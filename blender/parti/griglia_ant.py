"""Griglia tra i fari: lama curva con feritoie e quattro linguette avvitate in alto. In sede. Senza marchio."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, AV, GIOCO, M, PLASTICA_NERA, QG, TELAIO, VITI_G, finito, fondi, foro, genera, guscio, lin, meno, quote, scatola, z_griglia  # noqa: E402

ID = "griglia_ant"


def crea(variante="nuova"):
    s, mezza = QG["spessore"], QG["larghezza"] / 2
    corpo = guscio([[A(su, M + d, z_griglia(d, su)) for su in lin(429, 566, 12)] for d in lin(-mezza, mezza, 61)], s, (30, 6, AV))
    feritoie = []
    for k in range(5):
        su = 440 + 23.0 * k
        for j in range(-6, 6):
            a = 72.0 * j + 5.0
            feritoie.append(scatola(su, su + 14, M + a, M + a + 62.0, -700, -590, 0))
    for f in feritoie:
        meno(corpo, [f])
    su0 = TELAIO[1] + GIOCO
    for k, p in enumerate(VITI_G):
        d = p.y - M
        if variante != "nuova" and k == 0:
            continue
        fondi(corpo, scatola(su0, su0 + s, p.y - 11, p.y + 11, z_griglia(d, su0) + 1.2, -569, 0.3))
        meno(corpo, [foro(p, (p - p) + _su(), quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.5, 8)])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


def _su():
    from carrozzeria import SU
    return SU


if __name__ == "__main__":
    genera(ID, crea)
