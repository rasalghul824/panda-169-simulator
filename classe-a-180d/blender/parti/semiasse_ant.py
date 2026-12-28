"""Semiasse anteriore destra, distesa. z=0 = battuta contro il mozzo, +Z = codolo verso la ruota.

Otto solidi con materiali diversi: il gioco li separa, piega i giunti e fa scorrere quello interno. La sinistra e' piu' lunga e finisce con un codolo.
Forma da una foto del ricambio (docs/parti/mozzo_semiasse_ant.md). Dentro i giunti sfere e gabbia non ci sono: solo stella e rulli semplificati.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import (arco, chiudi, estruso, fondi, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito, unisci, vesti)  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "semiasse_ant"
BOCCA = 15.0        # dal centro del giunto ruota al bordo della campana
TULIPANO = 39.0     # dal centro del giunto cambio al bordo del tulipano
GOMMA = 2.6


def giro(r, g):
    return r * math.cos(math.radians(g)), r * math.sin(math.radians(g))


def denti(n, re, ri):
    """Dente maschio, un po' piu' stretto della gola di mozzo_ant.scanalato."""
    return [giro(r, 360 / n * (i + f)) for i in range(int(n)) for f, r in ((-0.31, ri), (-0.145, re), (0.145, re), (0.31, ri))]


def gole(n, re, ri):
    """Utensile per uno scanalato femmina: come quello del mozzo."""
    return [giro(r, 360 / n * (i + f)) for i in range(int(n)) for f, r in ((-0.34, ri), (-0.17, re), (0.17, re), (0.34, ri))]


def soffietto(largo, z0, stretto, z1, pieghe):
    """Cuffia a pieghe che si stringe. largo, stretto = raggi su cui calza; z0 > z1."""
    p = (z0 - z1 - 27) / pieghe
    dentro, fuori = [(largo + 0.03, z0), (largo + 0.03, z0 - 13)], [(largo + GOMMA, z0), (largo + GOMMA, z0 - 12.5)]
    for k in range(pieghe):
        a, b = k / pieghe, (k + 0.5) / pieghe
        valle, cresta = (largo - 2) * (1 - a) + (stretto + 8) * a, (largo + 4) * (1 - b) + (stretto + 11) * b
        z = z0 - 16 - p * k
        fuori += [(valle, z), (cresta - 0.7, z - p * 0.42), (cresta - 0.7, z - p * 0.58)]
        dentro += [(valle - GOMMA, z), (cresta - GOMMA * 1.5, z - p * 0.5)]
    dentro += [(stretto + 0.03, z1 + 10), (stretto + 0.03, z1)]
    fuori += [(stretto + GOMMA, z1 + 9.5), (stretto + GOMMA, z1)]
    return tornito("soffietto", dentro + fuori[::-1], 96)


def fascetta(r, z):
    """Nastro d'acciaio stretto a pinza, con la sua orecchia."""
    o = tornito("fascetta", [(r, z - 3.5), (r + 0.9, z - 3.5), (r + 0.9, z + 3.5), (r, z + 3.5)], 96)
    fondi(o, estruso("orecchia", [(r + 0.4, -3.2), (r + 4.2, -2.6), (r + 4.2, 2.6), (r + 0.4, 3.2)], z - 3.2, z + 3.2, 0.5))
    return o


def strappo(cuffia, z, r, gradi, largo=1.0):
    taglio = [(-17, -2), (-8, 2.5), (0, 0.5), (9, 3), (18, -1), (9, -4), (0, -5.5), (-9, -4)]
    sottrai(cuffia, posa(estruso("strappo", [(x * largo, y * 2.6) for x, y in taglio], r - 22, r + 20), (0, 0, z), Euler((math.radians(90), 0, math.radians(gradi)))))


