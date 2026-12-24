"""Riparo di plastica sui tubi e sul radiatore, a sinistra della scatola. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import CASSA, GIOCO, PLASTICA_NERA, VITI_RIPARO, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402

ID = "riparo_tubi"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    y0, y1 = -772.0, CASSA[2] - 2 * GIOCO
    corpo = scatola(383.0, 553.0, y0, y0 + s, 356.0, 502.0, 1.0)
    for su in (383.0, 553.0 - s):                   # sotto e sopra
        fondi(corpo, scatola(su, su + s, y0, -744.5, 356.0, 502.0, 0.5))
    fondi(corpo, scatola(383.0, 553.0, y0, -741.0, 499.5, 502.0, 0.5))
    for k, (p, _) in enumerate(VITI_RIPARO):        # tre linguette piatte contro la scatola
        su, z = -p.x, p.z
        fondi(corpo, scatola(su - 7, su + 7, y1 - 2.5, y1, z - 7, z + 7, 0.3))
        if k == 0:
            fondi(corpo, scatola(380.0, 384.5, -746.0, y1, z - 7, z + 7, 0.3))
            fondi(corpo, scatola(381.0, 385.0, -760.0, -744.0, z - 7, z + 7, 0.3))
        else:
            fondi(corpo, scatola(su - 7, su + 7, -743.5, y1, 499.6, 502.2, 0.3))
    r = quote("vite_riscaldatore")["diametro_filetto"] / 2 + 0.4
    meno(corpo, [foro(p, v, r, 5) for p, v in VITI_RIPARO])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
