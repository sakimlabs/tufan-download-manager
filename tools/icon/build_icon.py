"""Builds every app icon size from art/Tufan Download Manager.png (the official Tufan master).

- 48 px and up: the full artwork (blue lightning-vortex, download arrow on dark rounded-square).
- 16-32 px: a tighter crop optimized for the vortex center; ensures the lightning bolt
  and arrow remain recognizable at small sizes.
- The source's solid areas are ~1 % transparent (alpha 252-253); they are made opaque so
  the taskbar never shows through.

Writes crates/app/assets/icons/app/tufan-<size>.png, tufan.ico (all sizes) and the
browser extension's icons. Run from the repository root: python -I tools/icon/build_icon.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "Tufan Download Manager.png"
APP = ROOT / "crates" / "app" / "assets" / "icons" / "app"
EXT = ROOT / "extension" / "icons"
SIZES = [16, 20, 24, 32, 48, 64, 128, 256]
# The vortex center crop for small icons (left, top, right, bottom).
# The dark rounded-square background has ~64px padding, vortex centered.
TIGHT = (382, 382, 642, 642)


def opaque(im: Image.Image) -> Image.Image:
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda v: 255 if v >= 240 else v)))


def square(im: Image.Image, box, pad: float) -> Image.Image:
    c = im.crop(box)
    w, h = c.size
    s = int(max(w, h) * (1 + 2 * pad))
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    out.paste(c, ((s - w) // 2, (s - h) // 2), c)
    return out


def main() -> None:
    src = opaque(Image.open(SRC).convert("RGBA"))
    bbox = src.split()[3].point(lambda v: 255 if v > 16 else 0).getbbox()
    full = square(src, bbox, 0.02)
    tight = square(src, TIGHT, 0.0)
    icons = {}
    for size in SIZES:
        base = tight if size <= 32 else full
        icons[size] = base.resize((size, size), Image.LANCZOS)
        icons[size].save(APP / f"tufan-{size}.png")
    big = icons[256]
    big.save(
        APP / "tufan.ico",
        sizes=[(s, s) for s in SIZES],
        append_images=[icons[s] for s in SIZES if s != 256],
    )
    for size in (16, 32, 48, 128):
        icons[size].save(EXT / f"icon-{size}.png")
    print("wrote", ", ".join(str(s) for s in SIZES), "+ tufan.ico + extension icons")


if __name__ == "__main__":
    main()
