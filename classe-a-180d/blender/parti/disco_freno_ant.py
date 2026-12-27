"""Disco freno anteriore autoventilato 305x28, classe A 180 d (177.010).

Z = asse di rotazione, +Z = lato ruota, z=0 = faccia frenante interna.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (arco, carica, chiudi, esporta, estruso, fresa, materiale, normale_tornitura, posa, rifinisci,  # noqa: E402
                    scena_vuota, sottrai, tornito, unisci)

ID = "disco_freno_ant"
SEGMENTI = 144


def profilo(q, spessore):
    """Sezione. La campana sta attaccata alla pista di fuori; quella di dentro la reggono solo le alette."""
    re, t, h = q["diametro_esterno"] / 2, q["spessore_nuovo"], q["altezza_totale"]
    rc, ri, ro = q["diametro_centraggio"] / 2, q["diametro_interno_campana"] / 2, q["diametro_esterno_campana"] / 2
    pi, pe, pu = q["diametro_interno_pista"] / 2, q["diametro_esterno_pista"] / 2, q["diametro_interno_usura"] / 2
    zf, zs = h - q["spessore_flangia"], t - q["spessore_parete"] + 1.2  # zs = sotto la pista di fuori, un poco sopra il canale
    u = (t - spessore) / 2
    sopra = [(pi, t)] if u == 0 else [(pi, t), (pu - 0.3, t), (pu, t - u), (pe, t - u), (pe + 0.3, t)]
    sotto = [(pi, 0)] if u == 0 else [(pe + 0.3, 0), (pe, u), (pu, u), (pu - 0.3, 0), (pi, 0)]
    return [
        (rc, zf + 0.5), (rc, h - 1.0), (rc + 1.0, h),
        *arco(ro - 3, h - 3, 3, 90, 0),
        (ro, t + 2), *arco(ro + 2, t + 2, 2, 180, 270)[1:],
        *sopra, (re - 0.8, t), (re, t - 0.8), (re, 0.8), (re - 0.8, 0),
        *sotto, (pi - 1, 0), (pi - 2, 1.0), (pi - 2, zs), (ri + 1.5, zs), (ri, zs + 1.5),
        *arco(ri - 1.2, zf - 1.2, 1.2, 0, 90, 3), (rc + 0.5, zf),
    ]


def canali(q):
    """L'aria tra un'aletta e l'altra: spicchi che passano da parte a parte."""
    n, s = int(q["numero_alette"]), q["spessore_alette"] / 2
    r0, r1 = q["diametro_interno_pista"] / 2 - 6, q["diametro_esterno"] / 2 + 4
    z0, z1 = q["spessore_parete"], q["spessore_nuovo"] - q["spessore_parete"]
    pezzi = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = []
        for r, verso in ((r0, 1), (r1, 1), (r1, -1), (r0, -1)):
            ang = a + math.asin(s / r) if verso == 1 else b - math.asin(s / r)
            p.append((r * math.cos(ang), r * math.sin(ang)))
        pezzi.append(estruso(f"canale{i}", p, z0, z1))
    return unisci(pezzi, "canali")


def crea(variante="nuovo"):
    dati = carica(ID)
    q = {k: v["valore"] for k, v in dati["quote"].items()}
    spessore = dati["varianti"][variante]["spessore"]
    pi, pe, t = q["diametro_interno_pista"] / 2, q["diametro_esterno_pista"] / 2, q["spessore_nuovo"]
    u = (t - spessore) / 2

    def mat(r, z):
        return 1 if pi < r < pe + 0.6 and (abs(z - u) < 0.01 or abs(z - (t - u)) < 0.01) else 0

    ogg = tornito(ID, profilo(q, spessore), SEGMENTI, mat)
    usato = u > 0
    corpo = ("ghisa_ossidata", (0.085, 0.042, 0.026), 0.2, 0.9) if usato else ("ghisa_tornita", (0.46, 0.46, 0.47), 1.0, 0.42)
    ogg.data.materials.append(materiale(*corpo, normale_tornitura("n_corpo", 0.10, 1)))
    ogg.data.materials.append(materiale("pista_frenante", (0.60, 0.60, 0.61), 1.0, 0.24 if usato else 0.33,
                                        normale_tornitura("n_pista", 0.16 if usato else 0.07, 2)))
    aria = canali(q)  # dentro il disco resta il grezzo di fusione: le pareti dei canali prendono il materiale dell'utensile
    aria.data.materials.clear()
    aria.data.materials.append(materiale("ghisa_grezza", (0.10, 0.09, 0.085), 0.6, 0.85))
    aria.data.polygons.foreach_set("material_index", [0] * len(aria.data.polygons))
    sottrai(ogg, aria)
    h, zf, ip = q["altezza_totale"], q["altezza_totale"] - q["spessore_flangia"], q["interasse_fori"] / 2
    nb, nf = int(q["numero_fori_bulloni"]), int(q["numero_fori_fissaggio"])
    fori = [(360 / nb * i, q["diametro_fori_bulloni"], 0.8) for i in range(nb)]
    fori += [(q["angolo_fori_fissaggio"] + 360 / nf * i, q["diametro_fori_fissaggio"], 0.8) for i in range(nf)]
    for ang, d, sm in fori:
        f = fresa(d, zf, h, sm)
        f.location = (ip * 0.001 * math.cos(math.radians(ang)), ip * 0.001 * math.sin(math.radians(ang)), 0)
        sottrai(ogg, f)
    v, sv = q["diametro_fori_fissaggio"] / 2, q["diametro_svasatura"] / 2
    for i in range(nf):  # svasatura della testa
        a = math.radians(q["angolo_fori_fissaggio"] + 360 / nf * i)
        sottrai(ogg, posa(tornito("svasatura", [(0, h - (sv - v) - 0.9), (v + 0.01, h - (sv - v) - 0.9), (sv, h - 0.9), (sv, h + 2), (0, h + 2)], 48), (ip * math.cos(a), ip * math.sin(a), 0)))
    chiudi(ogg)
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
