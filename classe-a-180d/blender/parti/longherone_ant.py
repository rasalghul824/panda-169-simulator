"""Tratto di longherone INVENTATO, a ruota sollevata: regge il telaietto e sale verso il duomo. Assi del disco. Si rifa' al passo 15."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rettangolo, rifinisci, sottrai, vesti  # noqa: E402

ID = "longherone_ant"
Z0 = -358.0   # faccia verso la ruota


def crea(variante="nuovo"):
    q = M.quote(ID)
    xc, yc, zc = SO.POSTI["corno_telaietto"]
    s, b, h = q["spessore"], q["larghezza"], q["altezza"]
    z1, basso = Z0 - b, xc - 0.02
    ogg = estruso("scatola", rettangolo(basso - h, basso, -250, 200), z1, Z0, 5)
    sottrai(ogg, estruso("vuoto", rettangolo(basso - h + s, basso - s, -300, 250), z1 + s, Z0 - s, 3))
    for y0, y1, d in ((-140, -60, 2.0), (60, 130, 2.0)):  # rinforzi
        fondi(ogg, estruso("rinforzo", rettangolo(basso - h + 12, basso - 12, y0, y1), Z0 - 1, Z0 + d, 1.5))
    # parete che sale fin sotto il duomo: resta staccata di qualche millimetro, perche' il telaietto si inclina appena e il duomo no
    fondi(ogg, estruso("parete", [(basso - h + 20, -95), (basso - h + 20, 95), (-420, 62), (-575, 46), (-575, -34), (-420, -52)], Z0 - s - 0.6, Z0 - 0.6, 0.6))
    fondi(ogg, estruso("nervatura", [(basso - h + 14, 2), (basso - h + 14, 18), (-555, 14), (-555, 6)], Z0 - 14, Z0 - 1.5, 2))
    for x in (-300, -390, -480):
        sottrai(ogg, cilindro((x, -22, Z0 - 30), (x, -22, Z0 + 10), 11, 40, 0.1))
    sottrai(ogg, cilindro((basso - 9, yc, zc), (basso + 9, yc, zc), 8.0, 40, 0.1))
    vesti(ogg, materiale("vernice_scocca", (0.35, 0.36, 0.37), 0.0, 0.4))
    chiudi(ogg)
    ogg.name = ID
    rifinisci(ogg, 30)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
