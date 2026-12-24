"""Basamento in ghisa: canne ricavate nel getto, cinque supporti di banco, camicia d'acqua, sede della pompa acqua. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import AV, CANALE, CILINDRI, DX, FACCIA_STAFFA, FILTRO, FILTRO_VERSO, FONDO, GHISA, GIU, IND, INGRESSO_POMPA, K30, K50, LAVORATO, MEZZO_BLOCCO, P, PASSO_CIL, PIANO, Point, Polygon, SEDE_VITE_BANCO, SEDE_VITE_TESTA, SU, SX, TENDITORE, VITI_BANCO, VITI_CAMPANA, VITI_CARTER, VITI_COPPA, VITI_POMPA_ACQUA, VITI_POMPA_OLIO, VITI_STAFFA_BLOCCO, VITI_SUPPORTO, VITI_TESTA, VITE_TUBO_ACQUA, box, cil, corona_olio, dipingi, fetta, filettato, fondi, fora_olio, foro, giro, meno, parete, passante, pezzo, piano, scatola, sottrai, unary_union, unisci  # noqa: E402
from minuteria import FASE, filetto, genera, quote  # noqa: E402

ID = "blocco_motore"


MURO = 11.0   # mezzo spessore dei supporti di banco


def _canne(r):
    return unary_union([Point(0, y).buffer(r, 48) for y in CILINDRI])


def crea(variante="nuovo"):
    q = quote(ID)
    r, rb, m = q["alesaggio"] / 2, q["diametro_sede_banco"] / 2, q["larghezza"] / 2
    fianco = [(PIANO, m), (100, m), (60, 90), (-42, 91), (-42, 95), (FONDO, 95)]
    corpo = fetta(Polygon(fianco + [(u, -z) for u, z in reversed(fianco)]), -MEZZO_BLOCCO, MEZZO_BLOCCO, 1.0)
    # Nervature sui supporti, sedi di pompa acqua, filtro e alternatore.
    costola = [(178, 60), (174, 67), (72, 94), (-41, 94.6)]
    for y in (-78.0, 0.0, 78.0):
        # Davanti si ferma piu' in basso: sopra passa il tubo di ferro dell'acqua.
        fondi(corpo, fetta(Polygon(costola + [(-41, -94.6), (72, -94), (90, -89), (96, -60)]), y - 5, y + 5, 1.5))
    fondi(corpo, fetta(Point(95, -72).buffer(45, 48).union(box(60, -72, 140, -20)).convex_hull, 140.3, MEZZO_BLOCCO, 1.0))
    fondi(corpo, cil(FILTRO, FILTRO_VERSO, -62, 0, 34, 64, 1.0))
    fondi(corpo, fetta(Polygon([(56, -108), (44, -120), (32, -108), (28, -80), (66, -72)]).buffer(1), 128.2, 149.95, 1.0))
    # Ingresso dell'acqua: borchia rivolta verso il cambio, col foro del tubo rigido. In fondo al basamento la borchia della sua vite.
    I, V = INGRESSO_POMPA, VITE_TUBO_ACQUA
    fondi(corpo, fetta(unary_union([Point(-I.x, I.z).buffer(18, 48), box(-I.x - 18, -60, -I.x + 18, -50)]).convex_hull, I.y, 146, 0.8))
    fondi(corpo, cil(V, IND, 0, 45, 9, 48, 0.6))
    # Orecchie dove si avvita il cambio.
    for (u, z), spalla in zip(VITI_CAMPANA, (box(88, 50, 138, 60), box(110, -58, 165, -48), box(-46, -90, -20, -80))):
        fondi(corpo, fetta(Point(u, z).buffer(13, 32).union(spalla).convex_hull, -MEZZO_BLOCCO + 0.05, -136, 0.8))
    # Borchie dei sensori di pressione olio e detonazione: il muro da solo e' 11 mm, poi c'e' l'acqua.
    for p in (K30, K50):
        fondi(corpo, cil(p, IND, -12, 0, 14.5, 48, 0.6))
    # Due borchie per la staffa del catalizzatore.
    for p in VITI_STAFFA_BLOCCO:
        fondi(corpo, cil(P(-p.x, p.y, FACCIA_STAFFA), IND, 0, 14, 10.5, 32, 0.6))
    # Condotto dell'olio dalla pompa al filtro: corre in una costola sul davanti.
    fondi(corpo, fetta(Point(20, -92).buffer(8.5, 24).union(box(11.5, -92, 28.5, -80)), 74, 163, 1.0))
    # Attacco filettato del filtro.
    f = quote("filtro_olio")
    rf, pf = f["diametro_filetto"] / 2, f["passo_filetto"]
    creste = filetto(rf, pf, 2, 15, FASE + 2)
    fondi(corpo, giro([(0, -6), (rf - 1.2, -6), (rf - 1.2, creste[0][1] - 0.4), *creste, (rf - 1.6, 16), (0, 16)], FILTRO, FILTRO_VERSO))
    # Vani: cinque pareti restano tra una manovella e l'altra. Il canale centrale riceve i cappelli.
    vano = Point(0, 0).buffer(84.5, 64).intersection(box(-30, -90, 90, 90)).union(box(-70, -78, 0, 78))
    vuoti = [fetta(vano, y - PASSO_CIL / 2 + MURO, y + PASSO_CIL / 2 - MURO, 0) for y in CILINDRI]
    vuoti += [cil(P(0, 0, 0), DX, -200, 200, rb, 96, 0.1), scatola(-70, 0, -200, 200, -42.05, 42.05, 0)]
    vuoti += [cil(P(50, y, 0), SU, 0, 170, r, 96, 0.1) for y in CILINDRI]
    # Camicia d'acqua attorno alle canne, aperta verso la testata da otto fori e verso la pompa.
    viti = unary_union([Point(z, y).buffer(9.5, 16) for y, z in VITI_TESTA])
    giu = _canne(52).intersection(box(-60, -154, 60, 154)).difference(_canne(41.5)).difference(viti)
    vuoti += [piano(g, 86, 186, 0) for g in (giu.geoms if hasattr(giu, "geoms") else [giu]) if g.area > 50]
    vuoti += [cil(P(180, y, z), SU, 0, 30, 3.5, 24, 0.1) for y in CILINDRI for z in (-46.0, 46.0)]
    vuoti += [cil(P(95, 0, -72), DX, 148, 180, 32.5, 64, 0.1)]
    vuoti.append(cil(I, DX, -5, 30, quote("tubo_acqua")["diametro_innesto"] / 2 + 0.3, 48, 0.1))
    meno(corpo, vuoti)
    # Filetti.
    fori = [filettato("vite_testata", P(SEDE_VITE_TESTA, y, z), SU, 54, 97, 3) for y, z in VITI_TESTA]
    fori += [filettato("vite_banco", P(SEDE_VITE_BANCO, y, z), GIU, 36, 69, 3) for y, z in VITI_BANCO]
    fori += [passante(P(FONDO - 6.5, y, z), GIU, 3.05, 2, 24) for z, y in VITI_COPPA if abs(z) > 50]
    fori += [passante(P(u, 180, z), DX, 3.05, 5, 31) for u, z in VITI_POMPA_OLIO] + [passante(P(u, -176, z), SX, 3.05, 5, 31) for u, z in VITI_POMPA_OLIO]
    fori += [passante(P(u, 177, z), DX, 3.05, 5, 25) for u, z in VITI_POMPA_ACQUA]
    fori += [passante(P(u, y, z), DX, 3.05, 5, 23) for u, z, y in VITI_CARTER[1:]]
    fori += [passante(P(u, y, 75), IND, 4.05, 5, 24) for u, y in VITI_SUPPORTO] + [passante(P(44, 162, -108), DX, 4.05, 5, 25)]
    fori += [cil(P(TENDITORE.x * -1, 0, TENDITORE.z), DX, 157, 180, 4.05, 32, 0.1), cil(P(10, -160, -120), IND, 0, 50, 4.6, 24, 0.1)]
    fori += [filettato("vite_campana", P(u, -186, z), SX, 17, 46, 2) for u, z in VITI_CAMPANA]
    fori.append(filettato("vite_tubo_acqua", V + AV * 2.05, AV, 1, 19, 2))
    fori += [filettato("vite_staffa_scarico", p, AV, 1, 16.5, 2) for p in VITI_STAFFA_BLOCCO]
    fori += [foro(quote("pressostato_olio"), K30, IND, 11.5, 0), foro(quote("sensore_detonazione"), K50, IND, 14.5, 0)]
    meno(corpo, fori)
    # Passaggi dell'olio: forati per ultimi, cosi' attraversano tutto il getto.
    fora_olio(corpo, ID, corona_olio(PIANO - 14, PIANO + 4))
    # Tappi della camicia, dietro.
    tappi = []
    for k, y in enumerate((-78.0, 0.0, 78.0)):
        sottrai(corpo, cil(P(145, y, m - 2), IND, 0, 10, 15.05, 48, 0.1))
        tappi.append(giro([(0, 0.05), (15, 0.05), (15, 3), (13, 3), (12, 1.5), (0, 1.5)], P(145, y, m - 2), IND, 48))
    tappi.append(cil(P(-CANALE.x, 0, CANALE.z), SX, MEZZO_BLOCCO - 6, MEZZO_BLOCCO - 0.5, 4.45, 24, 0.3))      # chiude il canale dell'olio dietro
    canna = lambda c, n: 55 < c[0] < PIANO - 0.01 and abs(n[0]) < 0.3 and min(math.hypot(c[1] - y, c[2]) for y in CILINDRI) < r + 0.05  # noqa: E731
    piani = lambda c, n: c[0] > PIANO - 0.05 or c[0] < FONDO + 0.05 or abs(math.hypot(c[0], c[2]) - rb) < 0.1 or abs(c[1]) > MEZZO_BLOCCO - 0.05  # noqa: E731
    vecchio = variante != "nuovo"
    lucido = ((0.33, 0.33, 0.34), 1.0, 0.35) if not vecchio else ((0.40, 0.33, 0.24), 1.0, 0.18)
    dipingi(corpo, "ghisa", GHISA, ("canne", lucido, canna), ("piani", LAVORATO, piani))
    return pezzo(ID, [(corpo,), (somma_libera(tappi), "tappi", ((0.55, 0.5, 0.35), 1.0, 0.4))])


def somma_libera(oggetti):
    return unisci(oggetti, "gruppo")


if __name__ == "__main__":
    genera(ID, crea)
