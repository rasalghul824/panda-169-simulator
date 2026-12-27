"""Cavalletto da officina: regge il montante e la pinza appesa. Non e' un pezzo dell'auto. Sistema del disco: -X = alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
import montante_ant as MO  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rettangolo, rifinisci, unisci, vesti  # noqa: E402

ID = "cavalletto_freno"


def scatola(x0, x1, y0, y1, z0, z1, smusso=2.0):
    return estruso("scatola", rettangolo(x0, x1, y0, y1), z0, z1, smusso)


def crea(variante="nuova"):
    q = M.quote(ID)
    terra, zm, dietro = q["altezza_asse"], MO.MORSETTO[0], -175.0
    alto = -262.0
    corpo = scatola(alto, terra - 8, -28, 28, dietro - 28, dietro + 28)
    for y in (-1, 1):
        fondi(corpo, scatola(terra - 42, terra, *sorted((y * 20, y * 230)), dietro - 26, dietro + 26))
    fondi(corpo, scatola(terra - 42, terra, -26, 26, dietro - 210, 60))
    fondi(corpo, scatola(alto, alto + 44, -22, 22, dietro, zm + 24))
    fondi(corpo, cilindro((alto + 20, 0, zm), (MO.MORSETTO[2] - 6, 0, zm), q["diametro_canna"] / 2, 64, 1))
    xs, zs = MO.SFERA  # spina sotto la sfera
    fondi(corpo, scatola(xs + 26, xs + 60, -18, 18, dietro, zs + 18))
    fondi(corpo, cilindro((xs - 12, 0, zs), (xs + 34, 0, zs), 9.9, 40, 1))
    vesti(corpo, materiale("vernice", (0.03, 0.16, 0.42), 0.0, 0.4))
    # tondino col gancio per la pinza
    gx, gy, gz = F.POSTI["gancio"]
    punti = [(alto + 18, 15, gz), (alto + 18, gy - 40, gz), (alto + 20, gy - 18, gz), (alto + 26, gy - 6, gz), (alto + 36, gy, gz), (gx - 14, gy, gz), (gx + 2, gy, gz)]
    gancio = M.tubo3d("gancio", punti + curva_gancio(gx, gy, gz), 2.6, 16)
    vesti(gancio, materiale("acciaio", (0.6, 0.6, 0.6), 1.0, 0.35))
    for o in (corpo, gancio):
        chiudi(o)
    ogg = unisci([corpo, gancio], ID)
    rifinisci(ogg, 35)
    return ogg


def curva_gancio(x, y, z):
    """Uncino: gira verso l'interno dell'auto e risale."""
    return [(x + 7, y, z + 1), (x + 9.5, y, z + 4), (x + 10, y, z + 8), (x + 10, y, z + 16), (x + 10, y, z + 26)]


if __name__ == "__main__":
    M.genera(ID, crea)
