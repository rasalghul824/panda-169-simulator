"""Piantone con servosterzo elettrico: tubo fisso, albero che gira, riduttore, motore, centralina e staffa. Nasce in sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ALLUMINIO, NERO, PLASTICA, asta, b, finito, giro, meno, piastra, somma  # noqa: E402
from comune import posa  # noqa: E402
from minuteria import FASE, ZINCO, femmina, genera, quote  # noqa: E402
from sterzo import GIUNTO_ALTO, PIANTONE, VOLANTE  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "piantone_sterzo"
CIMA = -40.0       # fine dell'albero, dal centro del volante
RIDUTTORE = 225.0  # inizio, dal giunto alto
LATO = PIANTONE.cross(Vector((-1, 0, 0))).normalized()
LATO = LATO if LATO.y > 0 else -LATO             # verso destra
SOPRA = PIANTONE.cross(LATO)
SOPRA = SOPRA if SOPRA.x < 0 else -SOPRA


def crea(variante="nuovo"):
    q, qv = quote(ID), quote("vite_volante")
    n = (VOLANTE - GIUNTO_ALTO).length
    su = lambda u, l=0.0, s=0.0: GIUNTO_ALTO + PIANTONE * u + LATO * l + SOPRA * s  # noqa: E731
    r, rt, rr, rm = (q[k] / 2 for k in ("diametro_albero", "diametro_tubo", "diametro_riduttore", "diametro_motore"))
    fine = n + CIMA
    albero = giro([(0, 24), (r - 0.8, 24), (r, 25), (r, fine - 1), (r - 0.8, fine), (0, fine)], GIUNTO_ALTO, PIANTONE)
    vite = posa(femmina(qv["diametro_filetto"] / 2 + 0.16, qv["passo_filetto"], -qv["lunghezza"] - 5, -5, -qv["lunghezza"] + FASE), b(VOLANTE + PIANTONE * (CIMA + 8.05)), b(PIANTONE).to_track_quat("Z", "Y"))
    meno(albero, [vite])
    foro = lambda a, c: giro([(0, a), (r + 0.6, a), (r + 0.6, c), (0, c)], GIUNTO_ALTO, PIANTONE)  # noqa: E731
    tubo = giro([(0, RIDUTTORE + 52.1), (rt + 6, RIDUTTORE + 52.1), (rt + 6, RIDUTTORE + 60), (rt, RIDUTTORE + 61), (rt, n - 110), (rt - 2, n - 108), (0, n - 108)], GIUNTO_ALTO, PIANTONE)
    # Riduttore: ruota e vite senza fine stanno qui dentro.
    vite_y = rr - 14
    cassa = somma([giro([(0, RIDUTTORE - 60), (18, RIDUTTORE - 60), (20, RIDUTTORE - 58), (24, RIDUTTORE), (rr - 2, RIDUTTORE), (rr, RIDUTTORE + 2), (rr, RIDUTTORE + 50), (rr - 2, RIDUTTORE + 52), (0, RIDUTTORE + 52)], GIUNTO_ALTO, PIANTONE, 64),
                   asta(su(RIDUTTORE + 26, 30, vite_y), su(RIDUTTORE + 26, -66, vite_y), 24, 48, 2)])
    motore = giro([(0, 66.1), (rm + 4, 66.1), (rm + 4, 72), (rm, 73), (rm, 64 + q["lunghezza_motore"] - 4), (rm - 5, 64 + q["lunghezza_motore"]), (0, 64 + q["lunghezza_motore"])], su(RIDUTTORE + 26, 0, vite_y), -LATO, 64)
    scatola = piastra([(-48, -58), (48, -58), (48, 58), (-48, 58)], su(RIDUTTORE + 105, 0, -rt - 42), PIANTONE, LATO, 34, 3)      # sotto: sopra passa il condotto della bocchetta sinistra
    piedi = piastra([(-34, -16), (34, -16), (34, 16), (-34, 16)], su(RIDUTTORE + 105, 0, -rt - 7.95), PIANTONE, LATO, 10.95, 0.5)
    tubo = somma([tubo, piedi])
    # Staffa: due ali con quattro fori, si appende sotto la plancia.
    ua = n - 148
    mezza = q["larghezza"] / 2 - 32
    ala = piastra([(-30, -mezza), (30, -mezza), (30, mezza), (-30, mezza)], su(ua, 0, rt - 2), PIANTONE, LATO, 5, 0.6)
    staffa = somma([ala, giro([(0, ua - 25), (rt + 4, ua - 25), (rt + 4, ua + 25), (0, ua + 25)], GIUNTO_ALTO, PIANTONE, 64)])
    meno(staffa, [giro([(0, ua - 80), (rt + 0.05, ua - 80), (rt + 0.05, ua + 80), (0, ua + 80)], GIUNTO_ALTO, PIANTONE, 64)] + [asta(su(ua + i, j, -10 + rt), su(ua + i, j, rt + 30), 4.5, 32, 0.1) for i in (-18, 18) for j in (-mezza + 14, mezza - 14)])
    meno(tubo, [foro(100, n)])
    meno(cassa, [foro(100, n)])
    guasto = variante != "nuovo"
    return finito(ID, [(tubo, "tubo", ((0.05, 0.05, 0.055), 0.3, 0.45)), (albero, "albero", ((0.45, 0.45, 0.46), 1.0, 0.35)), (cassa, "riduttore", ALLUMINIO),
                       (motore, "motore", ((0.10, 0.10, 0.11), 0.8, 0.4)), (scatola, "centralina", PLASTICA if not guasto else ((0.10, 0.05, 0.035), 0, 0.8)), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
