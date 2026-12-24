"""Scatola del filtro dell'aria: camera sporca davanti, pulita dietro, bocca sulla farfalla. In sede. Sagoma ipotizzata, disposizione dal disegno Fiat."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import AV, BOCCA, CERNIERE, DX, D_ARIA, D_VAPORI, FL, FONDO, FP, GANCI, IND, INGRESSO, LUNGA_PRESA, LUNGA_VAPORI, ORECCHIE, PLASTICA_NERA, PRESA_S, S, SEDE, SU, SU_GANCI, SX, TAGLIO, VAPORI_S, Y0, Y1, YF, Z0, Z1, ZF, Z_MURO, asta, blocco, bocchettone, finito, fondi, foro, genera, giro, meno, quote, scatola  # noqa: E402

ID = "scatola_filtro"


def crea(variante="buona"):
    y0, z1 = INGRESSO
    corpo = scatola(FONDO, TAGLIO, Y0, Y1, Z0, Z1, 3.0)
    fondi(corpo, scatola(FONDO + 0.5, TAGLIO - 2.0, y0, Y0 + 12, Z0 + 0.5, z1, 2.0))
    c = BOCCA + SU * (FONDO - BOCCA.x * -1)
    fondi(corpo, giro([(0, -FONDO - BOCCA.x + 8.1), (24.0, -FONDO - BOCCA.x + 8.1), (24.0, 0), (30, 4), (0, 4)], c, SU, 64))
    for p, v, d, n in ((PRESA_S, AV, D_ARIA, LUNGA_PRESA), (VAPORI_S, DX, D_VAPORI, LUNGA_VAPORI)):
        fondi(corpo, asta(p - v * 1.5, p + v * 3, d / 2 + 1.6, 64, 0.3))
        fondi(corpo, giro(bocchettone(d, n), p, v, 48))
    r = quote("vite_filtro_aria")["diametro_filetto"] / 2 + 0.5
    for p in ORECCHIE:
        fondi(corpo, meno(scatola(FONDO, FONDO + 4.0, p.y - 11, p.y + 11, Z1 - 4, p.z + 9, 0.5), [foro(p, SU, r, 8)]))
        fondi(corpo, scatola(FONDO + 1.0, FONDO + 26.0, p.y - 11, p.y - 8.5, Z1 - 1, p.z - 6, 0.3))
    for y in GANCI:
        fondi(corpo, scatola(SU_GANCI[0], SU_GANCI[0] + 4.0, y - 8, y + 8, Z0 - 4.5, Z0 + 1, 0.4))
    for y in CERNIERE:                              # asole dove si infilano le linguette del coperchio
        fondi(corpo, scatola(574.0, 578.0, y - 9, y + 9, Z1 - 1, Z1 + 5, 0.4))
    sede = scatola(SEDE, TAGLIO + 5, YF - FL - 0.4, YF + FL + 0.4, ZF - FP - 0.4, ZF + FP + 0.4, 0)
    sporca = scatola(FONDO + S, SEDE + 3, YF - FL + 5.5, YF + FL - 5.5, ZF - FP + 5.5, ZF + FP - 5.5, 1.0)
    ingresso = scatola(FONDO + S, TAGLIO - 2.0 - S, y0 + S, Y0 - 0.5, Z0 + S, z1 - S, 1.0)
    varco = scatola(FONDO + S + 0.7, SEDE - 3.0, Y0 - 4, YF - FL + 8, Z0 + 9.3, z1 - S - 0.7, 0.4)
    pulita = scatola(FONDO + S, TAGLIO + 5, Y0 + S, Y1 - S, Z_MURO[1], Z1 - S, 1.5)
    vuoti = [sede, sporca, ingresso, varco, pulita, asta(BOCCA + SU * -5, c + SU * 10, 20.0, 64, 0.1), asta(PRESA_S + AV * 40, PRESA_S + IND * 9, D_ARIA / 2 - 2.5, 64, 0.1),
             asta(VAPORI_S + DX * 30, VAPORI_S + SX * 8, D_VAPORI / 2 - 2.0, 40, 0.1)]
    if variante != "buona":
        vuoti += [blocco((-(FONDO + 24 + 7 * k), -500 + 4 * (k % 2), Z1 - 1), (3.9, 0.5 + 2.2 * (k % 2), 4), 0) for k in range(4)]
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
