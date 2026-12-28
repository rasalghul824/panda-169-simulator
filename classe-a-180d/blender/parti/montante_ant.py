"""Montante PROVVISORIO: regge mozzo e supporto finche' non c'e' la sospensione (passo 2). Sistema del disco: -X = alto, +Y = avanti."""
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
import mozzo_ant  # noqa: E402
from comune import (chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rettangolo, rifinisci, sottrai,  # noqa: E402
                    tornito, uv_cubica, vesti)

ID = "montante_ant"
MORSETTO = (-62.0, -152.0, -106.0)  # z dell'asse dell'ammortizzatore, da x a x: sta dentro il cerchio
SFERA = (106.0, -34.0)              # x, z della sfera in basso
TESTINA = (30.0, -128.0, -48.0)     # x, y, z dell'attacco dello sterzo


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
    # morsetto dell'ammortizzatore, in alto
    zm, xa, xb = MORSETTO
    rm = q["diametro_morsetto"] / 2
    fondi(corpo, cilindro((xa, 0, zm), (xb, 0, zm), rm + 8, 64, 2))
    fondi(corpo, M.fascia(Polygon([(-150, zm), (-124, zm - 20), (-44, z0 - 8), (-44, z1 - 1), (-60, z1 - 1), (-112, zm + 32), (-150, zm + 26)]), "y", -17, 17, 2))
    fondi(corpo, M.fascia(Polygon([(xa + 3, zm - rm - 24), (xb - 3, zm - rm - 24), (xb - 3, zm - rm + 2), (xa + 3, zm - rm + 2)]), "y", -11, 11, 1))
    # sfera del braccio, in basso
    xs, zs = SFERA
    fondi(corpo, cilindro((xs - 17, 0, zs), (xs + 14, 0, zs), 17, 48, 2))
    fondi(corpo, M.fascia(Polygon([(44, z1 - 2), (44, z0 - 6), (xs - 12, zs - 13), (xs + 8, zs - 13), (xs + 8, zs + 14), (76, -15), (60, z1 - 2)]), "y", -15, 15, 2))
    # braccio dello sterzo, dietro
    xt, yt, zt = TESTINA
    fondi(corpo, cilindro((xt - 11, yt, zt), (xt + 11, yt, zt), 14, 48, 1.5))
    fondi(corpo, estruso("sterzo", [(xt - 9, yt + 4), (xt + 9, yt + 4), (22, -48), (-22, -48)], zt - 9, zt + 9, 2))
    fondi(corpo, estruso("gomito", rettangolo(-24, 26, -62, -46), zt - 8, z0 + 8, 2))
    # tre colonnine per il parapolvere: due accanto alla pinza, una sul braccio dello sterzo
    zp = F.POSTI["parapolvere_z"]
    for (x, y), giu in zip(F.POSTI["viti_parapolvere"], (-34, -34, -50)):
        fondi(corpo, cilindro((x, y, giu), (x, y, zp + 0.7), 7.5, 40, 1))
        if giu == -34:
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
    taglia(tornito("sede", [(0, z0 + 0.8), (rs - 0.6, z0 + 0.8), (rs, z0 + 1.6), (rs, z1 - 1), (rs + 1.5, z1 + 0.6), (rs + 1.5, z1 + 20), (0, z1 + 20)], 128))
    taglia(estruso("faccia", list(lobi.buffer(6).exterior.coords)[:-1], z1, z1 + 15))
    for x, y in viti:
        taglia(cilindro((x, y, z0 - 40), (x, y, z0), 11.8, 48, 0.1))
        taglia(cilindro((x, y, z0 - 5), (x, y, z1 + 5), 6.6, 32, 0.1))
    taglia(estruso("piano", [(-90, 58.0), (90, 58.0), (90, 100), (-90, 100)], za, za + 30))
    for s in (-1, 1):
        taglia(cilindro((s * xv, yv, dietro - 20), (s * xv, yv, dietro), 13.2, 48, 0.1))
        taglia(cilindro((s * xv, yv, dietro - 5), (s * xv, yv, za + 5), 6.6, 32, 0.1))
    taglia(cilindro((xa - 10, 0, zm), (xb + 6, 0, zm), rm, 64, 0.1))
    taglia(M.fascia(Polygon([(xa - 5, zm - 90), (xb + 5, zm - 90), (xb + 5, zm - 10), (xa - 5, zm - 10)]), "y", -2, 2))
    xm = (xa + xb) / 2
    for dx in (-12, 12):
        taglia(cilindro((xm + dx, -30, zm - rm - 14), (xm + dx, 30, zm - rm - 14), 5.2, 32, 0.1))
    taglia(cilindro((xs - 30, 0, zs), (xs + 30, 0, zs), 10.1, 40, 0.1))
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
