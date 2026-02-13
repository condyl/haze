from __future__ import annotations

import argparse
from pathlib import Path

from .generator import PALETTES, WallpaperOptions, generate_wallpaper


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate haze wallpapers (color gradients with grain)")
    parser.add_argument("-o", "--output", default="haze.png", help="output image path")
    parser.add_argument("--width", type=int, default=3456, help="image width in pixels")
    parser.add_argument("--height", type=int, default=2234, help="image height in pixels")
    parser.add_argument("--palette", choices=["random", *sorted(PALETTES.keys())], default="random", help="palette preset")
    parser.add_argument("--grain", type=float, default=0.08, help="grain amount (0.0-1.0)")
    parser.add_argument("--blur", type=float, default=0.35, help="gaussian blur radius")
    parser.add_argument("--seed", type=int, default=None, help="random seed for repeatable output")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    options = WallpaperOptions(
        width=args.width,
        height=args.height,
        palette=args.palette,
        grain=max(0.0, args.grain),
        blur=max(0.0, args.blur),
        seed=args.seed,
    )

    img = generate_wallpaper(options)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output)

    print(f"Saved haze wallpaper to {output.resolve()}")


if __name__ == "__main__":
    main()
