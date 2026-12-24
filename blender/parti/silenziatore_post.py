"""Silenziatore posteriore: tubo che scavalca l'assale, corpo a tre camere, uscita. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math

from scarico import APPESI, CANNA_1 as T1, CANNA_2 as T2, CANNA_3 as T3, CORPO, DIETRO, FINE_CORPO, LAMIERA, LINEA_ENTRATA, LINEA_USCITA, QS, Vector, arrugginito, asta, cavo, finito, fondi, genera, giro, meno, ovale, perno, somma  # noqa: E402

ID = "silenziatore_post"
Z = CORPO.z
PARATIE = (Z + 105, Z + 215)                # davanti a ognuna una camera
RI = 19.0                                   # tubi interni di ritorno e uscita


def canna(xy, da, a, r, fori=None):
    """Tubo interno; fori = (da, a) del tratto forato."""
    o = giro([(r - 1.2, 0), (r, 0), (r, a - da), (r - 1.2, a - da)], (*xy, da), DIETRO, 40)
    if fori:
        n = int((fori[1] - fori[0]) / 9)
        for k in range(n + 1):
            v, z = Vector((math.cos(k * 0.9), math.sin(k * 0.9), 0)), fori[0] + k * 9
            c = Vector((*xy, z))
            meno(o, [asta(c - v * (r + 5), c + v * (r + 5), 3, 12, 0.1)])
    return o


def crea(variante="nuovo"):
    r, s, g = QS["diametro_tubo"] / 2, QS["spessore"], QS["spessore_guscio"]
    entrata, vuoto = cavo(LINEA_ENTRATA, r, s)
    coda, vuoto_coda = cavo(LINEA_USCITA, QS["diametro_uscita"] / 2, s)
    guscio = ovale(Z, FINE_CORPO, 0, 6)
    for z in (Z + 9, FINE_CORPO - 15):      # bordi aggraffati dei fondelli
        fondi(guscio, ovale(z, z + 6, -3, 1.2))
    meno(guscio, [ovale(Z + g, FINE_CORPO - g, g, 5)])
    fondi(guscio, entrata)
    fondi(guscio, coda)
    for nome, f, v in APPESI:
        if nome.startswith("silenziatore"):
            fondi(guscio, perno(f, v, 0.7))
    meno(guscio, [vuoto, vuoto_coda])
    if variante != "nuovo":
        x = CORPO.x + QS["altezza_corpo"] / 2
        for y, z, q in ((-668, Z + 288, 15), (-650, Z + 274, 13), (-680, Z + 266, 10), (-622, Z + 290, 6), (-706, Z + 284, 5)):
            meno(guscio, [asta((x - 12, y, z), (x + 9, y, z), q, 9, 0.1)])
    pareti = [ovale(p - 0.6, p + 0.6, g + 0.4) for p in PARATIE]
    interno = somma([canna(T1, Z + g + 0.4, Z + 245, r, (PARATIE[0] + 10, PARATIE[1] - 10)), *pareti, canna(T2, Z + 70, Z + 250, RI, (PARATIE[0] + 10, PARATIE[1] - 10)), canna(T3, Z + 60, FINE_CORPO - g - 0.4, RI, (PARATIE[0] + 10, PARATIE[1] - 10))])
    canne = ((T1, r), (T2, RI), (T3, RI))
    meno(interno, [asta((*xy, Z + 20), (*xy, FINE_CORPO + 20), q - 1.2, 40, 0.1) for xy, q in canne])
    lana = ovale(PARATIE[0] + 0.8, PARATIE[1] - 0.8, g + 0.6)
    meno(lana, [asta((*xy, Z), (*xy, FINE_CORPO), q + 0.3, 40, 0.1) for xy, q in canne])
    return finito(ID, [(guscio, "guscio", LAMIERA) if variante == "nuovo" else arrugginito(guscio, "guscio"), (interno, "interno", ((0.62, 0.60, 0.56), 1.0, 0.4)), (lana, "lana", ((0.72, 0.62, 0.30), 0.0, 1.0))])


if __name__ == "__main__":
    genera(ID, crea)
