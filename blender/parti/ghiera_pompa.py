"""Ghiera di plastica che schiaccia la flangia della pompa sul collo. z=0 = bordo del collo, asse lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import PLASTICA_CHIARA, QG, QS, femmina, finito, fondi, genera, quote, sottrai, tornito, cilindro, math  # noqa: E402

ID = "ghiera_pompa"


def crea(variante="nuova"):
    q, rc, passo = quote(ID), QS["diametro_collo"] / 2, QS["passo_collo"]
    ri, re = q["diametro_interno"] / 2, q["diametro_esterno"] / 2 - 2.5
    labbro = QG["altezza"] + 4.05                       # sopra la flangia
    alto = labbro + 4.0
    o = tornito("ghiera", [(61.0, labbro), (61.8, alto - 0.8), (62.6, alto), (re - 1.5, alto), (re, alto - 1.5), (re, alto - q["altezza"] + 1), (re - 1, alto - q["altezza"]), (55.0, alto - q["altezza"]), (55.0, labbro)], 128)
    for k in range(12):                                 # tacche per la chiave
        a = 2 * math.pi * k / 12
        c, s = math.cos(a) * (re - 1.5), math.sin(a) * (re - 1.5)
        fondi(o, cilindro((c, s, alto - q["altezza"] + 2), (c, s, alto - 2), 4.0, 24, 0.6))
    # Filetto in fase col collo, poi alesatura per guarnizione e flangia.
    f = femmina(rc, passo, -30.0, -1.0, -4.0, 128)
    fondi(f, cilindro((0, 0, -1.6), (0, 0, labbro), ri, 128, 0.05))
    fondi(f, cilindro((0, 0, -40), (0, 0, -15.5), rc + 0.6, 128, 0.4))
    sottrai(o, f)
    return finito(ID, [(o, "plastica", PLASTICA_CHIARA)])


if __name__ == "__main__":
    genera(ID, crea)
