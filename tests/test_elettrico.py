"""Impianto elettrico: solidi, quote, nessun contatto con tutta l'auto (anche in movimento), cablaggi continui, schema coerente coi pezzi."""
import json

import numpy as np
import pytest
import trimesh
import elettrico as E
from circuito import DATI as SCHEMA
from elettrico import CABLAGGI, IDS, MASSE, PORTE, SEDI, corpi, montati, vicini
from misure import GAME, scheda, solidi
from motore import urti
from sterzo import specchia

S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
CAVI = json.loads((GAME / "dati/percorsi_elettrici.json").read_text(encoding="utf-8"))["cablaggi"]
# Materiali che raccolgono piu' pezzetti uguali.
A_PARTI = {"viti", "lame", "spine", "prese", "segni", "lancette", "spie", "leve", "ossido", "occhielli"}
# Entrano nel pezzo che li porta: nei getti i fori filettati non sono ancora aperti. mm3 al massimo.
AVVITATI = {("sensore_temperatura ottone", "motore termostato"): 700, ("sensore_pressione plastica", "motore collettore_aspirazione"): 60, ("sensore_pressione becco", "motore collettore_aspirazione"): 600,
            ("pressostato_olio acciaio", "motore blocco_motore"): 1900, ("sensore_detonazione vite", "motore blocco_motore"): 800, ("attuatore_minimo punta", "motore corpo_farfallato"): 1500, ("interruttore_retromarcia ottone", "cambio scatola_cambio"): 1300}


def e_cavo(nome):
    return nome.split()[0] in CABLAGGI


@pytest.fixture(scope="module")
def tutto():
    return montati()


@pytest.fixture(scope="module")
def cavi(tutto):
    return {k: m for k, m in tutto.items() if e_cavo(k)}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0, (v, n)
            assert n in A_PARTI or len(m.split()) == 1, (v, n)


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "elettrico"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def ingombro(id_, *materiali):
    s = solidi(S[id_], list(S[id_]["varianti"])[0])
    b = np.array([s[m].bounds for m in (materiali or s)])
    return b[:, 1].max(0) - b[:, 0].min(0)


def test_quote():
    q = Q["batteria"]
    assert ingombro("batteria") == pytest.approx([q["altezza"], q["lunghezza"], q["larghezza"]], abs=0.2)
    for i in ("fusibile", "maxifusibile"):
        assert ingombro(i) == pytest.approx([Q[i]["larghezza"], Q[i]["altezza"], Q[i]["spessore"]], abs=0.05), i
    assert ingombro("rele", "base", "cappa") == pytest.approx([Q["rele"]["spessore"], Q["rele"]["altezza"] - 0.1, Q["rele"]["larghezza"]], abs=0.05)
    assert ingombro("centralina_motore", "cassa")[0] == pytest.approx(Q["centralina_motore"]["altezza"], abs=0.1)
    assert ingombro("centralina_vano_motore", "scatola")[2] == pytest.approx(Q["centralina_vano_motore"]["profondita"], abs=0.1)
    f = Q["faro_ant"]
    assert ingombro("faro_ant", "scatola")[:2] == pytest.approx([f["altezza"], f["larghezza"]], abs=4)
    p = Q["fanale_post"]
    assert ingombro("fanale_post", "scatola")[:2] == pytest.approx([p["altezza"], p["larghezza"]], abs=0.1)
    assert Q["morsetto_positivo"]["diametro_foro"] == q["polo_positivo"] > q["polo_negativo"] == Q["morsetto_negativo"]["diametro_foro"], "i due morsetti non si scambiano"


def test_nessun_contatto(tutto):
    diversi = lambda u: {k: v for k, v in u.items() if k[0].split()[0] != k[1].split()[0] or not e_cavo(k[0])}  # noqa: E731
    assert diversi(urti(tutto)) == {}, "tra loro"
    coi = urti(tutto, vicini())
    assert set(coi) == set(AVVITATI)
    for k, v in coi.items():
        assert 5 < v < AVVITATI[k], k


def test_varianti_senza_contatti():
    m = montati(1, senza=CABLAGGI)
    assert urti(m) == {} and set(urti(m, vicini())) <= set(AVVITATI)


def test_spine_infilate(cavi):
    """Ogni spina tocca il suo pezzo se la si spinge di 3 mm."""
    fermi = montati(senza=CABLAGGI) | vicini()
    aspettano = {"K18", "K70 dx", "K70 sx"}     # la seconda lambda non e' modellata; i cavi ABS davanti li stende il gioco
    for n, p in PORTE.items():
        if n in aspettano:
            continue
        spinta = E.manifold(trimesh.convex.convex_hull(np.array(p["spina"]) - 3.0 * np.array(p["verso"])))
        assert any((spinta ^ m).volume() > 0.05 for m in fermi.values()), n


