"""Parafango anteriore destro: pelle, canale sotto il cofano, orlo dell'arco, orlo della porta. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ARCO_R, ARCO_SU, DX, F_Z1, GIU, IND, MONTANTE_Z, QF, SOTTO, SPESSO, SU, TAGLIO, TINTA, VITI_P, Y_CANALE, Z_UNIONE, alto_paraurti, asta, bordo, fianco, finito, fondi, foro, genera, guscio, lastra, lin, meno, pelle_parafango, piastra, quote, rett, scatola  # noqa: E402

ID = "parafango_ant"


def crea(variante="nuovo"):
    corpo = pelle_parafango((230.0, 420.0, 16.0, 55.0) if variante != "nuovo" else None)
    # Arco della ruota e parte che spetta al paraurti.
    meno(corpo, [asta(A(ARCO_SU, 30, 0), A(ARCO_SU, 200, 0), ARCO_R, 160, 0.1), scatola(-200, TAGLIO, 30, 200, -700, 0, 0)])
    # Davanti il taglio sale: li' il bordo del paraurti arriva sotto il faro.
    salita = [(alto_paraurti(None, z) + 1.5, z) for z in lin(-520.0, -400.0, 25)]
    meno(corpo, [piastra([(300.0, -520.0), *salita, (300.0, -400.0)], (0, 30, 0), SU, IND, 170, 0)])
    meno(corpo, [lastra(rett(47.0, 600.0, -120.0, Y_CANALE - 1.4), -30, 40)])       # via il canale dove lavora la cerniera
    import math
    a0, a1 = math.asin((TAGLIO + 0.3 - ARCO_SU) / ARCO_R), math.pi - math.asin((SOTTO - ARCO_SU) / ARCO_R)
    arco = []
    for t in lin(a0, a1, 70):
        su, z = ARCO_SU + ARCO_R * math.sin(t), -ARCO_R * math.cos(t)
        arco.append([A(su, fianco(z, su) - s, z) for s in lin(0.35, 13.0, 5)])
    fondi(corpo, guscio(arco, -SPESSO, (0, 2, IND)))
    # Orlo verso la porta, orlo sotto, linguetta del paraurti.
    fondi(corpo, guscio([[A(su, fianco(F_Z1, su) - s, F_Z1) for s in lin(0.35, 36.0, 5)] for su in lin(SOTTO - 0.3, bordo(F_Z1) - 62.0, 24)], SPESSO, (3, 2, IND)))
    fondi(corpo, guscio([[A(SOTTO - SPESSO, fianco(z, SOTTO) - s, z) for s in lin(0.35, 36.0, 5)] for z in lin(334.0, F_Z1 - 0.3, 8)], SPESSO, (3, 2, GIU)))
    fondi(corpo, scatola(TAGLIO + 0.4, 346, 56, fianco(Z_UNIONE, 330) - 0.3, Z_UNIONE, Z_UNIONE + SPESSO, 0))
    r = quote("vite_carrozzeria_m6")["diametro_filetto"] / 2 + 0.6
    meno(corpo, [foro(p, v, r, 6) for p, v in VITI_P])
    from elettrico import F21, tondo                # finestra della freccia laterale
    meno(corpo, [F21.lastra(tondo(27.5, 11.5, 8), -8, 8, 0)])
    return finito(ID, [(corpo, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
