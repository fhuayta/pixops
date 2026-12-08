from __future__ import annotations

from io import BytesIO

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from pixops.exceptions import TransformError

Fit = str


def parse_color(value: str) -> tuple[int, int, int, int]:
    raw = value.strip().lower()
    if raw == "transparent":
        return 0, 0, 0, 0
    raw = raw.lstrip("#")
    if len(raw) in {3, 4}:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) == 6:
        raw += "ff"
    if len(raw) != 8:
        raise TransformError(
            f"invalid color: {value!r}; use #RRGGBB, #RRGGBBAA, or transparent"
        )
    try:
        return (
            int(raw[0:2], 16),
            int(raw[2:4], 16),
            int(raw[4:6], 16),
            int(raw[6:8], 16),
        )
    except ValueError as exc:
        raise TransformError(
            f"invalid color: {value!r}; use #RRGGBB, #RRGGBBAA, or transparent"
        ) from exc


def parse_size(value: str) -> tuple[int, int]:
    parts = value.lower().replace(" ", "").split("x")
    if len(parts) != 2:
        raise TransformError(f"size must look like 1000x1000, got {value!r}")
    try:
        width, height = int(parts[0]), int(parts[1])
    except ValueError as exc:
        raise TransformError(f"size must look like 1000x1000, got {value!r}") from exc
    if width <= 0 or height <= 0:
        raise TransformError("width and height must be positive")
    return width, height


def parse_crop(
    value: str | tuple[int, int] | tuple[int, int, int, int],
) -> tuple[str, tuple[int, ...]]:
    if isinstance(value, tuple):
        if len(value) == 2:
            rw, rh = value
            if rw <= 0 or rh <= 0:
                raise TransformError("crop ratio must be positive")
            return "aspect", (int(rw), int(rh))
        if len(value) == 4:
            left, top, width, height = value
            if width <= 0 or height <= 0:
                raise TransformError("crop box must be positive")
            return "box", (int(left), int(top), int(width), int(height))
        raise TransformError("crop tuple must be (w, h) or (left, top, width, height)")

    raw = value.strip().lower().replace(" ", "")
    if ":" in raw:
        parts = raw.split(":")
        if len(parts) != 2:
            raise TransformError(f"crop ratio must look like 1:1, got {value!r}")
        try:
            rw, rh = int(parts[0]), int(parts[1])
        except ValueError as exc:
            raise TransformError(f"crop ratio must look like 1:1, got {value!r}") from exc
        if rw <= 0 or rh <= 0:
            raise TransformError("crop ratio must be positive")
        return "aspect", (rw, rh)

    if "," in raw:
        parts = raw.split(",")
        if len(parts) != 4:
            raise TransformError(f"crop box must look like 10,20,400,300, got {value!r}")
        try:
            left, top, width, height = (int(part) for part in parts)
        except ValueError as exc:
            raise TransformError(f"crop box must look like 10,20,400,300, got {value!r}") from exc
        if width <= 0 or height <= 0:
            raise TransformError("crop box must be positive")
        return "box", (left, top, width, height)

    raise TransformError(f"crop must look like 1:1 or 10,20,400,300, got {value!r}")


def crop(
    image: Image.Image,
    spec: str | tuple[int, int] | tuple[int, int, int, int],
) -> Image.Image:
    kind, values = parse_crop(spec)
    if kind == "box":
        left, top, width, height = values
        right, bottom = left + width, top + height
        if left < 0 or top < 0 or right > image.width or bottom > image.height:
            raise TransformError(
                f"crop box {left},{top},{width},{height} is outside {image.width}x{image.height}"
            )
        return image.crop((left, top, right, bottom))

    ratio_w, ratio_h = values
    target = ratio_w / ratio_h
    current = image.width / image.height
    if abs(current - target) < 1e-6:
        return image.copy()
    if current > target:
        width = max(1, round(image.height * target))
        height = image.height
        left = (image.width - width) // 2
        top = 0
    else:
        width = image.width
        height = max(1, round(image.width / target))
        left = 0
        top = (image.height - height) // 2
    return image.crop((left, top, left + width, top + height))


