"""Passaruota destro: riparo di plastica attorno alla gomma, stretto in alto dove passa la gamba. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ARCO_SU, IND, LINER_R, PLASTICA_NERA, SPESSO_L, SU, VITI_L, fianco, finito, foro, genera, guscio, lin, liscio, meno, quote, scatola  # noqa: E402

ID = "passaruota_ant"


def crea(variante="nuovo"):
    import math
    g = []
    for t in lin(math.asin((-38.0 - ARCO_SU) / LINER_R), math.pi - math.asin((-46.0 - ARCO_SU) / LINER_R), 180):
        su, z = ARCO_SU + LINER_R * math.sin(t), -LINER_R * math.cos(t)
        dentro = -140.0 + 104.0 * liscio(z, -215.0, -120.0) + 16.0 * liscio(z, 120.0, 220.0)
        fuori = min(fianco(z, su), fianco(z, 330)) - 5.0
        r = 1 + SPESSO_L / LINER_R
        g.append([A(ARCO_SU + (su - ARCO_SU) * r, dentro + (fuori - dentro) * k, z * r) for k in lin(0, 1, 9)])
    corpo = guscio(g, SPESSO_L, (45, 4, SU))
    r = quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.5
    meno(corpo, [foro(p, v, r, 6) for p, v in VITI_L])
    if variante != "nuovo":                         # manca l'angolo basso davanti, con la sua vite
        meno(corpo, [scatola(-80, 22, 40, 130, -380, -280, 0)])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
