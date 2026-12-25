"""Diagnosi completa: ogni guasto si distingue da tutti gli altri, le prove indicate bastano a vederlo, i pezzi esistono, il gioco fa gli stessi conti."""
import json

import pytest
from circuito import DATI as SCHEMA
from misure import GAME, scheda
from paziente import DATI, Paziente

GUASTI = {g["id"]: g for g in DATI["guasti"]}
PROVE = {d["id"]: d for d in DATI["prove"]}
FERMI = {"batteria_scarica", "morsetto_ossidato", "massa_motore", "fusibile_pompa", "inerziale", "rele_iniezione", "centralina_muta", "sensore_giri", "rete_can", "cinghia_rotta"}
ATTESI = GAME / "test/attesi_diagnosi.json"


@pytest.fixture(scope="module")
def firme():
    return {g: Paziente(g).firma() for g in ["", *GUASTI]}


def test_dati():
    assert len(PROVE) == len(DATI["prove"]) and len(GUASTI) == len(DATI["guasti"]) > 75
    assert {g["circuito"] for g in GUASTI.values() if "circuito" in g} == {g["id"] for g in SCHEMA["guasti"]}, "ogni guasto elettrico c'e' anche qui"
    for g in GUASTI.values():
        assert g["colpevole"] in DATI["sospetti"], g["id"]
        assert g["chiave"] and set(g["chiave"]) | set(g["esclude"]) | set(g.get("esiti", {})) <= set(PROVE), g["id"]
        assert set(g.get("p", {})) <= set(DATI["sano"]), g["id"]
        assert "circuito" in g or len(g["sintomo"]) > 20 and len(g["spiegazione"]) > 80, g["id"]


def test_i_pezzi_esistono():
    for i, s in DATI["sospetti"].items():
        assert s["variante"] in scheda(s["pezzo"])["varianti"], i


def test_auto_sana(firme):
    s = firme[""]
    assert s["spie"] == s["codici"] == s["altre"] == "" and s["strumento"] == "acceso"
    assert s["minimo giri"] == "820" and s["prova pressione_benzina"] == "3,5 bar" and s["prova ohm_acqua"].startswith("220 ohm")
    assert float(s["prova ricarica"].split()[0].replace(",", ".")) > 13.5
    for d in PROVE.values():        # ogni prova dice quanto e' buono
        assert d.get("sano") or d["buono"], d["id"]


def test_ogni_guasto_e_diverso(firme):
    viste = {}
    for g, f in firme.items():
        k = json.dumps(f, sort_keys=True)
        assert k not in viste, f"{g} e {viste.get(k)} non si distinguono"
        viste[k] = g


@pytest.mark.parametrize("g", GUASTI)
def test_prove_chiave(g, firme):
    """Le prove chiave danno un valore anormale, quelle che escludono uno normale."""
    for i in GUASTI[g]["chiave"]:
        r = firme[g]["prova " + i]
        assert r != firme[""]["prova " + i] and "Non si può" not in r, i
    for i in GUASTI[g]["esclude"]:
        assert firme[g]["prova " + i] == firme[""]["prova " + i], i


def test_prove_e_strumento_bastano(firme):
    """Con le prove indicate piu' strumento e spie, nessun altro guasto con un pezzo diverso da' lo stesso quadro."""
    for g, d in GUASTI.items():
        campi = ["prova " + i for i in d["chiave"] + d["esclude"]] + ["spie", "codici", "altre"]
        uguali = [h for h, f in firme.items() if h and GUASTI[h]["colpevole"] != d["colpevole"] and all(f[c] == firme[g][c] for c in campi)]
        assert not uguali, (g, uguali)


def test_parte_o_non_parte():
    for g in GUASTI:
        assert Paziente(g).metti("minimo").acceso == (g not in FERMI), g


def test_ragionamenti():
    m = lambda g, s="minimo": Paziente(g).metti(s).motore()  # noqa: E731
    assert m("aria_servofreno")["passi"] < 5 and m("aria_servofreno")["giri"] > 900, "troppa aria falsa: l'attuatore e' chiuso e i giri salgono"
    assert 10 < m("guarnizione_farfalla")["passi"] < 30 and m("guarnizione_farfalla")["giri"] == pytest.approx(820), "poca aria falsa: la centralina la nasconde"
    assert m("valvola_vapori")["correzione"] < -15 and abs(m("valvola_vapori", "alto")["correzione"]) < 8, "i vapori pesano solo al minimo"
    assert m("pompa_debole")["correzione"] > 15 and m("pressione_collettore")["correzione"] < -15
    assert Paziente("bobina").mancano() == [1, 4] and Paziente("valvola_bruciata").mancano() == [3]
    assert Paziente("bobina").spie() == ["motore, lampeggiante"] and Paziente("sonda_monte").spie() == ["motore, fissa"]
    assert Paziente("sensore_acqua").metti("minimo").letta() == pytest.approx(-20)
    p = Paziente().metti("minimo", False)
    assert p.parametri()["acqua"] == "20" and "ferma" in p.parametri()["correzione"], "a freddo la sonda non lavora ancora"


def test_strumento():
    p = Paziente("fusibile_presa").metti("mar")
    assert not p.strumento() and p.parametri() == {} and p.codici() == []
    p = Paziente("centralina_muta").metti("mar")
    assert p.strumento() and not p.dialoga() and "motore" in p.altre_centraline()[0]
    assert Paziente().metti("fermo").parametri() == {}, "a chiave tolta le centraline dormono"


def test_attesi_per_il_gioco(firme):
    """Il gioco rifa' gli stessi conti in GDScript e li confronta con questo file: se cambia, va riscritto (cancellarlo e rilanciare)."""
    if not ATTESI.exists():
        ATTESI.write_text(json.dumps(firme, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    assert json.loads(ATTESI.read_text(encoding="utf-8")) == firme
