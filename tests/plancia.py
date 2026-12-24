"""Plancia montata: posizioni da game/dati/plancia.json (scritto da blender/plancia.py). Coordinate dell'auto, mm. Stessi conti di game/script/plancia.gd: cambiarli insieme."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from cambio import solido
from misure import GAME, scheda, solidi
from motore import sede
from sterzo import specchia

DATI = json.loads((GAME / "dati/plancia.json").read_text(encoding="utf-8"))
SEDI = {v["nome"]: v for v in DATI["sedi"]}
MOTI = DATI["moti"]
IDS = sorted({v["id"] for v in SEDI.values()})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}


@lru_cache(None)
def mesh(id_, variante=0):
    """{materiale: Trimesh}"""
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(variante, len(v) - 1)])


def moto(nome, cassetto=0.0, bocchette=0.0):
    """Matrice nelle coordinate dell'auto. cassetto 0 = chiuso, 1 = aperto; bocchette 0-1 = mezzo giro."""
    if nome == "cassetto_plancia sportello":
        su, z = MOTI["cerniera"]
        return trimesh.transformations.rotation_matrix(np.radians(MOTI["corsa_cassetto"] * cassetto), [0, 1, 0], [-su, 0, z])
    if nome.startswith("bocchetta_plancia") and nome.endswith("alette"):
        p = SEDI[nome.rsplit(" ", 1)[0]]["p"]
        return trimesh.transformations.rotation_matrix(np.radians(MOTI["corsa_bocchette"] * bocchette), [0, 0, 1], p)
    return np.eye(4)


def montati(variante=0, **stato):
    """{nome materiale: Manifold}"""
    out = {}
    for n, v in SEDI.items():
        for k, m in mesh(v["id"], variante).items():
            nome = f"{n} {k}"
            m = m.copy().apply_transform(moto(nome, **stato) @ sede(v))
            out[nome] = solido(specchia(m) if v.get("specchio") else m)
    return out
