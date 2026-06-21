"""Tests for the Click CLI."""

import json

from click.testing import CliRunner

from qrgen.cli import _slugify, cli


def test_slugify():
    assert _slugify("Pricing Ad!") == "pricing-ad"
    assert _slugify("www.mentimeter.com/pricing") == "www-mentimeter-com-pricing"
    assert _slugify("") == "qr-code"
    assert _slugify("---") == "qr-code"


def test_generate_single(tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "generate",
            "--url", "https://example.com",
            "--name", "homepage",
            "--fg", "#101820",
            "--bg", "#FEE715",
            "--output-dir", str(tmp_path),
        ],
    )

    assert result.exit_code == 0, result.output
    assert (tmp_path / "homepage.png").exists()


def test_generate_name_defaults_to_url_slug(tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["generate", "--url", "https://example.com/foo", "--output-dir", str(tmp_path)],
    )

    assert result.exit_code == 0, result.output
    assert (tmp_path / "example-com-foo.png").exists()


def test_batch_generates_all_specs(tmp_path):
    specs = [
        {"name": "one", "url": "https://example.com/1"},
        {"name": "two", "url": "https://example.com/2", "foreground": "#FFFFFF", "background": "#196CFF"},
    ]
    specs_file = tmp_path / "specs.json"
    specs_file.write_text(json.dumps(specs))
    out_dir = tmp_path / "out"

    runner = CliRunner()
    result = runner.invoke(cli, ["batch", str(specs_file), "--output-dir", str(out_dir)])

    assert result.exit_code == 0, result.output
    assert (out_dir / "one.png").exists()
    assert (out_dir / "two.png").exists()


def test_batch_rejects_missing_required_field(tmp_path):
    specs_file = tmp_path / "specs.json"
    specs_file.write_text(json.dumps([{"name": "no-url"}]))

    runner = CliRunner()
    result = runner.invoke(cli, ["batch", str(specs_file), "--output-dir", str(tmp_path)])

    assert result.exit_code != 0
    assert "missing a required field" in result.output


def test_batch_rejects_non_array(tmp_path):
    specs_file = tmp_path / "specs.json"
    specs_file.write_text(json.dumps({"not": "a list"}))

    runner = CliRunner()
    result = runner.invoke(cli, ["batch", str(specs_file), "--output-dir", str(tmp_path)])

    assert result.exit_code != 0
    assert "JSON array" in result.output
