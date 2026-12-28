"""Supporto della pinza posteriore destra, con le quattro mollette: due tubi per i perni e una traversa che chiude il telaio di fuori. Nel sistema del disco (blender/freno_post.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rifinisci, sottrai,  # noqa: E402
                    tornito, unisci, uv_cubica, vesti)

ID = "supporto_pinza_post"


def molletta(lato, z0, z1):
    area = R.posto_ala(lato, 0.12).difference(R.posto_ala(lato, 0.62))
    a, b = sorted((lato * 46.0, lato * 70))
    area = area.intersection(R.box(a, 80, b, 140))
    return estruso("molletta", list(area.exterior.coords)[:-1], z0, z1)


def crea(variante="nuovo"):
    q, s = M.quote(ID), R.supporto()
    z0, z1, gd, t = q["faccia_attacco"], q["faccia_fuori"], q["gioco_disco"], M.quote("disco_freno_post")["spessore_nuovo"]
    xp, yp = R.POSTI["perni"]
    corpo = R.solido(s["dentro"], z0 - 0.8, 0.8 - gd)
    for l, ponte, torre in zip((-1, 1), s["ponti"], s["torri"]):
        fondi(corpo, cilindro((l * xp, yp, R.POSTI["torre_z"] - 0.7), (l * xp, yp, 27), 10.4, 64, 2.5))
        fondi(corpo, R.solido(ponte, z0 - 0.5, 0.6 - gd))
        fondi(corpo, R.solido(ponte, t + gd - 0.6, 30))
        fondi(corpo, R.solido(torre, t + gd - 0.8, z1))
    fondi(corpo, R.solido(s["traversa"], z1 - 12.5, z1 + 0.4))
    come_fusione(corpo, 0.9, 12, 28000)
    vecchio = variante != "nuovo"
    colore = ((0.13, 0.075, 0.05), 0.25, 0.9) if vecchio else ((0.42, 0.42, 0.41), 0.9, 0.55)
    vesti(corpo, materiale("fusione", *colore, normale_grana("n_fusione", 0.12, 6)))
    lucido = materiale("lavorato", (0.25, 0.13, 0.07) if vecchio else (0.64, 0.64, 0.65), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.32)

    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    for lato in (-1, 1):
        taglia(estruso("sede", list(R.posto_ala(lato).exterior.coords)[:-1], -60, 80))
    re = M.quote("disco_freno_post")["diametro_esterno"] / 2
    taglia(tornito("disco", [(0, -gd), (re + 1.6, -gd), (re + 1.6, t + gd), (0, t + gd)], 256))
    taglia(tornito("campana", [(0, 0), (R.TRAVERSA[0] - 0.4, 0), (R.TRAVERSA[0] - 0.4, 60), (0, 60)], 256))
    taglia(estruso("spianatura", [(-120, 40), (120, 40), (120, 126), (-120, 126)], z0 - 20, z0))
    for lato in (-1, 1):
        taglia(posa(tornito("faccia", [(0, R.POSTI["torre_z"] - 10), (14, R.POSTI["torre_z"] - 10), (14, R.POSTI["torre_z"]), (0, R.POSTI["torre_z"])], 48), (lato * xp, yp, 0)))
        r, zt = q["diametro_sede_perno"] / 2, R.POSTI["torre_z"]
        taglia(posa(tornito("foro", [(0, zt - 5), (r + 1, zt - 5), (r + 1, zt), (r, zt + 1), (r, 20), (0, 23)], 48), (lato * xp, yp, 0)))
        x, y = lato * R.POSTI["viti_supporto"][0], R.POSTI["viti_supporto"][1]
        v = M.quote("vite_supporto_post")
        taglia(posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], z0 - 4, 2, R.POSTI["vite_supporto_z"] + v["lunghezza"] - M.FASE), (x, y, 0)))
    chiudi(corpo)
    uv_cubica(corpo)
    inox = materiale("inox", (0.35, 0.3, 0.26) if vecchio else (0.72, 0.72, 0.72), 1.0, 0.5 if vecchio else 0.25)
    lamine = [molletta(l, *z) for l in (-1, 1) for z in ((z0 + 0.5, -gd - 0.6), (t + gd + 0.6, z1 - 8))]
    for o in lamine:
        vesti(o, inox)
        chiudi(o)
    ogg = unisci([corpo, *lamine], ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
