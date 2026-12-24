"""Pannello dei comandi: tre manopole e il cursore del ricircolo. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, CURSORE, DX, IND, MANOPOLE, PANNELLO, SELETTORE, SU, SU_MANOPOLE, asta, blocco, finito, fondi, genera, giro, meno, piastra, quote, scatola  # noqa: E402

ID = "comandi_riscaldatore"


def crea(variante="buoni"):
    r = quote(ID)["diametro_manopola"] / 2
    s0, s1, y0, y1, z0, z1 = PANNELLO
    pannello = scatola(*PANNELLO, 1.5)
    centri = {n: A(SU_MANOPOLE, y, 0) for n, y in MANOPOLE.items()}
    for c in centri.values():
        fondi(pannello, asta(c + IND * (z0 - 14), c + IND * z0 + IND, 15.0, 40, 0.5))
    fondi(pannello, scatola(CURSORE[0] - 5, CURSORE[0] + 5, CURSORE[1] - 8, CURSORE[1] + CURSORE[2] + 8, z0 - 6, z0 + 1, 0.5))
    fondi(pannello, scatola(SELETTORE[0], SELETTORE[0] + 14.0, SELETTORE[1] - 17, SELETTORE[1] + 17, z0 - 18, z0 + 1, 0.5))      # selettore della ventola: la spina H80 entra da sotto
    vuoti = [asta(c + IND * (z0 - 20), c + IND * (z1 + 5), 4.3, 32, 0.1) for c in centri.values()]
    vuoti += [scatola(CURSORE[0] - 2, CURSORE[0] + 2, CURSORE[1] - 5, CURSORE[1] + CURSORE[2] + 5, z0 - 20, z1 + 5, 0)]
    # Tacche delle quattro velocita', dello zero e dei due estremi della temperatura.
    for n, giri in (("manopola_ventola", (-90, -45, 0, 45, 90)), ("manopola_temperatura", (-120, -60, 0, 60, 120)), ("manopola_aria", (-90, -45, 0, 45, 90))):
        for g in giri:
            a = math.radians(g)
            p = centri[n] + (SU * math.cos(a) + DX * math.sin(a)) * (r + 4)
            vuoti.append(asta(p + IND * (z1 - 0.8), p + IND * (z1 + 3), 1.3, 16, 0.1))
    meno(pannello, vuoti)
    voci = [(pannello, "pannello", ((0.10, 0.10, 0.105), 0.0, 0.5))]
    for n, c in centri.items():
        o = giro([(0, z0 - 26), (4, z0 - 26), (4, z1 + 0.6), (r, z1 + 0.6), (r - 1, z1 + 9), (0, z1 + 9)], c, IND, 64)
        parte_da = -120 if n == "manopola_temperatura" else -90
        a = math.radians(parte_da)
        d = SU * math.cos(a) + DX * math.sin(a)
        fondi(o, piastra([(-r + 2.5, -3.5), (r - 0.5, -3.5), (r - 0.5, 3.5), (-r + 2.5, 3.5)], c + IND * (z1 + 8), d, IND.cross(d), 13, 1.0))
        if variante != "buoni" and n == "manopola_ventola":
            meno(o, [blocco((c.x, c.y, z1 + 18), (22, 0.5, 6), 0)])
        voci.append((o, n, ((0.05, 0.05, 0.055), 0.0, 0.35)))
    c = scatola(CURSORE[0] - 1.7, CURSORE[0] + 1.7, CURSORE[1] - 3, CURSORE[1] + 3, z0 - 12, z1 + 2, 0.2)
    fondi(c, scatola(CURSORE[0] - 5, CURSORE[0] + 5, CURSORE[1] - 5, CURSORE[1] + 5, z1 + 0.6, z1 + 11, 1.0))
    return finito(ID, voci + [(c, "cursore", ((0.05, 0.05, 0.055), 0.0, 0.35))])


if __name__ == "__main__":
    genera(ID, crea)
