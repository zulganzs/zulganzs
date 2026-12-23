"""Alat gambar pixel art ke SVG: sprite dari teks ASCII dan huruf bitmap 5x7."""

# Tiap huruf = 5 kolom, bit terendah = baris paling atas.
_FONT_HEX = {
    "A": "7C1211127C", "B": "7F49494936", "C": "3E41414122", "D": "7F4141413E",
    "E": "7F49494941", "F": "7F09090901", "G": "3E41415173", "H": "7F0808087F",
    "I": "00417F4100", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040",
    "M": "7F021C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906",
    "Q": "3E4151215E", "R": "7F09192946", "S": "2649494932", "T": "03017F0103",
    "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463",
    "Y": "0304780403", "Z": "6159494D43",
    "a": "2054547840", "b": "7F28444438", "c": "3844444428", "d": "384444287F",
    "e": "3854545418", "f": "00087E0902", "g": "18A4A49C78", "h": "7F08040478",
    "i": "00447D4000", "j": "2040403D00", "k": "7F10284400", "l": "00417F4000",
    "m": "7C04780478", "n": "7C08040478", "o": "3844444438", "p": "FC18242418",
    "q": "18242418FC", "r": "7C08040408", "s": "4854545424", "t": "04043F4424",
    "u": "3C4040207C", "v": "1C2040201C", "w": "3C4030403C", "x": "4428102844",
    "y": "4C9090907C", "z": "4464544C44",
    "0": "3E5149453E", "1": "00427F4000", "2": "7249494946", "3": "2141494D33",
    "4": "1814127F10", "5": "2745454539", "6": "3C4A494931", "7": "4121110907",
    "8": "3649494936", "9": "464949291E",
    ",": "0080703000", ".": "0000606000", "-": "0808080808",
    "/": "2010080402", "_": "8080808080", "+": "08083E0808", "!": "00005F0000",
}


def _columns(char):
    if char == " ":
        return [0, 0, 0]
    raw = _FONT_HEX.get(char, _FONT_HEX["-"])
    cols = [int(raw[i:i + 2], 16) for i in range(0, 10, 2)]
    while cols[0] == 0:
        cols.pop(0)
    while cols[-1] == 0:
        cols.pop()
    return cols


def text_width(content, scale=1):
    return (sum(len(_columns(c)) + 1 for c in content) - 1) * scale


def _rows_to_path(rows, x, y, scale):
    """rows: {baris: himpunan kolom}. Piksel sebaris digabung supaya file kecil."""
    parts = []
    for row in sorted(rows):
        cols = sorted(rows[row])
        start = prev = cols[0]
        for col in cols[1:] + [None]:
            if col is not None and col == prev + 1:
                prev = col
                continue
            width = (prev - start + 1) * scale
            parts.append(f"M{x + start * scale:g} {y + row * scale:g}h{width:g}v{scale:g}h-{width:g}z")
            start = prev = col
    return "".join(parts)


def text(content, x, y, fill, scale=1):
    rows, cursor = {}, 0
    for char in content:
        cols = _columns(char)
        for i, bits in enumerate(cols):
            for row in range(8):
                if bits >> row & 1:
                    rows.setdefault(row, set()).add(cursor + i)
        cursor += len(cols) + 1
    return f'<path fill="{fill}" d="{_rows_to_path(rows, x, y, scale)}"/>'


def sprite(art, palette, x=0, y=0, scale=1):
    """Ubah gambar ASCII jadi path. Titik = transparan."""
    layers = {}
    for row, line in enumerate(art.strip("\n").split("\n")):
        for col, key in enumerate(line):
            if key != ".":
                layers.setdefault(key, {}).setdefault(row, set()).add(col)
    return "".join(f'<path fill="{palette[key]}" d="{_rows_to_path(rows, x, y, scale)}"/>'
                   for key, rows in layers.items())
