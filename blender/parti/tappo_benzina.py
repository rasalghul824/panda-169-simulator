"""Tappo a vite con guarnizione. z=0 = bordo della bocca, asse lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import GOMMA, PLASTICA_SCURA, QB, cilindro, filetto, finito, fondi, genera, math, quote, tornito  # noqa: E402

ID = "tappo_benzina"


def crea(variante="nuovo"):
    q = quote(ID)
    r, rf, passo = q["diametro"] / 2, QB["diametro_filetto_tappo"] / 2, QB["passo_filetto_tappo"]
    sotto = 24.0
    alto = q["altezza"] - sotto                         # sopra il bordo, con la presa per le dita
    f = filetto(rf - 0.35, passo, -20.0, -2.0, -5.0)
    base = rf - 0.62 * passo - 0.35
    o = tornito("tappo", [(0, -sotto), (base - 2, -sotto), (base, -sotto + 2), (base, f[0][1] - 0.4), *f, (base, f[-1][1] + 0.3), (base, 3.0), (r - 1, 3.0), (r, 4), (r, 9), (r - 2, 11), (0, 11)], 96)
    presa = [(-r + 6, -6), (r - 6, -6), (r - 6, 6), (-r + 6, 6)]
    from comune import estruso
    fondi(o, estruso("presa", presa, 9.0, alto, 1.5))
    for k in range(24):
        a = 2 * math.pi * k / 24
        c, s = math.cos(a) * (r - 1.4), math.sin(a) * (r - 1.4)
        fondi(o, cilindro((c, s, 4.2), (c, s, 8.8), 1.4, 12, 0.3))
    rotta = variante != "nuovo"
    g = tornito("guarnizione", [(base + 0.05, 0.03), (31.0, 0.03), (31.0, 2.95), (base + 0.05, 2.95)], 96)
    if rotta:
        from comune import sottrai
        sottrai(g, cilindro((27, 0, -5), (27, 0, 9), 2.5, 24, 0.1))
        sottrai(g, cilindro((26, 9, -5), (32, 11, 9), 1.0, 16, 0.1))
    return finito(ID, [(o, "tappo", PLASTICA_SCURA), (g, "guarnizione", GOMMA if not rotta else ((0.20, 0.17, 0.13), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
