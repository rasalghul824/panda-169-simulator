"""Il motore montato e in moto: posizioni da game/dati/motore.json (scritto da blender/motore.py), gli stessi conti di game/script/motore.gd.

Sistema del motore, mm: x = basso, y = distribuzione, z = indietro. Angoli di manovella in gradi, orari visti dalla distribuzione.
"""
import json
from functools import lru_cache

import manifold3d
import numpy as np
import trimesh
from misure import GAME, insieme, scheda, solidi

DATI = json.loads((GAME / "dati/motore.json").read_text(encoding="utf-8"))
MOTI, SEDI = DATI["moti"], {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
R, T = trimesh.transformations.rotation_matrix, trimesh.transformations.translation_matrix
RAPPORTI = MOTI["rapporti"]
# Materiali che si muovono rispetto al resto del pezzo.
MOBILI = {"pompa_acqua": ("puleggia", "girante"), "tenditore": ("rullo",), "alternatore": ("puleggia", "tacca"), "pompa_olio": ("rotore_interno", "rotore_esterno")}
CON_ALBERO = ("albero_motore", "volano", "vite_volano", "ingranaggio_albero_motore", "vite_ingranaggio", "puleggia_albero_motore", "vite_puleggia")
CON_CAMME = ("albero_camme", "puleggia_camme", "vite_puleggia_camme")


def orario(gradi, su=0.0, indietro=0.0):
    """Rotazione oraria vista dalla distribuzione, attorno a un asse parallelo all'albero."""
    return R(-np.radians(gradi), [0, 1, 0], [-su, 0, indietro])


def sede(v):
    m = np.eye(4)
    if "base" in v:
        m[:3, :3] = np.array(v["base"]).T
    m[:3, 3] = v["p"]
    return m


def spinotto(gradi):
    r, b, a = MOTI["manovella"], MOTI["biella"], np.radians(gradi)
    return r * np.cos(a) + np.sqrt(b * b - (r * np.sin(a)) ** 2)


def alzata(gradi, valvola):
    """Corsa della valvola: camma meno gioco, mai negativa."""
    d = ((gradi - MOTI["valvole"][valvola] + 360) % 720 - 360) / 2 / MOTI["semidurata_camma"]
    return max(0.0, (MOTI["alzata"] * (1 - d * d) ** 2 if abs(d) < 1 else 0.0) - MOTI["gioco"][valvola[0]])


def dove(nome, gradi, materiale=None):
    """Posizione del pezzo (o di un suo materiale mobile) con l'albero girato di tanti gradi."""
    v = SEDI[nome]
    i, m = v["id"], sede(v)
    if i in CON_ALBERO:
        return orario(gradi) @ m
    if i in CON_CAMME:
        return orario(gradi * RAPPORTI["camme"], MOTI["asse_camme"]) @ m
    if materiale == "rullo":
        return orario(gradi * RAPPORTI["tenditore"], *MOTI["tenditore"]) @ m
    if i == "pompa_acqua" and materiale:
        return orario(gradi * RAPPORTI["pompa"], *MOTI["pompa"]) @ m
    if i == "alternatore" and materiale:
        return orario(gradi * RAPPORTI["alternatore"], *MOTI["alternatore"]) @ m
    if materiale == "rotore_interno":
        return orario(gradi) @ m
    if materiale == "rotore_esterno":
        return orario(gradi * Q[i]["denti_interni"] / Q[i]["denti_esterni"], -2.6) @ m
    if i in ("pistone", "fasce_pistone"):
        c = int(nome.split()[1])
        return T([-(spinotto(gradi + MOTI["fase_cilindri"][c]) - spinotto(MOTI["fase_cilindri"][c])), 0, 0]) @ m
    if i in ("biella", "vite_biella", "semicuscinetto_biella"):
        c = int(nome.split()[2 if i == "semicuscinetto_biella" else 1])
        a, a0 = np.radians(gradi + MOTI["fase_cilindri"][c]), np.radians(MOTI["fase_cilindri"][c])
        r = MOTI["manovella"]
        perno, p0 = np.array([-r * np.cos(a), 0, -r * np.sin(a)]), np.array([-r * np.cos(a0), 0, 0])
        piega = -np.degrees(np.arcsin(r * np.sin(a) / MOTI["biella"]))
        return T(perno) @ orario(piega) @ T(-p0) @ m
    if i in ("valvola_aspirazione", "valvola_scarico", "punteria", "piattello_valvola"):
        return T([alzata(gradi, nome.split()[1]), 0, 0]) @ m
    if i == "molla_valvola":
        h = Q[i]["lunghezza_montata"]
        k = np.eye(4)
        k[0, 0] = (h - alzata(gradi, nome.split()[1])) / h
        return m @ k
    return m


@lru_cache(None)
def corpi(id_, variante=0):
    """{materiale mobile o None: solido} di un pezzo."""
    s = solidi(S[id_], list(S[id_]["varianti"])[variante])
    mobili = MOBILI.get(id_, ())
    fermo = [k for k in s if k not in mobili]
    return {None: insieme(s, *fermo), **{k: s[k] for k in mobili}}


@lru_cache(None)
def _manifold(id_, materiale):
    m = corpi(id_)[materiale]
    return manifold3d.Manifold(manifold3d.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


def montati(gradi=0.0, solo=None):
    """{nome: Manifold} di tutto il motore a un certo angolo. solo = filtro sull'id."""
    out = {}
    for n, v in SEDI.items():
        if solo and v["id"] not in solo:
            continue
        for k in corpi(v["id"]):
            out[n + (f" {k}" if k else "")] = _manifold(v["id"], k).transform(dove(n, gradi, k)[:3])
    return out


def urti(a, b=None, soglia=0.5):
    """{coppia: mm3} dei solidi che si compenetrano. Senza b: tutti contro tutti."""
    nomi, out = list(a), {}
    scatole = {n: np.array(m.bounding_box()) for n, m in {**a, **(b or {})}.items()}
    coppie = ((x, y) for i, x in enumerate(nomi) for y in nomi[i + 1:]) if b is None else ((x, y) for x in a for y in b)
    for x, y in coppie:
        p, q = scatole[x], scatole[y]
        if (p[:3] < q[3:]).all() and (q[:3] < p[3:]).all():
            v = (a[x] ^ (b or a)[y]).volume()
            if v > soglia:
                out[x, y] = round(v, 1)
    return out
