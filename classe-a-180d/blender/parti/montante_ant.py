"""Montante anteriore destro: porta mozzo, pinza, sensore giri e parapolvere. In alto stringe l'ammortizzatore, dietro prende lo sterzo, in basso la sfera.

Sistema del disco: -X = alto, +Y = avanti, +Z = ruota. Forma dalle foto del pezzo gemello (docs/parti/sospensione_ant.md), misure stimate.
"""
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
import mozzo_ant  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import (chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rettangolo, rifinisci, sottrai,  # noqa: E402
                    tornito, uv_cubica, vesti)
from mathutils import Matrix  # noqa: E402

ID = "montante_ant"
TESTINA = SO.POSTI["testina"]  # x, y, z dell'attacco dello sterzo
P = SO.punto


def piano(*punti):
    """Sagoma nel piano (x, z) da punti della gamba (lungo, verso la ruota) o, con tre numeri, gia' nel sistema del disco."""
    return Polygon([(p[0], p[1]) if len(p) == 3 else P(*p)[::2] for p in punti])


def crea(variante="nuovo"):
    q, qm = M.quote(ID), M.quote("mozzo_ant")
    rs, z0, z1, za = q["diametro_sede"] / 2, q["dietro_mozzo"], q["faccia_mozzo"], q["faccia_supporto"]
    viti = [mozzo_ant.giro(qm["raggio_viti"], g) for g in mozzo_ant.angoli_viti(qm)]
    lobi = unary_union([Point(0, 0).buffer(rs + 9, 64), *[Point(*v).buffer(13, 32) for v in viti]])
    corpo = estruso("anello", list(lobi.exterior.coords)[:-1], z0 - 0.6, z1 + 0.6)
    fondi(corpo, tornito("dorso", [(rs - 6, z0 - 5), (rs + 6, z0 - 5), (rs + 8, z0 + 4), (rs - 6, z0 + 4)], 96))
    # braccio con le due orecchie del supporto
    xv, yv = F.POSTI["viti_supporto"]
    dietro = za - q["spessore_orecchie"]
    ali = unary_union([Point(s * xv, yv).buffer(14.5, 32) for s in (-1, 1)] + [Polygon([(-40, 44), (40, 44), (78, 66), (70, 88), (50, 86), (40, 66), (-40, 66), (-50, 86), (-70, 88), (-78, 66)])])
    fondi(corpo, F.solido(ali, dietro - 0.6, za + 0.6, raccordo=3))
    fondi(corpo, estruso("attacco", rettangolo(-34, 34, 49, 57), dietro, z1 - 6))
    # collare che stringe l'ammortizzatore, con le due orecchie della vite dalla parte dell'auto
    m0, m1 = SO.POSTI["morsetto"]
    rm, rc = q["diametro_morsetto"] / 2, q["raggio_morsetto"]
    vs, vf, vy = SO.POSTI["vite_morsetto"]
    fondi(corpo, cilindro(P(m0 + 0.5), P(m1), rc, 64, 1.5))
    fondi(corpo, M.fascia(piano((vs - 20, -22), (vs - 17, vf - 9), (vs - 10, vf - 13), (vs + 10, vf - 13), (vs + 17, vf - 9), (vs + 26, -22)), "y", vy, -vy + 4, 2))
    # colonna dal mozzo al collare: due nervature con una finestra in mezzo
    colonna = piano((-42, -24, 0), (-42, 1, 0), (-57, 1, 0), (-62, -14.5, 0), (-84, -18, 0), (m1 - 12, rc - 4), (m1 - 8, 4), (m0 + 6, 4), (m0 + 2, rc - 12), (-66, -46, 0))
    fondi(corpo, M.fascia(colonna, "y", -33, 33, 3))
    sottrai(corpo, M.fascia(Polygon([(-68, 30), (-100, 30), (-100, -73), (-68, -73)]), "y", -15, 15, 4))
    # bugna della staffa del tubo freno, davanti
    a0, a1, ay = SO.POSTI["attacco_staffa"]
    fondi(corpo, cilindro(P(a0, a1, 20), P(a0, a1, ay + 0.6), 10, 40, 1))
    # sede della sfera del braccio, in basso: un mozzo inclinato come il perno
    _, sotto, sopra = SO.POSTI["cono_sfera"]
    fondi(corpo, cilindro(SO.sul_perno(sotto - 0.6), SO.sul_perno(sopra + 0.6), 19, 48, 2))
    a, b = SO.sul_perno(sopra - 3), SO.sul_perno(sotto + 3)
    fondi(corpo, M.fascia(Polygon([(42, z1 - 2), (42, z0 - 14), (a[0], a[2] - 16), (b[0], b[2] - 15), (b[0], b[2] + 15), (a[0] + 4, a[2] + 17), (66, -10), (58, z1 - 2)]), "y", -16, 16, 2))
    # braccio dello sterzo, dietro
    xt, yt, zt = TESTINA
    fondi(corpo, cilindro((xt - 12, yt, zt), (xt + 12, yt, zt), 15, 48, 1.5))
    fondi(corpo, estruso("sterzo", [(xt - 10, yt + 4), (xt + 10, yt + 4), (16, -90), (24, -48), (-22, -48), (-20, -90)], zt - 10, zt + 10, 3))
    fondi(corpo, estruso("nervatura", rettangolo(xt - 4, xt + 4, -132, -48), zt - 4, z0 - 4, 2))
    fondi(corpo, estruso("gomito", rettangolo(-24, 26, -64, -46), zt - 9, z0 + 8, 3))
    # tre colonnine per il parapolvere: due accanto alla pinza, una sul braccio dello sterzo
    zp = F.POSTI["parapolvere_z"]
    for (x, y), giu in zip(F.POSTI["viti_parapolvere"], (-34, -34, -54)):
        fondi(corpo, cilindro((x, y, giu), (x, y, zp + 0.7), 7.5, 40, 1))
        if giu == -54:
            fondi(corpo, estruso("mensola", [(x - 7, y - 5), (x + 26, y - 8), (x + 26, y + 10), (x - 7, y + 7)], -58, -44, 2))
        else:
            s = 1 if x > 0 else -1
            fondi(corpo, F.solido(Polygon([(s * 56, 46), (s * 72, 72), (s * 97, 48), (s * 90, 36.5), (s * 60, 40)]), -36, -23, raccordo=2))
    # bugna del sensore giri
    r0, _, _ = F.POSTI["sensore"]
    bugna = cilindro((0, 0, 46 - r0), (0, 0, 0.7), 10.0, 48, 0.8)
    fondi(bugna, estruso("orecchia", list(unary_union([Point(0, 0).buffer(9.6, 24), Point(M.quote("sensore_giri_ant")["distanza_vite"], 0).buffer(7.5, 24)]).convex_hull.exterior.coords)[:-1], -17, 0.65, 0.6))
    bugna.data.transform(F.sensore_in_sede())
    fondi(corpo, bugna)
    come_fusione(corpo, 1.1, 14, 34000)
    usato = variante != "nuovo"
    vesti(corpo, materiale("fusione", (0.35, 0.34, 0.32) if usato else (0.62, 0.62, 0.62), 0.8, 0.6, normale_grana("n_fusione", 0.12, 8)))
    lucido = materiale("lavorato", (0.45, 0.44, 0.42) if usato else (0.75, 0.75, 0.76), 1.0, 0.35)

    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    taglia(cilindro((0, 0, -90), (0, 0, 40), rs - 2.4, 96, 0.1))
    taglia(cilindro((0, 0, -90), (0, 0, z0 - 14), M.quote("semiasse_ant")["diametro_giunto_ruota"] / 2 + 3, 96, 0.1))  # posto per il giunto della semiasse
    taglia(tornito("sede", [(0, z0 + 0.8), (rs - 0.6, z0 + 0.8), (rs, z0 + 1.6), (rs, z1 - 1), (rs + 1.5, z1 + 0.6), (rs + 1.5, z1 + 20), (0, z1 + 20)], 128))
    taglia(estruso("faccia", list(lobi.buffer(6).exterior.coords)[:-1], z1, z1 + 15))
    for x, y in viti:
        taglia(cilindro((x, y, z0 - 40), (x, y, z0), 11.8, 48, 0.1))
        taglia(cilindro((x, y, z0 - 5), (x, y, z1 + 5), 6.6, 32, 0.1))
    taglia(estruso("piano", [(-90, 58.0), (90, 58.0), (90, 100), (-90, 100)], za, za + 30))
    for s in (-1, 1):
        taglia(cilindro((s * xv, yv, dietro - 20), (s * xv, yv, dietro), 13.2, 48, 0.1))
        taglia(cilindro((s * xv, yv, dietro - 5), (s * xv, yv, za + 5), 6.6, 32, 0.1))
    taglia(cilindro(P(m0 - 12), P(m1 + 12), rm + 0.03, 96, 0.1))
    taglia(cilindro(P(m1), P(m1 + 30), rc + 12, 64, 0.1))  # faccia dove si ferma il gradino
    t = q["taglio_morsetto"] / 2
    taglia(M.fascia(piano((m0 - 8, -10), (m0 - 8, vf - 40), (m1 + 8, vf - 40), (m1 + 8, -10)), "y", -t, t))
    w = M.quote("vite_morsetto_ant")
    taglia(cilindro(P(vs, vf, vy - 15), P(vs, vf, vy), 13.5, 48, 0.1))
    taglia(cilindro(P(vs, vf, vy - 5), P(vs, vf, 0), 6.5, 32, 0.1))
    dado = M.femmina(w["diametro_filetto"] / 2 + 0.1, w["passo_filetto"], -60, -18, -w["lunghezza"] + M.FASE)  # lungo la vite, che va in avanti
    dado.data.transform(Matrix([(SO.RUOTA[0], SO.SU[0], 0, 0), (0, 0, -1, 0), (SO.RUOTA[2], SO.SU[2], 0, 0), (0, 0, 0, 1)]))
    taglia(posa(dado, P(vs, vf, vy)))
    taglia(cilindro(P(a0, a1, ay), P(a0, a1, ay + 12), 14, 48, 0.1))
    taglia(cilindro(P(a0, a1, ay - 14), P(a0, a1, ay + 5), 4.1, 32, 0.1))
    taglia(cilindro(SO.sul_perno(sotto - 30), SO.sul_perno(sotto), 24, 64, 0.1))
    taglia(cilindro(SO.sul_perno(sopra), SO.sul_perno(sopra + 26), 16.5, 64, 0.1))
    taglia(cilindro(SO.sul_perno(sotto - 9), SO.sul_perno(sopra + 9), M.quote("bussola_sfera_ant")["diametro_esterno"] / 2 + 0.03, 64, 0.1))
    taglia(cilindro((xt - 30, yt, zt), (xt + 30, yt, zt), 6.2, 40, 0.1))
    v = M.quote("vite_parapolvere_ant")
    for x, y in F.POSTI["viti_parapolvere"]:
        taglia(cilindro((x, y, zp), (x, y, zp + 9), 12, 40, 0.1))
        taglia(posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], zp - 16, zp + 3, zp + M.quote("parapolvere_ant")["spessore"] - v["lunghezza"] + M.FASE), (x, y, 0)))
    s, v = M.quote("sensore_giri_ant"), M.quote("vite_sensore_ant")
    for u in (cilindro((0, 0, 0), (0, 0, 12), 26, 48, 0.1), cilindro((0, 0, 42 - r0), (0, 0, 5), s["diametro_sonda"] / 2 + 0.35, 48, 0.1),
              posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], -14, 3, s["spessore_flangia"] - v["lunghezza"] + M.FASE), (s["distanza_vite"], 0, 0))):
        u.data.transform(F.sensore_in_sede())
        taglia(u)
    chiudi(corpo)
    uv_cubica(corpo)
    corpo.name = ID
    rifinisci(corpo, 40)
    return corpo


if __name__ == "__main__":
    M.genera(ID, crea)
