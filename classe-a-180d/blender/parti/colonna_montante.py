"""Colonnina da officina sotto il montante: tiene il posto del braccio fino al passo 2b. Non e' un pezzo dell'auto. Sistema del disco: -X = alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import montante_ant as MO  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rettangolo, rifinisci, sottrai, unisci, vesti  # noqa: E402

ID = "colonna_montante"


def scatola(x0, x1, y0, y1, z0, z1, smusso=2.0):
    return estruso("scatola", rettangolo(x0, x1, y0, y1), z0, z1, smusso)


def crea(variante="nuova"):
    terra, dietro = M.quote(ID)["altezza_asse"], -175.0
    xs, zs = MO.SFERA
    # Il basamento resta a terra, la colonna scorre nel suo manicotto: cosi' la ruota si alza e si abbassa. Libero sotto la gomma.
    base = scatola(terra - 42, terra, -256, 256, dietro - 26, dietro + 26)
    for y in (-1, 1):
        fondi(base, scatola(terra - 42.5, terra - 0.5, *sorted((y * 206, y * 255)), dietro - 200, 60))
    fondi(base, scatola(terra - 150, terra - 10, -36, 36, dietro - 36, dietro + 36))
    sottrai(base, scatola(terra - 170, terra - 6, -28.5, 28.5, dietro - 28.5, dietro + 28.5, 0.5))
    vesti(base, materiale("base", (0.03, 0.16, 0.42), 0.0, 0.4))
    # Il braccio entra nel cerchio da dietro: niente passa dove gira la gomma.
    corpo = scatola(xs + 26, terra - 10, -28, 28, dietro - 28, dietro + 28)
    fondi(corpo, scatola(xs + 26.3, xs + 60, -18, 18, dietro, zs + 18))
    fondi(corpo, cilindro((xs - 12, 0, zs), (xs + 34, 0, zs), 9.9, 40, 1))
    vesti(corpo, materiale("vernice", (0.03, 0.16, 0.42), 0.0, 0.4))
    for o in (corpo, base):
        chiudi(o)
    ogg = unisci([corpo, base], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
