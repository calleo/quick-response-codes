"""Core QR-code generation logic."""

from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_M


def generate_qr(
    url: str,
    output_path: Path,
    *,
    foreground: str = "black",
    background: str = "white",
    box_size: int = 10,
    border: int = 4,
) -> Path:
    """Generate a simple, square QR code and write it to ``output_path``.

    Args:
        url: The data the QR code encodes (typically a URL).
        output_path: Where to write the PNG image.
        foreground: Color of the QR modules (any PIL-accepted color, e.g.
            ``"black"`` or ``"#1a1a1a"``).
        background: Color of the background.
        box_size: Pixels per QR module — controls the output resolution.
        border: Width of the quiet zone, in modules (4 is the spec minimum).

    Returns:
        The path the image was written to.
    """
    qr = qrcode.QRCode(
        version=None,  # auto-size to fit the data
        error_correction=ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color=foreground, back_color=background)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path)
    return output_path
