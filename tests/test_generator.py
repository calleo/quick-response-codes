"""Tests for the core QR-code generation logic."""

from PIL import Image

from qrgen.generator import generate_qr


def _hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def test_generate_qr_writes_a_square_png(tmp_path):
    out = generate_qr("https://example.com", tmp_path / "code.png")

    assert out.exists()
    with Image.open(out) as img:
        assert img.format == "PNG"
        assert img.width == img.height  # square


def test_generate_qr_creates_parent_dirs(tmp_path):
    out = generate_qr("https://example.com", tmp_path / "nested" / "deep" / "code.png")

    assert out.exists()


def test_generate_qr_applies_custom_colors(tmp_path):
    fg, bg = "#101820", "#FEE715"
    out = generate_qr(
        "https://example.com",
        tmp_path / "code.png",
        foreground=fg,
        background=bg,
    )

    with Image.open(out) as img:
        colors_present = {color for _, color in img.convert("RGB").getcolors()}
        # The quiet-zone corner is always background.
        corner = img.convert("RGB").getpixel((0, 0))

    assert colors_present == {_hex_to_rgb(fg), _hex_to_rgb(bg)}
    assert corner == _hex_to_rgb(bg)


def test_box_size_scales_resolution(tmp_path):
    small = generate_qr("https://example.com", tmp_path / "small.png", box_size=5)
    large = generate_qr("https://example.com", tmp_path / "large.png", box_size=20)

    with Image.open(small) as s, Image.open(large) as l:
        assert l.width > s.width
