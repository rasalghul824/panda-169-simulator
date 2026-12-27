"""Supporto della pinza anteriore destra, con le quattro mollette delle pastiglie. Nel sistema del disco (blender/freno_ant.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (chiudi, come_fusione, estruso, fondi, materiale, normale_grana, posa, rifinisci, sottrai,  # noqa: E402
                    tornito, unisci, uv_cubica, vesti)

ID = "supporto_pinza_ant"


def molletta(lato, z0, z1):
    """Lamina a U infilata nella sede dell'ala."""
    area = F.posto_ala(lato, 0.12).difference(F.posto_ala(lato, 0.62))
    area = area.intersection(F.box(*sorted((lato * 58.5, lato * 80))[:1], 90, sorted((lato * 58.5, lato * 80))[1], 150))
    return estruso("molletta", list(area.exterior.coords)[:-1], z0, z1)


def crea(variante="nuovo"):
    q, s = M.quote(ID), F.supporto(M.quote(ID))
    z0, z1, gd, t = q["faccia_attacco"], q["faccia_fuori"], q["gioco_disco"], M.quote("disco_freno_ant")["spessore_nuovo"]
    corpo = F.solido(s["dentro"], z0 - 0.8, 0.8 - gd)  # sovrametallo per la spianatura
    for ponte, fuori in zip(s["ponti"], s["fuori"]):
        fondi(corpo, F.solido(ponte, z0 - 0.3, z1))
        fondi(corpo, F.solido(fuori, t + gd - 0.8, z1))
    come_fusione(corpo, 0.9, 12, 26000)
    vecchio = variante != "nuovo"
    colore = ((0.13, 0.075, 0.05), 0.25, 0.9) if vecchio else ((0.42, 0.42, 0.41), 0.9, 0.55)
    vesti(corpo, materiale("fusione", *colore, normale_grana("n_fusione", 0.12, 6)))
    lucido = materiale("lavorato", (0.25, 0.13, 0.07) if vecchio else (0.64, 0.64, 0.65), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.32)

    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    for lato in (-1, 1):  # prima le sedi delle ali: dopo il disco restano spigoli sottilissimi
        taglia(estruso("sede", list(F.posto_ala(lato).exterior.coords)[:-1], -60, 80))
    re = M.quote("disco_freno_ant")["diametro_esterno"] / 2
    taglia(tornito("disco", [(0, -gd), (re + 1.9, -gd), (re + 1.9, t + gd), (0, t + gd)], 256))
    taglia(estruso("spianatura", [(-120, 40), (120, 40), (120, 190), (-120, 190)], z0 - 20, z0))
    for lato in (-1, 1):
        x, y = lato * F.POSTI["perni"][0], F.POSTI["perni"][1]
        taglia(tornito_a((x, y), [(0, z0 - 5), (q["diametro_sede_perno"] / 2 + 1, z0 - 5), (q["diametro_sede_perno"] / 2 + 1, z0), (q["diametro_sede_perno"] / 2, z0 + 1), (q["diametro_sede_perno"] / 2, 30), (0, 33)]))
        x, y = lato * F.POSTI["viti_supporto"][0], F.POSTI["viti_supporto"][1]
        v = M.quote("vite_supporto_ant")
        taglia(posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], z0 - 4, 2, F.POSTI["vite_supporto_z"] + v["lunghezza"] - M.FASE), (x, y, 0)))
    chiudi(corpo)
    uv_cubica(corpo)
    inox = materiale("inox", (0.35, 0.3, 0.26) if vecchio else (0.72, 0.72, 0.72), 1.0, 0.5 if vecchio else 0.25)
    lamine = [molletta(l, *z) for l in (-1, 1) for z in ((z0 + 0.5, -gd - 0.6), (t + gd + 0.6, z1 - 0.5))]
    for o in lamine:
        vesti(o, inox)
        chiudi(o)
    ogg = unisci([corpo, *lamine], ID)
    rifinisci(ogg, 40)
    return ogg


def tornito_a(centro, profilo):
    return posa(tornito("foro", profilo, 48), (*centro, 0))


if __name__ == "__main__":
    M.genera(ID, crea)