def resize(
    image: Image.Image,
    *,
    max_side: int | None = None,
    width: int | None = None,
    height: int | None = None,
    fit: Fit = "contain",
) -> Image.Image:
    if max_side is not None and max_side <= 0:
        raise TransformError("max_side must be positive")
    if fit not in {"contain", "cover", "stretch"}:
        raise TransformError(f"unknown fit {fit!r}")

    src = image
    if max_side and not width and not height:
        longest = max(src.size)
        if longest <= max_side:
            return src.copy()
        scale = max_side / longest
        size = (max(1, round(src.width * scale)), max(1, round(src.height * scale)))
        return src.resize(size, Image.Resampling.LANCZOS)

    if width and height:
        box = (width, height)
        if fit == "stretch":
            return src.resize(box, Image.Resampling.LANCZOS)
        if fit == "cover":
            return ImageOps.fit(src, box, method=Image.Resampling.LANCZOS)
        fitted = ImageOps.contain(src, box, method=Image.Resampling.LANCZOS)
        return fitted

    if width:
        scale = width / src.width
        size = (width, max(1, round(src.height * scale)))
        return src.resize(size, Image.Resampling.LANCZOS)
    if height:
        scale = height / src.height
        size = (max(1, round(src.width * scale)), height)
        return src.resize(size, Image.Resampling.LANCZOS)
    return src.copy()


def grayscale(image: Image.Image) -> Image.Image:
    if image.mode in {"RGBA", "LA"}:
        alpha = image.getchannel("A")
        gray = ImageOps.grayscale(image.convert("RGB")).convert("RGBA")
        gray.putalpha(alpha)
        return gray
    return ImageOps.grayscale(image)


def canvas(
    image: Image.Image,
    width: int,
    height: int,
    *,
    color: str = "#FFFFFF",
) -> Image.Image:
    if width <= 0 or height <= 0:
        raise TransformError("canvas size must be positive")
    red, green, blue, alpha = parse_color(color)
    needs_alpha = alpha < 255 or image.mode in {"RGBA", "LA"}
    mode = "RGBA" if needs_alpha else "RGB"
    fill: tuple[int, ...] = (red, green, blue, alpha) if mode == "RGBA" else (red, green, blue)
    board = Image.new(mode, (width, height), fill)
    fitted = ImageOps.contain(image.convert(mode), (width, height), method=Image.Resampling.LANCZOS)
    x = (width - fitted.width) // 2
    y = (height - fitted.height) // 2
    if mode == "RGBA":
        board.paste(fitted, (x, y), fitted)
    else:
        board.paste(fitted, (x, y))
    return board


def parse_pad(value: int | str | tuple[int, ...]) -> tuple[int, int, int, int]:
    if isinstance(value, int):
        parts: tuple[int, ...] = (value,)
    elif isinstance(value, tuple):
        parts = tuple(int(part) for part in value)
    else:
        raw = value.strip().lower().replace(" ", "")
        try:
            parts = tuple(int(part) for part in raw.split(","))
        except ValueError as exc:
            raise TransformError(
                f"pad must look like 40, 10,20, or 10,20,10,20, got {value!r}"
            ) from exc

    if len(parts) == 1:
        top = right = bottom = left = parts[0]
    elif len(parts) == 2:
        top = bottom = parts[0]
        right = left = parts[1]
    elif len(parts) == 4:
        top, right, bottom, left = parts
    else:
        raise TransformError(
            f"pad must look like 40, 10,20, or 10,20,10,20, got {value!r}"
        )
    if min(top, right, bottom, left) < 0:
        raise TransformError("pad cannot be negative")
    return top, right, bottom, left


