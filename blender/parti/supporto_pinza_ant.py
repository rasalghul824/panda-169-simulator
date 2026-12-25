"""Supporto della pinza anteriore destra (Bendix, disco 240x11).

Origine: asse ruota, z=0 = faccia interna del disco nuovo. +Z = lato ruota, +Y = verso l'esterno, guida a -X.
La forma nasce dallo spazio libero: sagome piane da cui si tolgono pastiglie e volume spazzato dalla pinza che ruota.
"""
import math
import sys
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import pastiglia_freno_ant  # noqa: E402
from comune import (carica, chiudi, cilindro, come_fusione, esporta, estruso, fondi, maschio, materiale,  # noqa: E402
                    normale_grana, posa, rifinisci, ruggine, scena_vuota, sottrai, tornito, uv_cubica, vesti)

ID = "supporto_pinza_ant"
Z_DENTRO, Z_FUORI = -18.0, 27.0  # tra la bocca del cilindro e le dita, a pastiglie nuove
RACCORDO = 4.0  # raggio degli spigoli in pianta: un getto non ha angoli vivi
Z_DITA = 15.5  # oltre questa quota, a pezzi consumati, arrivano le dita della pinza


def quote(id_parte):
    return {k: v["valore"] for k, v in carica(id_parte)["quote"].items()}


def anello(r0, r1):
    return Point(0, 0).buffer(r1, 128).difference(Point(0, 0).buffer(r0, 128))


def spazzata(sagoma, perno, gradi=78):
    """Area occupata dalla pinza mentre si apre ruotando sul perno di guida."""
    return unary_union([affinity.rotate(sagoma, a, origin=perno) for a in range(0, gradi, 2)])


def intero(area):
    """Tiene solo il blocco principale, senza schegge."""
    area = area.buffer(-RACCORDO, 32).buffer(RACCORDO, 32)
    return max(area.geoms, key=lambda g: g.area) if area.geom_type == "MultiPolygon" else area


def solido(area, z0, z1, smusso=0.0):
    area = area.simplify(0.05)
    assert not area.interiors, "la sagoma non deve avere fori"
    return estruso("blocco", list(area.exterior.coords)[:-1], z0, z1, smusso)


def sagome(q):
    """Tutte le sezioni piane: ingombri dei vicini e blocchi del supporto."""
    p, pp = quote("pinza_freno_ant"), quote("pastiglia_freno_ant")
    yc, ri = p["raggio_asse_pistoncino"], p["raggio_interno_ponte"]
    re, mezzo = ri + p["spessore_ponte"], p["larghezza_ponte"] / 2
    perno = (-p["distanza_guida"], yc)
    past = affinity.translate(Polygon(pastiglia_freno_ant.contorni(carica("pastiglia_freno_ant"))["piastra"]), 0, pp["raggio_montaggio"])
    ponte = anello(ri, re).intersection(box(-mezzo, 0, mezzo, 200))
    dita = Polygon([(-mezzo, yc + 45), (-mezzo, yc + 8), (-37, yc - 19), (37, yc - 19), (mezzo, yc + 8), (mezzo, yc + 45)]).intersection(anello(76, re))
    hx, hy = p["larghezza_totale"] - p["distanza_guida"] - p["diametro_guida"] / 2, yc + 24
    linguetta = box(44, hy - 6, hx, hy + 6)
    s = {"pistone": Point(0, yc).buffer(p["diametro_cilindro"] / 2 + 1.5, 64), "perno": perno, "pastiglia": past, "ponte": spazzata(ponte, perno).buffer(1), "dita": spazzata(dita, perno).buffer(1.5),
         "linguetta": spazzata(linguetta, perno).buffer(1.2)}

    # Torri ai due lati: attorno alla guida a sinistra, fin sotto il perno inferiore a destra.
    sx = unary_union([Point(perno).buffer(17.5, 64), Polygon([(-46, 118), (-58, 118), (-80, 108), (-84, 92), (-66, 74), (-44, 74), (-40, 100)])])
    dx = Polygon([(46, 118), (56, 118), (72, 114), (82, 104), (82, 92), (66, 74), (44, 74), (40, 100)])
    s["torri"] = [sx, dx]
    xv, yv = q["interasse_viti"] / 2, q["raggio_viti_y"]
    # Due orecchie coi fori filettati scendono dalla traversa verso l'asse ruota.
    orecchie = [unary_union([Point(x, yv).buffer(13, 64), Point(x * 1.04, 76).buffer(12)]).convex_hull for x in (-xv, xv)]
    s["attacco"] = unary_union([Polygon([(-66, 92), (-63, 70), (-36, 60), (-22, 63), (22, 63), (36, 60), (63, 70), (66, 92)]), *orecchie])
    xp, yp = q["raggio_perno_inferiore_x"], q["raggio_perno_inferiore_y"]
    s["orecchia"] = unary_union([Point(xp, yp).buffer(5.4), LineString([(xp, yp), (xp + 4, yp - 14)]).buffer(5.4), box(56, 100, 74, 113)]).buffer(1).buffer(-1)
    return s


