"""Libreria dei materiali: file completi, 2K, fonti annotate, nessuna copia nei GLB, campi allineati ai modelli."""
import json
import re
import sys
from pathlib import Path

import cv2
import pytest
import trimesh
from misure import GAME, scheda, solidi_di

sys.path.append(str(GAME.parent / "strumenti"))
from campi import SENZA, libreria  # noqa: E402

MAT = GAME / "materiali"
CODICE = (GAME / "script/libreria_materiali.gd").read_text(encoding="utf-8")
BASI = sorted(set(re.findall(r'"t": "(\w+)"', CODICE)))
INDICE = json.loads((MAT / "campi/indice.json").read_text())


def _attrezzi():
    """Oggetti di attrezzi.glb, uniti anche se hanno piu' materiali."""
    scena, parti = trimesh.load(GAME / "modelli/attrezzi.glb"), {}
    for nodo in scena.graph.nodes_geometry:
        padre = scena.graph.transforms.parents.get(nodo)
        parti.setdefault(nodo if padre in (None, scena.graph.base_frame) else padre, []).append(scena.geometry[scena.graph[nodo][1]])
    return {n: trimesh.util.concatenate([trimesh.Trimesh(p.vertices, p.faces, process=False) for p in ps]) for n, ps in parti.items()}


ATTREZZI = _attrezzi()


@pytest.mark.parametrize("nome", [*BASI, "ruggine", "cemento"])
def test_mappe_complete_2k(nome):
    for tipo in ("colore", "orm", "normale"):
        a = cv2.imread(str(MAT / "texture" / f"{nome}_{tipo}.jpg"))
        assert a is not None and a.shape == (2048, 2048, 3), (nome, tipo)


def test_fonti_annotate():
    fonti = (MAT / "FONTI.md").read_text(encoding="utf-8")
    for f in (MAT / "texture").glob("*.*"):
        if f.suffix != ".import":
            assert f"`{f.stem.rsplit('_', 1)[0]}`" in fonti, f.name
    assert "CC0" in fonti and "officina.hdr" in fonti


def test_importate_con_mipmap():
    for f in (MAT / "texture").glob("*.import"):
        assert "mipmaps/generate=true" in f.read_text(), f.name


@pytest.mark.parametrize("stelo", sorted(INDICE))
def test_campo_attorno_al_modello(stelo):
    """Se cambia la forma di un pezzo il suo campo va rifatto: strumenti/campi.py."""
    c = INDICE[stelo]
    foglio = cv2.imread(str(MAT / "campi" / f"{c['file']}.png"))
    nx, ny, nz = (round(v / c["passo_mm"]) for v in c["lati_mm"])
    assert foglio.shape[0] * foglio.shape[1] == nx * ny * nz
    colonne = foglio.shape[1] // nx
    if stelo.startswith("attrezzo_"):
        m = ATTREZZI[stelo.removeprefix("attrezzo_")]
        solidi = [trimesh.Trimesh(m.vertices * 1000, m.faces, process=False)]
    else:
        solidi = solidi_di(GAME / "modelli" / f"{stelo}.glb").values()
    for m in solidi:
        for k in range(3):
            assert m.bounds[0][k] > c["min_mm"][k] and m.bounds[1][k] < c["min_mm"][k] + c["lati_mm"][k]
        # Al centro di una faccia piana e larga il campo vale circa meta' pieno: qui basta che non sia vuoto ne' colmo ovunque.
        v = []
        for p in m.triangles_center[:: max(1, len(m.faces) // 300)]:
            x, y, z = (int((p[k] - c["min_mm"][k]) / c["passo_mm"]) for k in range(3))
            v.append(foglio[z // colonne * ny + y, z % colonne * nx + x, 2] / 255)
        assert 0.15 < sum(v) / len(v) < 0.95, stelo


def test_ogni_pezzo_della_libreria_ha_i_suoi_campi():
    attesi = {Path(v[k]).stem for p in libreria() if "".join(p) not in SENZA for v in scheda("".join(p))["varianti"].values() for k in ("modello", "modello_sx") if k in v}
    assert attesi | {f"attrezzo_{n}" for n in ATTREZZI} == set(INDICE)


def test_ogni_scheda_sta_in_un_gruppo_della_grafica():
    """Nessun pezzo puo' restare fuori dal lavoro sull'estetica."""
    from grafica_mancante import attrezzi, stato
    in_elenco = [i for _, tutti, _ in stato().values() for i in tutti]
    assert sorted(in_elenco) == sorted(f.stem for f in (GAME / "dati/parti").glob("*.json"))
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11):
        assert stato()[n][2] == [], f"il gruppo {n} e' finito"
    assert attrezzi()[1] == [], "ogni colore degli attrezzi ha la sua ricetta"
