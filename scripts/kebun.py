"""Gambar grafik kontribusi GitHub sebagai kebun pixel art yang dipanen ular.

Tiap bulan punya gambar tanaman sendiri, lihat tanaman.py.
Pakai:  GITHUB_TOKEN=... python3 scripts/kebun.py zulganzs assets/kebun.svg
Tes:    python3 scripts/kebun.py zulganzs assets/kebun.svg --data kalender.json
"""
import json
import math
import os
import random
import sys
import urllib.request

import pixel
from tanaman import BULAN, WARNA

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date weekday contributionLevel}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
         "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
TILE = {1: ("#4E8F55", "#3F7A47"), 2: ("#7DBB58", "#66A344"),   # makin ramai makin terang
        3: ("#B5D65F", "#9ABD45"), 4: ("#FFD95A", "#EDBB35")}

PLOT, STEP = 13, 15          # sisi petak, jarak antarpetak
LEFT, TOP = 21, 98           # posisi petak pertama
BODY = 160                   # panjang badan ular
SECONDS = 54
INK, CREAM, SNAKE = "#241F3A", "#FBEBCB", "#E0673C"
EMPTY, WATER = "#566092", "#7580B4"

HEAD = """
....KKKKK.......
..KKSSSSSKK.....
.KSSSSSSSSSKK...
KSSSSSWWWSSSSK..
KSSSSSWKKSSSSSK.
KSSSSSWKKSSSSKSK
KSSSSSSSSSSSSSSK
KSSSSSWKKSSSSKSK
KSSSSSWKKSSSSSK.
KSSSSSWWWSSSSK..
.KSSSSSSSSSKK...
..KKSSSSSKK.....
....KKKKK......."""


def weeks_from(payload):
    if payload.get("errors") or not (payload.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub tidak mengirim data kontribusi: {payload.get('errors')}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]


def fetch_weeks(login):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return weeks_from(json.load(response))


def snake_route(columns, rng):
    """Jalur yang melewati semua petak tepat sekali, campuran sapuan datar dan tegak."""
    route, col, from_top = [], 0, True
    while col < columns:
        left = columns - col
        if left >= 4 and rng.random() < 0.55:
            width = rng.randint(4, min(8, left))
            for i in range(7):
                row = i if from_top else 6 - i
                cols = range(col, col + width)
                route += [(c, row) for c in (cols if i % 2 == 0 else reversed(cols))]
            from_top = not from_top
        else:
            width = min(rng.randint(2, 5), left)
            for c in range(col, col + width):
                rows = range(7) if from_top else range(6, -1, -1)
                route += [(c, row) for row in rows]
                from_top = not from_top
        col += width
    return route


def snake_path(route):
    """Path SVG dan jarak tempuh saat kepala tiba di tiap petak."""
    points = [(LEFT + c * STEP + PLOT / 2, TOP + r * STEP + PLOT / 2) for c, r in route]
    margin = BODY + 41
    points = [(points[0][0] - margin, points[0][1]), *points, (points[-1][0] + margin, points[-1][1])]
    reach = [0]
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        reach.append(reach[-1] + abs(bx - ax) + abs(by - ay))
    corners = [points[0]]
    for before, here, after in zip(points, points[1:], points[2:]):
        if (before[0] == here[0]) != (here[0] == after[0]):
            corners.append(here)
    corners.append(points[-1])
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in corners), reach[1:-1], reach[-1]


def body_layers(total):
    """Badan ular: garis tepi, isi yang meruncing ke ekor, dan corak."""
    layers, styles = [], []

    def add(name, color, width, tail, dash=None):
        styles.append(f"@keyframes {name}{{from{{stroke-dashoffset:{tail}px}}"
                      f"to{{stroke-dashoffset:{tail - total:g}px}}}}")
        layers.append(f'<use href="#jalur" stroke="{color}" stroke-width="{width}" '
                      f'stroke-dasharray="{dash or f"{tail} {total + tail:g}"}" style="animation-name:{name}"/>')

    for i, (width, tail) in enumerate([(5, BODY), (7, BODY - 18), (9, BODY - 42)]):
        add(f"o{i}", INK, width, tail)
    for i, (width, tail) in enumerate([(3, BODY - 1), (5, BODY - 18), (7, BODY - 42)]):
        add(f"b{i}", SNAKE, width, tail)
    marks = ["4", "8"] * 9
    marks[-1] = f"{total + BODY:g}"
    add("c0", CREAM, 3, BODY - 42, " ".join(marks))
    return "".join(layers), "".join(styles)


