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


def insieme(solidi_, *nomi):
    """Un solido solo dai pezzi di superficie che hanno materiali diversi (getto e lavorazioni)."""
    m = trimesh.util.concatenate([trimesh.Trimesh(solidi_[n].vertices, solidi_[n].faces) for n in nomi])
    m.merge_vertices()
    return m


def compenetrazione(a, b):
    """Volume in mm3 occupato da entrambi i solidi."""
    r = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if r.is_empty else abs(r.volume)
