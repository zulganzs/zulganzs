"""Gambar log aktivitas publik GitHub sebagai papan jurnal pixel art.

Pakai: python3 scripts/jurnal.py zulganzs assets/jurnal.svg
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

import pixel
from tanaman import BULAN

WIB = timezone(timedelta(hours=7))
ROWS = 5
WIDTH, ROW_HEIGHT, TOP = 420, 22, 34
INK, PAPER, LINE = "#3B2A20", "#FBEBCB", "#E6CFA0"
WOOD, WOOD_DARK, WOOD_LIGHT = "#8A5A3C", "#5C3826", "#B07A4E"

NAMES = {  # jenis event -> (kata, ikon)
    "PushEvent": ("push", "push"),
    "PullRequestEvent": ("pull request", "pr"),
    "PullRequestReviewEvent": ("review", "chat"),
    "PullRequestReviewCommentEvent": ("komentar kode", "chat"),
    "IssueCommentEvent": ("komentar", "chat"),
    "IssuesEvent": ("issue", "chat"),
    "ReleaseEvent": ("rilis", "star"),
    "WatchEvent": ("bintang", "star"),
    "ForkEvent": ("fork", "pr"),
}
ICONS = {
    "push": ("""
....K....
...KGK...
..KGGGK..
.KGGGGGK.
KKKGGGKKK
..KGGGK..
..KGGGK..
..KGGGK..
..KKKKK..""", {"K": INK, "G": "#5FA060"}),
    "pr": ("""
KKK...KKK
KBK...KBK
KKK...KKK
.K.....K.
.K.....K.
.KKK.KKK.
...KKK...
...KBK...
...KKK...""", {"K": INK, "B": "#7A4F86"}),
    "chat": ("""
KKKKKKKKK
KWWWWWWWK
KWKKKKKWK
KWWWWWWWK
KWKKKWWWK
KWWWWWWWK
KKKKKKKKK
.KWK.....
.KK......""", {"K": INK, "W": "#F0A25E"}),
    "star": ("""
....K....
...KYK...
...KYK...
KKKKYKKKK
KYYYYYYYK
.KYYYYYK.
..KYYYK..
.KYYKYYK.
.KKK.KKK.""", {"K": INK, "Y": "#FFD04F"}),
}


def fetch_events(login):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    request = urllib.request.Request(
        f"https://api.github.com/users/{login}/events/public?per_page=100", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def summarise(events, login):
    """Satu baris per hari per repo, misalnya '2 push, 1 pull request'."""
    grouped = {}
    for event in events:
        repo = event["repo"]["name"]
        if event["type"] not in NAMES or repo == f"{login}/{login}":
            continue
        when = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).astimezone(WIB)
        counts = grouped.setdefault((when.date(), repo), {})
        counts[event["type"]] = counts.get(event["type"], 0) + 1
    rows = []
    for (day, repo), counts in sorted(grouped.items(), key=lambda item: item[0][0], reverse=True)[:ROWS]:
        ranked = sorted(counts.items(), key=lambda item: -item[1])
        rows.append({
            "date": f"{day.day} {BULAN[day.month][0]}",
            "repo": repo.removeprefix(f"{login}/"),
            "what": ", ".join(f"{n} {NAMES[kind][0]}" for kind, n in ranked[:2]),
            "icon": NAMES[ranked[0][0]][1]})
    return rows


def fit(content, room):
    if pixel.text_width(content) <= room:
        return content
    while pixel.text_width(content + "...") > room:
        content = content[:-1]
    return content + "..."


def render(rows):
    height = TOP + max(1, len(rows)) * ROW_HEIGHT + 12
    parts = [f'<path fill="{WOOD_DARK}" d="M0 0h{WIDTH}v{height}h-{WIDTH}z"/>',
             f'<path fill="{WOOD}" d="M2 2h{WIDTH - 4}v{height - 4}h-{WIDTH - 4}z"/>',
             f'<path fill="{WOOD_LIGHT}" d="M2 2h{WIDTH - 4}v2h-{WIDTH - 4}z"/>',
             f'<path fill="{PAPER}" d="M8 26h{WIDTH - 16}v{height - 34}h-{WIDTH - 16}z"/>',
             pixel.text("Jurnal aktivitas", 12, 10, PAPER)]
    for x, y in ((4, 6), (WIDTH - 6, 6), (4, height - 7), (WIDTH - 6, height - 7)):
        parts.append(f'<path fill="{WOOD_DARK}" d="M{x} {y}h2v2h-2z"/>')
    if not rows:
        parts.append(pixel.text("Belum ada aktivitas publik bulan ini.", 28, TOP + 6, INK))
    for i, row in enumerate(rows):
        y = TOP + i * ROW_HEIGHT
        if i:
            parts.append(f'<path fill="{LINE}" d="M14 {y - 4}h{WIDTH - 28}v1h-{WIDTH - 28}z"/>')
        art, colors = ICONS[row["icon"]]
        parts.append(pixel.sprite(art, colors, 28, y + 2))
        parts.append(pixel.text(row["date"], 44, y + 3, "#9C5A2E"))
        what_x = WIDTH - 16 - pixel.text_width(row["what"])
        parts.append(pixel.text(fit(row["repo"], what_x - 90), 82, y + 3, INK))
        parts.append(pixel.text(row["what"], what_x, y + 3, "#3D7A48"))
    arrow = f'<path class="panah" fill="#E0673C" d="M15 {TOP + 2}h2v1h2v1h2v1h2v2h-2v1h-2v1h-2v1h-2z"/>'
    alt = "; ".join(f"{r['date']} {r['repo']}: {r['what']}" for r in rows) or "belum ada aktivitas publik"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" shape-rendering="crispEdges" role="img" aria-labelledby="judul">
<title id="judul">Jurnal aktivitas: {alt}</title>
<style>.panah{{animation:geser .9s step-end infinite}}@keyframes geser{{50%{{transform:translateX(2px)}}}}
@media (prefers-reduced-motion:reduce){{.panah{{animation:none}}}}</style>
{''.join(parts)}{arrow if rows else ''}
</svg>
"""


def main():
    login, output = sys.argv[1], sys.argv[2]
    rows = summarise(fetch_events(login), login)
    with open(output, "w", encoding="utf-8") as handle:
        handle.write(render(rows))
    for row in rows:
        print(row["date"], row["repo"], "|", row["what"])


if __name__ == "__main__":
    main()