def scenery(width, height):
    """Langit senja, matahari, dan dua lapis bukit dari balok piksel."""
    block = 4
    parts = [pixel_rect(0, y, width, h, c) for y, h, c in
             [(0, 16, "#4A3F78"), (16, 12, "#7A4F86"), (28, 12, "#B45A7E"), (40, 24, "#E07A5A")]]
    dither = "".join(f"M{x} {y}h{block}v{block}h-{block}z" for y, shift in ((12, 0), (24, 4), (36, 0))
                     for x in range(shift, width, block * 2))
    for y, color in ((12, "#7A4F86"), (24, "#B45A7E"), (36, "#E07A5A")):
        row = "".join(p + "z" for p in dither.split("z") if p and p.split("h")[0].endswith(f" {y}"))
        parts.append(f'<path fill="{color}" d="{row}"/>')
    sun_x, sun_y = round(width * 0.76 / block) * block, 48
    for row, half in enumerate([2, 4, 5, 5, 6, 6]):
        parts.append(pixel_rect(sun_x - half * block, sun_y - (6 - row) * block, half * 2 * block, block, "#FFD27A"))

    def hills(base, swing, speed, phase, color):
        d = f"M0 {height}"
        for x in range(0, width, block):
            wave = math.sin(x * speed + phase) + 0.5 * math.sin(x * speed * 2.7 + phase * 2)
            d += f"V{round((base - wave * swing) / block) * block}H{min(x + block, width)}"
        return f'<path fill="{color}" d="{d}V{height}z"/>'

    parts.append(hills(48, 9, 0.013, 0.6, "#4B4374"))
    parts.append(hills(62, 3, 0.021, 2.1, "#3C5A4E"))
    rng = random.Random(7)
    tufts = "".join(f"M{x} {y}h2v2h2v-2h2v4h-6z" for x, y in
                    [(rng.randrange(8, width - 12, 4), rng.choice([68, 72, height - 30, height - 22, height - 14]))
                     for _ in range(34)])
    parts.append(f'<path fill="#4E7560" d="{tufts}"/>')
    return "".join(parts)


def pixel_rect(x, y, w, h, fill):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"/>'


def symbols():
    tiles = "".join(
        f'<g id="t{level}">{pixel_rect(0, 0, PLOT, PLOT, light)}'
        f'<path fill="{dark}" d="M0 {PLOT - 2}h{PLOT}v2h-{PLOT}z"/></g>'
        for level, (light, dark) in TILE.items())
    crops = "".join(f'<g id="m{month}">{pixel.sprite(art, WARNA, 2, 1)}</g>'
                    for month, (_, art) in BULAN.items())
    stubble = f'<path id="sisa" fill="{INK}" fill-opacity=".55" d="M3 7h1v3h-1zM6 6h1v4h-1zM9 7h1v3h-1z"/>'
    return tiles + crops + stubble


def month_labels(weeks):
    labels, last = [], None
    for c, week in enumerate(weeks[:-1]):
        month = int(week["contributionDays"][0]["date"][5:7])
        if month != last:
            if labels and c - labels[-1][0] < 3:
                labels.pop()
            labels.append((c, BULAN[month][0]))
        last = month
    return "".join(pixel.text(name, LEFT + c * STEP, TOP - 20, CREAM, 2) for c, name in labels)


def legend(width, month):
    y = TOP + 7 * STEP + 11
    right = "siap panen"
    x = width - LEFT - pixel.text_width(right, 2)
    parts = [pixel.text(right, x, y - 1, CREAM, 2)]
    x -= 5 * STEP + 6
    parts.append(pixel_rect(x, y, PLOT, PLOT, EMPTY))
    parts += [f'<g transform="translate({x + i * STEP} {y})"><use href="#t{i}"/><use href="#m{month}"/></g>'
              for i in range(1, 5)]
    parts.append(pixel.text("kosong", x - 8 - pixel.text_width("kosong", 2), y - 1, CREAM, 2))
    return "".join(parts)


