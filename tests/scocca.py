"""Scocca anteriore e pianale montati: posizioni da game/dati/scocca.json (scritto da blender/scocca.py). Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from cambio import solido
from misure import GAME, scheda, solidi
from motore import sede
from sterzo import specchia

SEDI = {v["nome"]: v for v in json.loads((GAME / "dati/scocca.json").read_text(encoding="utf-8"))["sedi"]}
IDS = sorted({v["id"] for v in SEDI.values()})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}


@lru_cache(None)
def pezzo(id_, variante=0, sinistra=False):
    """Il solido unico del pezzo. A sinistra si usa modello_sx, quando c'e'."""
    v = list(S[id_]["varianti"].values())
    v = v[min(variante, len(v) - 1)]
    s = solidi({"varianti": {"x": {"modello": v.get("modello_sx", v["modello"]) if sinistra else v["modello"]}}}, "x")
    assert len(s) == 1, id_
    return next(iter(s.values()))


def montati(variante=0):
    """{nome: Manifold}"""
    out = {}
    for n, v in SEDI.items():
        sx = v.get("specchio", False)
        m = pezzo(v["id"], variante, sx).copy().apply_transform(sede(v))
        out[n] = solido(specchia(m) if sx else m)
    return out


def ruota_sterzata(gradi):
    """Ingombro della gomma sinistra sterzata: cilindro pieno, attorno al centro ruota."""
    g = solidi(scheda("pneumatico_ant"), "nuovo")
    b = np.array([m.bounds for m in g.values()])
    largo, r = b[:, 1, 1].max() - b[:, 0, 1].min(), b[:, 1, 0].max()
    c = trimesh.creation.cylinder(r - 6, largo, sections=96)        # la spalla e' tonda
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    c.apply_transform(trimesh.transformations.rotation_matrix(np.radians(gradi), [1, 0, 0]))
    c.apply_translation([0, 40 + (b[:, 1, 1].max() + b[:, 0, 1].min()) / 2, 0])
    return c
