"""Serbatoio di plastica soffiata: corpo basso, cupola per la pompa, collo filettato, valvola dei vapori e benzina dentro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import A, BENZINA, BOCCA_S, CIELO, COLLO, DENTRO, DX, FASE, FUORI, GIU, H_B, IND, LITRI_MODELLO, PLASTICA_SCURA, PLURI, POLIETILENE, POMPA_Y, POMPA_Z, SFIATO_S, SU, SU_PLURI, VITI_SERBATOIO, asta, benzina, blocco, bocchettone, dipingi, femmina, filetto, fondi, genera, giro, incidi, meno, pezzo, pila, quote  # noqa: E402

ID = "serbatoio_benzina"


def crea(variante="nuovo"):
    q = quote(ID)
    o = pila(FUORI)
    # Collo filettato per la ghiera: creste contate dal bordo in giu'.
    asse, r, passo, h = A(COLLO, POMPA_Y, POMPA_Z), q["diametro_collo"] / 2, q["passo_collo"], COLLO - CIELO
    f = filetto(r - 0.3, passo, -15.0, -1.0, -4.0)
    base = r - 0.62 * passo - 0.3
    fondi(o, giro([(0, -h - 3), (base, -h - 3), (base, f[0][1] - 0.5), *f, (base, f[-1][1] + 0.3), (base, 0), (0, 0)], asse, SU, 96))
    porte = [(BOCCA_S, q["diametro_bocchettone"], H_B + 1.0, 3.5), (SFIATO_S, q["diametro_sfiato"], 23.0, 2.0)]
    for p, d, n, _ in porte:
        fondi(o, giro([(0, -5), (d / 2 + 5, -5), (d / 2 + 4, 2.5), (0, 2.5)], p, DX, 48))
        fondi(o, giro(bocchettone(d, n), p, DX, 48))
    # Orecchie delle viti: linguette spesse sui bordi davanti e dietro.
    for p in VITI_SERBATOIO:
        v = -1 if p.z < POMPA_Z else 1
        fondi(o, blocco((p.x - 5.05, p.y, p.z - v * 6.0), (5.0, 19.0, 20.0), 2.0))
    vuoti = [pila(DENTRO), asta(asse + GIU * (h + 9), asse + SU * 5, 60.0, 96, 0.1)]
    vuoti += [asta(p - DX * 9.0, p + DX * (n + 5), d / 2 - t, 40, 0.1) for p, d, n, t in porte]
    vuoti += [asta(p + SU * 20, p + GIU * 6, 4.4, 32, 0.1) for p in VITI_SERBATOIO]
    vuoti.append(asta(PLURI + GIU * 12, PLURI + SU * 6, 12.0, 40, 0.1))
    meno(o, vuoti)
    # Valvola plurifunzioni: chiude se il serbatoio e' troppo pieno o l'auto si ribalta. Attacco dei vapori di lato.
    d = q["diametro_vapori"]
    v = giro([(0, -34), (9.5, -34), (11.9, -30), (11.9, 0.05), (17, 0.05), (17, 3), (15, 5), (15, 18), (13, 20), (0, 20)], PLURI, SU, 48)
    lato = PLURI + SU * SU_PLURI + DX * 15.0
    fondi(v, giro([(0, -4), (6, -4), (6, 1.5), (0, 1.5)], lato, DX, 32))
    fondi(v, giro(bocchettone(d, 22.0), lato, DX, 32))
    meno(v, [asta(lato - DX * 15, lato + DX * 25, d / 2 - 1.5, 24, 0.1), asta(PLURI + GIU * 40, PLURI + SU * SU_PLURI, 6.0, 32, 0.1)])
    perde = variante != "nuovo"
    macchia = [("alone", ((0.20, 0.13, 0.05), 0.0, 0.25), lambda c, n: c[0] < 6 and (c[1] + 720) ** 2 / 150 ** 2 + (c[2] - 1700) ** 2 / 70 ** 2 < 1)] if perde else []
    if perde:   # crepa sul fondo
        meno(o, [blocco((3.0, -745.0 + 16 * k, 1690.0 + (-1) ** k * 4), (1.6, 9.0, 0.5), 0) for k in range(4)])
    if perde:   # reticolo sul fondo, per il contorno tondo dell'alone
        incidi(o, [(A(0, -870.0 + 12.0 * k, 0), DX) for k in range(26)] + [(A(0, 0, 1630.0 + 12.0 * k), IND) for k in range(13)])
    dipingi(o, "plastica", POLIETILENE, *macchia)
    return pezzo(ID, [(o,), (v, "valvola", PLASTICA_SCURA), (pila(benzina(4.0 if perde else LITRI_MODELLO)), "benzina", BENZINA)])


if __name__ == "__main__":
    genera(ID, crea)
