"""Gambar kontribusi per bulan. Ubah sesukanya: 9 baris x 9 huruf per gambar.

Tiap huruf = satu piksel, titik = kosong. Warnanya ada di WARNA.
"""

WARNA = {
    "L": "#143A26",  # daun
    "R": "#C5283D",  # merah
    "O": "#D9571E",  # oranye
    "D": "#7A3B12",  # cokelat
    "Y": "#C47A0E",  # kuning tua
    "P": "#4F1C69",  # ungu
    "W": "#FFF6DC",  # putih
    "K": "#241F3A",  # hitam
}

BULAN = {
    1: ("Jan", """
...Y.Y...
..YY.YY..
.YY.L.YY.
.Y..L..Y.
....L....
..L.L.L..
..LLLLL..
...LLL...
....L...."""),   # padi
    2: ("Feb", """
......L..
....LLL..
.....RL..
....RRR..
....RRR..
...RRR...
..RRR....
.RRR.....
.R......."""),   # cabai
    3: ("Mar", """
....Y....
...YWY...
...YYY...
.L.YWY.L.
.LLYYYLL.
.LLYWYLL.
..LLYLL..
...LLL...
....L...."""),   # jagung
    4: ("Apr", """
....L....
..LLLLL..
.RRRLRRR.
RRRRRRRRR
RRWRRRRRR
RRWRRRRRR
RRRRRRRRR
.RRRRRRR.
..RRRRR.."""),   # tomat
    5: ("Mei", """
.......L.
.....LLL.
.....PLL.
...PPPPP.
..PPPPPP.
.PPWPPPP.
.PWPPPP..
.PPPPP...
..PPP...."""),   # terong
    6: ("Jun", """
..L.L.L..
..LLLLL..
...LLL...
..OOOOO..
..OWOOO..
..OOOOO..
...OOO...
...OOO...
....O...."""),   # wortel
    7: ("Jul", """
.........
RRRRRRRRR
RRKRRRKRR
RRRRKRRRR
WRRRRRRRW
LWRRKRRWL
.LWWRWWL.
..LLWLL..
....L...."""),   # semangka
    8: ("Agu", """
.KRRRRRRR
.KRRRRRRR
.KRRRRRRR
.KWWWWWWW
.KWWWWWWW
.KWWWWWWW
.K.......
.K.......
.K......."""),   # merah putih
    9: ("Sep", """
...L.L...
..LLLLL..
.RRLLLRR.
.RRRLRRR.
.RWRRRWR.
.RRRWRRR.
..RRRRR..
..RRWRR..
....R...."""),   # stroberi
    10: ("Okt", """
....LL...
....L....
..OOOOO..
.OODODOO.
OOODODOOO
OOODODOOO
OOODODOOO
.OODODOO.
..OOOOO.."""),   # labu
    11: ("Nov", """
...RRR...
..RRWRR..
.RRRRRRR.
.RWRRRWR.
RRRRWRRRR
RRRRRRRRR
...WWW...
...WWW...
...WWW..."""),   # jamur
    12: ("Des", """
..Y.Y.Y..
.YYYYYYY.
..YDDDY..
.YYDDDYY.
..YDDDY..
.YYYYYYY.
..Y.L.Y..
..LLL....
....L...."""),   # bunga matahari
}
