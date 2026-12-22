"""Misura il GLB esportato (non lo script) e lo confronta con la scheda."""
import json
from pathlib import Path

import numpy as np
import pytest
import trimesh

GAME = Path(__file__).resolve().parent.parent / "game"
D = json.loads((GAME / "dati/parti/disco_freno_ant.json").read_text(encoding="utf-8"))
Q = {k: v["valore"] for k, v in D["quote"].items()}


def carica(variante):
    m = trimesh.load(GAME / D["varianti"][variante]["modello"].removeprefix("res://"), force="mesh")
    m.apply_scale(1000)
    m.merge_vertices(merge_tex=True, merge_norm=True)
    return m  # asse = Y, come in Godot


@pytest.fixture(scope="module", params=list(D["varianti"]))
def var(request):
    return request.param, carica(request.param)


def spessore_a(m, r, ang=0.3):
    o = [[r * np.cos(ang), 100, r * np.sin(ang)]]
    y = m.ray.intersects_location(o, [[0, -1, 0]])[0][:, 1]
    return y.max() - y.min()


def fori(m):
    z = Q["altezza_totale"] - Q["spessore_flangia"] / 2
    sez = m.section([0, 1, 0], [0, z, 0])
    out = []
    for c in sez.discrete:
        p = c[:-1][:, [0, 2]]
        centro = (p.max(0) + p.min(0)) / 2
        out.append((np.hypot(*centro), 2 * np.hypot(*(p - centro).T).max(), np.degrees(np.arctan2(centro[1], centro[0])) % 360))
    return out


def test_solido_chiuso(var):
    m = var[1]
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert len(m.split()) == 1


def test_ingombri(var):
    assert var[1].extents == pytest.approx([Q["diametro_esterno"], Q["altezza_totale"], Q["diametro_esterno"]], abs=0.02)


def test_spessore_pista(var):
    nome, m = var
    for r in (82, 98, 115):
        assert spessore_a(m, r) == pytest.approx(D["varianti"][nome]["spessore"], abs=0.02)


def test_bordo_non_consumato(var):
    for r in (75, 119.2):  # la pastiglia non arriva qui
        assert spessore_a(var[1], r) == pytest.approx(Q["spessore_nuovo"], abs=0.02)


def test_centraggio_e_fori(var):
    f = fori(var[1])
    bulloni = [x for x in f if abs(x[1] - Q["diametro_fori_bulloni"]) < 0.05]
    fissaggio = [x for x in f if abs(x[1] - Q["diametro_fori_fissaggio"]) < 0.05]
    centro = [x for x in f if abs(x[1] - Q["diametro_centraggio"]) < 0.05]
    assert (len(bulloni), len(fissaggio), len(centro), len(f)) == (4, 2, 1, 8)  # 8 = i fori + il contorno
    for x in bulloni + fissaggio:
        assert 2 * x[0] == pytest.approx(Q["interasse_fori"], abs=0.05)
    ab = sorted(x[2] for x in bulloni)
    assert np.diff(ab) == pytest.approx([90] * 3, abs=0.1)
    for x in fissaggio:
        assert min(abs((x[2] - b + 180) % 360 - 180) for b in ab) == pytest.approx(45, abs=0.1)


def test_diametro_interno_campana(var):
    sez = var[1].section([0, 1, 0], [0, 20, 0])
    d = sorted(2 * np.hypot(c[:, 0], c[:, 2]).max() for c in sez.discrete)
    assert d == pytest.approx([Q["diametro_interno_campana"], Q["diametro_esterno_campana"]], abs=0.05)


def test_massa_come_catalogo():
    kg = carica("nuovo").volume * 1e-9 * D["materiale"]["densita_kg_m3"]
    lo, hi = D["massa_catalogo_kg"]
    assert lo * 0.98 <= kg <= hi * 1.02, f"{kg:.3f} kg"


def test_massa_usurato_minore():
    assert carica("usurato").volume < carica("nuovo").volume


def test_leggero_per_il_gioco(var):
    assert len(var[1].faces) < 15000
