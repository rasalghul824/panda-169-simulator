"""Contenitore degli attrezzi dentro il cerchio del ruotino: polistirolo con le impronte, chiave dei bulloni, cacciavite, gancio di traino. Il cric e' un pezzo a parte. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import scorta as R  # noqa: E402
from auto import giro, tubo  # noqa: E402
from porte import A, M, SU, ZINCATO, asta, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "contenitore_attrezzi"


def crea(variante="completo"):
    q = quote(ID)
    r, h, f = q["diametro"] / 2, q["altezza"], R.FONDO_CA
    p, z = R.centro(f), R.ZR
    corpo = giro([(0, 0), (118.0, 0), (r - 8.0, 26.0), (r, 34.0), (r, h - 1.5), (r - 1.5, h), (0, h)], p, SU, 96)
    cima = f + h
    vuoti = [asta(R.centro(R.SOTTO_POMELLO), R.centro(cima + 5.0), 27.0, 48, 0), asta(R.centro(f - 5.0), R.centro(cima), 5.0, 32, 0)]
    vuoti += [scatola(cima - 62.0, cima + 5.0, M + 34.0, M + 90.0, z - 115.0, z + 115.0, 3.0)]        # cric
    vuoti += [scatola(cima - 24.0, cima + 5.0, M - 92.0, M - 68.0, z - 108.0, z + 108.0, 3.0), scatola(cima - 40.0, cima + 5.0, M - 98.0, M - 60.0, z + 70.0, z + 112.0, 3.0)]      # chiave
    vuoti += [scatola(cima - 21.5, cima + 5.0, M - 60.0, M - 40.0, z - 100.0, z + 100.0, 3.0)]        # cacciavite
    vuoti += [scatola(cima - 22.0, cima + 5.0, M - 126.0, M - 97.0, z - 62.0, z + 62.0, 3.0)]          # gancio
    meno(corpo, vuoti)
    su = cima - 14.0
    voci = [(corpo, "polistirolo", ((0.05, 0.05, 0.055), 0.0, 0.95))]
    ferro = tubo([A(su, M - 80.0, z - 102.0), A(su, M - 80.0, z + 91.0), A(su - 1.0, M - 80.0, z + 91.6)][:2], 7.0, 24)
    bussola = asta(A(cima - 34.0, M - 80.0, z + 91.0), A(cima - 3.0, M - 80.0, z + 91.0), 12.5, 36, 0.5)
    meno(bussola, [asta(A(cima - 40.0, M - 80.0, z + 91.0), A(cima - 16.0, M - 80.0, z + 91.0), 9.82, 6, 0)])      # esagono da 17
    fondi(ferro, bussola)
    if variante == "completo":
        voci.append((ferro, "chiave", ZINCATO))
    manico = asta(A(su + 2.0, M - 50.0, z - 96.0), A(su + 2.0, M - 50.0, z - 10.0), 8.5, 8, 1.5)
    lama = asta(A(su + 2.0, M - 50.0, z - 9.9), A(su + 2.0, M - 50.0, z + 94.0), 3.0, 20, 0.3)
    meno(lama, [scatola(su + 2.8, su + 9.0, M - 60.0, M - 40.0, z + 84.0, z + 99.0, 0), scatola(su - 9.0, su + 1.2, M - 60.0, M - 40.0, z + 84.0, z + 99.0, 0)])
    gancio = asta(A(su + 1.0, M - 111.0, z - 58.0), A(su + 1.0, M - 111.0, z + 32.0), 8.0, 32, 0.8)
    occhio = asta(A(su - 6.0, M - 111.0, z + 44.0), A(su + 8.0, M - 111.0, z + 44.0), 14.0, 40, 2.0)
    meno(occhio, [asta(A(su - 9.0, M - 111.0, z + 44.0), A(su + 11.0, M - 111.0, z + 44.0), 7.0, 32, 0)])
    meno(gancio, [asta(A(su - 9.0, M - 111.0, z + 44.0), A(su + 11.0, M - 111.0, z + 44.0), 12.0, 32, 0)])
    fondi(gancio, occhio)
    return finito(ID, voci + [(manico, "manico", ((0.02, 0.03, 0.10), 0.0, 0.5)), (lama, "lama", ZINCATO), (gancio, "gancio", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
