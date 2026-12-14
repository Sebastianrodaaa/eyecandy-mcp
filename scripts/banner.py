"""docs/screenshots/banner.png: 1280x400, pure black and white.

Pixel blackletter title, mono tagline, and two dithered public-domain plates dissolving in from the edges.
Every setting lives in BANNER below; edit it and run:

    uv run --with pillow python scripts/banner.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "scripts" / "assets"
W, H = 1280, 400

BANNER = {
    "title": "eyecandy",
    "tagline": ["every shot has a name.", "136 techniques · local · MCP"],
    # Crop boxes are fractions of the source image (left, top, right, bottom).
    "left": {"src": "docs/art/durer_draughtsman_lute.jpg", "crop": (0.04, 0.04, 0.42, 0.62), "invert": True, "levels": (85, 2.2)},
    "right": {"src": "docs/art/muybridge_horse_in_motion.jpg", "crop": (0.50, 0.03, 0.98, 0.80), "invert": True},
    "plate_width": 380,
    "out": "docs/screenshots/banner.png",
}


def plate(spec, side, width):
    """A dithered strip of the source that fades into black towards the centre."""
    img = Image.open(ROOT / spec["src"]).convert("L")
    l, t, r, b = spec["crop"]
    img = img.crop((int(img.width * l), int(img.height * t), int(img.width * r), int(img.height * b)))
    img = ImageOps.fit(img, (width, H), Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)
    if spec.get("invert", True):  # ink on paper becomes white lines on black
        img = ImageOps.invert(img)
    lo, gain = spec.get("levels", (40, 1.4))
    img = Image.eval(img, lambda v: max(0, min(255, int((v - lo) * gain))))
    fade = Image.linear_gradient("L").rotate(-90 if side == "left" else 90).resize((width, H))
    fade = Image.eval(fade, lambda v: int(255 * (v / 255) ** 1.6))
    img = Image.composite(img, Image.new("L", (width, H), 0), fade)
    return img.convert("1", dither=Image.FLOYDSTEINBERG)


def pixel_text(text, font, size, scale):
    """Render without antialiasing at a small size, then scale up with hard pixels: a bitmap face."""
    f = ImageFont.truetype(str(font), size)
    box = f.getbbox(text)
    img = Image.new("1", (box[2] - box[0] + 4, box[3] - box[1] + 4), 0)
    ImageDraw.Draw(img).text((2 - box[0], 2 - box[1]), text, font=f, fill=1)
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def main():
    cfg = BANNER
    pw = cfg["plate_width"]
    out = Image.new("1", (W, H), 0)
    out.paste(plate(cfg["left"], "left", pw), (0, 0))
    out.paste(plate(cfg["right"], "right", pw), (W - pw, 0))
    title = pixel_text(cfg["title"], FONTS / "unifraktur.ttf", 44, 4)
    lines = [pixel_text(s, FONTS / "jbm.ttf", 14, 2) for s in cfg["tagline"]]
    block = title.height + 24 + sum(x.height + 10 for x in lines)
    y = (H - block) // 2
    clear = Image.new("1", (max([title.width] + [x.width for x in lines]) + 40, block + 20), 0)
    out.paste(clear, ((W - clear.width) // 2, y - 10))  # keep the text on clean black
    out.paste(title, ((W - title.width) // 2, y))
    y += title.height + 24
    for line in lines:
        out.paste(line, ((W - line.width) // 2, y))
        y += line.height + 10
    path = ROOT / cfg["out"]
    path.parent.mkdir(parents=True, exist_ok=True)
    out.convert("L").save(path, optimize=True)
    print(path)


if __name__ == "__main__":
    main()
