"""Tergicristallo e lavavetri davanti: solidi chiusi, misure di catalogo, viti in presa, nessun contatto in tutto il giro e col cofano aperto, spazzole sul vetro, smontaggio nell'ordine del gioco."""
import re

import numpy as np
import pytest
import trimesh
import abitacolo as B
import carrozzeria as C
import elettrico as E
import tergi as T
from cambio import solido
from misure import GAME, scheda
from motore import urti

GIRI = np.linspace(0, 1, 17)[:-1]
GD = (GAME / "script/tergi.gd").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def auto():
    """Tutto quello che sta vicino, senza la ruota che gira."""
    m = E.montati(senza=("motorino_tergicristallo",)) | E.vicini() | B.montati(("cellula", "porte", "interni"))
    b = [np.array(x.bounding_box()) for x in T.montati().values()]
    lo, hi = np.min([x[:3] for x in b], 0) - 60, np.max([x[3:] for x in b], 0) + 60
    return {k: x for k, x in m.items() if (np.array(x.bounding_box()[:3]) < hi).all() and (np.array(x.bounding_box()[3:]) > lo).all()}


def via(m, *nomi):
    return {k: x for k, x in m.items() if not k.startswith(nomi)}


@pytest.mark.parametrize("id_", T.IDS)
def test_solidi_chiusi(id_):
    for k in range(len(T.S[id_]["varianti"])):
        for nome, m in T.mesh(id_, k).items():
            assert m.is_watertight and m.volume > 0, nome
            assert len([p for p in m.split(only_watertight=False) if p.volume > 0]) == 1, nome
            assert solido(m).volume() == pytest.approx(m.volume, rel=1e-3), nome


def test_quantita():
    assert {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "tergi"} == set(T.IDS)
    for i in T.IDS:
        assert sum(v["id"] == i for v in T.SEDI.values()) == T.S[i]["quantita_per_auto"], i


def test_misure_di_catalogo():
    assert T.mesh("serbatoio_lavavetri")["liquido"].volume / 1e6 == pytest.approx(1.8, abs=0.05), "litri, dal libretto"
    for k, lungo in (("guida", 575), ("pass", 400)):
        assert T.mesh(f"spazzola_tergicristallo_{k}")["gomma"].extents.max() == pytest.approx(lungo, abs=8), k


def test_viti_in_presa(auto):
    """Ogni vite ha attorno il suo dado o il suo filetto: spostata di lato lo tocca, in sede no."""
    m = T.montati()
    tutto = auto | via(m, "vite_", "dado_") | T.motorino()
    for n, x in m.items():
        if n.startswith(("vite_", "dado_")):
            lati = [max((x.translate(v) ^ y).volume() for y in tutto.values()) for v in ([0, 1.2, 0], [0, -1.2, 0])]
            assert min(lati) > 1.0, (n, lati)


def test_nessun_contatto_da_fermo(auto):
    m = T.montati() | T.motorino()
    assert urti(m) == {}
    assert urti(m, auto) == {}


@pytest.mark.parametrize("giro", GIRI)
def test_nessun_contatto_in_moto(auto, giro):
    m = {k: x for k, x in T.montati(giro=float(giro)).items() if "tergicristallo" in k} | T.motorino(float(giro))
    fermi = {k: x for k, x in T.montati().items() if "lavacristallo" in k}
    assert urti(m) == {}
    assert urti(m, auto | fermi) == {}


def test_cofano_che_si_apre():
    for a in np.linspace(0.1, 1.08, 8):
        c = {k: x for k, x in C.montati(alzato=float(a)).items() if C.col_cofano(k)}
        assert urti(T.montati(cofano=float(a)), c) == {}, a


def test_spazzole_sul_vetro():
    """In tutto il giro la gomma sta a filo del vetro: ne' dentro ne' staccata."""
    v = B.mesh("parabrezza")
    vetro = trimesh.proximity.ProximityQuery(max(v.values(), key=lambda m: m.volume))
    for g in GIRI:
        for k in ("guida", "pass"):
            n = f"spazzola_tergicristallo_{k}"
            p = trimesh.transform_points(T.mesh(n)["gomma"].vertices, T.moto(n + " gomma", float(g)))
            _, d, _ = vetro.on_surface(p)
            lungo = np.linalg.norm(p - p.mean(0), axis=1)
            assert d.min() < 0.8, (k, g, d.min())
            for capo in (lungo > lungo.max() * 0.85,):
                assert d[capo].min() < 25, (k, g)  # il vetro e' curvo: ai capi la gomma vera si piega


