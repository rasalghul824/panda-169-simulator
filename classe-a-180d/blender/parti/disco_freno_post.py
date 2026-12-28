"""Disco freno posteriore pieno, 276 x 11. Z = asse di rotazione, +Z = lato ruota, z=0 = faccia frenante interna."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import arco, carica, chiudi, fresa, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito  # noqa: E402

ID = "disco_freno_post"


def profilo(q, spessore):
    re, t, h = q["diametro_esterno"] / 2, q["spessore_nuovo"], q["altezza_totale"]
    rc, ri, ro = q["diametro_centraggio"] / 2, q["diametro_interno_campana"] / 2, q["diametro_esterno_campana"] / 2
    pi, pe, pu = q["diametro_interno_pista"] / 2, q["diametro_esterno_pista"] / 2, q["diametro_interno_usura"] / 2
    zf, u = h - q["spessore_flangia"], (t - spessore) / 2
    sopra = [(pi, t)] if u == 0 else [(pi, t), (pu - 0.3, t), (pu, t - u), (pe, t - u), (pe + 0.3, t)]
    sotto = [(pi, 0)] if u == 0 else [(pe + 0.3, 0), (pe, u), (pu, u), (pu - 0.3, 0), (pi, 0)]
    return [(rc, zf + 0.5), (rc, h - 1.0), (rc + 1.0, h), *arco(ro - 3, h - 3, 3, 90, 0), (ro, t + 2), *arco(ro + 2, t + 2, 2, 180, 270)[1:],
            *sopra, (re - 0.8, t), (re, t - 0.8), (re, 0.8), (re - 0.8, 0), *sotto, (ri + 1.5, 0), (ri, 1.5), *arco(ri - 1.2, zf - 1.2, 1.2, 0, 90, 3), (rc + 0.5, zf)]


def crea(variante="nuovo"):
    q, spessore = M.quote(ID), carica(ID)["varianti"][variante]["spessore"]
    pi, pe, t = q["diametro_interno_pista"] / 2, q["diametro_esterno_pista"] / 2, q["spessore_nuovo"]
    u = (t - spessore) / 2
    ogg = tornito(ID, profilo(q, spessore), 144, lambda r, z: 1 if pi < r < pe + 0.6 and (abs(z - u) < 0.01 or abs(z - (t - u)) < 0.01) else 0)
    usato = u > 0
    corpo = ("ghisa_ossidata", (0.085, 0.042, 0.026), 0.2, 0.9) if usato else ("ghisa_tornita", (0.46, 0.46, 0.47), 1.0, 0.42)
    ogg.data.materials.append(materiale(*corpo, normale_tornitura("n_corpo", 0.10, 1)))
    ogg.data.materials.append(materiale("pista_frenante", (0.60, 0.60, 0.61), 1.0, 0.24 if usato else 0.33, normale_tornitura("n_pista", 0.16 if usato else 0.07, 2)))
    h, ip = q["altezza_totale"], q["interasse_fori"] / 2
    n, g, d = int(q["numero_fori_bulloni"]), math.radians(q["angolo_fori_fissaggio"]), q["diametro_fori_fissaggio"]
    fori = [(2 * math.pi * i / n, q["diametro_fori_bulloni"]) for i in range(n)] + [(g, d)]
    for a, diametro in fori:
        sottrai(ogg, posa(fresa(diametro, h - q["spessore_flangia"], h, 0.8), (ip * math.cos(a), ip * math.sin(a), 0)))
    v, sv = d / 2, q["diametro_svasatura"] / 2
    sottrai(ogg, posa(tornito("svasatura", [(0, h - (sv - v) - 0.9), (v + 0.01, h - (sv - v) - 0.9), (sv, h - 0.9), (sv, h + 2), (0, h + 2)], 48), (ip * math.cos(g), ip * math.sin(g), 0)))
    chiudi(ogg)
    rifinisci(ogg)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
