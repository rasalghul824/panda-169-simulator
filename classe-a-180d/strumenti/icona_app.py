"""Icona del gioco: un dado esagonale con dentro il profilo di un disco freno. Disegnata qui, nessun marchio. Uso: python3 strumenti/icona_app.py (serve cairocffi)."""
import math
import pathlib
import cairocffi as cairo

DOVE = pathlib.Path(__file__).resolve().parent.parent / "game" / "icone"
FONDO, AZZURRO, SCURO, CHIARO = (0.063, 0.082, 0.110), (0.36, 0.68, 0.86), (0.20, 0.44, 0.60), (0.93, 0.95, 0.97)


def dado(c, m, r):
    for k, colore in ((1.0, AZZURRO), (0.93, SCURO), (0.88, AZZURRO)):
        for i in range(6):
            a = math.pi / 3 * i + math.pi / 6
            (c.line_to if i else c.move_to)(m + r * k * math.cos(a), m + r * k * math.sin(a))
        c.close_path()
        c.set_source_rgb(*colore)
        c.fill()
    c.arc(m, m, r * 0.60, 0, 2 * math.pi)
    c.set_source_rgb(*FONDO)
    c.fill()
    c.set_line_width(r * 0.05)
    c.set_source_rgb(*CHIARO)
    for k in (0.50, 0.24):
        c.arc(m, m, r * k, 0, 2 * math.pi)
        c.stroke()
    for i in range(5):
        a = 2 * math.pi / 5 * i - math.pi / 2
        c.arc(m + r * 0.37 * math.cos(a), m + r * 0.37 * math.sin(a), r * 0.055, 0, 2 * math.pi)
        c.fill()


def immagine(nome, lato, r, fondo=True, pezzo=True, tondo=0.0):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, lato, lato)
    c = cairo.Context(s)
    if fondo:
        if tondo:
            q = lato * tondo
            for x, y, a in ((lato - q, q, -0.5), (lato - q, lato - q, 0), (q, lato - q, 0.5), (q, q, 1)):
                c.arc(x, y, q, a * math.pi, (a + 0.5) * math.pi)
            c.close_path()
        else:
            c.rectangle(0, 0, lato, lato)
        c.set_source_rgb(*FONDO)
        c.fill()
    if pezzo:
        dado(c, lato / 2, lato * r)
    s.write_to_png(str(DOVE / nome))


immagine("app.png", 192, 0.42, tondo=0.18)
immagine("app_davanti.png", 432, 0.27, fondo=False)  # Android taglia i bordi: il disegno sta nel cerchio di mezzo
immagine("app_dietro.png", 432, 0, pezzo=False)