def test_in_moto(tutto):
    """Pedali a fondo, tutte le marce, freno a mano tirato."""
    assert urti(E.in_moto(), {k: m for k, m in tutto.items() if not k.startswith("interruttore_retromarcia")}) == {}


@pytest.mark.parametrize("corsa", (-60.0, 60.0))
def test_sterzata(tutto, corsa):
    from sterzo import centrali, lato
    m = {**lato(corsa), **{k + " sx": specchia(x) for k, x in lato(-corsa).items()}, **{k: x for k, x in centrali(corsa).items() if "centralina" not in k}}
    m = {k: E.manifold(x) for k, x in m.items()}
    urtati = {k: v for k, v in urti({k: x for k, x in m.items() if x.status().name == "NoError"}, tutto).items()}
    assert urtati == {}


# --- Cablaggi ---------------------------------------------------------------------------------------------------------
def test_ogni_connettore_ha_un_cavo():
    usate = [p for c in CAVI.values() for p in c["porte"]]
    assert sorted(usate) == sorted(PORTE), "una spina per porta, nessuna dimenticata"
    assert sorted(m for c in CAVI.values() for m in c["masse"]) == sorted(MASSE)


@pytest.mark.parametrize("nome", CABLAGGI)
def test_cavi_continui(nome):
    """Dalla spina alla sorgente i tratti si toccano, e verso la sorgente i fili non diminuiscono mai."""
    c = CAVI[nome]
    linee = [np.array(t["punti"]) for t in c["tratti"]]
    for capo, strada in c["strade"].items():
        fine = capo_di(c["sorgente"])
        qui, resta, fili = capo_di(capo), set(strada), 0
        while resta:
            k = min(resta, key=lambda i: min(np.linalg.norm(linee[i][j] - qui) for j in (0, -1)))
            d = [np.linalg.norm(linee[k][j] - qui) for j in (0, -1)]
            assert min(d) < 0.05, (capo, k)
            qui = linee[k][-1 if d[0] < d[1] else 0]
            assert c["tratti"][k]["fili"] >= fili, (capo, k)
            fili = c["tratti"][k]["fili"]
            resta.remove(k)
        assert np.linalg.norm(qui - fine) < 0.05, capo
    assert sum(np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l in linee) == pytest.approx(c["lunghezza"], abs=1)


def capo_di(n):
    if n in PORTE:
        return np.array(PORTE[n]["cavo"][0])
    return np.array(MASSE[n[6:]]["cavo"][0] if n.startswith("massa ") else E.DATI["capi"][n][0])


@pytest.mark.parametrize("nome", CABLAGGI)
def test_grossezza(nome):
    """Il modello e' grosso quanto dicono i dati: volume del tratto diviso lunghezza."""
    s = solidi(S[nome], "nuovo")
    for t in CAVI[nome]["tratti"]:
        l, r = np.linalg.norm(np.diff(np.array(t["punti"]), axis=0), axis=1).sum(), t["raggio"]
        if l > 60:
            assert np.sqrt(s[t["nome"]].volume / l / np.pi) == pytest.approx(r, rel=0.06), t["nome"]


# --- Schema -----------------------------------------------------------------------------------------------------------
def test_schema_e_pezzi():
    """Ogni simbolo che nomina un pezzo lo nomina giusto, i fusibili hanno gli stessi ampere, le tavole accendono rami veri."""
    altri = {v["nome"] for v in json.loads((GAME / "dati/motore.json").read_text(encoding="utf-8"))["sedi"]} | {"centralina_abs", "piantone_sterzo", "elettroventola"}
    for i, d in SCHEMA["elementi"].items():
        assert "pezzo" not in d or d["pezzo"] in set(SEDI) | altri, i
        if d["tipo"] == "fusibile":
            assert SEDI[f"fusibile {i}"]["ampere"] == d["ampere"], i
        if d["tipo"] == "rele" and i.startswith("T"):
            assert f"rele {i}" in SEDI
    usati = {x for t in SCHEMA["tavole"] for r in t["rami"] for x in r.split()[1::2]} | {x for t in SCHEMA["tavole"] for x in t.get("segnali", [])}
    assert usati == set(SCHEMA["elementi"])
    for t in SCHEMA["tavole"]:
        for cavo, capi in t["cablaggi"].items():
            assert capi == "tutti" or set(capi) <= set(CAVI[cavo]["strade"]) | {CAVI[cavo]["sorgente"]}, (t["id"], cavo)


def test_corpi_in_memoria():
    assert corpi("fusibile") is corpi("fusibile")
