# Usage

Install first (`pip install -e .`). Without `-o`, a single file is written next to the source as `name_pix.ext`.

## Resize

```bash
pixops photo.jpg --max 1200
```

```python
from pixops import process

process("photo.jpg", "photo.webp", max_side=1200)
```

## Crop

Square from the center, then optionally shrink:

```bash
pixops photo.jpg --crop 1:1 --max 1200
```

```python
from pixops import process

process("photo.jpg", "square.webp", crop="1:1", max_side=1200)
```

A pixel box is `left,top,width,height`:

```bash
pixops photo.jpg --crop 10,20,400,300 -o cut.png
```

## Sharpen

Unsharp after resize so downscaled photos stay crisp:

```bash
pixops photo.jpg --max 1200 --sharpen
```

```python
from pixops import process

process("photo.jpg", "photo.webp", max_side=1200, sharpen=True)
```

## Brightness and contrast

Factor `1.0` leaves the photo alone. Above `1` brightens or adds punch; `0` is black for brightness or flat gray for contrast:

```bash
pixops photo.jpg --brightness 1.1 --contrast 1.2 -o punchy.jpg
```

```python
from pixops import process

process("photo.jpg", "punchy.jpg", brightness=1.1, contrast=1.2)
```

## Saturation

Factor `1.0` leaves color alone. Above `1` makes hues stronger; `0` is grayscale:

```bash
pixops photo.jpg --saturate 1.3 -o vivid.jpg
```

```python
from pixops import process

process("photo.jpg", "vivid.jpg", saturate=1.3)
```

## Blur

Soften a photo after it has been resized. The radius is in output pixels. On a cutout, the alpha is blurred too, which feathers the edge:

```bash
pixops photo.jpg --max 800 --blur 2 -o soft.jpg
```

```python
from pixops import process

process("photo.jpg", "soft.jpg", max_side=800, blur=2)
```

## Border

Stroke around the image after padding. Defaults to black; set `--border-color` for another fill:

```bash
pixops photo.jpg --border 8 --border-color "#111111" -o framed.jpg
```

```python
from pixops import process

process("photo.jpg", "framed.jpg", border=8, border_color="#111111")
```

## Rounded corners

Clip the outer corners after resize, canvas, padding, and border. Use PNG or WebP so the corners stay transparent:

```bash
pixops tile.png --corners 48 -o rounded.png
```

```python
from pixops import process

process("tile.png", "rounded.png", corners=48)
```

## Grayscale

```bash
pixops photo.jpg --gray -o photo-gray.png
```

```python
from pixops import process

process("photo.jpg", "photo-gray.png", gray=True)
```

## Catalog canvas

Every product on a 1000×1000 white square:

```bash
pixops shots/ -o tiles/ --canvas 1000x1000 --bg "#FFFFFF"
```

```python
from pixops import process_many

process_many("shots/", "tiles/", canvas_size=(1000, 1000), background="#FFFFFF")
```

A cutout keeps transparent margins on PNG or WebP. JPEG flattens them to white:

```bash
pixops cutout.png --canvas 1000x1000 --bg transparent -o tile.png
```

```python
process("cutout.png", "tile.png", canvas_size=(1000, 1000), background="transparent")
```

## Padding

Add a margin and keep the photo the same size. `40` is every side. `10,20` is vertical, then horizontal. `10,20,10,20` is top, right, bottom, left.

```bash
pixops cutout.png --pad 40 --bg transparent -o padded.png
```

```python
process("cutout.png", "padded.png", pad=40, background="transparent")
```

## Strip metadata

Orientation is fixed on load. Use `--strip` if the output should not keep the remaining EXIF or ICC profile:

```bash
pixops photo.jpg --max 1200 --strip -o clean.jpg
```

```python
process("photo.jpg", "clean.jpg", max_side=1200, strip=True)
```

## Smallest useful file

```bash
pixops photo.jpg --format webp --max-bytes 150kb
```

```python
process("photo.jpg", "photo.webp", fmt="webp", max_bytes="150kb")
```

Quality falls first; if that is not enough the image is scaled down until it fits.

## Scripts in this repo

```bash
python examples/resize_one.py photo.jpg
python examples/catalog_tile.py product.jpg
```
