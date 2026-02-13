# haze

Generate colorful gradient wallpapers with film-like grain.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage (MacBook default)

Default resolution is `3456x2234`.

```bash
python3 -m haze.cli \
  --palette random \
  --grain 0.08 \
  --blur 0.35 \
  --output output/macbook-random-gradient.png
```

## Palette presets

- `random` (default, new colors every run)
- `sunset`
- `ocean`
- `forest`
- `neon`
- `candy`
- `lava`