def getto(q, s):
    past, gd = s["pastiglia"], q["gioco_disco"]
    pezzi = []
    # Lato interno: piastra d'attacco sotto la pastiglia e torri con le guide.
    pezzi.append(solido(intero(s["attacco"].difference(past.buffer(2)).difference(s["pistone"])), -gd - q["spessore_attacco"] - 0.8, -gd))  # 0,8 mm di sovrametallo per la spianatura
    for t in s["torri"]:
        pezzi.append(solido(intero(t.difference(past).difference(s["ponte"]).difference(s["linguetta"]).intersection(Point(0, 0).buffer(121.8, 128).union(box(-100, 0, -54.6, 140)).union(box(54.6, 0, 100, 140)))), Z_DENTRO, -gd))
        # Traverse che scavalcano il disco.
        ponticello = t.intersection(anello(122.6, 145)).difference(s["ponte"]).difference(s["linguetta"])
        pezzi.append(solido(intero(ponticello), Z_DENTRO, Z_DITA))
        pezzi.append(solido(intero(ponticello.difference(s["dita"])), Z_DITA - 2, Z_FUORI))
        # Lato ruota: guide della pastiglia esterna, libere dalle dita anche a pezzi consumati.
        pezzi.append(solido(intero(t.difference(past).difference(s["ponte"]).difference(s["linguetta"]).difference(s["dita"])), 11 + gd, Z_FUORI))
    # Orecchie del perno inferiore, ai due lati della linguetta.
    luce, z0 = q["luce_orecchie"], -5.5
    o = intero(s["orecchia"].difference(s["ponte"]))
    pezzi += [solido(o, z0 - 5.5, z0), solido(o, z0 + luce, z0 + luce + 5.5)]
    corpo = pezzi[0]
    for i, p in enumerate(pezzi[1:]):
        fondi(corpo, p)
    come_fusione(corpo, 0.8, 16, 26000)
    return corpo


def lavora(corpo, q, s, lucido):
    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    gd, (xg, yg) = q["gioco_disco"], s["perno"]
    taglia(tornito("disco", [(0, -gd), (122.3, -gd), (122.3, 11 + gd), (0, 11 + gd)], 256))
    taglia(solido(s["pastiglia"].buffer(q["gioco_pastiglia"]), -40, 60))
    # Sede del perno di guida: spianatura per la cuffia e filetto.
    taglia(cilindro((xg, yg, -40), (xg, yg, -11.9), 15, 64))
    taglia(posa(maschio(6.05, 1.25, -20, 6), (xg, yg, 0)))
    zi = -gd - q["spessore_attacco"]
    for x in (-q["interasse_viti"] / 2, q["interasse_viti"] / 2):
        taglia(cilindro((x, q["raggio_viti_y"], zi - 30), (x, q["raggio_viti_y"], zi), 12.6, 64))
        taglia(posa(maschio(q["diametro_filetto_viti"] / 2 - 0.62, 1.25, -23.5, 5.5), (x, q["raggio_viti_y"], 0)))
    xp, yp = q["raggio_perno_inferiore_x"], q["raggio_perno_inferiore_y"]
    taglia(cilindro((xp, yp, -40), (xp, yp, 60), q["diametro_foro_perno_inferiore"] / 2, 32, 0.1))


def crea(variante="nuovo"):
    q = quote(ID)
    s = sagome(q)
    vecchio = variante == "arrugginito"
    corpo = getto(q, s)
    grana = normale_grana("n_fusione", 0.12, 6)
    if vecchio:
        fusione = materiale("fusione", (0.13, 0.075, 0.05), 0.2, 0.9, grana, ruggine("t_supporto", (0.40, 0.36, 0.33), (0.37, 0.21, 0.13), 0.7, 21))
        lucido = materiale("lavorato", (0.25, 0.13, 0.07), 0.3, 0.85)
    else:
        fusione = materiale("fusione", (0.42, 0.42, 0.41), 0.9, 0.55, grana)
        lucido = materiale("lavorato", (0.64, 0.64, 0.65), 1.0, 0.32)
    vesti(corpo, fusione)
    lavora(corpo, q, s, lucido)
    chiudi(corpo)
    uv_cubica(corpo)
    corpo.name = ID
    rifinisci(corpo, 40)
    return corpo


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
