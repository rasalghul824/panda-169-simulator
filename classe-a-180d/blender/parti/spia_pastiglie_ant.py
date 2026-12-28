"""Spia di usura, infilata nella pastiglia interna. Stesso sistema della pastiglia: z=0 = dorso, +Z = verso il disco, +Y = verso il bordo del disco.

I due fili escono dalla finestra della pinza, passano sopra il ponte e finiscono nella spina.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import carica, chiudi, estruso, fondi, materiale, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "spia_pastiglie_ant"
SONDA = (17.0, 28.0, 5.6)      # y da, y a, z da
FILO_Z, SALE, ALTA = 7.6, 47.0, 51.0  # dove esce, dove curva, dove passa sopra il ponte


def lastra(asse_y, x, z0, z1, smusso):
    """Blocco con la sezione (x, z) lungo y."""
    from mathutils import Matrix
    o = estruso("blocco", rettangolo(-x, x, z0, z1), *asse_y, smusso)
    o.data.transform(Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4())
    o.data.flip_normals()
    return o


def linea(q, filo_z):
    """Asse dei fili, dalla sonda alla spina; la spina parte dove finisce la lunghezza di catalogo meno la spina."""
    p = [(SONDA[1] - 6.0, filo_z), (SALE, filo_z)]
    r = ALTA - SALE
    p += [(SALE + r * math.sin(a), filo_z - r * (1 - math.cos(a))) for a in (math.pi / 2 * i / 8 for i in range(1, 9))]
    spesi = (SONDA[1] - SONDA[0]) + (SALE - SONDA[1]) + r * math.pi / 2
    fine = filo_z - r - (q["lunghezza"] - spesi - 24.0)
    return p + [(ALTA, z) for z in (fine * 0.35, fine * 0.7, fine - 5)], fine


def crea(variante="nuova"):
    q = M.quote(ID)
    past = M.quote("pastiglia_int_ant")
    ferro = past["spessore_lamierino"] + past["spessore_piastra"]
    x, cima = q["larghezza_sonda"] / 2, ferro + q["attrito_avviso"]
    if variante == "consumata":  # il disco l'ha limata insieme all'attrito
        cima = ferro + carica("pastiglia_int_ant")["varianti"]["usurata"]["spessore"] - 0.05
    corpo = lastra(SONDA[:2], x, SONDA[2], cima, 0.0 if variante == "consumata" else 0.5)
    rf = q["diametro_filo"] / 2
    punti, fine = linea(q, FILO_Z - 1.6 if variante == "consumata" else FILO_Z)  # a pastiglia finita i fili stanno sotto l'orlo del disco
    spina = lastra((ALTA - 3.3, ALTA + 3.3), 5.5, fine - 24, fine + 0.5, 0.6)
    fondi(spina, lastra((ALTA + 2.5, ALTA + 4.2), 2.0, fine - 15, fine - 10, 0.3))
    fili, rame = [], []
    for s in (-1, 1):
        tre = [(s * 1.35, y, z) for y, z in punti]
        if variante == "rotta" and s > 0:  # manca un pezzo di guaina e il rame e' spezzato
            fili += [M.tubo3d("filo", tre[:8], rf, 16), M.tubo3d("filo", [(s * 1.35 + 1.2, ALTA + 0.8, fine + 9.0), (s * 1.35 + 0.5, ALTA + 0.2, fine + 6), tre[-1]], rf, 16)]
            rame += [M.tubo3d("rame", [tre[6], tre[7], (tre[7][0] - 0.3, tre[7][1] + 0.4, tre[7][2] - 2.4)], 0.5, 8), M.tubo3d("rame", [(s * 1.35 + 0.5, ALTA + 0.2, fine + 6), (s * 1.35 + 1.2, ALTA + 0.8, fine + 9), (s * 1.35 + 1.8, ALTA + 1.5, fine + 11.5)], 0.5, 8)]
        else:
            fili.append(M.tubo3d("filo", tre, rf, 16))
    for s in (-1, 1):  # sedi dei fili, un pelo piu' larghe
        tre = [(s * 1.35, y, z) for y, z in punti]
        sottrai(corpo, M.tubo3d("sede", tre[:2], rf + 0.05, 16))
        sottrai(spina, M.tubo3d("sede", [(s * 1.35, ALTA, fine + 5), tre[-1]], rf + 0.05, 16))
    if variante == "consumata":  # i due capi di rame affiorano sulla faccia limata
        for s in (-1, 1):
            u = tornito("rame", [(0, -1.2), (0.8, -1.2), (0.8, 0.0), (0, 0.0)], 20)
            u.data.transform(M_trasla(s * 2.6, 21.0, cima - 0.02))
            c = tornito("sede", [(0, -1.25), (0.85, -1.25), (0.85, 1.0), (0, 1.0)], 20)
            c.data.transform(M_trasla(s * 2.6, 21.0, cima - 0.02))
            sottrai(corpo, c)
            rame.append(u)
    vecchia = variante != "nuova"
    vesti(corpo, materiale("sonda", (0.35, 0.28, 0.16) if vecchia else (0.55, 0.42, 0.20), 0, 0.6))
    vesti(spina, materiale("connettore", (0.05, 0.05, 0.055), 0, 0.45))
    mf, mr = materiale("filo", (0.10, 0.07, 0.05) if vecchia else (0.16, 0.10, 0.06), 0, 0.6), materiale("rame", (0.80, 0.42, 0.26), 1.0, 0.35)
    for o in fili:
        vesti(o, mf)
    for o in rame:
        vesti(o, mr)
    tutti = [corpo, spina, *fili, *rame]
    for o in tutti:
        chiudi(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 35)
    return ogg


def M_trasla(x, y, z):
    from mathutils import Matrix
    return Matrix.Translation((x * 0.001, y * 0.001, z * 0.001))


if __name__ == "__main__":
    M.genera(ID, crea)
