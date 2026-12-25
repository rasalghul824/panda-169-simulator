"""Cerniera destra del portellone: ala fissa sotto il tetto coi due colli e il perno, ala mobile sul gradino del portellone. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import A, IND, M, PERNO_PORTELLONE, SU, ZINCATO, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from auto import asta, piastra  # noqa: E402

ID = "cerniera_portellone"


def profilo(punti, d0, d1):
    """Lastra sagomata [(z, su)] larga da d0 a d1."""
    return piastra(punti, (0, M + d1, 0), IND, SU, d1 - d0, 0.3)


def crea(variante="buona"):
    q = quote(ID)
    r, s = q["diametro_perno"] / 2, q["spessore"]
    c = T.D_CERNIERA
    su, z = -PERNO_PORTELLONE.x, PERNO_PORTELLONE.z
    perno = lambda a, b, raggio: asta(A(su, M + a, z), A(su, M + b, z), raggio, 40, 0.3)  # noqa: E731
    alto = T.SOTTO_TETTO - 0.05
    basso = alto - T.ALA_CERNIERA
    fissa = scatola(basso, alto, M + c - 35.0, M + c + 35.0, 2598.0, 2649.0, 0.4)
    for a, b in ((c - 24.0, c - 14.0), (c + 14.0, c + 24.0)):
        fondi(fissa, profilo([(2636.0, basso), (2666.0, basso), (2683.5, 1251.0), (2683.5, 1257.0), (2678.0, 1263.5), (2672.0, 1263.0), (2668.0, 1258.0), (2661.5, 1238.0), (2658.0, alto - 0.3), (2636.0, alto - 0.3)], a, b))
    fondi(fissa, perno(c - 24.5, c + 24.5, r))
    meno(fissa, [foro(p, SU, 4.6, 12) for p in T.VITI_CERN_P])
    g = T.SU_GRADINO
    mobile = scatola(g, g + s, M + c - 21.0, M + c + 21.0, 2650.0, 2664.4, 0.3)
    fondi(mobile, profilo([(2662.0, g + 0.2), (2664.4, g + 0.2), (2664.4, 1244.0), (2674.0, 1251.0), (2674.0, 1258.0), (2662.0, 1247.0)], c - 13.0, c + 13.0))
    fondi(mobile, perno(c - 13.0, c + 13.0, 6.5))
    meno(mobile, [perno(c - 30.0, c + 30.0, r + (0.1 if variante == "buona" else 0.9)), *[foro(p, SU, 3.4, 5) for p in T.PRIGIONIERI]])
    return finito(ID, [(fissa, "fissa", ZINCATO), (mobile, "mobile", ZINCATO if variante == "buona" else ((0.33, 0.18, 0.08), 0.4, 0.85))])

if __name__ == "__main__":
    genera(ID, crea)
