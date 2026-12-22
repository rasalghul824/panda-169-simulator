"""Misura i pezzi della sospensione posteriore e li prova montati col freno, sollevati, a terra e mentre si smontano."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, con_forma, scheda, solidi
from posteriore import monta as monta_freno, ruota_e_viti
from sospensione_post import (ALTO, ASSE, BASSO, BOCCOLA, IDS, MOLLA, Q, QA, QC, QD, QM, S, T, a_terra, lunghezza_molla, monta, punto, ruota_assale)
from test_freno_post import scegli, senza, urti
from test_pinza_freno_ant import colpi

A_TERRA = a_terra()


def sp(m, *d):
    return m.copy().apply_translation(d)


@pytest.fixture(scope="module")
def su():
    return monta()


@pytest.fixture(scope="module")
def freno():
    return {**monta_freno(0), **ruota_e_viti()}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        s = solidi(S[id_], v)
        for n, m in s.items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, n)
        assert urti(s, s) == {}, v


def test_quote():
    b = solidi(S["boccola_assale_post"], "nuova")
    q = Q["boccola_assale_post"]
    assert b["canotto"].extents[1] == pytest.approx(q["lunghezza"], abs=0.05)
    assert b["anello"].extents[0] == pytest.approx(q["diametro_collare"], abs=0.1)
    assert 2 * np.hypot(*b["canotto"].vertices[:, [0, 2]].T).min() == pytest.approx(q["diametro_interno"], abs=0.05)
    t = solidi(S["tampone_post"], "nuovo")["poliuretano"]
    assert t.extents == pytest.approx([62, 106, 62], abs=0.1)
    p = solidi(S["piattello_molla_post"], "nuovo")["gomma"]
    assert p.volume * 1200e-9 == pytest.approx(S["piattello_molla_post"]["massa_catalogo_kg"][0], rel=0.03)
    a = solidi(S["ammortizzatore_post"], "nuovo")
    assert np.hypot(a["vernice"].vertices[:, 0], a["vernice"].vertices[:, 2])[a["vernice"].vertices[:, 1] > 60].max() * 2 == pytest.approx(QD["diametro_corpo"], abs=0.05)
    assert a["canotto_alto"].bounds.mean(axis=0)[1] - a["canotto_basso"].bounds.mean(axis=0)[1] == pytest.approx(QD["lunghezza_estesa"], abs=0.05)


def test_ammortizzatore_rientra():
    """Fino alla lunghezza compressa di catalogo il corpo sta nel parapolvere senza toccare nulla."""
    a = solidi(S["ammortizzatore_post"], "nuovo")
    alte = ("parapolvere", "cromo", "gomma_alto", "canotto_alto")
    basse = {n: m for n, m in a.items() if n not in alte}
    for l in (381, 351, 300, QD["lunghezza_compressa"]):
        mosse = {n: sp(a[n], 0, l - QD["lunghezza_estesa"], 0) for n in alte}
        toccano = {k: v for k, v in urti(mosse, basse).items() if k != ("cromo", "vernice")}  # lo stelo entra nel corpo, che e' modellato pieno
        assert toccano == {}, l


@pytest.mark.parametrize("lunga", [QM["lunghezza_libera"], QM["lunghezza_montata"], QM["lunghezza_a_terra"], QM["lunghezza_banco"]])
def test_molla(lunga):
    m = con_forma(S["molla_post"], "nuova", (QM["lunghezza_libera"] - lunga) / (QM["lunghezza_libera"] - QM["lunghezza_banco"]))
    assert m.is_watertight and m.extents[1] == pytest.approx(lunga, abs=0.1) and m.extents[0] == pytest.approx(QM["diametro_esterno"], abs=0.7)
    assert m.volume * 7850e-9 == pytest.approx(np.mean(S["molla_post"]["massa_catalogo_kg"]), rel=0.05)


def test_peso_sulla_molla():
    """Rigidita' e peso devono andare d'accordo: circa 1300 N a terra, quasi niente ad auto sollevata."""
    d = QM["diametro_filo"]
    k = QM["modulo_taglio"] * d ** 4 / (8 * (QM["diametro_esterno"] - d) ** 3 * (QM["spire"] - 2 * QM["spire_appoggio"]))
    assert lunghezza_molla(0) == pytest.approx(QM["lunghezza_montata"], abs=0.05)
    assert 1200 < k * (QM["lunghezza_libera"] - QM["lunghezza_a_terra"]) < 1400
    assert k * (QM["lunghezza_libera"] - lunghezza_molla(0)) < 350
    assert 3 < A_TERRA < 5


def test_assale(su):
    m = su["assale vernice"]
    # Mezzo assale: la traversa e' tagliata sulla mezzeria dell'auto.
    et = scheda("cerchio_ant")["quote"]["campanatura_et"]["valore"]
    assert -m.bounds[0][1] == pytest.approx(QA["carreggiata"] / 2 + et, abs=0.05)
    kg = m.volume * 7850e-9 + sum(x.volume for n, x in su.items() if n.startswith("boccola")) * 5000e-9
    print(f"mezzo assale {kg:.1f} kg")
    assert kg == pytest.approx(np.mean(S["assale_post"]["massa_catalogo_kg"]) / 2, rel=0.12)
    # Luce tra linguetta e longherone, misurata poco sopra il foro.
    p = [BASSO[0] - 8, BASSO[1], BASSO[2]]
    assert colpi(m, p, [0, 1, 0])[0] + colpi(m, p, [0, -1, 0])[0] == pytest.approx(QA["luce_ammortizzatore"], abs=0.1)


@pytest.mark.parametrize("n", [0, 1])
@pytest.mark.parametrize("gradi", [0.0, A_TERRA, -14.0])
def test_montato(n, gradi, freno):
    t = monta(n, gradi)
    if gradi < 0:  # abbassato: molla e ammortizzatore sono staccati
        t = senza(t, "ammo", "vite alta", "molla")
    trovati = urti(t, t)
    # Torcendosi la gomma si deforma, e l'appoggio della molla segue l'assale di pochi gradi: qui sono modellati rigidi.
    ammessi = {frozenset(k): v for k, v in {("boccola anello", "boccola gomma"): 5000, ("assale vernice", "molla vernice"): 1100, ("molla vernice", "piattello gomma"): 1000}.items()} if gradi else {}
    assert {k: v for k, v in trovati.items() if v > ammessi.get(frozenset(k), 0)} == {}
    mobile = {k: m.copy().apply_transform(ruota_assale(gradi)) for k, m in freno.items()}
    incroci = {**{"S " + k: m for k, m in t.items()}, **mobile}
    assert {k: v for k, v in urti({k: m for k, m in incroci.items() if k.startswith("S ")}, mobile).items()} == {}


def test_accoppiamenti(su):
    def tocca(a, d, b, minimo=1.0):
        return compenetrazione(sp(su[a], *d), su[b]) > minimo
    assert tocca("molla vernice", (0.3, 0, 0), "assale vernice") and tocca("molla vernice", (-0.3, 0, 0), "piattello gomma")
    assert tocca("piattello gomma", (-0.3, 0, 0), "scocca vernice_scocca") and tocca("tampone poliuretano", (-0.3, 0, 0), "scocca vernice_scocca")
    assert tocca("tampone poliuretano", (0, 0.5, 0), "scocca vernice_scocca"), "il perno tiene il tampone centrato"
    assert tocca("vite alta zinco", (0, -0.3, 0), "ammo canotto_alto") and tocca("ammo canotto_alto", (0, -0.3, 0), "scocca vernice_scocca")
    assert tocca("vite alta zinco", (0.4, 0, 0), "scocca vernice_scocca", 0.5), "vite in presa nella scocca"
    assert tocca("bullone basso zinco", (0, 0.4, 0), "assale vernice") and tocca("dado basso zinco", (0, -0.4, 0), "assale vernice")
    for d, b in (("dado basso zinco", "bullone basso zinco"), ("dado boccola zinco", "bullone boccola zinco")):
        assert tocca(d, (0.4, 0, 0), b, 0.5), (d, "in presa")
    assert tocca("staffa vernice", (-0.4, 0, 0), "scocca vernice_scocca")
    for i in range(3):
        assert tocca(f"vite staffa {i} zinco", (-0.4, 0, 0), "staffa vernice") and tocca(f"vite staffa {i} zinco", (0, 0.4, 0), "scocca vernice_scocca", 0.5)
    asse = np.array([0, np.cos(ASSE), np.sin(ASSE)])
    for v in (1, -1):
        assert tocca("boccola canotto", asse * 0.3 * v, "staffa vernice"), "il canotto riempie la staffa"
    assert tocca("boccola anello", (0.4, 0, 0), "assale vernice"), "boccola piantata nell'occhio"


def test_fuso_avvitato(su, freno):
    assert compenetrazione(sp(freno["fuso acciaio"], 0, -0.3, 0), su["assale vernice"]) > 5
    assert compenetrazione(freno["fuso acciaio"], su["assale vernice"]) < 0.5


def test_smontaggio(su, freno):
    """Stesso ordine del gioco, con la ruota gia' tolta. La molla a parte: inclinata a mano attorno al tampone, qui non si prova."""
    resta = {**su, **senza(freno, "cerchio", "gomma", "bullone")}

    def esce(inizio, percorso):
        via = scegli(resta, *inizio)
        assert via, inizio
        for n in via:
            resta.pop(n)
        for p in percorso:
            assert urti({n: sp(m, *p) for n, m in via.items()}, resta) == {}, (inizio, p)

    esce(["vite alta"], [(0, y, 0) for y in (32, 50, 72, 85)])
    esce(["dado basso"], [(0, 16, 0), (0, 16, 20), (0, 16, 80)])
    esce(["bullone basso"], [(0, -y, 0) for y in (38, 60, 90, 127, 140)])
    esce(["ammo"], [(0, 0, z) for z in (1, 5, 10, 20, 40, 60, 90)] + [(0, y, 90 + y / 5) for y in (50, 120, 250)])
    esce(["molla"], [])
    # Assale giu' di 14 gradi: sotto il tampone resta piu' spazio di quanto serve alla molla per scaricarsi.
    assert lunghezza_molla(-14) > QM["lunghezza_libera"] + 80
    giu = punto(ruota_assale(-14), MOLLA)
    assert giu[0] - MOLLA[0] > 90
    for k in list(resta):
        if k in freno or k in ("assale vernice", "boccola anello"):
            resta[k] = resta[k].copy().apply_transform(ruota_assale(-14))
    esce(["tampone", "piattello"], [(x, 0, 0) for x in (1, 10, 40, 80, 130)])
    for i in range(3):
        esce([f"vite staffa {i}"], [(x, 0, 0) for x in (25, 40, 60)])


def test_pezzi_interi_a_banco(su):
    """Con l'assale a terra si sfila il bullone della boccola e la staffa sale."""
    t = scegli(su, "assale", "boccola", "bullone boccola", "dado boccola", "staffa")
    asse = np.array([0, np.cos(ASSE), np.sin(ASSE)])
    b = t.pop("bullone boccola zinco")
    d = t.pop("dado boccola zinco")
    for y in (16, 25, 40):
        assert urti({"dado": sp(d, *(-asse * y))}, t) == {}
    for y in (20, 50, 77, 100):
        assert urti({"bullone": sp(b, *(asse * y))}, t) == {}
    s = t.pop("staffa vernice")
    for x in (5, 20, 50, 90):
        assert urti({"staffa": sp(s, -x, 0, 0)}, t) == {}
