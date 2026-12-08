# pixops

[![PyPI version](https://img.shields.io/pypi/v/pixops.svg)](https://pypi.org/project/pixops/)
[![Python versions](https://img.shields.io/pypi/pyversions/pixops.svg)](https://pypi.org/project/pixops/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Local image utilities. Resize, convert, compress, grayscale, or drop a photo onto a fixed canvas. Nothing is uploaded.

Sister library of [cleanbg](https://github.com/fhuayta/cleanbg) (background removal). This package is only [Pillow](https://python-pillow.org/) — no ONNX models, no GPU.

## Features

- CLI and Python API
- Resize by longest side or width/height with contain, cover, or stretch
- Center crop by ratio or pixel box
- Catalog canvas and padding with solid or transparent fill
- Grayscale, brightness, contrast, and saturation
- Gaussian blur, unsharp sharpen, border, and rounded corners
- Encode PNG, JPEG, WebP, or AVIF with quality and max-bytes targets
- Strip EXIF/ICC on save; EXIF orientation applied on load
- Batch a folder of images

## Requirements

- Python 3.11+
- Pillow

## Install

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

Batch a folder:

```python
from pixops import process_many

for item in process_many("shots/", "out/", max_side=1000, gray=True):
    print(item.source, "->", item.output)
```

Common transforms:

```python
process("photo.jpg", "square.webp", crop="1:1", max_side=1200, sharpen=True)
process("photo.jpg", "soft.jpg", max_side=800, blur=2)
process("tile.png", "rounded.png", corners=48)
process("photo.jpg", "framed.jpg", border=8, border_color="#111111")
process("photo.jpg", "punchy.jpg", brightness=1.1, contrast=1.2)
process("photo.jpg", "vivid.jpg", saturate=1.3)
process("product.jpg", "tile.png", canvas_size=(1000, 1000), background="#FFFFFF")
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

`pixops` is a thin API over Pillow. It loads the photo, applies the transforms you asked for, then encodes PNG, JPEG, WebP, or AVIF. Everything runs on your machine.

## License

MIT © [Franz Huayta](https://github.com/fhuayta).
