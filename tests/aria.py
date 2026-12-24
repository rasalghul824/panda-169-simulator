"""Filtro aria e riscaldamento montati e in moto: posizioni da game/dati/aria.json (scritto da blender/aria.py). Coordinate dell'auto, mm. Stessi conti di game/script/aria.gd: cambiarli insieme."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from cambio import solido
from misure import GAME, scheda, solidi
from motore import sede

DATI = json.loads((GAME / "dati/aria.json").read_text(encoding="utf-8"))
SEDI = {v["nome"]: v for v in DATI["sedi"]}
MOTI = DATI["moti"]
IDS = sorted({v["id"] for v in SEDI.values()} - {"fascetta_media"})     # quella e' del gruppo raffreddamento
S = {i: scheda(i) for i in [*IDS, "fascetta_media"]}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}


@lru_cache(None)
def mesh(id_, variante=0):
    """{materiale: Trimesh}"""
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(variante, len(v) - 1)])


@lru_cache(None)
def corpi(id_, variante=0):
    return {k: solido(m) for k, m in mesh(id_, variante).items()}


def gira(gradi, su, z):
    """Attorno a un asse lungo y: positiva = la parte bassa va in avanti."""
    return trimesh.transformations.rotation_matrix(np.radians(gradi), [0, 1, 0], [-su, 0, z])


def moto(nome, temperatura=0.0, direzione=0.0, ricircolo=0.0, giro=0.0):
    """Matrice che porta un pezzo dalla sede alla posizione. temperatura 0 = freddo, 1 = caldo; direzione 0 = bocchette, 1 = piedi, 2 = parabrezza; giro in gradi."""
    perni, corse = MOTI["perni"], MOTI["corse"]
    if nome.startswith("sportello_miscela"):
        return gira(corse["miscela"] * temperatura, *perni["miscela"])
    if nome == "sportelli_aria alto":           # sdraiato chiude il parabrezza, appeso chiude le bocchette
        return gira(-corse["alto"] * min(1.0, max(0.0, direzione - 1.0)), *perni["alto"])
    if nome == "sportelli_aria piedi":
        return gira(corse["piedi"] * max(0.0, 1.0 - abs(direzione - 1.0)), *perni["piedi"])
    if nome == "sportelli_aria ricircolo":      # disegnato chiuso verso fuori
        return gira(-corse["ricircolo"] * (1.0 - ricircolo), *perni["ricircolo"])
    if nome in ("ventola_abitacolo girante",):
        return trimesh.transformations.rotation_matrix(np.radians(giro), [0, 1, 0], [-MOTI["asse_ventola"][0], 0, MOTI["asse_ventola"][1]])
    return np.eye(4)


def montati(variante=0, **stato):
    """{nome materiale: Manifold}"""
    out = {}
    for n, v in SEDI.items():
        for k, m in corpi(v["id"], variante).items():
            nome = f"{n} {k}"
            out[nome] = m.transform((moto(nome, **stato) @ sede(v))[:3])
    return out
