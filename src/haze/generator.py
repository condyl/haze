from __future__ import annotations

import colorsys
from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageFilter


Color = Tuple[int, int, int]


PALETTES: Dict[str, Tuple[Color, Color, Color]] = {
    "sunset": ((255, 94, 77), (255, 195, 113), (137, 76, 255)),
    "ocean": ((13, 110, 253), (32, 201, 151), (0, 206, 255)),
    "forest": ((28, 126, 76), (96, 211, 148), (194, 255, 146)),
    "neon": ((255, 0, 110), (131, 56, 236), (58, 134, 255)),
    "candy": ((255, 122, 162), (255, 209, 102), (111, 255, 233)),
    "lava": ((255, 63, 52), (255, 159, 28), (255, 214, 10)),
}


@dataclass
class WallpaperOptions:
    width: int = 3456
    height: int = 2234
    palette: str = "random"
    grain: float = 0.08
    blur: float = 0.35
    seed: int | None = None


def _random_palette(rng: np.random.Generator) -> Tuple[Color, Color, Color]:
    base_hue = float(rng.uniform(0.0, 1.0))
    offsets = np.array([-0.08, 0.0, 0.08], dtype=np.float32)
    rng.shuffle(offsets)
    colors: list[Color] = []
    for offset in offsets:
        hue = float((base_hue + offset + rng.uniform(-0.03, 0.03)) % 1.0)
        saturation = float(rng.uniform(0.65, 0.95))
        value = float(rng.uniform(0.72, 1.0))
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
        colors.append((int(r * 255), int(g * 255), int(b * 255)))
    return (colors[0], colors[1], colors[2])


def _make_gradient(width: int, height: int, colors: Tuple[Color, Color, Color], rng: np.random.Generator) -> np.ndarray:
    c1 = np.array(colors[0], dtype=np.float32)
    c2 = np.array(colors[1], dtype=np.float32)
    c3 = np.array(colors[2], dtype=np.float32)

    x = np.linspace(0, 1, width, dtype=np.float32)
    y = np.linspace(0, 1, height, dtype=np.float32)
    xx, yy = np.meshgrid(x, y)

    angle = rng.uniform(0, np.pi)
    direction = np.cos(angle) * xx + np.sin(angle) * yy
    direction = (direction - direction.min()) / (direction.max() - direction.min() + 1e-8)

    mid = np.clip(direction * 2.0, 0, 1)[..., None]
    tail = np.clip((direction - 0.5) * 2.0, 0, 1)[..., None]

    layer1 = c1 + (c2 - c1) * mid
    layer2 = c2 + (c3 - c2) * tail
    mix = np.clip(direction[..., None] * 1.2, 0, 1)
    grad = layer1 * (1 - mix) + layer2 * mix

    radial = np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2)
    vignette = np.clip(1.08 - radial * 0.78, 0.42, 1.12)
    grad *= vignette[..., None]

    # Darker overall tone while preserving saturated color peaks.
    grad = grad * 0.42 + 5.0
    return np.clip(grad, 0, 255)


def _apply_grain(image_arr: np.ndarray, grain_strength: float, rng: np.random.Generator) -> np.ndarray:
    if grain_strength <= 0:
        return image_arr

    noise = rng.normal(0, 255 * grain_strength, image_arr.shape).astype(np.float32)
    return np.clip(image_arr + noise, 0, 255)


def generate_wallpaper(options: WallpaperOptions) -> Image.Image:
    if options.palette != "random" and options.palette not in PALETTES:
        raise ValueError(f"Unknown palette '{options.palette}'. Available: random, {', '.join(PALETTES)}")
    if options.width <= 0 or options.height <= 0:
        raise ValueError("Width and height must be > 0")

    rng = np.random.default_rng(options.seed)
    colors = _random_palette(rng) if options.palette == "random" else PALETTES[options.palette]
    base = _make_gradient(options.width, options.height, colors, rng)
    grainy = _apply_grain(base, options.grain, rng)

    img = Image.fromarray(grainy.astype(np.uint8), mode="RGB")
    if options.blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=options.blur))

    return img
