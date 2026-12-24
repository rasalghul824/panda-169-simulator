"""Filtro a carboni attivi: scatola di plastica con attacchi davanti, presa d'aria sotto, due orecchie. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import AL_MOTORE, AV, CANISTER, DAL_SERBATOIO, DX, FIANCO_SCOCCA, GIU, IND, PLASTICA_SCURA, SX, VITI_CANISTER, asta, blocco, bocchettone, dipingi, pezzo, fondi, genera, giro, incidi, meno, quote, SU  # noqa: E402

ID = "canister"


def crea(variante="nuovo"):
    q = quote(ID)
    mx, my, mz = q["altezza"] / 2, q["larghezza"] / 2, q["profondita"] / 2
    C, d, da = CANISTER, q["diametro_attacco"], q["diametro_aria"]
    o = blocco(C, (mx, my, mz), 6.0)
    for k in range(-2, 3):          # costole
        fondi(o, blocco((C.x + 28.0 * k, C.y, C.z), (1.5, my + 1.5, mz + 1.5), 0.5))
    porte = [(p, AV, d, 22.0, 1.5) for p in (DAL_SERBATOIO, AL_MOTORE)] + [(C + GIU * mx, GIU, da, 20.0, 2.0)]
    for p, v, dp, n, _ in porte:
        fondi(o, giro([(0, -4), (dp / 2 + 4, -4), (dp / 2 + 3, 1.2), (0, 1.2)], p, v, 32))
        fondi(o, giro(bocchettone(dp, n), p, v, 32))
    for p in VITI_CANISTER:
        v = 1 if p.z < C.z else -1
        fondi(o, blocco((p.x, p.y - 1.5, p.z + v * 5.0), (12.0, 1.5, 15.0), 0.5))
    vuoti = [blocco(C, (mx - 3, my - 3, mz - 3), 3.0)]
    vuoti += [asta(p - v * 9, p + v * (n + 4), dp / 2 - t, 28, 0.1) for p, v, dp, n, t in porte]
    vuoti += [asta(p - DX * 8, p + DX * 6, 3.3, 28, 0.1) for p in VITI_CANISTER]
    meno(o, vuoti)
    bagnato = variante != "nuovo"
    # Carboni tra due spugne; sotto resta il vano dell'aria.
    carboni = blocco((C.x - 4.0, C.y, C.z), (mx - 24, my - 3.3, mz - 3.3), 3.2)
    alone = [("alone", ((0.24, 0.16, 0.05), 0.0, 0.2), lambda c, n: c[0] < 190.0)] if bagnato else []
    if bagnato:
        incidi(o, [(SU * 190.0, SU)])
    dipingi(o, "plastica", PLASTICA_SCURA, *alone)
    return pezzo(ID, [(o,), (carboni, "carboni", ((0.02, 0.02, 0.02), 0.0, 0.95) if not bagnato else ((0.07, 0.045, 0.015), 0.0, 0.2))])


if __name__ == "__main__":
    genera(ID, crea)
