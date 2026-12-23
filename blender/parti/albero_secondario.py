"""Albero secondario col pignone del differenziale; gli ingranaggi delle marce ci girano folli. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import FASE, G, QS, SECONDARIO, TEMPRATO, dipingi, elicoidale, filetto, finale, fondi, genera, millerighe, pezzo  # noqa: E402

ID = "albero_secondario"


def crea(variante="nuovo"):
    rc = QS["diametro_cuscinetti"] / 2
    creste = filetto(10.0, 1.5, 510.0, 521.0, 521.2 - FASE)
    o = G(SECONDARIO, [(0, 247), (rc - 0.6, 247), (rc, 247.6), (rc, 262), (18, 262.1), (18, 287.5), (22, 288), (22, 294.8), (17.0, 294.9), (17.0, 322.8), (15.5, 323), (15.5, 402.8), (14.1, 403), (14.1, 446.9),
                       (rc, 447), (rc, 462.4), (13.9, 462.5), (13.9, 493.8), (12.5, 494), (12.5, 507.8), (9.0, 508.4), *creste, (9.0, 521.4), (0, 521.4)])
    for s0, s1, re, ri in ((323.2, 344.8, 16.84, 15.52), (403.2, 416.8, 15.34, 14.12), (494.2, 507.5, 13.74, 12.52)):
        fondi(o, elicoidale(millerighe(24, re, ri, SECONDARIO), s0, s1))
    fondi(o, finale(True)[0])
    piste = lambda c, n: any(a < -c[1] < e for a, e in ((296, 322), (346, 402), (418, 445), (464, 493))) and abs(n[1]) < 0.3  # noqa: E731
    dipingi(o, "acciaio", TEMPRATO, *([("piste", ((0.42, 0.26, 0.14), 1.0, 0.6), piste)] if variante != "nuovo" else []))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
