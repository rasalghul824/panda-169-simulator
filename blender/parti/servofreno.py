"""Servofreno a depressione da 9 pollici, con asta verso il pedale e valvola del tubo di depressione. Nasce in sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, GOMMA, PLASTICA, asta, blocco, finito, giro, meno, punto, somma  # noqa: E402
from freni import AVANTI, CORPO_SERVO, DX, SERVO, SU  # noqa: E402
from minuteria import FASE, ZINCO, filetto, genera, quote  # noqa: E402

ID = "servofreno"
SPORGE = 16.0  # prigioniero oltre la faccia del dado
RETRO = 6.05   # faccia del dado in abitacolo, dietro la paratia


def prigioniero(p, verso, q, fino):
    """Prigioniero che esce da p lungo verso fino alla distanza `fino`."""
    r, s = q["diametro_filetto"] / 2, q["passo_filetto"]
    f = filetto(r, s, 5, fino - 0.4, fino - FASE)
    return giro([(0, -4), (r - 0.05, -4), (r - 0.05, 4.5), *f, (r - 1.1, fino), (0, fino)], p, verso)


def crea(variante="nuovo"):
    q, qd, qm = quote(ID), quote("dado_servofreno"), quote("dado_pompa_freni")
    r = q["diametro_esterno"] / 2
    guscio = giro([(0, 2), (62, 2), (92, 7), (r - 8, 26), (r, 44), (r, 49), (r + 3, 50), (r + 3, 55), (r - 3, 56), (r - 4, 72), (r - 22, 94), (58, CORPO_SERVO - 0.05), (0, CORPO_SERVO - 0.05)], SERVO, AVANTI, 96)
    i = q["interasse_prigionieri"] / 2
    pezzi = [guscio, giro([(0, -46), (18, -46), (21, -44), (21, 10), (0, 10)], SERVO, AVANTI, 64)]
    pezzi += [prigioniero(SERVO + SU * a * i + DX * d * i + AVANTI * 5.3, -AVANTI, qd, 5.3 + RETRO + SPORGE) for a in (-1, 1) for d in (-1, 1)]
    ip = quote("pompa_freni")["interasse_fori"] / 2
    pezzi += [prigioniero(SERVO + DX * d * ip + AVANTI * (CORPO_SERVO - 3), AVANTI, qm, 3 + 10.05 + 12) for d in (-1, 1)]
    corpo = somma(pezzi)
    valvola = SERVO + AVANTI * 88 + SU * 62 + DX * 40
    meno(corpo, [giro([(0, -80), (9, -80), (9, 60), (12, 60.5), (12, 140), (0, 140)], SERVO, AVANTI)])
    # Asta: dal pistone interno fino alla forcella sullo spinotto del pedale.
    pp = punto("pedale_perno")
    c = pp + SU * -quote("pedale_freno")["braccio_corto"]
    sa = quote("pedale_freno")
    a = asta(SERVO + AVANTI * 58, c + AVANTI * 26, 5.5, 32, 0.6)
    ganasce = [blocco((c.x, c.y + v, c.z - 9), (9, 3, 19), 0.8) for v in (-8.6, 8.6)] + [blocco((c.x, c.y, c.z - 25), (8.4, 11, 4.3), 0.8)]
    asta_ = somma([a] + ganasce)
    meno(asta_, [asta(c - DX * 30, c + DX * 30, sa["diametro_spinotto"] / 2 + 0.1, 32, 0.1)])
    # Puntalino che spinge il pistone della pompa.
    puntale = asta(SERVO + AVANTI * 60, SERVO + AVANTI * (CORPO_SERVO + 6), 5, 32, 0.8)
    v = giro([(0, 2), (12, 2), (12, 9), (8, 10), (8, 20), (6, 21), (6, 44), (7, 45), (7, 48), (5, 50), (0, 50)], valvola - AVANTI * 8, AVANTI + SU * 0.35, 40)
    guasto = variante != "nuovo"
    nero = ((0.02, 0.02, 0.022), 0.2, 0.4) if not guasto else ((0.16, 0.09, 0.05), 0.2, 0.8)
    meno(corpo, [giro([(0, -5), (12.1, -5), (12.1, 80), (0, 80)], valvola - AVANTI * 8, AVANTI + SU * 0.35, 40)])
    return finito(ID, [(corpo, "guscio", nero), (asta_, "asta", ACCIAIO), (puntale, "puntale", ZINCO), (v, "valvola", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
