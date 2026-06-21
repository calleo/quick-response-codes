# Quick Response Codes

Generate simple, standard, square QR codes for ads. Python + [`uv`](https://docs.astral.sh/uv/),
a [Click](https://click.palletsprojects.com/) CLI, and a GitHub workflow that regenerates
the codes from a spec file and commits them back to the repo.

## Requirements

- Python 3.14
- [`uv`](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

## Usage

The CLI is exposed as `qrgen`. Run it through `uv run`.

### Generate a single QR code

You control the URL, foreground color, and background color:

```bash
uv run qrgen generate \
  --url "https://www.mentimeter.com" \
  --fg "#1A1A2E" \
  --bg "#FFFFFF" \
  --name homepage
```

Colors accept any PIL-recognized value — named colors (`black`, `white`) or hex
(`#FEE715`). Codes are written to the `qr-codes/` folder by default.

Options:

| Option | Description | Default |
| --- | --- | --- |
| `--url` | URL/text to encode (required) | — |
| `--name` | Output filename stem | slug of the URL |
| `--fg` / `--foreground` | Foreground (module) color | `black` |
| `--bg` / `--background` | Background color | `white` |
| `--output-dir` | Destination folder | `qr-codes` |
| `--box-size` | Pixels per module | `10` |
| `--border` | Quiet-zone width (modules) | `4` |

### Generate a batch from specs

Define your ad QR codes in [`specs.json`](specs.json):

```json
[
  {
    "name": "homepage",
    "url": "https://www.mentimeter.com",
    "foreground": "#1A1A2E",
    "background": "#FFFFFF"
  }
]
```

Then generate them all:

```bash
uv run qrgen batch specs.json
```

## Generated codes

Generated PNGs live in [`qr-codes/`](qr-codes/) and are tracked in git, so they're
versioned alongside the specs that produced them.

## Automation

The [`Generate QR codes`](.github/workflows/generate-qr-codes.yml) workflow runs on
pushes to `main` (when `specs.json` or the generator changes) and on manual dispatch.
It regenerates every code from `specs.json` and commits any changes back to the repo.
