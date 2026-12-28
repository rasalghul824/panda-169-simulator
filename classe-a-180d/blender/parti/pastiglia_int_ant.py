"""Pastiglia freno anteriore, interna ed esterna: cambia solo l'altezza della piastra (WVA 22988/22989).

Origine sull'asse del pistoncino, z=0 = dorso, +Z = verso il disco, +Y = verso il bordo del disco.
Strati: lamierino antifischio, piastra d'acciaio, materiale d'attrito.
"""
import sys
from pathlib import Path

from shapely import affinity

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import carica, chiudi, estruso, grana, materiale, rettangolo, rifinisci, sottrai, unisci, vesti  # noqa: E402

ID = "pastiglia_int_ant"


def prisma(profilo, y0, y1):
    """Profilo in (x, z), lungo y."""
    from mathutils import Matrix
    o = estruso("prisma", profilo, y0, y1)
    o.data.transform(Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4())
    o.data.flip_normals()
    return o


def crea(variante, id_parte=ID):
    q, spessore = M.quote(id_parte), carica(id_parte)["varianti"][variante]["spessore"]
    zl = q["spessore_lamierino"]
    zp = zl + q["spessore_piastra"]

    def lastra(area, z0, z1, smusso):
        area = affinity.translate(area, 0, -q["raggio_montaggio"]).simplify(0.03)
        return estruso("lastra", list(area.exterior.coords)[:-1], z0, z1, smusso)

    piastra, attrito = F.piastra(id_parte), F.attrito()
    ferro = lastra(piastra, zl, zp, 0.4)
    freno = lastra(attrito, zp, zp + spessore, 0.0)
    if spessore > 4:  # taglio di mezzo e inviti ai lati: spariscono consumandosi
        sottrai(freno, estruso("taglio", rettangolo(-1.5, 1.5, -60, 60), zp + 3.0, zp + 30))
        alto = zp + spessore
        for s in (-1, 1):
            sottrai(freno, prisma([(s * 41, alto + 0.01), (s * 60, alto - 4.2), (s * 60, alto + 5), (s * 41, alto + 5)], -60, 60))
    if id_parte == ID:  # sede della spia di usura: si apre verso il disco solo quando l'attrito e' quasi finito
        x, z0, z1 = q["larghezza_sede_spia"] / 2, 3.0, zp + F.quote("spia_pastiglie_ant")["attrito_avviso"] + 0.2
        for o, largo in ((ferro, 0.0), (freno, 0.05)):  # non gli stessi vertici: i due solidi si toccano
            sottrai(o, prisma(rettangolo(-x - largo, x + largo, z0, z1), 16.7 - largo, 60))
    dietro = lastra(piastra.intersection(attrito.buffer(1.0)).buffer(-2.0), 0, zl, 0.0)
    nuova = variante == "nuova"
    vesti(ferro, materiale("piastra", (0.02, 0.02, 0.022) if nuova else (0.05, 0.035, 0.028), 0.1, 0.5))
    base = (0.115, 0.11, 0.105) if nuova else (0.16, 0.145, 0.135)
    vesti(freno, materiale("attrito", base, 0.0, 0.9 if nuova else 0.6, immagine=grana("t_attrito", [v ** (1 / 2.2) for v in base], 0.22, 3)))
    vesti(dietro, materiale("lamierino", (0.055, 0.05, 0.05), 0.4, 0.55))
    for o in (ferro, freno, dietro):
        chiudi(o)
    ogg = unisci([ferro, freno, dietro], id_parte)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