def pad(
    image: Image.Image,
    amount: int | str | tuple[int, ...],
    *,
    color: str = "#FFFFFF",
) -> Image.Image:
    top, right, bottom, left = parse_pad(amount)
    if top == right == bottom == left == 0:
        return image.copy()
    red, green, blue, alpha = parse_color(color)
    needs_alpha = alpha < 255 or image.mode in {"RGBA", "LA"}
    mode = "RGBA" if needs_alpha else "RGB"
    fill: tuple[int, ...] = (red, green, blue, alpha) if mode == "RGBA" else (red, green, blue)
    width = image.width + left + right
    height = image.height + top + bottom
    board = Image.new(mode, (width, height), fill)
    pasted = image.convert(mode)
    if mode == "RGBA":
        board.paste(pasted, (left, top), pasted)
    else:
        board.paste(pasted, (left, top))
    return board


def border(
    image: Image.Image,
    width: int,
    *,
    color: str = "#000000",
) -> Image.Image:
    """Draw a stroke around the image. Existing alpha is preserved inside."""
    if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
        raise TransformError("border width must be a positive integer")
    red, green, blue, alpha = parse_color(color)
    needs_alpha = alpha < 255 or image.mode in {"RGBA", "LA"}
    mode = "RGBA" if needs_alpha else "RGB"
    fill: tuple[int, ...] = (red, green, blue, alpha) if mode == "RGBA" else (red, green, blue)
    out_w = image.width + width * 2
    out_h = image.height + width * 2
    board = Image.new(mode, (out_w, out_h), fill)
    board.paste(image.convert(mode), (width, width))
    return board


def round_corners(image: Image.Image, radius: int) -> Image.Image:
    """Clip the outer corners. Existing alpha is kept and then masked."""
    if isinstance(radius, bool) or not isinstance(radius, int) or radius <= 0:
        raise TransformError("corner radius must be a positive integer")
    src = image.convert("RGBA")
    limit = min(src.width, src.height) // 2
    if limit <= 0:
        return src
    mask = Image.new("L", src.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, src.width, src.height),
        radius=min(radius, limit),
        fill=255,
    )
    src.putalpha(ImageChops.multiply(src.getchannel("A"), mask))
    return src


def _enhance_rgb(
    image: Image.Image,
    *,
    kind: str,
    factor: float,
) -> Image.Image:
    if factor < 0:
        raise TransformError(f"{kind} factor cannot be negative")
    if abs(factor - 1.0) < 1e-9:
        return image.copy()
    enhancers = {
        "brightness": ImageEnhance.Brightness,
        "contrast": ImageEnhance.Contrast,
        "saturate": ImageEnhance.Color,
    }
    enhancer_cls = enhancers.get(kind)
    if enhancer_cls is None:
        raise TransformError(f"unknown enhance kind {kind!r}")
    if image.mode in {"RGBA", "LA"}:
        alpha = image.getchannel("A")
        rgb = enhancer_cls(image.convert("RGB")).enhance(factor)
        out = rgb.convert("RGBA")
        out.putalpha(alpha)
        return out
    if image.mode == "P":
        return enhancer_cls(image.convert("RGB")).enhance(factor)
    return enhancer_cls(image).enhance(factor)


def brightness(image: Image.Image, factor: float) -> Image.Image:
    """Scale brightness. 1.0 leaves the image unchanged; 0 is black."""
    return _enhance_rgb(image, kind="brightness", factor=factor)


def contrast(image: Image.Image, factor: float) -> Image.Image:
    """Scale contrast. 1.0 leaves the image unchanged; 0 is flat gray."""
    return _enhance_rgb(image, kind="contrast", factor=factor)


def saturate(image: Image.Image, factor: float) -> Image.Image:
    """Scale color saturation. 1.0 leaves the image unchanged; 0 is grayscale."""
    return _enhance_rgb(image, kind="saturate", factor=factor)


def blur(image: Image.Image, radius: float = 2) -> Image.Image:
    """Gaussian blur. Palette images are expanded first. Alpha is blurred too."""
    if radius <= 0:
        raise TransformError("blur radius must be positive")
    src = image
    if src.mode == "P":
        src = src.convert("RGBA" if "transparency" in src.info else "RGB")
    return src.filter(ImageFilter.GaussianBlur(radius=radius))