def crea(variante="nuova", sinistra=False):
    q = M.quote(ID)
    vecchia = variante != "nuova"
    lunga = q["lunghezza_sinistra" if sinistra else "lunghezza"]
    c1 = -q["centro_giunto_ruota"]
    c2 = c1 - q["tra_i_giunti"] - (lunga - q["lunghezza"])
    ra, rg, rt, rc = q["diametro_albero"] / 2, q["diametro_giunto_ruota"] / 2, q["diametro_giunto_cambio"] / 2, q["diametro_collo"] / 2
    punta = q["lunghezza_codolo"]
    fine = punta - lunga                       # fondo di tutto
    dorso = fine + q["lunghezza_collo"]        # dove comincia il tulipano
    bocca = c1 - BOCCA
    nor = normale_tornitura("n_semiasse", 0.07, 11)

    # Giunto lato ruota: codolo scanalato, spalla, campana vuota.
    ri = q["diametro_scanalato_min"] / 2
    fuori = [(0, punta), (ri - 1.4, punta), (ri - 0.2, punta - 1.4), (ri - 0.2, 1.5), (ri - 1.0, 0.5), (ri - 1.0, -0.02), (26.4, -0.02), (27, -0.6), (27, -14), (32, -18.5), (43, -23), (rg, -28), (rg, bocca + 14), (rg - 1.5, bocca + 13), (rg - 1.5, bocca), (rg - 5, bocca)]
    giunto = tornito("giunto", fuori + [(38, bocca), (33, bocca + 2.5), *[p for p in arco(0, c1, 36, -20, 82, 16)], (0, c1 + 36)], 96)
    fondi(giunto, estruso("scanalato", denti(q["denti_ruota"], q["diametro_scanalato"] / 2, ri - 0.3), 2.2, punta - 2))
    v = M.quote("vite_semiasse_ant")
    sottrai(giunto, M.femmina(q["diametro_filetto"] / 2 + 0.1, q["passo_filetto"], 0.5, punta + 3, punta + 2 - v["lunghezza"] + M.FASE))
    sottrai(giunto, tornito("invito", [(0, punta - 3), (6.4, punta - 3), (9.6, punta + 1), (0, punta + 1)], 48))

    # Albero: stella dentro la campana, tre rulli dentro il tulipano.
    albero = tornito("albero", [(0, c1 + 14), (28.8, c1 + 14), *arco(0, c1, 32, 26, -26, 8), (28.8, c1 - 14), (ra + 3, c1 - 15), (ra, c1 - 18), (ra, c2 + 18), (ra - 1.5, c2 + 15), (ra - 1.5, c2 + 9), (17, c2 + 9), (17, c2 - 9), (ra - 1.5, c2 - 9), (ra - 2, c2 - 13), (0, c2 - 13)], 64)
    for g in (0, 120, 240):
        rullo = tornito("rullo", [(0, 10), (13.4, 14), (15.2, 19), (15.2, 28.5), (13.4, 31.5), (9, 34), (4, 35.2), (0, 35.2)], 48)
        fondi(albero, posa(rullo, (0, 0, c2), Euler((math.radians(90), 0, math.radians(g + 90)))))

    # Giunto lato cambio: tulipano con tre piste, poi manicotto (destra) o codolo (sinistra).
    alto = c2 + TULIPANO
    interno = tornito("interno", [(0, dorso - 6), (rc, dorso - 6), (rc, dorso), (rt - 7, dorso), (rt - 1, dorso + 6), (rt - 1, alto - 15), (rt, alto - 14), (rt, alto - 0.8), (rt - 0.8, alto), (0, alto)], 128)
    for g in (60, 180, 300):
        sottrai(interno, posa(tornito("sgola", [(0, dorso - 20), (27, dorso - 20), (27, alto - 20), (20, alto - 14.5), (0, alto - 14.5)], 64), (*giro(rt + 14.5, g), 0)))
    vuoto = tornito("vuoto", [(0, dorso + 13), (19, dorso + 13), (21, dorso + 15), (21, alto + 5), (0, alto + 5)], 64)
    for g in (0, 120, 240):
        a, c, s = 15.7, math.cos(math.radians(g)), math.sin(math.radians(g))
        pista = [(-4, -a), (32.6, -a), (34.8, -a + 1), (35.8, -a + 3.2), (35.8, a - 3.2), (34.8, a - 1), (32.6, a), (-4, a)]
        fondi(vuoto, estruso("pista", [(x * c - y * s, x * s + y * c) for x, y in pista], dorso + 12.4, alto + 6))
    sottrai(interno, vuoto)
    if sinistra:
        n = q["denti_cambio"]
        fondi(interno, tornito("collo", [(0, fine), (11.6, fine), (12.9, fine + 1.4), (12.9, fine + 27), (rc, fine + 27.5), (rc, dorso - 4), (0, dorso - 4)], 64))
        fondi(interno, estruso("scanalato", denti(n, 14.3, 12.8), fine + 2, fine + 26))
        sottrai(interno, tornito("gola", [(11.2, fine + 4), (16, fine + 4), (16, fine + 6), (11.2, fine + 6)], 64))
    else:
        fondi(interno, tornito("collo", [(0, fine), (rc - 1, fine), (rc, fine + 1), (rc, dorso - 4), (0, dorso - 4)], 96))
        sottrai(interno, estruso("scanalato", gole(q["denti_cambio"], 14.5, 13.3), fine - 5, dorso + 5))
        sottrai(interno, tornito("invito", [(0, fine - 1), (16.5, fine - 1), (13, fine + 2.6), (0, fine + 2.6)], 64))

    ruota = soffietto(rg - 1.5, bocca + 12.6, ra, c1 - 92, 5)
    cambio = soffietto(rt, -(alto - 12.5), ra, -(alto + 72), 4)  # fatta a rovescio, poi girata: si stringe verso la ruota
    cambio = posa(cambio, (0, 0, 0), Euler((math.pi, 0, 0)))
    if vecchia:
        strappo(ruota, c1 - 46, 36, 200, 1.35)
        if variante == "scatta":
            strappo(ruota, c1 - 62, 32, 330, 0.8)
            strappo(ruota, c1 - 43, 36, 80, 0.7)
    fasce = {"fascetta_giunto": fascetta(rg - 1.5 + GOMMA + 0.06, bocca + 6.8), "fascetta_interno": fascetta(rt + GOMMA + 0.06, alto - 6.8)}
    stretta = fascetta(ra + GOMMA, c1 - 87.5)
    stretta2 = fascetta(ra + GOMMA, alto + 67.5)

    ferro = ((0.35, 0.24, 0.17), 0.5, 0.75) if vecchia else ((0.55, 0.55, 0.57), 1.0, 0.35)
    nero = ((0.10, 0.08, 0.07) if vecchia else (0.025, 0.025, 0.028), 0.0, 0.45)
    gomma = ((0.09, 0.09, 0.085) if vecchia else (0.02, 0.02, 0.022), 0.0, 0.55)
    nastro = ((0.45, 0.38, 0.32) if vecchia else (0.72, 0.72, 0.73), 1.0, 0.35)
    pezzi = [(giunto, "giunto", ferro), (albero, "albero", nero), (interno, "interno", ferro), (ruota, "cuffia_ruota", gomma), (cambio, "cuffia_cambio", gomma),
             (fasce["fascetta_giunto"], "fascetta_giunto", nastro), (fasce["fascetta_interno"], "fascetta_interno", nastro)]
    mat = {}
    for o, n, c in pezzi:
        mat[n] = materiale(n, *c, nor if n in ("giunto", "interno") else None)
        vesti(o, mat[n])
    fa = materiale("fascetta_albero", *nastro)
    for o in (stretta, stretta2):
        vesti(o, fa)
    tutti = [o for o, _, _ in pezzi] + [stretta, stretta2]
    for o in tutti:
        chiudi(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
