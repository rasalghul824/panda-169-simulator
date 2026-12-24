"""Semiasse anteriore distesa. z=0 = spallamento contro il cuscinetto, +Z = codolo verso la ruota.

Cinque solidi con materiali diversi: il gioco li separa e inclina l'albero attorno al centro dei due giunti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, crepe, estruso, materiale, posa, rettangolo, rifinisci, ruggine, sottrai, tornito, fondi, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import filetto, genera, quote  # noqa: E402

ID = "semiasse_ant"
PUNTA = 61.0     # codolo oltre lo spallamento
FACCIA = 41.0    # faccia del mozzo su cui stringe il dado
CRESTA = 1.0     # come dado_semiasse_ant
CAMPANA = -62.0  # dove la cuffia abbraccia la campana


def denti(n, re, ri):
    """Come mozzo_ant.scanalato, con un decimo di gioco per lato."""
    passo, p = 2 * math.pi / n, []
    for i in range(int(n)):
        for f, r in ((-0.31, ri), (-0.145, re), (0.145, re), (0.31, ri)):
            a = (i + f) * passo
            p.append((r * math.cos(a), r * math.sin(a)))
    return p


def soffietto(r0, z0, r1, z1, pieghe):
    """Cuffia conica a pieghe da r0 (sul giunto) a r1 (sull'albero), spessa 2 mm."""
    s, p = 2.0, (z1 - z0) / (pieghe + 1.6)
    d = 1 if z1 > z0 else -1
    fuori, dentro = [], []
    for k in range(pieghe + 1):
        t = k / pieghe
        valle = (r0 - 3) * (1 - t) + (r1 + 5) * t
        z = z0 + p * (0.8 + k)
        fuori.append((valle, z))
        dentro.append((valle - s, z))
        if k < pieghe:
            cresta = valle + 5.5 - 2 * t
            fuori.append((cresta, z + p / 2))
            dentro.append((cresta - s * 1.4, z + p / 2))
    a = [(r0 + 0.03, z0 - 6 * d), (r0 + 0.03, z0 + p * 0.45)] + dentro + [(r1 + 0.03, z1 - p * 0.35), (r1 + 0.03, z1 + 6 * d)]
    b = [(r0 + s + 1, z0 - 6 * d), (r0 + s + 1, z0 + p * 0.1)] + fuori + [(r1 + s + 1, z1 - p * 0.35), (r1 + s + 1, z1 + 6 * d)]
    return tornito("soffietto", a + b[::-1], 72)


def crea(variante="nuova", sinistra=False):
    q = quote(ID)
    lunga = q["lunghezza_sinistra" if sinistra else "lunghezza"]
    ra = q["diametro_albero_sinistra" if sinistra else "diametro_albero"] / 2
    fondo = PUNTA - lunga
    rg, rs, rf, p = q["diametro_giunto_ruota"] / 2, q["diametro_fascia"] / 2, q["diametro_filetto"] / 2, q["passo_filetto"]
    zg = PUNTA - q["lunghezza_giunto_ruota"]
    # Codolo e campana. La gola attorno al codolo lascia posto al mozzo, che sporge 1,5 mm dal cuscinetto.
    profilo = [(0, zg), (ra + 9, zg), (rg - 1.5, zg), (rg, zg + 1.5), (rg, -22), (rg - 5, -14), (rs + 0.5, -9), (rs, -7), (rs, -0.6), (rs - 0.6, 0),
               (18.6, 0), (18.2, -0.4), (18.2, -3), (11.3, -3), (11.3, FACCIA - 0.5), *filetto(rf, p, FACCIA + 0.2, PUNTA - 1, FACCIA + CRESTA), (rf - 1.6, PUNTA), (0, PUNTA)]
    giunto = tornito("giunto", profilo, 96)
    fondi(giunto, estruso("scanalato", denti(q["denti_ruota"], 12.8, 11.4), 1.5, FACCIA - 1.5))
    sottrai(giunto, estruso("cava", rettangolo(rf - 2.2, rf + 3, -2.5, 2.5), FACCIA + 9, PUNTA + 3))
    rn = q["diametro_collo_cambio"] / 2 - 0.05  # dove striscia il paraolio del cambio
    rc, zc = q["diametro_giunto_cambio"] / 2, fondo + q["lunghezza_codolo_cambio"]
    albero = tornito("albero", [(0, zg - 2), (ra, zg - 2), (ra, zc + 82), (0, zc + 82)], 64)
    interno = tornito("interno", [(0, fondo), (11.5, fondo), (12.5, fondo + 1.5), (12.5, zc - 12.4), (rn, zc - 12), (rn, zc), (rc - 6, zc), (rc, zc + 8), (rc, zc + 79), (rc - 2, zc + 81), (0, zc + 81)], 96)
    fondi(interno, estruso("scanalato", denti(q["denti_cambio"], 14.0, 12.4), fondo + 0.7, zc - 12))
    gola = fondo + q["gola_anello"]                 # gola dell'anello elastico che la trattiene nel planetario
    sottrai(interno, tornito("gola", [(10.3, gola - 1.1), (16, gola - 1.1), (16, gola + 1.1), (10.3, gola + 1.1)], 64))
    cuffia = soffietto(rg, CAMPANA, ra, CAMPANA - q["lunghezza_cuffia_ruota"], 5)
    cuffia_interna = soffietto(rc, zc + 72, ra, zc + 142, 3)
    vecchia = variante == "strappata"
    if vecchia:
        cre = CAMPANA - 40
        sottrai(cuffia, posa(estruso("taglio", [(-13, -3), (-4, 1.5), (5, -1), (14, 4), (4, 6), (-6, 5)], 15, 60), (0, 0, cre), ruota_x()))
        col, nor = crepe("t_semiasse", 311, quante=70)
        for o in (cuffia, cuffia_interna):
            for d in o.data.uv_layers.active.data:
                d.uv[0], d.uv[1] = d.uv[0] * 3, d.uv[1] / 6
        gomma = materiale("gomma", (0.1, 0.1, 0.09), 0, 0.85, nor, col)
        for o in (giunto, albero, interno):
            uv_cubica(o, 30)
        im = lambda n, s: ruggine(n, (0.40, 0.37, 0.34), (0.32, 0.17, 0.10), 0.55, s)  # noqa: E731
        tinte = {"giunto": materiale("giunto", (0.4, 0.3, 0.2), 0.4, 0.75, immagine=im("t_giunto", 312)), "albero": materiale("albero", (0.4, 0.3, 0.2), 0.3, 0.8, immagine=im("t_albero", 313)),
                 "interno": materiale("interno", (0.4, 0.3, 0.2), 0.4, 0.75, immagine=im("t_interno", 314))}
    else:
        gomma = materiale("gomma", (0.025, 0.025, 0.027), 0, 0.5)
        tinte = {"giunto": materiale("giunto", (0.55, 0.55, 0.56), 1.0, 0.33), "albero": materiale("albero", (0.02, 0.02, 0.022), 0.0, 0.38), "interno": materiale("interno", (0.50, 0.50, 0.51), 1.0, 0.36)}
    gomma2 = gomma.copy()
    gomma2.name = "gomma_cambio"
    pezzi = [(giunto, tinte["giunto"]), (albero, tinte["albero"]), (interno, tinte["interno"]), (cuffia, gomma), (cuffia_interna, gomma2)]
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg


def ruota_x():
    from mathutils import Euler
    return Euler((math.radians(90), 0, math.radians(200)))


if __name__ == "__main__":
    genera(ID, crea)
