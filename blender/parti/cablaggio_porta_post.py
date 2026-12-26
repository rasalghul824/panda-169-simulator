"""Fili della porta dietro destra: dall'innesto D36 alla serratura. In sede; a sinistra l'innesto e' D35."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from fili_porta import A, AV, PASSACAVO, fascio, fondi, pezzo, scatola, spina  # noqa: E402
from altoparlante import SPINA as ALT  # noqa: E402
from porte import DZ, DZ_SERRATURA  # noqa: E402
from serratura_porta import SPINA  # noqa: E402
from elettrico import presa  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "cablaggio_porta_post"
SERRATURA = SPINA - AV * DZ_SERRATURA

ALTOPARLANTE = ALT - AV * DZ


def crea(variante="buono"):
    innesto = scatola(214.0, 246.0, 37.0, 53.0, 1366.1, 1371.0, 0.5)
    fondi(innesto, presa("D36", 7.0))
    p = PASSACAVO["post"][1]
    strada = [p - AV * 0.2, A(265.0, 74.0, 1395.0), A(400.0, 84.0, 1470.0), A(405.0, 84.0, 1820.0), A(360.0, 84.0, 1870.0), SERRATURA + AV * 18.4]
    suono = [A(332.5, 79.0, 1432.5), A(290.0, 76.0, 1455.0), ALTOPARLANTE + AV * 26.0, ALTOPARLANTE + AV * 12.4]
    return pezzo(ID, innesto, fascio(strada, [suono]), [("spina_altoparlante", spina(ALTOPARLANTE, 2)), ("spina_serratura", spina(SERRATURA, 4))], variante != "buono")


if __name__ == "__main__":
    genera(ID, crea)