def render(weeks, seed):
    days = {(c, day["weekday"]): day for c, week in enumerate(weeks) for day in week["contributionDays"]}
    route = snake_route(len(weeks), random.Random(seed))
    path, reach, total = snake_path(route)
    width = LEFT * 2 + len(weeks) * STEP - (STEP - PLOT)
    height = TOP + 7 * STEP + 36

    soil, ripples, crops = [], [], []
    for cell, distance in zip(route, reach):
        if cell not in days:
            continue
        x, y = LEFT + cell[0] * STEP, TOP + cell[1] * STEP
        soil.append(f"M{x} {y}h{PLOT}v{PLOT}h-{PLOT}z")
        ripples.append(f"M{x + 2} {y + 4}h4v1h-4zM{x + 7} {y + 8}h3v1h-3z")
        level = LEVEL[days[cell]["contributionLevel"]]
        if level:
            month = int(days[cell]["date"][5:7])
            delay = distance / total * SECONDS - SECONDS
            crops.append(f'<g transform="translate({x} {y})" style="--d:{delay:.2f}s"><use href="#t{level}"/>'
                         f'<use href="#sisa" class="s"/><use href="#m{month}" class="t"/></g>')

    layers, layer_css = body_layers(total)
    steps = round(total / 3)
    this_month = int(weeks[-1]["contributionDays"][-1]["date"][5:7])
    head = pixel.sprite(HEAD, {"K": INK, "S": SNAKE, "W": CREAM}, -6.5, -6.5)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" shape-rendering="crispEdges" role="img" aria-labelledby="judul">
<title id="judul">Grafik kontribusi zulganzs setahun terakhir, digambar sebagai kebun pixel art yang dipanen ular</title>
<style>
.t{{animation:panen {SECONDS}s step-end infinite;animation-delay:var(--d)}}
.s{{opacity:0;animation:sisa {SECONDS}s step-end infinite;animation-delay:var(--d)}}
@keyframes sisa{{0%{{opacity:1}}6%,100%{{opacity:0}}}}
@keyframes panen{{0%{{opacity:0}}6%{{opacity:1;transform:translateY(-3px)}}6.4%{{transform:translateY(-1px)}}6.8%,100%{{opacity:1;transform:none}}}}
.u use{{animation:{SECONDS}s steps({steps}) infinite}}
.k{{offset-path:path("{path}");offset-rotate:auto;animation:maju {SECONDS}s steps({steps}) infinite}}
@keyframes maju{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
.l{{animation:lidah 1.6s step-end infinite}}
@keyframes lidah{{0%{{opacity:0}}70%{{opacity:1}}90%{{opacity:0}}}}
{layer_css}
@media (prefers-reduced-motion:reduce){{.t,.s,.l{{animation:none}}.u use,.k{{animation-play-state:paused;animation-delay:-{SECONDS * 0.4:.1f}s}}}}
</style>
<defs>{symbols()}<path id="jalur" d="{path}" fill="none"/></defs>
{scenery(width, height)}
{month_labels(weeks)}{legend(width, this_month)}
<path fill="{EMPTY}" d="{''.join(soil)}"/><path fill="{WATER}" d="{''.join(ripples)}"/>
{''.join(crops)}
<g class="u">{layers}</g>
<g class="k"><path class="l" fill="#C5283D" d="M9.5 -.5h4v-1h2v1h-1v1h1v1h-2v-1h-4z"/>{head}</g>
</svg>
"""


def main():
    login, output = sys.argv[1], sys.argv[2]
    if "--data" in sys.argv:
        with open(sys.argv[sys.argv.index("--data") + 1], encoding="utf-8") as handle:
            weeks = weeks_from(json.load(handle))
    else:
        weeks = fetch_weeks(login)
    svg = render(weeks, seed=weeks[-1]["contributionDays"][-1]["date"])
    with open(output, "w", encoding="utf-8") as handle:
        handle.write(svg)
    print(f"{output}: {len(weeks)} minggu, {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
