"""Fili della porta davanti destra: dall'innesto D31 al motorino dell'alzacristallo e alla serratura. In sede; a sinistra l'innesto e' D30."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from fili_porta import A, AV, PASSACAVO, RAGGIO, fascio, fondi, pezzo, scatola, spina  # noqa: E402
from alzacristallo_ant import SPINA as MOTORINO  # noqa: E402
from serratura_porta import SPINA as SERRATURA  # noqa: E402
from altoparlante import SPINA as ALTOPARLANTE  # noqa: E402
from elettrico import presa  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "cablaggio_porta_ant"


def crea(variante="buono"):
    innesto = scatola(62.0, 88.0, 9.5, 19.9, 356.0, 394.0, 0.8)
    fondi(innesto, presa("D31", 8.1))
    p = PASSACAVO["ant"][1]
    strada = [p + (-AV) * 0.2, A(300.0, 72.0, 460.0), A(385.0, 82.0, 560.0), A(405.0, 84.0, 640.0), A(405.0, 84.0, 1080.0), A(360.0, 84.0, 1130.0), SERRATURA + AV * 18.4]
    ramo = [A(395.0, 83.0, 600.0), A(440.0, 82.0, 598.0), MOTORINO + AV * 26.0, MOTORINO + AV * 12.4]
    suono = [A(342.5, 77.0, 510.0), A(300.0, 74.0, 530.0), ALTOPARLANTE + AV * 26.0, ALTOPARLANTE + AV * 12.4]
    return pezzo(ID, innesto, fascio(strada, [ramo, suono]), [("spina_altoparlante", spina(ALTOPARLANTE, 2)), ("spina_motorino", spina(MOTORINO, 2)), ("spina_serratura", spina(SERRATURA, 4))], variante != "buono")


if __name__ == "__main__":
    genera(ID, crea)
