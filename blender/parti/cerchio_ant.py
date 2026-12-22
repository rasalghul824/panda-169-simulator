"""Cerchio in acciaio 5,00B x 13 H2 ET35. z=0 = faccia che appoggia sul disco freno, +Z = lato esterno.

Due lamiere saldate: canale (dove calza la gomma) e disco con gli appoggi dei bulloni. La valvola e' a -Y.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (carica, chiudi, cilindro, esporta, estruso, fondi, lamiera, materiale, posa, rifinisci, ruggine,  # noqa: E402
                    scena_vuota, sottrai, tornito, unisci, uv_cubica, vesti)

ID = "cerchio_ant"
VUOTI = (1, 9)  # posti senza foro di ventilazione, su 16, contati da +X in senso orario


def canale(q):
    """Lato gomma, dal bordo esterno a quello interno. z rispetto alla mezzeria del canale."""
    m, r, b = q["larghezza_canale"] / 2, q["diametro_calettamento"] / 2, q["altezza_bordo"]
    est = [(r + b - 2.2, m + 8.5), (r + b - 0.2, m + 6), (r + b - 0.3, m + 3), (r + b - 2.5, m + 1), (r + 6, m), (r + 1.8, m - 0.8), (r, m - 3),
           (r - 1.5, m - 20), (r - 0.4, m - 22.5), (r - 1.6, m - 25)]
    pozzo = [(r - 14.3, 28), (r - 15, 25), (r - 15, -7), (r - 13.5, -11), (r - 5.5, -22), (r - 3.5, -30)]
    return est + pozzo + [(x, -z) for x, z in est[::-1]]


def disco(q):
    """Faccia interna del disco, dal foro centrale alla saldatura."""
    rs = q["diametro_calettamento"] / 2 - 15 - q["spessore_canale"] - q["spessore_disco"] - 0.02
    rc = q["diametro_foro_centrale"] / 2
    return [(rc, 0), (61, 0), (65, 1.5), (70, 7.5), (74, 10), (90, 13), (106, 15.5), (111, 15.5), (118, 13.5), (134, 8.6), (rs - 4, 4), (rs - 1, 0.5), (rs, -4), (rs, -15.5)], rs


def valvola(q):
    """Posizione e verso d'uscita della valvola, sulla parete del canale rivolta verso l'esterno."""
    r, m, et = q["diametro_calettamento"] / 2, q["larghezza_canale"] / 2, q["campanatura_et"]
    a, b = (r - 14.3, 28), (r - 1.6, m - 25)
    t = (q["raggio_foro_valvola"] - a[0]) / (b[0] - a[0])
    lung = math.hypot(b[0] - a[0], b[1] - a[1])
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - et), (-(b[1] - a[1]) / lung, (b[0] - a[0]) / lung)


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    et, sc, sd = q["campanatura_et"], q["spessore_canale"], q["spessore_disco"]
    ip = q["interasse_fori"] / 2
    c = canale(q)
    can = tornito("canale", [(x, z - et) for x, z in lamiera(c, -sc)], 160)
    linea, rs = disco(q)
    dis = tornito("disco", lamiera(linea, sd), 160)

    # Appoggi dei bulloni: la lamiera e' imbutita di 3,5 mm e il foro e' conico.
    for i in range(4):
        x, y = ip * math.cos(math.pi / 2 * i), ip * math.sin(math.pi / 2 * i)
        fondi(dis, posa(tornito("borchia", [(0, 1), (12.8, 1), (12.8, sd + 1.5), (10.8, 3.5 + sd), (0, 3.5 + sd)], 48), (x, y, 0)))
        sottrai(dis, posa(tornito("sede", [(0, -3), (10, -3), (10, 2.7), (9.2, 3.5), (6.35, 3.5), (6.35 + (sd + 2) * math.tan(math.pi / 6), 5.5 + sd), (0, 5.5 + sd)], 48), (x, y, 0)))
        x, y = ip * math.cos(math.pi / 4 + math.pi / 2 * i), ip * math.sin(math.pi / 4 + math.pi / 2 * i)
        sottrai(dis, cilindro((x, y, -5), (x, y, 12), q["diametro_fori_viti"] / 2, 40))
    # Fori di ventilazione ovali.
    a, b = q["lunghezza_foro_ventilazione"] / 2, q["larghezza_foro_ventilazione"] / 2
    ovale = [(b * math.cos(t), a * math.sin(t)) for t in (2 * math.pi * k / 40 for k in range(40))]
    for i in range(16):
        if i in VUOTI:
            continue
        g = -math.pi / 8 * i
        r = q["raggio_fori_ventilazione"]
        giro = [(r * math.cos(g) + x * math.cos(g) - y * math.sin(g), r * math.sin(g) + x * math.sin(g) + y * math.cos(g)) for x, y in ovale]
        sottrai(dis, estruso("ventilazione", giro, 1, 30))
    (rv, zv), (nr, nz) = valvola(q)
    sottrai(can, cilindro((0, -rv - nr * 12, zv + nz * 12), (0, -rv + nr * 12, zv - nz * 12), q["diametro_foro_valvola"] / 2, 40))

    if variante == "storto":  # bordo esterno piegato da un urto
        for v in can.data.vertices:
            x, y, z = (k * 1000 for k in v.co)
            r, ang = math.hypot(x, y), math.atan2(y, x)
            if r > 160 and z > 5:
                k = math.exp(-((ang - 0.9) / 0.22) ** 2) * min((r - 160) / 16, 1)
                v.co.z -= 0.009 * k
                v.co.x *= 1 - 0.03 * k
                v.co.y *= 1 - 0.03 * k
    if variante == "arrugginito":
        for o in (can, dis):
            uv_cubica(o, 60)
        m = materiale("vernice", (0.2, 0.1, 0.06), 0.1, 0.85, immagine=ruggine("t_cerchio", (0.035, 0.034, 0.034), (0.36, 0.17, 0.09), 0.42, 81, 512))
    else:
        m = materiale("vernice", (0.028, 0.028, 0.03), 0.35, 0.32)
    for o in (can, dis):
        vesti(o, m)
        chiudi(o)
    # Valvola in gomma con cappuccio: base dentro il canale, stelo verso l'esterno.
    rf = q["diametro_foro_valvola"] / 2
    stelo = tornito("valvola", [(0, -8), (7, -8), (8.2, -6.5), (8.2, -sc - 1.5), (rf - 0.1, -sc - 0.4), (rf - 0.1, 0.1), (rf + 1.3, 0.8), (rf + 0.8, 3), (4.6, 8), (4.2, 21), (0, 21)], 32)
    tappo = tornito("tappo", [(0, 21.05), (3.4, 21.05), (3.4, 21.5), (4.3, 21.5), (4.3, 30), (3.6, 31), (0, 31)], 24)
    from mathutils import Vector
    verso = Vector((0, -nr, nz)).to_track_quat("Z", "Y")
    # La linea del canale e' il lato gomma: la faccia da cui esce lo stelo e' piu' in la' di uno spessore.
    for o, mat in ((stelo, materiale("gomma", (0.02, 0.02, 0.02), 0, 0.55)), (tappo, materiale("tappo", (0.03, 0.03, 0.03), 0, 0.35))):
        posa(o, (0, -(rv + nr * sc), zv + nz * sc), verso)
        vesti(o, mat)
        chiudi(o)
    ogg = unisci([can, dis, stelo, tappo], ID)
    rifinisci(ogg, 32)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
