"""Rakit assets/banner.svg dari gambar pixel di assets/raw (butuh Pillow).

Pakai: python3 scripts/banner.py
"""
import base64
import io
from pathlib import Path

from PIL import Image

import pixel

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "raw"
W, H = 384, 128                     # ukuran kanvas dalam piksel gambar
GRID = 4                            # satu piksel gambar = 4x4 di file mentah
SHARP = 6                           # perbesaran supaya tetap tajam di layar
CHAR_X, CHAR_Y, CELL = 172, 32, 96
TEXT_X, TEXT_Y = 9, 68
LINE_SECONDS = 5
TYPING = 2.4                        # detik mengetik per kalimat
LINES = ["Dari Laravel sampai ESP32", "Web, aplikasi, dan alat IoT",
         "Bojongsoang, Bandung", "Alamak, duit nih!"]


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


def typing_strip():
    sheet = cut_out(native("pixel-sheet.png"))
    strip = Image.new("RGBA", (CELL * 4, CELL))
    for i in range(4):
        x, y = (i % 2) * CELL, (i // 2) * CELL
        strip.paste(sheet.crop((x, y, x + CELL, y + CELL)), (i * CELL, 0))
    return strip


def character_keyframes():
    """Ngetik, angkat tangan saat kalimat selesai, kedip, lalu lanjut."""
    stops, t = [], 0.0
    while t < TYPING - 0.01:
        stops += [(t, 0), (t + 0.15, 1)]
        t += 0.3
    stops += [(TYPING, 3), (3.6, 0), (4.0, 2), (4.2, 0), (4.7, 2), (4.85, 1)]
    return "".join(f"{t / LINE_SECONDS * 100:.4g}%{{transform:translateX(-{f * CELL}px)}}" for t, f in stops)


def typed_lines(wall):
    total = LINE_SECONDS * len(LINES)
    css = [f"@keyframes tampil{{0%{{visibility:visible}}{100 / len(LINES):.4g}%,100%{{visibility:hidden}}}}"]
    body = []
    for i, line in enumerate(LINES):
        width = pixel.text_width(line)
        assert TEXT_X + width < CHAR_X, f"Kalimat kepanjangan: {line}"
        delay = f"animation-delay:{(i - len(LINES)) * LINE_SECONDS}s"
        css.append(f"@keyframes tik{i}{{0%{{transform:none}}{TYPING / total * 100:.4g}%,100%"
                   f"{{transform:translateX({width + 2}px)}}}}")
        body.append(
            f'<g class="baris b{i}" style="{delay}">{pixel.text(line, TEXT_X, TEXT_Y, "#FFD27A")}'
            f'<g class="tutup" style="animation:tik{i} {total}s steps({len(line)}) infinite;{delay}">'
            f'<path fill="{wall}" d="M{TEXT_X} {TEXT_Y - 1}h{width + 2}v10h-{width + 2}z"/>'
            f'<path class="kursor" fill="#FBEBCB" d="M{TEXT_X} {TEXT_Y - 1}h2v9h-2z"/></g></g>')
    return "".join(css), "".join(body)


def main():
    room = native("pixel-room.png")
    wall = "#%02X%02X%02X" % room.getpixel((20, 70))
    title = cut_out(native("pixel-title.png"))
    title = title.crop(title.getbbox())
    line_css, line_body = typed_lines(wall)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-labelledby="judul">
<title id="judul">Karakter pixel art zulganzs mengetik di laptop ditemani kucing, dengan jendela menghadap sawah saat matahari terbenam</title>
<style>
.orang{{animation:orang {LINE_SECONDS}s step-end infinite}}
@keyframes orang{{{character_keyframes()}}}
.baris{{visibility:hidden;animation:tampil {LINE_SECONDS * len(LINES)}s step-end infinite}}
.kursor{{animation:kedip .8s step-end infinite}}
@keyframes kedip{{50%{{opacity:0}}}}
{line_css}
.kuntul{{animation:terbang 24s steps(96) infinite}}
@keyframes terbang{{from{{transform:translate(-16px,8px)}}to{{transform:translate(80px,-8px)}}}}
.s1,.s2{{animation:kepak .8s step-end infinite}}.s2{{animation-delay:-.4s}}
@keyframes kepak{{0%{{opacity:1}}50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.b0{{visibility:visible}}.tutup,.s2{{display:none}}}}
</style>
<defs><clipPath id="kaca"><path d="M233 31h59v64h-59z"/></clipPath>
<clipPath id="tulis"><path d="M0 {TEXT_Y - 4}h{CHAR_X - 1}v16h-{CHAR_X - 1}z"/></clipPath></defs>
<image href="{embed(room)}" width="{W}" height="{H}"/>
<g clip-path="url(#kaca)"><g class="kuntul" fill="#FBEBCB">
<path class="s1" d="M233 40h2v1h-2zM235 41h1v1h-1zM236 40h2v1h-2zM224 45h2v1h-2zM226 46h1v1h-1zM227 45h2v1h-2z"/>
<path class="s2" d="M233 42h2v1h-2zM235 41h1v1h-1zM236 42h2v1h-2zM224 47h2v1h-2zM226 46h1v1h-1zM227 47h2v1h-2z"/></g></g>
<image href="{embed(title)}" x="8" y="12" width="{title.width}" height="{title.height}"/>
<g clip-path="url(#tulis)">{line_body}</g>
<svg x="{CHAR_X}" y="{CHAR_Y}" width="{CELL}" height="{CELL}" viewBox="0 0 {CELL} {CELL}">
<image class="orang" href="{embed(typing_strip())}" width="{CELL * 4}" height="{CELL}"/></svg>
</svg>
"""
    (ROOT / "assets" / "banner.svg").write_text(svg, encoding="utf-8")
    print(f"assets/banner.svg: {len(svg) // 1024} KB, dinding {wall}, judul {title.size}")


if __name__ == "__main__":
    main()
