"""Tappeto davanti, dalla paratia al gradino: sta sulle nervature del pianale e fa un dosso sopra ogni fascio di cavi (percorsi_elettrici.json). In sede. Sagoma ipotizzata."""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, finito, genera, lin, meno, quote, tra  # noqa: E402
from cellula import TUNNEL  # noqa: E402
from scocca import PIEDI_SEDILE, SU_DAVANTI, altro_lato, scatola  # noqa: E402

ID = "tappeto_pavimento"
Y0, Y1, Z0, Z1 = -1324.0, -32.0, 331.0, 1500.0
ALTO = 52.0                                         # i fasci che stanno piu' su escono dal tappeto
# Aperture: y0, y1, z0, z1.
TAGLI = [(TUNNEL[2] - 26.0, TUNNEL[3] + 26.0, 446.0, 912.0),          # leva e mobiletto
         (-746.0, -650.0, 936.0, 1424.0),                             # freno a mano
         (-1052.0, -968.0, 890.0, 978.0),                             # interruttore inerziale
         (-1340.0, -1262.0, 320.0, 622.0),                            # il fascio sale al body computer
         (-130.0, -62.0, 320.0, 448.0), (-302.0, -258.0, 1440.0, 1510.0),     # il tubo del lavalunotto scende dalla paratia e sale sul gradino
         (-62.0, -20.0, 1276.0, 1400.0), (-1336.0, -1294.0, 1276.0, 1400.0),     # i cavi dei pretensionatori escono sotto i montanti
         (-645.0, -555.0, 1256.0, 1510.0)]                            # il fascio sale sul gradino


def cavi():
    """Punti dei fasci sul pavimento: y, z, su della cima."""
    d = json.loads((Path(__file__).resolve().parents[2] / "game/dati/percorsi_elettrici.json").read_text(encoding="utf-8"))["cablaggi"]
    tubo = json.loads((Path(__file__).resolve().parents[2] / "game/dati/lavalunotto.json").read_text(encoding="utf-8"))["punti"]
    d["tubo"] = {"tratti": [{"raggio": 2.75, "punti": tubo}]}
    return [(p[1], p[2], -p[0] + t["raggio"], t["raggio"]) for c in d.values() for t in c["tratti"] for p in t["punti"] if -p[0] + t["raggio"] < ALTO + 8 and Y0 - 20 < p[1] < Y1 + 20 and Z0 - 20 < p[2] < Z1 + 20]


def crea(variante="asciutto"):
    q = quote(ID)
    base, s, fili = SU_DAVANTI + q["altezza"], q["spessore"], cavi()

    def sotto(y, z):
        h = base
        for cy, cz, cima, r in fili:
            d = math.hypot(y - cy, z - cz)
            if d < 90.0:
                h = max(h, cima + 1.5 - max(d - r - 9.0, 0.0) * 0.8)
        return h

    yy, zz = lin(Y0, Y1, 109), lin(Z0, Z1, 98)
    m = [[sotto(y, z) for z in zz] for y in yy]
    f = lambda g: [[A(m[i][j] + g, y, z) for j, z in enumerate(zz)] for i, y in enumerate(yy)]  # noqa: E731
    o = tra(f(0.0), f(s))
    tagli = list(TAGLI)
    for y in PIEDI_SEDILE:
        for k in (y, altro_lato(y)):
            tagli += [(k - 23.0, k + 23.0, z - 30.0, z + 30.0) for z in (890.0, 1320.0)]
    meno(o, [scatola(-10.0, 140.0, *t, 0) for t in tagli])
    bagnato = variante != "asciutto"
    return finito(ID, [(o, "moquette", ((0.075, 0.075, 0.085), 0.0, 0.95) if not bagnato else ((0.03, 0.03, 0.035), 0.0, 0.35))], 40)


if __name__ == "__main__":
    genera(ID, crea)
