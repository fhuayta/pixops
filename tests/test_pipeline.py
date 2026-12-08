from pathlib import Path

from PIL import Image

from pixops.cli import main
from pixops.pipeline import process, process_many


def test_process_writes_webp(tmp_path: Path) -> None:
    src = tmp_path / "in.jpg"
    Image.new("RGB", (400, 200), "orange").save(src, quality=90)
    dest = tmp_path / "out.webp"
    result = process(src, dest, max_side=200, quality=80)
    assert result.output == dest
    assert dest.is_file()
    assert Image.open(dest).size == (200, 100)
    assert result.bytes_written and result.bytes_written > 0


def test_process_many_folder(tmp_path: Path) -> None:
    folder = tmp_path / "shots"
    folder.mkdir()
    Image.new("RGB", (30, 30), "red").save(folder / "a.png")
    Image.new("RGB", (30, 30), "blue").save(folder / "b.png")
    out = tmp_path / "out"
    results = process_many(folder, out, gray=True)
    assert len(results) == 2
    assert (out / "a_pix.png").is_file()


def test_cli_max_side(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (300, 150), "teal").save(src)
    dest = tmp_path / "small.png"
    assert main([str(src), "--max", "150", "-o", str(dest)]) == 0
    assert Image.open(dest).size == (150, 75)


def test_process_crop_then_max(tmp_path: Path) -> None:
    src = tmp_path / "wide.png"
    Image.new("RGB", (400, 200), "orange").save(src)
    dest = tmp_path / "square.png"
    result = process(src, dest, crop="1:1", max_side=100)
    assert Image.open(dest).size == (100, 100)
    assert result.bytes_written and result.bytes_written > 0


def test_cli_crop(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (300, 150), "teal").save(src)
    dest = tmp_path / "square.png"
    assert main([str(src), "--crop", "1:1", "-o", str(dest)]) == 0
    assert Image.open(dest).size == (150, 150)


def test_cli_strip(tmp_path: Path) -> None:
    src = tmp_path / "photo.jpg"
    image = Image.new("RGB", (40, 20), "navy")
    exif = image.getexif()
    exif[271] = "TestCam"
    image.save(src, exif=exif, quality=90)
    dest = tmp_path / "clean.jpg"
    assert main([str(src), "--strip", "-o", str(dest)]) == 0
    assert dict(Image.open(dest).getexif()) == {}


def test_process_keeps_exif_by_default(tmp_path: Path) -> None:
    src = tmp_path / "photo.jpg"
    image = Image.new("RGB", (40, 20), "navy")
    exif = image.getexif()
    exif[271] = "TestCam"
    image.save(src, exif=exif, quality=90)
    dest = tmp_path / "kept.jpg"
    process(src, dest)
    assert dict(Image.open(dest).getexif()).get(271) == "TestCam"


def test_cli_pad(tmp_path: Path) -> None:
    src = tmp_path / "cutout.png"
    Image.new("RGBA", (20, 10), (255, 0, 0, 255)).save(src)
    dest = tmp_path / "padded.png"
    assert main([str(src), "--pad", "4", "--bg", "transparent", "-o", str(dest)]) == 0
    out = Image.open(dest)
    assert out.size == (28, 18)
    assert out.getpixel((0, 0))[3] == 0
    assert out.getpixel((4, 4))[:3] == (255, 0, 0)


def test_cli_transparent_canvas(tmp_path: Path) -> None:
    src = tmp_path / "cutout.png"
    Image.new("RGBA", (20, 10), (255, 0, 0, 255)).save(src)
    dest = tmp_path / "tile.png"
    assert main([str(src), "--canvas", "40x40", "--bg", "transparent", "-o", str(dest)]) == 0
    out = Image.open(dest)
    assert out.mode == "RGBA"
    assert out.size == (40, 40)
    assert out.getpixel((0, 0))[3] == 0


def test_cli_saturate(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (20, 20), (220, 40, 40)).save(src)
    dest = tmp_path / "vivid.png"
    assert main([str(src), "--saturate", "0", "-o", str(dest)]) == 0
    pixel = Image.open(dest).getpixel((0, 0))
    assert pixel[0] == pixel[1] == pixel[2]


def test_cli_brightness_contrast(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (20, 20), (180, 180, 180)).save(src)
    dest = tmp_path / "punchy.png"
    assert main([str(src), "--brightness", "1.2", "--contrast", "1.3", "-o", str(dest)]) == 0
    assert Image.open(dest).size == (20, 20)
    assert Image.open(dest).getpixel((0, 0)) != (180, 180, 180)


def test_cli_border(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (20, 10), "red").save(src)
    dest = tmp_path / "framed.png"
    assert main([str(src), "--border", "4", "--border-color", "#00FF00", "-o", str(dest)]) == 0
    out = Image.open(dest)
    assert out.size == (28, 18)
    assert out.getpixel((0, 0)) == (0, 255, 0)
    assert out.getpixel((4, 4)) == (255, 0, 0)


def test_cli_corners(tmp_path: Path) -> None:
    src = tmp_path / "tile.png"
    Image.new("RGBA", (40, 40), (0, 128, 255, 255)).save(src)
    dest = tmp_path / "rounded.png"
    assert main([str(src), "--corners", "12", "-o", str(dest)]) == 0
    out = Image.open(dest)
    assert out.size == (40, 40)
    assert out.getpixel((0, 0))[3] == 0
    assert out.getpixel((20, 20))[:3] == (0, 128, 255)


def test_cli_blur(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    image = Image.new("RGB", (20, 20), "white")
    for y in range(20):
        image.putpixel((0, y), (0, 0, 0))
    image.save(src)
    dest = tmp_path / "soft.png"
    assert main([str(src), "--blur", "2", "-o", str(dest)]) == 0
    out = Image.open(dest)
    assert out.size == (20, 20)
    assert out.getpixel((1, 10)) != (255, 255, 255)


def test_cli_sharpen(tmp_path: Path) -> None:
    src = tmp_path / "photo.png"
    image = Image.new("RGB", (200, 100), "white")
    for x in range(100):
        for y in range(100):
            image.putpixel((x, y), (0, 0, 0))
    image.save(src)
    dest = tmp_path / "crisp.png"
    assert main([str(src), "--max", "100", "--sharpen", "-o", str(dest)]) == 0
    assert Image.open(dest).size == (100, 50)