def sharpen(
    image: Image.Image,
    *,
    percent: int = 150,
    radius: float = 1.5,
    threshold: int = 3,
) -> Image.Image:
    if percent <= 0:
        raise TransformError("sharpen percent must be positive")
    if radius <= 0:
        raise TransformError("sharpen radius must be positive")
    if threshold < 0:
        raise TransformError("sharpen threshold cannot be negative")

    mask = ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold)
    if image.mode in {"RGBA", "LA"}:
        alpha = image.getchannel("A")
        rgb = image.convert("RGB").filter(mask)
        out = rgb.convert("RGBA")
        out.putalpha(alpha)
        return out
    if image.mode == "P":
        return image.convert("RGB").filter(mask)
    return image.filter(mask)


def rotate(image: Image.Image, degrees: float) -> Image.Image:
    return image.rotate(-degrees, expand=True, resample=Image.Resampling.BICUBIC)


def flip(image: Image.Image, *, horizontal: bool = False, vertical: bool = False) -> Image.Image:
    out = image
    if horizontal:
        out = ImageOps.mirror(out)
    if vertical:
        out = ImageOps.flip(out)
    return out


def strip_metadata(image: Image.Image) -> Image.Image:
    """Drop EXIF, ICC, and other sidecar tags from a copy of the image."""
    out = image.copy()
    out.info = {}
    return out


def _metadata_save_kwargs(image: Image.Image, *, strip: bool) -> dict[str, object]:
    if strip:
        return {}
    kwargs: dict[str, object] = {}
    exif = image.info.get("exif")
    if exif:
        kwargs["exif"] = exif
    icc = image.info.get("icc_profile")
    if icc:
        kwargs["icc_profile"] = icc
    return kwargs


def encode_image(
    image: Image.Image,
    fmt: str,
    *,
    quality: int = 85,
    strip: bool = False,
) -> bytes:
    fmt = fmt.upper()
    if fmt == "JPG":
        fmt = "JPEG"
    buf = BytesIO()
    meta = _metadata_save_kwargs(image, strip=strip)
    to_save = strip_metadata(image) if strip else image

    if fmt == "JPEG":
        if to_save.mode in {"RGBA", "LA"}:
            bg = Image.new("RGB", to_save.size, (255, 255, 255))
            bg.paste(to_save, mask=to_save.split()[-1])
            to_save = bg
        elif to_save.mode != "RGB":
            to_save = to_save.convert("RGB")
        save_kwargs: dict[str, object] = {"quality": quality, "optimize": True}
    elif fmt == "WEBP":
        save_kwargs = {"quality": quality, "method": 4}
    elif fmt == "PNG":
        save_kwargs = {"optimize": True}
    elif fmt == "AVIF":
        save_kwargs = {"quality": quality}
    else:
        save_kwargs = {}

    save_kwargs.update(meta)
    to_save.save(buf, format=fmt, **save_kwargs)
    return buf.getvalue()


def encode_under_bytes(
    image: Image.Image,
    fmt: str,
    max_bytes: int,
    *,
    min_quality: int = 35,
    strip: bool = False,
) -> bytes:
    """Drop quality, then scale, until the file fits under max_bytes."""
    if max_bytes <= 0:
        raise TransformError("max_bytes must be positive")

    working = image
    for _ in range(8):
        for quality in range(90, min_quality - 1, -5):
            payload = encode_image(working, fmt, quality=quality, strip=strip)
            if len(payload) <= max_bytes:
                return payload
        next_w = max(1, int(working.width * 0.85))
        next_h = max(1, int(working.height * 0.85))
        if (next_w, next_h) == working.size:
            break
        working = working.resize((next_w, next_h), Image.Resampling.LANCZOS)

    payload = encode_image(working, fmt, quality=min_quality, strip=strip)
    if len(payload) > max_bytes:
        raise TransformError(
            f"could not fit image under {max_bytes} bytes (got {len(payload)})"
        )
    return payload
