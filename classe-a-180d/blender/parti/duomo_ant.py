"""Tratto di scocca attorno agli attacchi della gamba, con la lama che porta il capo del tubo freno. Nel sistema del disco, a ruota sollevata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
import staffe as ST  # noqa: E402
import supporto_ammortizzatore_ant as SU  # noqa: E402
from comune import chiudi, cilindro, fondi, lamiera, materiale, rifinisci, rettangolo, estruso, sottrai, tornito, vesti  # noqa: E402

ID = "duomo_ant"


def spallamento():
    a = M.quote("ammortizzatore_ant")
    return a["lunghezza_estesa"] - a["lunghezza_filetto"]


def crea(variante="nuovo"):
    q = M.quote(ID)
    s, rf, rt = q["spessore"], q["diametro_foro"] / 2, q["diametro_tratto"] / 2
    # linea di sotto, dal foro al bordo: la grossezza va verso l'alto
    linea = [(rt + 8, -10), (rt + 5.5, -6), (rt, -2), (rt - 5, -0.3), (rt - 9, 0), (rf, 0)]
    ogg = tornito(ID, lamiera(linea[::-1], s), 160)
    for x, y in SU.fori(M.quote("supporto_ammortizzatore_ant")):
        sottrai(ogg, cilindro((x, y, -10), (x, y, 20), 5.6, 40, 0.1))
    SO.in_sede(ogg, spallamento())
    # lama della parete del passaruota: scende dalla parte dell'auto fino al capo del tubo
    centro, verso, raggio, mezza = ST.capo()
    piatto, fuori = ST.bocca(centro, verso, raggio, mezza, 44)
    cima, _, bordo = SO.punto(spallamento() - 9, -rt - 7)  # il bordo basso del duomo
    zp = bordo - 11
    a = centro - fuori * 34
    fondi(ogg, estruso("parete", [(cima - 6, -34), (cima - 6, 50), (a.x - 110, a.y + 22), (a.x + 22, a.y + 22), (a.x + 22, a.y - 22), (a.x - 90, a.y - 44)], zp - 1.8, zp + 1.8, 0.4))
    fondi(ogg, estruso("mensola", rettangolo(cima - 6, cima + 7, -32, 32), zp - 0.8, bordo + 5, 0.4))
    fondi(piatto, cilindro(a, (a.x, a.y, zp), 7.0, 32, 0.5))
    fondi(ogg, piatto)
    vesti(ogg, materiale("vernice_scocca", (0.35, 0.36, 0.37), 0.0, 0.4))
    chiudi(ogg)
    ogg.name = ID
    rifinisci(ogg, 30)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
