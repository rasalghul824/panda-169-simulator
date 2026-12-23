"""Anello sincronizzatore. y=0 = faccia dell'ingranaggio, +Y verso il mozzo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import DX, N_INNESTO, OTTONE, R_INNESTO, R_INNESTO_FONDO, elicoidale, fondi, genera, giro, millerighe, pezzo  # noqa: E402

ID = "anello_sincronizzatore"


def giro_cavo(t0):
    """Corona di dentini: scanalato pieno con il foro del cono. Lungo +Y, quindi stazioni negative."""
    from cambio import cil, sottrai
    o = elicoidale(millerighe(N_INNESTO, R_INNESTO, R_INNESTO_FONDO), -t0 - 2.3, -t0)
    sottrai(o, cil((0, 0, 0), DX, t0 - 3, t0 + 6, 25.4, 96, 0.1))
    return o


def crea(variante="nuovo"):
    t0 = 5.0 + (1.0 if variante == "nuovo" else 0.3)
    r = lambda t: 24.6 - 0.9 * (t - 5.0) / 4.6 + 0.12  # noqa: E731
    o = giro([(r(t0 + 0.1), t0 + 0.1), (R_INNESTO_FONDO + 0.05, t0 + 0.1), (R_INNESTO_FONDO + 0.05, t0 + 2.4), (24.8, t0 + 2.5), (24.8, 9.7), (r(9.6), 9.7)], (0, 0, 0), DX, 96)
    fondi(o, giro_cavo(t0))
    return pezzo(ID, [(o, "ottone", OTTONE if variante == "nuovo" else ((0.5, 0.33, 0.15), 1.0, 0.2))])


if __name__ == "__main__":
    genera(ID, crea)
