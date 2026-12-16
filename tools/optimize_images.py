#!/usr/bin/env python3
"""Make web-ready images from the originals in source-images/.

Run from the project root:  python3 tools/optimize_images.py
Writes to site/assets/img/. Needs Pillow (pip install Pillow).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source-images"
OUT = ROOT / "site" / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = (15, 31, 61)

# Photos: name -> source file. Each is written at three widths as WebP, plus a JPEG fallback.
PHOTOS = {
    "consulting": "consulting.jpg",
    "education": "education.jpg",
    "healthcare": "healthcare.jpg",
    "compliance": "compliance-optimization.jpg",
    "cross-cultural": "cross-cultural.jpg",
    "interpretation": "interpretation.jpg",
    "inclusion-training": "die-training.jpg",
    "monitoring-evaluation": "monitoring-evaluation.jpg",
}
WIDTHS = (640, 1024, 1600)


def resize(im, width):
    if im.width <= width:
        return im.copy()
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def photos():
    for name, src in PHOTOS.items():
        im = Image.open(SRC / src).convert("RGB")
        for w in WIDTHS:
            resize(im, w).save(OUT / f"{name}-{w}.webp", "WEBP", quality=74, method=6)
        resize(im, 1024).save(OUT / f"{name}-1024.jpg", "JPEG", quality=78, optimize=True, progressive=True)


def logo():
    im = Image.open(SRC / "logo-original.png").convert("RGBA")
    # Full logo (mark + wordmark), trimmed.
    full = im.crop(im.getchannel("A").getbbox())
    full.save(OUT / "logo-full-large.png", optimize=True)  # for structured data
    small = full.resize((round(full.width * 148 / full.height), 148), Image.LANCZOS)  # 2x of 74px footer height
    small.save(OUT / "logo-full.png", optimize=True)
    small.save(OUT / "logo-full.webp", "WEBP", quality=90, method=6)
    # The mark alone (rows above the wordmark), used in the header beside HTML text.
    top = im.crop((0, 0, im.width, 190))
    mark = top.crop(top.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
    h = 112  # 2x of the 56px display height
    mark_h = mark.resize((round(mark.width * h / mark.height), h), Image.LANCZOS)
    mark_h.save(OUT / "logo-mark.png", optimize=True)
    mark_h.save(OUT / "logo-mark.webp", "WEBP", quality=90, method=6)
    # Large mark for structured data / sharing.
    mark.save(OUT / "logo-mark-large.png", optimize=True)
    # Favicons: the mark centred on a white rounded tile.
    for size, fname in ((180, "apple-touch-icon.png"), (512, "icon-512.png"), (192, "icon-192.png")):
        tile = Image.new("RGBA", (size, size), (255, 255, 255, 255))
        m = mark.copy()
        m.thumbnail((int(size * 0.78), int(size * 0.78)), Image.LANCZOS)
        tile.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2))
        tile.convert("RGB").save(OUT / fname, optimize=True)
    ico = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    m = mark.copy()
    m.thumbnail((60, 60), Image.LANCZOS)
    ico.alpha_composite(m, ((64 - m.width) // 2, (64 - m.height) // 2))
    ico.save(ROOT / "site" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    return full


def badges():
    Image.open(SRC / "ctg-badge.jpg").convert("RGB").save(OUT / "cert-ctg.jpg", "JPEG", quality=88, optimize=True)
    Image.open(SRC / "ctg-badge.jpg").convert("RGB").save(OUT / "cert-ctg.webp", "WEBP", quality=88)
    Image.open(SRC / "mnucp-logo.jpg").convert("RGB").save(OUT / "cert-mnucp.jpg", "JPEG", quality=90, optimize=True)
    Image.open(SRC / "mnucp-logo.jpg").convert("RGB").save(OUT / "cert-mnucp.webp", "WEBP", quality=90)


def font(size, bold=False):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def og_image(full_logo):
    """1200x630 social sharing image: photo on the right, navy panel with logo on the left."""
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), NAVY)
    photo = Image.open(SRC / "consulting.jpg").convert("RGB")
    ph = photo.resize((round(photo.width * H / photo.height), H), Image.LANCZOS)
    canvas.paste(ph.crop((0, 0, 620, H)), (W - 620, 0))
    # Soft fade from navy panel into the photo.
    fade = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(fade)
    for x in range(W):
        v = 255 if x < 560 else max(0, 255 - int((x - 560) * 255 / 220))
        d.line([(x, 0), (x, H)], fill=v)
    canvas = Image.composite(Image.new("RGB", (W, H), NAVY), canvas, fade)
    d = ImageDraw.Draw(canvas)
    card = Image.new("RGBA", (300, 190), (255, 255, 255, 255))
    lg = full_logo.copy()
    lg.thumbnail((260, 160), Image.LANCZOS)
    card.alpha_composite(lg, ((300 - lg.width) // 2, (190 - lg.height) // 2))
    canvas.paste(card.convert("RGB"), (72, 72))
    d.rectangle([72, 300, 132, 303], fill=(196, 164, 96))
    d.text((72, 326), "Empowering Organizations.", font=font(38, True), fill=(255, 255, 255))
    d.text((72, 376), "Transforming Communities.", font=font(38, True), fill=(255, 255, 255))
    d.text((72, 462), "Education · Healthcare · Compliance", font=font(26), fill=(190, 214, 214))
    d.text((72, 500), "Multilingual Communication · M&E", font=font(26), fill=(190, 214, 214))
    d.text((72, 560), "St. Cloud, Minnesota", font=font(22), fill=(196, 164, 96))
    canvas.save(OUT / "og-image.jpg", "JPEG", quality=84, optimize=True)


if __name__ == "__main__":
    photos()
    full = logo()
    badges()
    og_image(full)
    total = sum(p.stat().st_size for p in OUT.iterdir())
    print(f"Wrote {len(list(OUT.iterdir()))} files, {total / 1024:.0f} KB total")
