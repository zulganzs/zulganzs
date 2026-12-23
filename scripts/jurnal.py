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
LINES = 6                           # baris isi, termasuk nama repo
WIDTH, ROW_HEIGHT, TOP = 300, 15, 28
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
    """Kelompokkan per repo supaya namanya cukup muncul sekali."""
    grouped = {}
    for event in events:
        repo = event["repo"]["name"]
        if event["type"] not in NAMES or repo == f"{login}/{login}":
            continue
        when = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).astimezone(WIB)
        counts = grouped.setdefault((when.date(), repo), {})
        counts[event["type"]] = counts.get(event["type"], 0) + 1
    groups, used = {}, 0
    for (day, repo), counts in sorted(grouped.items(), key=lambda item: item[0][0], reverse=True):
        needed = 1 if repo in groups else 2
        if used + needed > LINES:
            break
        used += needed
        ranked = sorted(counts.items(), key=lambda item: -item[1])
        groups.setdefault(repo, []).append({
            "date": f"{day.day} {BULAN[day.month][0]}",
            "what": ", ".join(f"{n} {NAMES[kind][0]}" for kind, n in ranked[:2]),
            "icon": NAMES[ranked[0][0]][1]})
    return {repo.removeprefix(f"{login}/"): rows for repo, rows in groups.items()}


def fit(content, room):
    if pixel.text_width(content) <= room:
        return content
    while pixel.text_width(content + "...") > room:
        content = content[:-1]
    return content + "..."


def render(groups):
    lines = sum(1 + len(rows) for rows in groups.values()) or 1
    height = TOP + lines * ROW_HEIGHT + 9
    parts = [f'<path fill="{WOOD_DARK}" d="M0 0h{WIDTH}v{height}h-{WIDTH}z"/>',
             f'<path fill="{WOOD}" d="M2 2h{WIDTH - 4}v{height - 4}h-{WIDTH - 4}z"/>',
             f'<path fill="{WOOD_LIGHT}" d="M2 2h{WIDTH - 4}v2h-{WIDTH - 4}z"/>',
             f'<path fill="{PAPER}" d="M7 20h{WIDTH - 14}v{height - 27}h-{WIDTH - 14}z"/>',
             pixel.text("Jurnal aktivitas", 10, 8, PAPER)]
    if not groups:
        parts.append(pixel.text("Belum ada aktivitas publik.", 14, TOP, INK))
    y = TOP - 1
    for index, (repo, rows) in enumerate(groups.items()):
        if index:
            parts.append(f'<path fill="{LINE}" d="M12 {y - 4}h{WIDTH - 24}v1h-{WIDTH - 24}z"/>')
        parts.append(pixel.text(fit(repo, WIDTH - 28), 14, y, INK))
        y += ROW_HEIGHT
        for row in rows:
            art, colors = ICONS[row["icon"]]
            parts.append(pixel.sprite(art, colors, 26, y - 1))
            parts.append(pixel.text(row["date"], 42, y, "#8A4A22"))
            parts.append(pixel.text(fit(row["what"], WIDTH - 98), 84, y, "#2F6B3B"))
            y += ROW_HEIGHT
    arrow = f'<path class="panah" fill="#E0673C" d="M14 {TOP + ROW_HEIGHT - 1}h2v1h2v1h2v1h2v2h-2v1h-2v1h-2v1h-2z"/>'
    alt = "; ".join(f"{repo}: " + ", ".join(f"{r['date']} {r['what']}" for r in rows)
                    for repo, rows in groups.items()) or "belum ada aktivitas publik"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" shape-rendering="crispEdges" role="img" aria-labelledby="judul">
<title id="judul">Jurnal aktivitas: {alt}</title>
<style>.panah{{animation:geser .9s step-end infinite}}@keyframes geser{{50%{{transform:translateX(2px)}}}}
@media (prefers-reduced-motion:reduce){{.panah{{animation:none}}}}</style>
{''.join(parts)}{arrow if groups else ''}
</svg>
"""


def main():
    login, output = sys.argv[1], sys.argv[2]
    groups = summarise(fetch_events(login), login)
    with open(output, "w", encoding="utf-8") as handle:
        handle.write(render(groups))
    for repo, rows in groups.items():
        print(repo, "|", "; ".join(f"{r['date']}: {r['what']}" for r in rows))


if __name__ == "__main__":
    main()
