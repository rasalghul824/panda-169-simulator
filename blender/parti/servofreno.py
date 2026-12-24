"""Servofreno a depressione da 9 pollici: guscio vuoto, membrana col suo piatto, corpo valvola, molla di ritorno, aste. Nasce in sede, a pedale su.

La valvola del tubo di depressione e' di tubo_depressione."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, GOMMA, asta, blocco, finito, giro, meno, punto, somma, tubo  # noqa: E402
from freni import ASSE_VALVOLA, AVANTI, CORPO_SERVO, DX, FORO_VALVOLA, SEDE_VALVOLA, SERVO, SU  # noqa: E402
from comune import fondi  # noqa: E402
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
    r, s = q["diametro_esterno"] / 2, q["spessore_guscio"]
    f1 = CORPO_SERVO - 0.05
    # Un solo profilo: fuori da dietro in avanti, dentro al ritorno. Il collo guida il corpo valvola, davanti passa il puntalino.
    fuori = [(17.6, -46), (20.5, -46), (21, -45.5), (21, 2), (62, 2), (92, 7), (r - 8, 26), (r, 44), (r, 49), (r + 3, 50), (r + 3, 55), (r - 3, 56), (r - 4, 72), (r - 22, 94), (58, f1), (12, f1)]
    dentro = [(17.6, 2 + s), (62 - 0.2, 2 + s), (92 - 0.8, 7 + s), (r - 8 - s, 26 + s * 0.6), (r - s, 44 + s * 0.3), (r - s, 55), (r - 3 - s, 56), (r - 4 - s, 72 - s * 0.3), (r - 22 - s * 0.6, 94 - s), (58 - 0.3, f1 - s), (12, f1 - s)]
    corpo = giro(fuori + dentro[::-1], SERVO, AVANTI, 96)
    i = q["interasse_prigionieri"] / 2
    prigionieri = [prigioniero(SERVO + SU * a * i + DX * d * i + AVANTI * 1.13, -AVANTI, qd, 1.13 + RETRO + SPORGE) for a in (-1, 1) for d in (-1, 1)]
    ip = quote("pompa_freni")["interasse_fori"] / 2
    prigionieri += [prigioniero(SERVO + DX * d * ip + AVANTI * (CORPO_SERVO - 2.6), AVANTI, qm, 2.6 + 10.05 + 12) for d in (-1, 1)]
    for p in prigionieri:
        fondi(corpo, p)
    meno(corpo, [giro([(0, -14), (FORO_VALVOLA, -14), (FORO_VALVOLA, 14), (0, 14)], SEDE_VALVOLA, ASSE_VALVOLA, 40)])
    g = lambda profilo, lati=96: giro(profilo, SERVO, AVANTI, lati)  # noqa: E731
    # Membrana di gomma: il bordo resta stretto tra i due gusci, il centro va avanti col piatto. Dietro entra aria, davanti c'e' il vuoto.
    pelle = [(17.6, 12.2), (88, 12.2), (94, 16.2), (108, 32.5), (113.2, 43.5), (r - s - 0.3, 49.5), (r - s - 0.3, 54), (r - s - 4, 54), (111.4, 44.3), (106.4, 33.6), (92.8, 18), (87.4, 14), (17.6, 14)]
    membrana = g(pelle)
    piatto = g([(17.6, 14.1), (87, 14.1), (87, 22), (85.4, 22), (85.4, 15.7), (17.6, 15.7)])
    # Corpo valvola di plastica: scorre nel collo e porta aria filtrata dietro la membrana quando l'asta avanza.
    valvola = g([(17.4, -45.9), (17.4, 10), (24, 10), (24, 12.1), (17.5, 12.1), (17.5, 24), (12.5, 30), (9.4, 30), (9.4, 24.5), (10.2, 24.5), (10.2, 20), (6.1, 18), (6.1, 4), (11.2, 2), (11.2, -45.9)], 64)
    meno(valvola, [asta(SERVO + AVANTI * 7 + v * 5, SERVO + AVANTI * 7 + v * 30, 2.2, 20, 0) for v in (SU, -SU)])
    filtro = g([(5.6, -42), (11.1, -42), (11.1, -30), (5.6, -30)], 48)
    piattello = g([(5.6, -9), (7.5, -9), (11.1, -3.5), (11.1, -1.8), (7.4, 0.8), (5.6, 0.8)], 48)
    disco = g([(0, 20.05), (10.1, 20.05), (10.1, 24.4), (0, 24.4)], 48)
    # Asta: dal corpo valvola fino alla forcella sullo spinotto del pedale.
    pp = punto("pedale_perno")
    sa = quote("pedale_freno")
    c = pp + SU * -sa["braccio_corto"]
    a = asta(SERVO + AVANTI * 16.5, c + AVANTI * 26, 5.5, 32, 0.6)
    ganasce = [blocco((c.x, c.y + v, c.z - 9), (9, 3, 19), 0.8) for v in (-8.6, 8.6)] + [blocco((c.x, c.y, c.z - 25), (8.4, 11, 4.3), 0.8)]
    asta_ = somma([a] + ganasce)
    meno(asta_, [asta(c - DX * 30, c + DX * 30, sa["diametro_spinotto"] / 2 + 0.1, 32, 0.1)])
    # Puntalino che spinge il pistone della pompa.
    puntale = g([(0, 24.5), (9.2, 24.5), (9.2, 28.5), (5, 30.5), (5, CORPO_SERVO + 5.2), (4.2, CORPO_SERVO + 6), (0, CORPO_SERVO + 6)], 32)
    # Molla di ritorno, conica: larga davanti, stretta sul piatto.
    f, w0, w1, spire = q["diametro_filo_molla"] / 2, 15.8, CORPO_SERVO - 0.1 - s, 5.0
    n, molla = int(spire * 28), []
    for k in range(n + 1):
        t = k / n
        rr, w = 27 + 19 * t, w0 + f + 0.02 + (w1 - w0 - 2 * f - 0.04) * min(1.0, max(0.0, (t - 0.1) / 0.8))
        an = 2 * math.pi * spire * t
        molla.append(SERVO + AVANTI * w + (SU * math.cos(an) + DX * math.sin(an)) * rr)
    molla = tubo(molla, f, 12)
    guasto = variante != "nuovo"
    if guasto:                      # strappo nella piega della membrana
        meno(membrana, [asta(SERVO + AVANTI * 24 + (SU * math.cos(t) + DX * math.sin(t)) * 86, SERVO + AVANTI * 24 + (SU * math.cos(t) + DX * math.sin(t)) * 116, 4.0 - abs(k) * 0.9, 16, 0) for k, t in ((k, 0.6 + 0.062 * k) for k in range(-3, 4))])
    nero = ((0.02, 0.02, 0.022), 0.2, 0.4) if not guasto else ((0.16, 0.09, 0.05), 0.2, 0.8)
    return finito(ID, [(corpo, "guscio", nero), (asta_, "asta", ACCIAIO), (puntale, "puntale", ZINCO), (membrana, "membrana", ((0.055, 0.05, 0.045), 0.0, 0.8)), (piatto, "piatto", ((0.62, 0.55, 0.30), 0.9, 0.4)),
                       (valvola, "corpo_valvola", ((0.55, 0.53, 0.47), 0.0, 0.6)), (filtro, "filtro", ((0.75, 0.72, 0.62), 0.0, 1.0)), (piattello, "piattello", GOMMA), (disco, "disco", GOMMA), (molla, "molla", ACCIAIO)])


if __name__ == "__main__":
    genera(ID, crea)