def test_asta_legata_alla_manovella():
    for g in GIRI:
        for k in ("guida", "pass"):
            p = np.append(T.MOTI[k]["perno_asta"], 1.0)
            a = T.moto(f"tiranteria_tergicristallo asta_{k}", float(g)) @ p
            assert np.allclose(a, T.moto("motorino_tergicristallo manovella", float(g)) @ p, atol=0.05)
    assert np.allclose(T.FASI[0], 0, atol=1e-6) and abs(T.FASI[-1][1]) < 1e-6
    for i in (1, 3):
        assert 80 < np.ptp(T.FASI[:, i]) < 100, "gradi spazzati"


def test_tubo_continuo():
    """I due tratti del tubo si toccano sull'asse della cerniera: aprendo il cofano non si staccano."""
    a, b = (T.mesh("tubo_lavacristallo")[k] for k in ("scocca", "cofano"))
    assert np.min(np.linalg.norm(a.vertices[:, None] - b.vertices[None], axis=2)) < 6


def _mosse():
    t = re.search(r"const MOSSE := \{(.*?)\n\}", GD, re.S)[1]
    su, dx, dietro, fuori = np.array([-1., 0, 0]), np.array([0, 1., 0]), np.array([0, 0, 1.]), np.array([-0.8077, 0, -0.5896])
    t = re.sub(r"\s+\]", "]", t.replace("\n", " "))
    return eval("{" + t + "}", {"SU": su, "DX": dx, "DIETRO": dietro, "FUORI": fuori})  # noqa: S307 - il nostro stesso file


def test_smontaggio(auto):
    """Ogni pezzo esce senza toccare quello che resta, nell'ordine dei passi."""
    ordine = [x for x in re.findall(r'^\t\["[^"]+", "(\w+)", 1\.0', GD, re.M)]
    mosse = _mosse()
    for a in np.linspace(0.1, 1, 6):
        su = T.montati(alzato=float(a))
        assert urti({k: x for k, x in su.items() if "braccio" in k or "spazzola" in k}, auto | T.motorino() | {k: x for k, x in su.items() if "braccio" not in k and "spazzola" not in k}) == {}, a
    resta = auto | T.montati(alzato=1.0) | T.motorino()
    resta |= {k: x for k, x in E.montati().items() if k.startswith("pompa_lavavetri")}
    # Cofano aperto: ugelli e tubo sono saliti con lui. I cavi e i tubi si spostano a mano, le spine sono staccate.
    resta = via(resta, "ugello_lavacristallo", "tubo_lavacristallo", "cablaggio", "carrozzeria cofano", "carrozzeria cerniera_cofano", "carrozzeria asta_cofano", "carrozzeria tampone_cofano")
    banco = {}
    for passo in ordine:
        if passo not in mosse:
            continue
        righe = [r for r in mosse[passo] if not isinstance(r[1], str)]
        chi = {}
        for r in mosse[passo]:
            for k in list(resta):
                kk = k.removeprefix("carrozzeria ").removeprefix("cellula ").removeprefix("porte ")
                if kk.startswith(r[0]):
                    chi[k] = resta.pop(k)
                    if isinstance(r[1], str):
                        chi.pop(k) if not any(kk.startswith(q[0]) for q in righe) else None
        if passo == "ruota_tolta":
            resta = via(resta, "gomma", "cerchio")
        if passo in ("ruota_tolta", "motorino_tolto", "ugelli_tolti", "passaruota_tolto"):  # il passaruota flette
            continue
        for t in np.linspace(0.05, 1, 20):
            m = {}
            for k, x in chi.items():
                kk = k.removeprefix("carrozzeria ").removeprefix("cellula ").removeprefix("porte ")
                d = sum((r[1] * np.clip((t - r[2]) / (r[3] - r[2]), 0, 1) for r in righe if kk.startswith(r[0])), np.zeros(3))
                m[k] = x.translate([float(c) for c in d])
            u = {k: v for k, v in urti(m, resta).items() if v > 3}
            assert not u, (passo, t, u)
        if passo == "tiranteria_tolta":
            banco = chi
    assert banco
