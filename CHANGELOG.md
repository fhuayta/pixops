# Changelog

## 0.1.10

- Saturation (`--saturate 1.3` / `saturate=1.3`). Factor `1.0` is unchanged; `0` is grayscale. Alpha is preserved.
- Packaging polish for PyPI (metadata, Trusted Publishing workflow, README badges).

## 0.1.9

- Brightness and contrast (`--brightness 1.1`, `--contrast 1.2`). Factor `1.0` is unchanged. Alpha is preserved.

## 0.1.8

- Image border (`--border 8` / `border=8`). Color defaults to `#000000` (`--border-color`). Applied after padding and before rounded corners.

## 0.1.7

- Rounded corners (`--corners 48` / `corners=48`). Applied after padding. Clipped pixels stay transparent on PNG and WebP.

## 0.1.6

- Gaussian blur (`--blur 2` / `blur=2`). The radius is in pixels after resize and flips. Alpha is blurred with the color.

## 0.1.5

- Drop EXIF and ICC on save (`--strip` / `strip=True`). Without it, remaining tags are kept after EXIF orientation is applied on load.

## 0.1.4

- Margin around the image (`--pad 40`, `10,20`, or `10,20,10,20`). Uses the same fill as the canvas, including `transparent`.

## 0.1.3

- Canvas fill can be `transparent` or an 8-digit hex (`#RRGGBBAA`). Opaque `#RRGGBB` is unchanged. Use PNG or WebP if the margins should stay transparent.

## 0.1.2

- Unsharp mask after transforms (`--sharpen` / `sharpen=True`). Useful after resize.

## 0.1.1

- Center crop by ratio (`--crop 1:1`) or box (`--crop 10,20,400,300`). Crop runs before resize.

## 0.1.0

- First release: resize, grayscale, canvas, format conversion, quality, and max-bytes encode.
- CLI `pixops` and batch folders. EXIF orientation on load.
