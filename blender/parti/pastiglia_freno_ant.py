"""Pastiglia freno anteriore, impianto Bendix (WVA 21436).

Origine tra i due fori delle ali. +Y = verso il bordo del disco, +Z = verso il disco.
Strati lungo Z: lamierino antifischio, piastra d'acciaio, guarnizione.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (carica, curva, esporta, estruso, fondi, fresa, grana, materiale, rettangolo,  # noqa: E402
                    rientra, rifinisci, scena_vuota, sottrai, specchia, unisci, vesti)

ID = "pastiglia_freno_ant"


def contorni(dati):
    """Contorni completi, scalati perche' la piastra abbia esattamente l'ingombro di catalogo."""
    q, c = dati["quote"], dati["contorni"]
    grezza = curva(specchia(c["piastra"]))
    ys = [y for _, y in grezza]
    kx = q["larghezza"]["valore"] / 2 / max(x for x, _ in grezza)
    ky = q["altezza"]["valore"] / (max(ys) - min(ys))
    return {n: [(x * kx, y * ky) for x, y in curva(specchia(c[n]))] for n in ("piastra", "guarnizione")}


def bordo(contorno, x, alto):
    """Quota y e pendenza del contorno in x, sul lato alto o basso."""
    lati = [(a, b) for a, b in zip(contorno, contorno[1:] + contorno[:1])
            if min(a[0], b[0]) <= x < max(a[0], b[0])]
    a, b = (max if alto else min)(lati, key=lambda s: s[0][1] + s[1][1])
    m = (b[1] - a[1]) / (b[0] - a[0])
    return a[1] + m * (x - a[0]), math.atan(m)


def linguetta(piastra, x, alto, tl, presa):
    """Gancio a L del lamierino, piegato sopra il bordo della piastra."""
    y, ang = bordo(piastra, x, alto)
    v = 1 if alto else -1
    gancio = estruso("gancio", rettangolo(-3, 3, *sorted((-4.0 * v, 0.7 * v))), 0, tl)
    fondi(gancio, estruso("piega", rettangolo(-3, 3, *sorted((0.2 * v, 0.7 * v))), tl / 2, tl + presa))
    gancio.location = (x * 0.001, y * 0.001, 0)
    gancio.rotation_euler = (0, 0, ang)
    return gancio


def crea(variante="nuova"):
    dati = carica(ID)
    q = {k: v["valore"] for k, v in dati["quote"].items()}
    spessore = dati["varianti"][variante]["spessore"]
    c = contorni(dati)
    tl = q["spessore_lamierino"]
    zp = tl + q["spessore_piastra"]

    piastra = estruso("piastra", c["piastra"], tl, zp, 0.4)
    for lato in (-1, 1):
        f = fresa(q["diametro_fori"], tl, zp, 0.3, 32)
        f.location.x = lato * q["interasse_fori"] / 2 * 0.001
        sottrai(piastra, f)

    guarnizione = estruso("guarnizione", c["guarnizione"], zp, zp + spessore, 0.4)
    if spessore > q["fondo_scanalatura"]:
        m = q["larghezza_scanalatura"] / 2
        sottrai(guarnizione, estruso("lama", rettangolo(-m, m, -40, 40), zp + q["fondo_scanalatura"], zp + 30))

    lamierino = estruso("lamierino", rientra(c["guarnizione"], 0.6), 0, tl)
    for x, alto in ((-25, True), (25, True), (0, False)):
        fondi(lamierino, linguetta(c["piastra"], x, alto, tl, 3.5))

    usata = variante != "nuova"
    vesti(piastra, materiale("vernice_nera", (0.02, 0.02, 0.022) if not usata else (0.05, 0.035, 0.028),
                                            0.1, 0.45 if not usata else 0.8))
    base = (0.115, 0.11, 0.105) if not usata else (0.16, 0.145, 0.135)
    vesti(guarnizione, materiale("attrito", base, 0.0, 0.9 if not usata else 0.6,
                                                immagine=grana("t_attrito", [v ** (1 / 2.2) for v in base], 0.22, 3)))
    vesti(lamierino, materiale("lamierino", (0.055, 0.05, 0.05), 0.4, 0.55))
    ogg = unisci([piastra, guarnizione, lamierino], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
