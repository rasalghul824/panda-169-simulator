"""Tamburo freno posteriore.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, fresa, materiale, normale_tornitura, rifinisci, sottrai, tornito  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "tamburo_post"
def crea(variante="nuovo"):
    q = quote(ID)
    misura = carica(ID)["varianti"][variante]["misura"]
    s, h, rp, re, rf = q["spessore_flangia"], q["altezza_totale"], q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["diametro_fascia"] / 2
    fondo, rc, ru = s - h, q["diametro_centraggio"] / 2, misura / 2
    zp = fondo + q["profondita_pista"]
    # La pista consumata lascia un gradino vicino al bordo aperto, dove le ganasce non arrivano.
    pista = [(rp, zp), (rp, fondo + 1)] if ru == rp else [(rp, zp), (rp, zp - 4), (ru, zp - 4.4), (ru, fondo + 3.2), (rp, fondo + 2.8), (rp, fondo + 1)]
    profilo = [(rc, 0.5), (rc + 0.5, 0), (61, 0), (63, zp), *pista, (rp + 1, fondo), (re - 1, fondo), (re, fondo + 1), (re, fondo + q["altezza_bordo"] - 1), (re - 1, fondo + q["altezza_bordo"]),
               (rf + 1.5, fondo + q["altezza_bordo"]), (rf, fondo + q["altezza_bordo"] + 1.5), (rf, zp + 3), (rf - 4, zp + 7), (68, zp + 7.5), (65, s - 1), (64, s), (rc + 1, s), (rc, s - 1)]
    ogg = tornito(ID, profilo, 128, lambda r, z: 1 if fondo + 1 < z < zp - 0.01 and r < rp + 1.2 else 0)
    vecchio = ru > rp
    if vecchio:
        corpo = materiale("ghisa", (0.085, 0.042, 0.026), 0.2, 0.9, normale_tornitura("n_tamburo", 0.1, 401))
    else:
        corpo = materiale("ghisa", (0.30, 0.30, 0.31), 1.0, 0.45, normale_tornitura("n_tamburo", 0.1, 401))
    ogg.data.materials.append(corpo)
    ogg.data.materials.append(materiale("pista", (0.60, 0.60, 0.61), 1.0, 0.25 if vecchio else 0.35, normale_tornitura("n_pista_post", 0.2 if vecchio else 0.08, 402)))
    ip = q["interasse_fori"] / 2
    fori = [(90 * i, q["diametro_fori_bulloni"], 0.8) for i in range(4)] + [(45 + 180 * i, q["diametro_fori_fissaggio"], 0.4) for i in range(int(q["numero_fori_fissaggio"]))]
    for a, d, sm in fori:
        u = fresa(d, 0, s, sm)
        u.location = (ip * 0.001 * math.cos(math.radians(a)), ip * 0.001 * math.sin(math.radians(a)), 0)
        u.data.materials.append(corpo)
        sottrai(ogg, u)
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
