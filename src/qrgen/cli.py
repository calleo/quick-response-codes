"""Command-line interface for generating QR codes."""

import json
import re
from pathlib import Path

import click

from .generator import generate_qr

DEFAULT_OUTPUT_DIR = Path("qr-codes")


def _slugify(name: str) -> str:
    """Turn an arbitrary name into a safe, lowercase filename stem."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "qr-code"


@click.group()
@click.version_option(package_name="quick-response-codes")
def cli() -> None:
    """Generate simple, standard, square QR codes for ads."""


@cli.command()
@click.option("--url", required=True, help="The URL (or text) the QR code encodes.")
@click.option(
    "--name",
    default=None,
    help="Output filename stem. Defaults to a slug derived from the URL.",
)
@click.option("--foreground", "--fg", default="black", show_default=True, help="Foreground (module) color.")
@click.option("--background", "--bg", default="white", show_default=True, help="Background color.")
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=DEFAULT_OUTPUT_DIR,
    show_default=True,
    help="Directory to write the QR code into.",
)
@click.option("--box-size", default=10, show_default=True, help="Pixels per QR module.")
@click.option("--border", default=4, show_default=True, help="Quiet-zone width, in modules.")
def generate(
    url: str,
    name: str | None,
    foreground: str,
    background: str,
    output_dir: Path,
    box_size: int,
    border: int,
) -> None:
    """Generate a single QR code."""
    stem = _slugify(name) if name else _slugify(re.sub(r"^https?://", "", url))
    output_path = output_dir / f"{stem}.png"
    generate_qr(
        url,
        output_path,
        foreground=foreground,
        background=background,
        box_size=box_size,
        border=border,
    )
    click.echo(f"Wrote {output_path}")


@cli.command()
@click.argument(
    "specs_file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default="specs.json",
)
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=DEFAULT_OUTPUT_DIR,
    show_default=True,
    help="Directory to write QR codes into.",
)
def batch(specs_file: Path, output_dir: Path) -> None:
    """Generate every QR code defined in a JSON specs file.

    The specs file is a JSON array of objects, each with at least ``url`` and
    ``name``, and optional ``foreground`` / ``background`` colors. Example:

    \b
        [
          {"name": "homepage", "url": "https://example.com",
           "foreground": "#101820", "background": "#FEE715"}
        ]
    """
    specs = json.loads(specs_file.read_text())
    if not isinstance(specs, list):
        raise click.ClickException("Specs file must contain a JSON array of objects.")

    for i, spec in enumerate(specs):
        try:
            url = spec["url"]
            name = spec["name"]
        except (KeyError, TypeError) as exc:
            raise click.ClickException(
                f"Spec #{i} is missing a required field ({exc}). "
                "Each spec needs at least 'name' and 'url'."
            ) from exc

        output_path = output_dir / f"{_slugify(name)}.png"
        generate_qr(
            url,
            output_path,
            foreground=spec.get("foreground", "black"),
            background=spec.get("background", "white"),
            box_size=spec.get("box_size", 10),
            border=spec.get("border", 4),
        )
        click.echo(f"Wrote {output_path}")

    click.echo(f"Done — {len(specs)} QR code(s) generated.")


if __name__ == "__main__":
    cli()
