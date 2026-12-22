"""Strumenti di misura condivisi: leggono i GLB esportati, in mm, con gli assi di Godot (Y = asse del pezzo)."""
import json
from pathlib import Path

import trimesh

GAME = Path(__file__).resolve().parent.parent / "game"


def scheda(id_parte):
    return json.loads((GAME / "dati/parti" / f"{id_parte}.json").read_text(encoding="utf-8"))


def solidi(d, variante):
    """{nome materiale: mesh}, un solido chiuso per ogni materiale."""
    scena = trimesh.load(GAME / d["varianti"][variante]["modello"].removeprefix("res://"))
    out = {}
    for nodo in scena.graph.nodes_geometry:
        t, g = scena.graph[nodo]
        m = scena.geometry[g].copy()
        nome = m.visual.material.name
        m.apply_transform(t)
        m.apply_scale(1000)
        m.merge_vertices(merge_tex=True, merge_norm=True)
        out[nome] = m
    return out
