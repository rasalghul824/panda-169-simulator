"""Raffreddamento montato: posizioni e soglie da game/dati/raffreddamento.json (scritto da blender/raffreddamento.py), gli stessi conti di game/script/raffreddamento.gd.

Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro. Temperature in gradi centigradi.
"""
import json
from functools import lru_cache

import numpy as np
from cambio import solido
from misure import GAME, insieme, scheda, solidi
from motore import sede

DATI = json.loads((GAME / "dati/raffreddamento.json").read_text(encoding="utf-8"))
MOTI, SOGLIE = DATI["moti"], DATI["moti"]["soglie"]
LINEE = {k: np.array(v, float) for k, v in DATI["linee"].items()}
SEDI = {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
FREDDO = 20.0


def apertura(t):
    """Quanto e' aperto il termostato, 0-1."""
    return float(np.clip((t - SOGLIE["apre"]) / (SOGLIE["aperto"] - SOGLIE["apre"]), 0, 1))


def salita(t):
    """Di quanti mm sale il livello: il liquido di tutto l'impianto si dilata dentro la vaschetta."""
    return MOTI["litri"] * 1e6 * MOTI["dilatazione"] * (t - FREDDO) / MOTI["area_vaschetta"]


def pezzi(id_, variante):
    """{materiale: solido}. La crosta e' una macchia dipinta sulla vaschetta laterale: insieme sono un solido solo."""
    s = solidi(S[id_], variante)
    if "crosta" in s:
        s["vaschette"] = insieme(s, "vaschette", "crosta")
        del s["crosta"]
    return s


@lru_cache(None)
def _manifold(id_, variante, materiale):
    return solido(pezzi(id_, list(S[id_]["varianti"])[variante])[materiale])


def montati(variante=0):
    """{nome materiale: Manifold}. Il liquido tocca la vaschetta per forza: resta fuori."""
    out = {}
    for n, v in SEDI.items():
        k = min(variante, len(S[v["id"]]["varianti"]) - 1)
        for m in pezzi(v["id"], list(S[v["id"]]["varianti"])[k]):
            if not m.startswith("liquido"):
                out[f"{n} {m}"] = _manifold(v["id"], k, m).transform(sede(v)[:3])
    return out
