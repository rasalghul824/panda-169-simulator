"""Regole valide per TUTTE le parti: ogni quota dichiara unita', stato e origine."""
import json
from pathlib import Path

import pytest

GAME = Path(__file__).resolve().parent.parent / "game"
PARTI = sorted((GAME / "dati" / "parti").glob("*.json"))
STATI = {"misurato", "catalogo", "da_foto", "stimato", "da_confermare"}


@pytest.mark.parametrize("f", PARTI, ids=lambda f: f.stem)
def test_scheda(f):
    d = json.loads(f.read_text(encoding="utf-8"))
    assert d["id"] == f.stem
    for nome, q in {**d["quote"], **d["serraggi"]}.items():
        assert q["stato"] in STATI, nome
        assert "unita" in q and q["valore"] > 0, nome
        if q["stato"] in ("catalogo", "da_foto"):
            assert q["fonte"] in d["fonti"], nome
        else:
            assert q.get("nota") or q.get("fonte"), f"{nome}: spiegare l'origine"
    for v in d["varianti"].values():
        assert (GAME / v["modello"].removeprefix("res://")).exists()
