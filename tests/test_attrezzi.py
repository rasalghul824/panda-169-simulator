"""Cassetta degli attrezzi: ogni modello ha le misure della sua voce, e ogni vite dell'auto ha un attrezzo che la prende."""
import json
import re

import numpy as np
import pytest
import trimesh
from misure import GAME

DATI = json.loads((GAME / "dati/attrezzi.json").read_text(encoding="utf-8"))
A = DATI["attrezzi"]
LAVORI = json.loads((GAME / "dati/lavori.json").read_text(encoding="utf-8"))
VITI = [p.stem for p in sorted((GAME / "dati/parti").glob("*.json")) if re.match(r"vite_|dado_|bullone_|candela$|tappo_(coppa|cambio|scatto)|sonda_|raccordo_", p.stem)]


@pytest.fixture(scope="module")
def modelli():
    """{nome: mesh in mm}, y = asse della vite."""
    scena = trimesh.load(GAME / "modelli/attrezzi.glb")
    out = {}
    for n in scena.graph.nodes_geometry:
        t, g = scena.graph[n]
        m = scena.geometry[g].copy()
        m.apply_transform(t)
        m.apply_scale(1000)
        nome = n
        while nome not in A and scena.graph.transforms.parents.get(nome) not in (None, scena.graph.base_frame):
            nome = scena.graph.transforms.parents[nome]     # un pezzo con piu' materiali e' diviso in figli
        out.setdefault(nome, []).append(m)
    return {k: trimesh.util.concatenate(v) for k, v in out.items()}


def quote(i):
    return {k: v["valore"] for k, v in A[i]["quote"].items()}


def test_ci_sono_tutti(modelli):
    assert len(A) > 130 and {i for i, v in A.items() if v["famiglia"] != "mani"} <= {n for n in modelli if n in A}
    for i, v in A.items():
        assert v["nome"] and len(v["testo"]) > 30, i
        for q in v["quote"].values():
            assert q["stato"] in ("catalogo", "stimato", "da_confermare") and (q["stato"] != "catalogo" or q["fonte"] in DATI["fonti"]), i


@pytest.mark.parametrize("i", [i for i, v in A.items() if v["famiglia"] in ("bussole", "inserti")])
def test_bussole(i, modelli):
    q, m = quote(i), modelli[i]
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0, abs=0.05) and hi[1] == pytest.approx(q["lunghezza"], abs=0.05)
    assert hi[0] - lo[0] == pytest.approx(max(q["bocca"], q["coda"]) if A[i]["famiglia"] == "bussole" else q["coda"], abs=0.3)
    tipo, mis = A[i]["impronta"]
    if tipo == "esagono" and not A[i].get("cava"):  # la chiave misura tra le facce: il raggio minimo dentro la bocca
        bocca = m.vertices[(m.vertices[:, 1] < 1.0)]
        r = np.hypot(bocca[:, 0], bocca[:, 2])
        assert r.min() == pytest.approx((mis + 0.15) / 2, rel=0.16)
        assert mis * 1.155 < q["bocca"], "la parete deve restare fuori dagli spigoli"


@pytest.mark.parametrize("i", [i for i, v in A.items() if v["famiglia"] == "leve" and i not in ("giravite_14", "avvitatore")])
def test_leve(i, modelli):
    lo, hi = modelli[i].bounds
    assert hi[0] - lo[0] == pytest.approx(quote(i)["lunghezza"], abs=16)
    assert lo[1] < -6, "il quadro sporge sotto"


@pytest.mark.parametrize("i", [i for i, v in A.items() if v["famiglia"] == "chiavi" and i != "chiave_raccordi" and v["impronta"][0] == "esagono"])
def test_chiavi(i, modelli):
    lo, hi = modelli[i].bounds
    assert hi[0] - lo[0] == pytest.approx(quote(i)["lunghezza"], rel=0.08)


def test_ogni_vite_ha_il_suo_attrezzo():
    ha = {tuple(v["impronta"]) for v in A.values() if "impronta" in v}
    for i in VITI:
        q = json.loads((GAME / f"dati/parti/{i}.json").read_text(encoding="utf-8"))["quote"]
        if "impronta" in q:
            vuole = ("torx", q["impronta"]["valore"])
        elif "chiave" in q:
            vuole = ("brugola" if i == "tappo_scatto" else "esagono", q["chiave"]["valore"])
        elif "chiave_esagonale" in q:
            vuole = ("brugola", q["chiave_esagonale"]["valore"])
        else:
            continue
        assert vuole in ha, (i, vuole)
    for c in LAVORI["contrasto"].values():
        assert tuple(c) in ha


def test_dinamometriche_senza_buchi():
    campi = sorted(v["dinamometrica"] for v in A.values() if "dinamometrica" in v)
    assert campi[0][0] == 5 and campi[-1][1] == 340 and all(b[0] <= a[1] for a, b in zip(campi, campi[1:]))


def test_lavori():
    parti = {p.stem for p in (GAME / "dati/parti").glob("*.json")}
    for passi in LAVORI["speciali"].values():
        for su_giu in passi.values():
            assert len(su_giu) == 2 and all(x == "" or x in A for x in su_giu)
    for k in ("contrasto", "candele", "sonde", "raccordi", "ordine", "angoli", "no_avvitatore", "da_buttare", "usuali"):
        assert set(LAVORI[k]) <= parti, k
