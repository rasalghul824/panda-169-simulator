"""Casi difficili: due guasti insieme restano tutti e due visibili, quelli che vanno e vengono si possono far comparire."""
import json

import pytest
from misure import GAME
from paziente import DATI, Paziente

CASI = json.loads((GAME / "dati/casi.json").read_text(encoding="utf-8"))
GUASTI = {g["id"]: g for g in DATI["guasti"]}
DOPPI = [c for c in CASI["casi"] if "guasti" in c]
VANNO = [c for c in CASI["casi"] if "guasto" in c]
SANA = Paziente()


def anormali(quale):
    p = Paziente(quale)
    return {d["id"] for d in DATI["prove"] if (r := p.prova(d["id"])) != SANA.prova(d["id"]) and "Non si può" not in r}


@pytest.mark.parametrize("c", DOPPI, ids=lambda c: c["id"])
def test_due_insieme(c):
    a, b = (GUASTI[i] for i in c["guasti"])
    assert a["colpevole"] != b["colpevole"] and set(c["dopo"]) == set(c["guasti"])
    assert not set(a.get("p", {})) & set(b.get("p", {})), "uno coprirebbe l'altro"
    assert set(a.get("esiti", {})) & set(b.get("esiti", {})) <= {"strada"}, "solo in strada si sentono insieme"
    insieme = anormali("+".join(c["guasti"]))
    viste = [set(g["chiave"]) & insieme for g in (a, b)]
    assert all(viste) or c["id"] == "batteria_alternatore", "tutti e due si devono poter trovare subito"
    for g in (a, b):        # riparato l'altro, questo si trova come sempre
        assert set(g["chiave"]) <= anormali(g["id"])


def test_batteria_nasconde_alternatore():
    p = Paziente("batteria_scarica+alternatore")
    assert not p.metti("minimo").acceso and "Non si può" in p.prova("ricarica"), "finche' non parte la ricarica non si misura"
    assert Paziente("alternatore").metti("minimo").acceso


@pytest.mark.parametrize("c", VANNO, ids=lambda c: c["id"])
def test_va_e_viene(c):
    g = GUASTI[c["guasto"]]
    assert c["quando"] in {p["id"] for p in CASI["prove"]} - {"raffredda"}
    codici = Paziente(g["id"]).codici() + Paziente(g["id"]).altre_centraline()
    assert not c["memoria"] or codici, "se lascia memoria ci dev'essere un errore"
    assert c["memoria"] == ("quadro" in c)
    assert set(g["chiave"]) <= anormali(g["id"])


def test_testi():
    assert len({c["id"] for c in CASI["casi"]}) == len(CASI["casi"]) >= 14
    for c in CASI["casi"]:
        assert len(c["sintomo"]) > 20 and len(c["spiegazione"]) > 100, c["id"]
