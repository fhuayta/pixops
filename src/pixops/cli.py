from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pixops.exceptions import PixOpsError
from pixops.ops import parse_size
from pixops.pipeline import process_many


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pixops",
        description="Resize, convert, compress, or recolor a photo or a folder of photos.",
        epilog=(
            "examples:\n"
            "  pixops photo.jpg --max 1200\n"
            "  pixops photo.jpg --gray -o photo-gray.png\n"
            "  pixops shots/ -o out/ --max 1000 --canvas 1000x1000 --bg '#FFFFFF'\n"
            "  pixops cutout.png --canvas 1000x1000 --bg transparent -o tile.png\n"
            "  pixops cutout.png --pad 40 --bg transparent -o padded.png\n"
            "  pixops photo.jpg --crop 1:1 --max 1200 --sharpen\n"
            "  pixops photo.jpg --max 800 --blur 2 -o soft.jpg\n"
            "  pixops tile.png --corners 48 -o rounded.png\n"
            "  pixops photo.jpg --border 8 --border-color '#111111' -o framed.jpg\n"
            "  pixops photo.jpg --brightness 1.1 --contrast 1.2 -o punchy.jpg\n"
            "  pixops photo.jpg --saturate 1.3 -o vivid.jpg\n"
            "  pixops photo.jpg --format webp --max-bytes 150kb\n"
            "  pixops photo.jpg --max 1200 --strip -o clean.jpg"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="image file or directory")
    parser.add_argument("-o", "--output", help="output file or directory")
    parser.add_argument(
        "--max",
        dest="max_side",
        type=int,
        metavar="PX",
        help="longest side in pixels; keeps aspect ratio",
    )
    parser.add_argument("--width", type=int, help="target width in pixels")
    parser.add_argument("--height", type=int, help="target height in pixels")
    parser.add_argument(
        "--fit",
        choices=("contain", "cover", "stretch"),
        default="contain",
        help="how to fill width x height (default: contain)",
    )
    parser.add_argument(
        "--crop",
        metavar="SPEC",
        help="center crop by ratio (1:1) or box (10,20,400,300)",
    )
    parser.add_argument(
        "--canvas",
        metavar="WxH",
        help="letterbox onto a fixed canvas, e.g. 1000x1000",
    )
    parser.add_argument(
        "--bg",
        default="#FFFFFF",
        help="fill for --canvas and --pad: #RRGGBB, #RRGGBBAA, or transparent (default: #FFFFFF)",
    )
    parser.add_argument(
        "--pad",
        metavar="PX",
        help="margin around the image: 40, 10,20, or 10,20,10,20",
    )
    parser.add_argument("--gray", action="store_true", help="convert to grayscale")
    parser.add_argument(
        "--brightness",
        type=float,
        metavar="FACTOR",
        help="brightness multiplier; 1.0 is unchanged, 0 is black",
    )
    parser.add_argument(
        "--contrast",
        type=float,
        metavar="FACTOR",
        help="contrast multiplier; 1.0 is unchanged, 0 is flat gray",
    )
    parser.add_argument(
        "--saturate",
        type=float,
        metavar="FACTOR",
        help="saturation multiplier; 1.0 is unchanged, 0 is grayscale",
    )
    parser.add_argument(
        "--blur",
        type=float,
        metavar="RADIUS",
        help="Gaussian blur radius in pixels, after resize and flips",
    )
    parser.add_argument(
        "--border",
        type=int,
        metavar="PX",
        help="stroke around the image after pad, before corners",
    )
    parser.add_argument(
        "--border-color",
        default="#000000",
        help="border fill: #RRGGBB, #RRGGBBAA, or transparent (default: #000000)",
    )
    parser.add_argument(
        "--corners",
        type=int,
        metavar="PX",
        help="round the outer corners after pad; use PNG or WebP to keep them transparent",
    )
    parser.add_argument(
        "--sharpen",
        action="store_true",
        help="unsharp mask after transforms (helps after resize)",
    )
    parser.add_argument("--rotate", type=float, default=0, metavar="DEG")
    parser.add_argument("--flip-x", action="store_true")
    parser.add_argument("--flip-y", action="store_true")
    parser.add_argument("--quality", type=int, default=85, help="JPEG/WebP quality (default: 85)")
    parser.add_argument(
        "--strip",
        action="store_true",
        help="drop EXIF and ICC profile when saving",
    )
    parser.add_argument(
        "--max-bytes",
        metavar="SIZE",
        help="shrink quality (then size) until the file fits, e.g. 150kb",
    )
    parser.add_argument(
        "--format",
        dest="fmt",
        help="output format: png, jpg, webp, avif",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="include subdirectories when the input is a folder",
    )
    parser.add_argument(
        "--suffix",
        default="_pix",
        help="filename suffix in batch mode (default: _pix)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    source = Path(args.input)
    if not source.exists():
        parser.error(f"not found: {source}")

    canvas_size = parse_size(args.canvas) if args.canvas else None

    def progress(index: int, total: int, path: Path) -> None:
        print(f"[{index}/{total}] {path}", file=sys.stderr)

    try:
        results = process_many(
            source,
            args.output,
            recursive=args.recursive,
            suffix=args.suffix,
            fmt=args.fmt,
            max_side=args.max_side,
            width=args.width,
            height=args.height,
            fit=args.fit,
            crop=args.crop,
            canvas_size=canvas_size,
            background=args.bg,
            pad=args.pad,
            gray=args.gray,
            brightness=args.brightness,
            contrast=args.contrast,
            saturate=args.saturate,
            degrees=args.rotate,
            flip_x=args.flip_x,
            flip_y=args.flip_y,
            blur=args.blur,
            border=args.border,
            border_color=args.border_color,
            corners=args.corners,
            sharpen=args.sharpen,
            strip=args.strip,
            quality=args.quality,
            max_bytes=args.max_bytes,
            progress=progress if source.is_dir() else None,
        )
    except PixOpsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    for result in results:
        if result.output is not None:
            extra = f"  {result.bytes_written}B" if result.bytes_written else ""
            print(f"{result.output}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
