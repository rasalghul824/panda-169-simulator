"""Cofano: pelle, ossatura con tre finestre, attacchi delle cerniere, scontrino. In sede, chiuso."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ASOLA, AV, BARRA_SU, DX, FINE_COFANO, GIOCO, H_PERNO, IND, M, MUSO_COFANO, QH, QT_, RUGGINE, SU, TAMPONI, TINTA, VITI_D, Vector, Y_BRACCIO, ZINCATO, Z_TAMPONI, altro_lato, asta, bordo, cofano, dado_saldato, filettato, finito, fondi, foro, genera, lastra, linea, meno, morbida, pannello, rett, scatola, tubo  # noqa: E402

ID = "cofano_ant"


def crea(variante="nuovo"):
    colpo = (-560.0, 250.0, 9.0, 60.0) if variante != "nuovo" else None
    s, o = QH["spessore"], QH["spessore_ossatura"]
    pelle = pannello(0.0, 0.0, 12.0, colpo)
    meno(pelle, [pannello(s, s, 16.0, colpo)])
    dentro = pannello(20.0, s * 0.5, 20.0, colpo)
    meno(dentro, [pannello(20.0 + o, -2.0, 20.0 - o, colpo)])
    # Finestre come nel disegno Fiat: un trapezio grande e due triangoli ai lati.
    finestre = [[(-470, M - 200), (-30, M - 330), (-30, M + 330), (-470, M + 200)]] + [[(-500, M + k * 290), (-90, M + k * 420), (60, M + k * 520), (-90, M + k * 520), (-500, M + k * 520)] for k in (-1, 1)]
    meno(dentro, [lastra(f if k != 1 else f[::-1], 38.0, 66.8) for k, f in enumerate(finestre)])
    fondi(pelle, dentro)
    # Piastre per le cerniere, coi dadi.
    su0 = bordo(75.0) - 70.0 + 24.0
    lati = []
    for p, v in VITI_D:
        lati += [(p, v), (Vector((p.x, altro_lato(p.y), p.z)), -v)]
    a, c = Y_BRACCIO[0] - 2.0 - GIOCO, Y_BRACCIO[0] - GIOCO
    for y0, y1 in ((a, c), (altro_lato(c), altro_lato(a))):
        fondi(pelle, _piastra(y0, y1))
    for p, v in lati:
        fondi(pelle, dado_saldato(p, v, "vite_cerniera_m8", 3.0 + 2.0 + 2 * GIOCO))
    vuoti = [filettato(p, v, "vite_cerniera_m8") for p, v in lati]
    vuoti += [lastra(rett(ASOLA.z - 17, ASOLA.z + 17, ASOLA.y - 7, ASOLA.y + 7), 42.0, 60.0)]
    vuoti += [asta(A(linea(Z_TAMPONI) - 50, y, Z_TAMPONI), A(linea(Z_TAMPONI) - BOMBATURA_T - 10, y, Z_TAMPONI), 3.1, 24, 0.1) for y in TAMPONI]
    from tergi import UGELLI, sotto_cofano          # fori degli ugelli del lavacristallo
    for d in UGELLI[:1] + (-UGELLI[0],):
        p, v = sotto_cofano(UGELLI[1], d)
        vuoti.append(asta(p - v * 40.0, p + v * 9.0, 4.8, 32, 0))
    meno(pelle, vuoti)
    # Scontrino: un ponte di tondino.
    r, cima = QH["diametro_scontrino"] / 2, linea(-612.0) - 14.0
    u = tubo(morbida([A(cima, M, -628.0), A(BARRA_SU, M, -628.0), A(BARRA_SU, M, -597.0), A(cima + 3, M, -597.0)], 6.0, 1.5), r, 16)
    fondi(pelle, u)
    return finito(ID, [(pelle, "carrozzeria", TINTA)], 40)


BOMBATURA_T = 7.0


def _piastra(y0, y1):
    from carrozzeria import piano, piastra
    z0, z1 = 58.0, 134.0
    return piastra([(piano(z, 0, h).z, piano(z, 0, h).x) for z, h in ((z0, 26.0), (z1, 26.0), (z1, 51.5), (z0, 51.5))], (0, y0, 0), (0, 0, 1), (1, 0, 0), y1 - y0, 0.2)


if __name__ == "__main__":
    genera(ID, crea)
