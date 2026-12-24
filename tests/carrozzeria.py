"""Carrozzeria anteriore montata e in moto: posizioni da game/dati/carrozzeria.json (scritto da blender/carrozzeria.py). Coordinate dell'auto, mm. Stessi conti di game/script/carrozzeria.gd: cambiarli insieme."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from elettrico import manifold, sede
from misure import GAME, scheda, solidi

DATI = json.loads((GAME / "dati/carrozzeria.json").read_text(encoding="utf-8"))
SEDI = {v["nome"]: v for v in DATI["sedi"]}
MOTI = DATI["moti"]
IDS = sorted({v["id"] for v in SEDI.values()})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
gira = trimesh.transformations.rotation_matrix


@lru_cache(None)
def mesh(id_, variante=0):
    """{materiale: Trimesh}, lato destro."""
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(variante, len(v) - 1)])


@lru_cache(None)
def corpi(id_, variante=0):
    return {k: manifold(m) for k, m in mesh(id_, variante).items()}


def col_cofano(nome):
    """Pezzi che si alzano col cofano."""
    return nome.startswith(("cofano_ant", "tampone_cofano", "vite_cerniera_m8 cofano")) or (nome.startswith("cerniera_cofano") and nome.endswith("braccio"))


def giro_scrocco(alzato):
    """Gradi della forchetta: segue la barra dello scontrino che sale, poi resta aperta."""
    p, c = np.array([*MOTI["scontrino"], 1.0]), MOTI["perno_scrocco"]
    q = gira(np.radians(MOTI["apertura"] * alzato), [0, 1, 0], MOTI["perno_cofano"]) @ p
    return max(MOTI["giro_scrocco"], -np.degrees(np.arctan2(p[0] - q[0], c[1] - p[1])))


def moto(nome, alzato=0.0, asta=0.0, sicura=0.0):
    """Matrice che porta un pezzo dalla sede alla posizione. alzato: 0-1 dell'apertura; gli altri 0-1."""
    if col_cofano(nome):
        return gira(np.radians(MOTI["apertura"] * alzato), [0, 1, 0], MOTI["perno_cofano"])
    if nome.startswith("asta_cofano"):
        return gira(np.radians(MOTI["alzata_asta"] * asta), [0, 1, 0], MOTI["perno_asta"])
    if nome.endswith("forchetta"):
        return gira(np.radians(giro_scrocco(alzato)), [0, 0, 1], MOTI["perno_scrocco"])
    if nome.endswith("sicura"):
        return gira(np.radians(MOTI["giro_sicura"] * sicura), [0, 0, 1], MOTI["perno_sicura"])
    return np.eye(4)


def montati(variante=0, **stato):
    """{nome materiale: Manifold}"""
    out = {}
    for n, v in SEDI.items():
        for k, m in corpi(v["id"], variante).items():
            nome = f"{n} {k}"
            out[nome] = m.transform((moto(nome, **stato) @ sede(v))[:3])
    return out
