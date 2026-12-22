"""Disco freno anteriore pieno 240x11, Panda 169 1.2.

Z = asse di rotazione, +Z = lato ruota, z=0 = faccia frenante interna.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (arco, carica, esporta, fresa, materiale, normale_tornitura, rifinisci,  # noqa: E402
                    scena_vuota, sottrai, tornito)

ID = "disco_freno_ant"
SEGMENTI = 128


def profilo(q, spessore):
    """Sezione del disco. Le piste perdono meta' dell'usura per lato e lasciano il gradino sul bordo."""
    re, t, h = q["diametro_esterno"] / 2, q["spessore_nuovo"], q["altezza_totale"]
    rc, ri, ro = q["diametro_centraggio"] / 2, q["diametro_interno_campana"] / 2, q["diametro_esterno_campana"] / 2
    pi, pe = q["diametro_interno_pista"] / 2, q["diametro_esterno_pista"] / 2
    pu = q["diametro_interno_usura"] / 2
    zf = h - q["spessore_flangia"]
    u = (t - spessore) / 2
    sopra = [(pi, t)] if u == 0 else [(pi, t), (pu - 0.3, t), (pu, t - u), (pe, t - u), (pe + 0.3, t)]
    sotto = [(pi, 0)] if u == 0 else [(pe + 0.3, 0), (pe, u), (pu, u), (pu - 0.3, 0), (pi, 0)]
    return [
        (rc, zf + 0.5), (rc, h - 1.0), (rc + 1.0, h),            # centraggio, smusso d'invito
        *arco(ro - 2, h - 2, 2, 90, 0),                           # spigolo esterno campana
        (ro, t + 1), (ro, t - 1), (ro + 2.5, t - 1), (ro + 3.5, t),  # gola alla base
        *sopra, (re - 0.5, t), (re, t - 0.5), (re, 0.5), (re - 0.5, 0),
        *sotto, (pi - 1, 0), (pi - 1.5, 0.5), (ri + 1, 0.5), (ri, 1.5),
        *arco(ri - 4, zf - 4, 4, 0, 90),                          # raccordo interno
        (rc + 0.5, zf),
    ]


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
    h, zf, ip = q["altezza_totale"], q["altezza_totale"] - q["spessore_flangia"], q["interasse_fori"] / 2
    nb, nf = q["numero_fori_bulloni"], q["numero_fori_fissaggio"]
    fori = [(360 / nb * i, q["diametro_fori_bulloni"], 0.8) for i in range(nb)]
    fori += [(q["angolo_fori_fissaggio"] + 360 / nf * i, q["diametro_fori_fissaggio"], 0.4) for i in range(nf)]
    for ang, d, sm in fori:
        f = fresa(d, zf, h, sm)
        f.location = (ip * 0.001 * math.cos(math.radians(ang)), ip * 0.001 * math.sin(math.radians(ang)), 0)
        sottrai(ogg, f)
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
