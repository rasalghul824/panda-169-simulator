"""Staffa del tubo freno: una lama avvitata davanti al montante, che finisce nella bocca del gommino. Sistema del disco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
import staffe as ST  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, vesti  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402

ID = "staffa_tubo_ant"


def crea(variante="nuova"):
    q = M.quote(ID)
    s, w = q["spessore"], q["larghezza"] / 2
    lungo, fuori, y = SO.POSTI["attacco_staffa"]
    piatto, verso = ST.bocca(*ST.gommino(), 30)
    c = Vector(ST.gommino()[0]) - verso * 24  # meta' della coda: li' la lama si piega e va in avanti
    a = SO.punto(lungo, fuori)
    lama = LineString([(a[0], a[2]), (c.x, c.z)]).buffer(w * 0.85, 24).union(Point(a[0], a[2]).buffer(w + 1, 32))
    corpo = M.fascia(lama, "y", y + 0.05, y + s, 0.3)
    fondi(corpo, posa(estruso("piega", rettangolo(-5.5, 5.5, -w * 0.8, w * 0.8), y + 0.4, c.y + 2, 0.4), (c.x, 0, c.z), Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_quaternion()))
    fondi(corpo, piatto)
    vite = cilindro((a[0], y + s - 0.6, a[2]), (a[0], y + s + 1.4, a[2]), 9.5, 48, 0.4)
    e = M.esagono(13, 0, 7)
    e.data.transform(Matrix.Translation((a[0] * 0.001, (y + s + 0.8) * 0.001, a[2] * 0.001)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
    fondi(vite, e)
    fondi(vite, cilindro((a[0], y - 12, a[2]), (a[0], y + s, a[2]), 3.9, 32, 0.4))
    fondi(corpo, vite)
    vesti(corpo, materiale("zinco", *(M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))))
    chiudi(corpo)
    corpo.name = ID
    rifinisci(corpo, 35)
    return corpo


if __name__ == "__main__":
    M.genera(ID, crea)
