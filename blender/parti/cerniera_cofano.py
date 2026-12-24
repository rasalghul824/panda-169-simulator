"""Cerniera destra del cofano: piede sulla longherina, braccio sul cofano. Due solidi: il braccio gira. In sede, chiusa."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import DX, GIOCO, H_PERNO, PERNO, QE, RUGGINE, VITI_C, VITI_D, Vector, Y_BRACCIO, ZINCATO, asta, finito, fondi, foro, genera, lastra, meno, piano, piastra, rett  # noqa: E402

ID = "cerniera_cofano"


def crea(variante="nuova"):
    s, r = QE["spessore"], QE["diametro_perno"] / 2
    piede = lastra(rett(176, 272, -78, -34), GIOCO, GIOCO + s)
    y1 = Y_BRACCIO[0] - 0.1
    orecchia = lambda a, c, da, su: piastra([(piano(z, 0, h).z, piano(z, 0, h).x) for z, h in ((a, da), (c, da), (c, su), (a, su))], (0, y1 - s, 0), (0, 0, 1), (1, 0, 0), s, 0.3)  # noqa: E731
    fondi(piede, orecchia(204, 226, 1.5, H_PERNO + 9))
    perno = Vector((PERNO.x, 0, PERNO.z))
    fondi(piede, asta(perno + DX * (y1 - s + 0.4), perno + DX * (Y_BRACCIO[1] + 0.6), r, 32, 0.3))
    fondi(piede, asta(perno + DX * (Y_BRACCIO[1] + 0.2), perno + DX * (Y_BRACCIO[1] + 2.4), r + 2.5, 32, 0.4))
    larghi = quote_m8() / 2 + 1.2                      # fori larghi: da qui si regola il cofano
    meno(piede, [foro(p, v, larghi, 8) for p, v in VITI_C])
    braccio = piastra([(piano(z, 0, h).z, piano(z, 0, h).x) for z, h in ((60, H_PERNO - 8), (223, H_PERNO - 8), (223, H_PERNO + 8), (60, H_PERNO + 8))], (0, Y_BRACCIO[0], 0), (0, 0, 1), (1, 0, 0), s, 0.3)
    meno(braccio, [foro(perno + DX * (Y_BRACCIO[0] + s / 2), DX, r + 0.1, 10)] + [foro(p, v, larghi, 8) for p, v in VITI_D])
    c = ZINCATO if variante == "nuova" else RUGGINE
    return finito(ID, [(piede, "piede", c), (braccio, "braccio", c)])


def quote_m8():
    from carrozzeria import quote
    return quote("vite_cerniera_m8")["diametro_filetto"]


if __name__ == "__main__":
    genera(ID, crea)
