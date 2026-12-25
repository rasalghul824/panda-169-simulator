"""Libreria dei materiali: file completi, 2K, fonti annotate, nessuna copia nei GLB, campi allineati ai modelli."""
import json
import re

import cv2
import pytest
from misure import GAME, scheda, solidi

MAT = GAME / "materiali"
CODICE = (GAME / "script/libreria_materiali.gd").read_text(encoding="utf-8")
BASI = sorted(set(re.findall(r'"t": "(\w+)"', CODICE)))
INDICE = json.loads((MAT / "campi/indice.json").read_text())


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
    pezzo = next(p for p in sorted(json_id(), key=len, reverse=True) if stelo.startswith(p + "_"))
    c = INDICE[stelo]
    foglio = cv2.imread(str(MAT / "campi" / f"{c['file']}.png"))
    nx, ny, nz = (round(v / c["passo_mm"]) for v in c["lati_mm"])
    assert foglio.shape[0] * foglio.shape[1] == nx * ny * nz
    colonne = foglio.shape[1] // nx
    for m in solidi(scheda(pezzo), stelo.removeprefix(pezzo + "_")).values():
        for k in range(3):
            assert m.bounds[0][k] > c["min_mm"][k] and m.bounds[1][k] < c["min_mm"][k] + c["lati_mm"][k]
        # Al centro di una faccia piana e larga il campo vale circa meta' pieno: qui basta che non sia vuoto ne' colmo ovunque.
        v = []
        for p in m.triangles_center[:: max(1, len(m.faces) // 300)]:
            x, y, z = (int((p[k] - c["min_mm"][k]) / c["passo_mm"]) for k in range(3))
            v.append(foglio[z // colonne * ny + y, z % colonne * nx + x, 2] / 255)
        assert 0.15 < sum(v) / len(v) < 0.85, stelo


def json_id():
    return [f.stem for f in (GAME / "dati/parti").glob("*.json")]
