"""Strumenti di misura condivisi: leggono i GLB esportati, in mm, con gli assi di Godot (Y = asse del pezzo)."""
import json
import struct
from pathlib import Path

import numpy as np
import trimesh

GAME = Path(__file__).resolve().parent.parent / "game"


def scheda(id_parte):
    return json.loads((GAME / "dati/parti" / f"{id_parte}.json").read_text(encoding="utf-8"))


def solidi(d, variante):
    """{nome materiale: mesh}, un solido chiuso per ogni materiale."""
    return solidi_di(GAME / d["varianti"][variante]["modello"].removeprefix("res://"))


def solidi_di(percorso):
    scena = trimesh.load(percorso)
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


def con_forma(d, variante, peso):
    """Pezzo con una sola superficie e una forma chiave (per esempio la molla), deformato di `peso` (0-1). In mm."""
    dati = (GAME / d["varianti"][variante]["modello"].removeprefix("res://")).read_bytes()
    n = struct.unpack("<I", dati[12:16])[0]
    j, binario = json.loads(dati[20:20 + n]), dati[28 + n:]
    p = j["meshes"][0]["primitives"][0]

    def leggi(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        tipo = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        colonne = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(binario, tipo, a["count"] * colonne, o).reshape(-1, colonne)

    punti = (leggi(p["attributes"]["POSITION"]) + peso * leggi(p["targets"][0]["POSITION"])) * 1000.0
    m = trimesh.Trimesh(punti, leggi(p["indices"]).reshape(-1, 3), process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True)
    return m


def insieme(solidi_, *nomi):
    """Un solido solo dai pezzi di superficie che hanno materiali diversi (getto e lavorazioni)."""
    m = trimesh.util.concatenate([trimesh.Trimesh(solidi_[n].vertices, solidi_[n].faces) for n in nomi])
    m.merge_vertices()
    return m


def compenetrazione(a, b):
    """Volume in mm3 occupato da entrambi i solidi."""
    r = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if r.is_empty else abs(r.volume)
