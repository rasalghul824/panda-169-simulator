"""Leva del cambio col suo telaio: snodo a sfera, braccio laterale e squadretta per la selezione. In sede, in folle."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comandi import ACCIAIO, AVANTI, DIETRO, DX, ENTRATA, GIU, PERNO_LEVA, PERNO_SQUADRETTA, PLASTICA, SFERA_ALTA, SFERA_BASSA, SFERA_LATO, SPESSORE_STAFFA, COLLO_CAPO, SU, SX, ZINCO, asta, blocco, finito, genera, giro, meno, palla, piastra, quote, sfera_con_gambo, somma  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402

ID = "leva_cambio"


def crea(variante="nuova"):
    q, p = quote(ID), PERNO_LEVA
    rs, h = q["diametro_sfera"] / 2, q["altezza_pomello"]
    leva = somma([palla(p, rs, 64), asta(p, p + SU * (h - 4), 5, 32, 0.6), asta(p, SFERA_BASSA + SU * 14, 5, 32, 0.6), sfera_con_gambo(SFERA_BASSA, GIU, q["diametro_sfera_innesto"] / 2, 16),
                  asta(p, SFERA_LATO + DX * 3, 3.4, 32, 0.3), palla(SFERA_LATO, q["diametro_sfera_selezione"] / 2)])
    pomello = giro([(5.05, 0), (9, 0), (12, 4), (17, 18), (21, 32), (21, 40), (17, 47), (9, 50), (0, 50), (0, 25.5), (5.05, 25.5)], p + SU * (h - 29.4), SU, 48)
    # Squadretta: forcella che abbraccia la sfera di lato, braccio in alto per il cavo. x = basso, z = indietro.
    c, r2 = PERNO_SQUADRETTA, q["diametro_sfera_selezione"] / 2
    d = -q["braccio_rinvio"]
    sagoma = Point(0, 0).buffer(9, 24).union(box(-9, d - 8, 9, 0)).union(box(-q["braccio_cavo"] + 9, -4.5, 0, 4.5))
    sagoma = sagoma.difference(box(-r2 - 0.08, d - 20, r2 + 0.08, d + 7).union(Point(0, d + 7).buffer(r2 + 0.08, 16))).buffer(-0.4).buffer(0.4)
    squadretta = somma([piastra(list(sagoma.simplify(0.02).exterior.coords)[:-1], c + DX * 4, (1, 0, 0), (0, 0, 1), 8, 0.4), asta(c - DX * 9, c + DX * 9, 9, 40, 0.5), sfera_con_gambo(SFERA_ALTA, SU, r2, 12)])
    meno(squadretta, [asta(c - DX * 30, c + DX * 30, 4.08, 32, 0.1)])
    perno = asta(c - DX * 19, c + DX * 20, 4, 32, 0.5)
    # Telaio di plastica: fondo, anello dello snodo, orecchie della squadretta, due appoggi per le guaine.
    fondo = p.x + 76
    zi, zs = ENTRATA["innesto"].z, ENTRATA["selezione"].z
    base = blocco((fondo + 2, -692, p.z - 66), (2, 64, 134), 0.5)
    giu = c.x - fondo
    orecchie = [piastra([(-9, -9), (-9, 9), (-giu + 1, 16), (-giu + 1, -16)], c + DX * v, (1, 0, 0), (0, 0, 1), 5, 0.4) for v in (-11, 16.5)]
    anello = asta(p + GIU * 9, p + SU * 9, rs + 6, 48, 0.6)
    gamba = piastra([(-7, -14), (-7, 14), (-(p.x - fondo) + 1, 20), (-(p.x - fondo) + 1, -20)], p + DX * (rs + 25), (1, 0, 0), (0, 0, 1), 8, 0.6)
    collo = blocco(p + DX * (rs + 11), (6.5, 7, 12), 0.6)
    appoggi = []
    for e in (ENTRATA["innesto"], ENTRATA["selezione"]):
        s = box(-7, -13, fondo + 1 - e.x, 13).difference(box(-40, -5.6, 0, 5.6).union(Point(0, 0).buffer(5.6, 24)))
        z = e.z - COLLO_CAPO[0] - 0.1 - SPESSORE_STAFFA
        appoggi.append(piastra(list(s.exterior.coords)[:-1], (e.x, e.y, z), (1, 0, 0), (0, 1, 0), SPESSORE_STAFFA, 0.3))
    telaio = somma([base, anello, collo, gamba] + orecchie + appoggi)
    larga = 0.12 if variante == "nuova" else 0.9
    meno(telaio, [palla(p, rs + larga, 64), asta(p + GIU * 20, p + SU * 20, rs - 2.0, 48, 0.1), blocco(p + SX * 14, (12, 14, 4.2), 0), asta(c - DX * 30, c + DX * 30, 4.06, 32, 0.1)])
    # Svasi per l'inclinazione della leva, e quattro fori per fissarlo.
    meno(telaio, [giro([(0, 6.2), (rs - 2.1, 6.2), (rs + 2.0, 12), (0, 12)], p, v, 48) for v in (SU, GIU)])
    meno(telaio, [asta((fondo - 10, y, z), (fondo + 15, y, z), 4.5, 32, 0.1) for y in (-748, -636) for z in (zi + 6, p.z + 56)])
    return finito(ID, [(leva, "leva", ACCIAIO), (pomello, "pomello", ((0.03, 0.03, 0.033), 0.0, 0.35)), (squadretta, "squadretta", ZINCO), (perno, "perno", ACCIAIO), (telaio, "telaio", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
