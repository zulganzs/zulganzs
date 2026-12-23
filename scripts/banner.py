"""Rakit assets/banner.svg dari gambar pixel di assets/raw (butuh Pillow).

Pakai: python3 scripts/banner.py
"""
import base64
import io
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "raw"
W, H = 384, 128                     # ukuran kanvas dalam piksel gambar
GRID = 4                            # satu piksel gambar = 4x4 di file mentah
SHARP = 6                           # perbesaran supaya tetap tajam di layar


def native(name):
    image = Image.open(RAW / name).convert("RGB")
    return image.resize((image.width // GRID, image.height // GRID), Image.NEAREST)


def cut_out(image):
    """Magenta jadi transparan."""
    out = image.convert("RGBA")
    pixels = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, _ = pixels[x, y]
            if min(r, b) - g > 120:
                pixels[x, y] = (0, 0, 0, 0)
    return out


def embed(image):
    big = image.resize((image.width * SHARP, image.height * SHARP), Image.NEAREST)
    buffer = io.BytesIO()
    big.quantize(64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(buffer, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def main():
    room = native("pixel-room.png")
    title = cut_out(native("pixel-title.png"))
    title = title.crop(title.getbbox())
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-labelledby="judul">
<title id="judul">zulganzs, kamar pixel art dengan jendela menghadap sawah saat matahari terbenam</title>
<style>
.kuntul{{animation:terbang 24s steps(96) infinite}}
@keyframes terbang{{from{{transform:translate(-16px,8px)}}to{{transform:translate(80px,-8px)}}}}
.s1,.s2{{animation:kepak .8s step-end infinite}}.s2{{animation-delay:-.4s}}
@keyframes kepak{{0%{{opacity:1}}50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.s2{{display:none}}}}
</style>
<defs><clipPath id="kaca"><path d="M233 31h59v64h-59z"/></clipPath></defs>
<image href="{embed(room)}" width="{W}" height="{H}"/>
<g clip-path="url(#kaca)"><g class="kuntul" fill="#FBEBCB">
<path class="s1" d="M233 40h2v1h-2zM235 41h1v1h-1zM236 40h2v1h-2zM224 45h2v1h-2zM226 46h1v1h-1zM227 45h2v1h-2z"/>
<path class="s2" d="M233 42h2v1h-2zM235 41h1v1h-1zM236 42h2v1h-2zM224 47h2v1h-2zM226 46h1v1h-1zM227 47h2v1h-2z"/></g></g>
<image href="{embed(title)}" x="4" y="36" width="{title.width}" height="{title.height}"/>
</svg>
"""
    (ROOT / "assets" / "banner.svg").write_text(svg, encoding="utf-8")
    print(f"assets/banner.svg: {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
