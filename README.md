# pixops

Local image utilities. Resize, convert, compress, grayscale, or drop a photo onto a fixed canvas. Nothing is uploaded.

Sister library of [cleanbg](https://github.com/fhuayta/cleanbg) (background removal). This package is only [Pillow](https://python-pillow.org/) — no ONNX models, no GPU.

## Install

Python 3.11+.

```bash
pip install pixops
```

From this repo:

```bash
pip install -e .
```

## CLI

```bash
pixops photo.jpg --max 1200
pixops photo.jpg --gray -o photo-gray.png
pixops photo.jpg --format webp --quality 80
pixops photo.jpg --max-bytes 150kb --format webp
pixops photo.jpg --crop 1:1 --max 1200 --sharpen
pixops photo.jpg --max 800 --blur 2 -o soft.jpg
pixops tile.png --corners 48 -o rounded.png
pixops photo.jpg --border 8 --border-color "#111111" -o framed.jpg
pixops photo.jpg --brightness 1.1 --contrast 1.2 -o punchy.jpg
pixops photo.jpg --saturate 1.3 -o vivid.jpg
pixops product.jpg --canvas 1000x1000 --bg "#FFFFFF" -o product.png
pixops cutout.png --canvas 1000x1000 --bg transparent -o tile.png
pixops cutout.png --pad 40 --bg transparent -o padded.png
pixops photo.jpg --max 1200 --strip -o clean.jpg
pixops shots/ -o out/ --max 1000
```

Without `-o`, a single file is written next to the source as `photo_pix.jpg`. `python -m pixops` does the same as the CLI.

## Library

```python
from pixops import process

result = process("photo.jpg", "photo.webp", max_side=1200, quality=80)
print(result.output, result.bytes_written)
```

`source` can be a path, `Path`, `PIL.Image`, bytes, or an open file. Skip `output` if you only want the image object.

A folder does not need a model — each file is cheap:

```python
from pixops import process_many

for item in process_many("shots/", "out/", max_side=1000, gray=True):
    print(item.source, "->", item.output)
```

Center crop to a square, then shrink:

```python
process("photo.jpg", "square.webp", crop="1:1", max_side=1200, sharpen=True)
```

Soften after resize. The radius is in output pixels, and an alpha channel is blurred with the color:

```python
process("photo.jpg", "soft.jpg", max_side=800, blur=2)
```

Round the outer corners after every other transform. PNG and WebP keep the clipped corners transparent; JPEG flattens them to white:

```python
process("tile.png", "rounded.png", corners=48)
```

Frame a photo with a solid stroke. The color is separate from the canvas fill so catalog tiles can stay white while the border is dark:

```python
process("photo.jpg", "framed.jpg", border=8, border_color="#111111")
```

Lift a flat phone photo a little. `1.0` is unchanged; values above `1` brighten or add punch:

```python
process("photo.jpg", "punchy.jpg", brightness=1.1, contrast=1.2)
```

Push color without touching brightness. `0` is grayscale; above `1` makes hues stronger:

```python
process("photo.jpg", "vivid.jpg", saturate=1.3)
```

Catalog tile (subject fitted, white square, or a transparent one for a cutout):

```python
process(
    "product.jpg",
    "tile.png",
    canvas_size=(1000, 1000),
    background="#FFFFFF",
)

process(
    "cutout.png",
    "tile.png",
    canvas_size=(1000, 1000),
    background="transparent",
)
```

Extra margin without locking the size:

```python
process("cutout.png", "padded.png", pad=40, background="transparent")
```

## What it does

| Flag / argument | Effect |
| --- | --- |
| `--max` / `max_side` | longest side, keep aspect |
| `--width` `--height` `--fit` | box with contain, cover, or stretch |
| `--crop` / `crop` | center ratio `1:1` or box `10,20,400,300` |
| `--canvas` / `canvas_size` | letterbox onto WxH |
| `--bg` / `background` | fill for canvas and pad: `#RRGGBB`, `#RRGGBBAA`, or `transparent` |
| `--pad` / `pad` | margin: `40`, `10,20`, or `10,20,10,20` |
| `--gray` / `gray` | black and white |
| `--brightness` / `brightness` | brightness factor; `1.0` unchanged |
| `--contrast` / `contrast` | contrast factor; `1.0` unchanged |
| `--saturate` / `saturate` | saturation factor; `1.0` unchanged, `0` grayscale |
| `--format` / `fmt` | png, jpg, webp, avif |
| `--quality` | JPEG/WebP quality |
| `--max-bytes` | drop quality, then scale, until it fits |
| `--blur` / `blur` | Gaussian blur radius in pixels; alpha is blurred too |
| `--border` / `border` | stroke width in pixels around the image |
| `--border-color` / `border_color` | stroke fill: `#RRGGBB`, `#RRGGBBAA`, or `transparent` |
| `--corners` / `corners` | round the outer corners; clipped pixels stay transparent |
| `--sharpen` / `sharpen` | unsharp after transforms (helps after resize) |
| `--strip` / `strip` | drop EXIF and ICC when saving |
| `--rotate` `--flip-x` `--flip-y` | geometry |
| `-r` / `--suffix` | recurse folders; default filename suffix `_pix` |

Phone JPEGs are rotated from EXIF before any transform.

Copy-paste recipes: [USAGE.md](USAGE.md). Runnable scripts live in `examples/`.

## How it works

`pixops` is a thin API over Pillow. It loads the photo, applies the transforms you asked for (crop, resize, canvas, pad, border, grayscale, brightness, contrast, saturate, rotate, flip, blur, sharpen, rounded corners), then encodes PNG, JPEG, WebP, or AVIF. Crop runs before resize, so `--crop 1:1 --max 1200` is a 1200px square. Tone controls run after grayscale and before blur. `--blur` is a Gaussian blur after those steps, in output pixels, including the alpha channel. `--sharpen` is an unsharp mask after the blur. `--border` draws a stroke after padding; `--corners` clips the outer edge last so the stroke is included. `--max-bytes` lowers quality first and scales the image only if it still does not fit. `--strip` drops EXIF and ICC on save; otherwise remaining tags are kept. Everything runs on your machine.

## License

MIT © [Franz Huayta Quevedo](https://github.com/fhuayta).
