"""Impianto di scarico montato e col motore che dondola: posizioni da game/dati/scarico.json (scritto da blender/scarico.py), gli stessi conti di game/script/scarico.gd.

Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro.
"""
import json
from functools import lru_cache

import numpy as np
import trimesh
from cambio import solido
from misure import GAME, scheda, solidi
from motore import sede
from sterzo import P

DATI = json.loads((GAME / "dati/scarico.json").read_text(encoding="utf-8"))
MOTI, SEDI = DATI["moti"], {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
R, T = trimesh.transformations.rotation_matrix, trimesh.transformations.translation_matrix
MOTORE = P["motore"]
DONDOLIO = 2.0                      # gradi: quanto il motore gira sui supporti dando gas
CON_MOTORE = ("guarnizione_scarico", "paracalore_scarico", "vite_paracalore", "fascetta_catalizzatore", "dado_scarico catalizzatore", "staffa_catalizzatore", "vite_staffa_scarico")


def dondola(gradi):
    """Il motore gira attorno all'albero; positivo = la parte bassa va indietro."""
    return R(np.radians(gradi), [0, 1, 0], MOTORE)


def peso(z):
    """Quanto una sezione del flessibile segue il motore: 1 davanti, 0 dietro, senza spigoli ai capi."""
    a, b = MOTI["flessibile"]
    t = np.clip((np.asarray(z, float) - a - 18) / (b - a - 36), 0, 1)
    return 1 - t * t * (3 - 2 * t)


def piega(m, gradi):
    """Flessibile col capo davanti spostato dal motore."""
    m = m.copy()
    w = peso(m.vertices[:, 2])[:, None]
    m.vertices = trimesh.transform_points(m.vertices, dondola(gradi)) * w + m.vertices * (1 - w)
    return m


@lru_cache(None)
def pezzi(id_, variante=0):
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(variante, len(v) - 1)])


def montati(gradi=0.0, variante=0):
    """{"nome materiale": Manifold}"""
    out = {}
    for n, v in SEDI.items():
        for k, m in pezzi(v["id"], variante).items():
            t = dondola(gradi) @ sede(v) if n.startswith(CON_MOTORE) or k == "davanti" else sede(v)
            m = piega(m, gradi) if k == "flessibile" else m.copy().apply_transform(t)
            out[f"{n} {k}"] = solido(m)
    return out
