"""Misura braccio, sterzo, bielletta, barra, sensore e culla, poi li prova sull'auto sollevata, a terra e mentre si smontano."""
import numpy as np
import pytest
import trimesh
from avantreno import (BOCCOLA, CORSA, ID, Q, QA, QB, QE, QL, QM, QT, SCHEDE, SFERA, TESTINA, gamba_a, minuteria, monta, ruota_e_freno,  # noqa: E501
                       scocca, tutto_di)
from misure import compenetrazione, scheda
from test_molla_ant import QM as QMO
from test_molla_ant import molla

GOMME = {"semiasse gomma"}  # si deformano: qualche decina di mm3 di contatto e' la gomma che stringe


def vicini(a, b):
    return (a.bounds[0] < b.bounds[1]).all() and (b.bounds[0] < a.bounds[1]).all()


def urti(a, b, salta=()):
    out = {}
    for n, x in a.items():
        for m, y in b.items():
            if n == m or (n, m) in salta or (m, n) in salta or not vicini(x, y):
                continue
            v = compenetrazione(x, y)
            if v > (50 if n in GOMME or m in GOMME else 0.5):
                out[n, m] = round(v, 1)
    return out


@pytest.fixture(scope="module")
def fermi():
    return ruota_e_freno()


@pytest.mark.parametrize("id_", [i for i in ID if i not in ("semiasse_ant", "dado_semiasse_ant")])
def test_solidi_chiusi(id_):
    for v in SCHEDE[id_]["varianti"]:
        for n, m in tutto_di(id_, v).items():
            assert m.is_watertight and m.volume > 0, (v, n)
            attesi = {"braccio_ant": {"gomma": 2, "canotti": 2}, "bielletta_ant": {"gomma": 2}}.get(id_, {}).get(n, 1)
            assert len(m.split()) == attesi, (v, n)


def raggio_foro(m, o, verso):
    return colpo(m, o, verso) + colpo(m, o, -np.array(verso, float))


def colpo(m, o, verso):
    from test_pinza_freno_ant import colpi
    return colpi(m, o, verso)[0]


def test_braccio():
    s = tutto_di("braccio_ant")
    L, B = -QB["lunghezza"], QB["interasse_boccole"]
    centri = []
    for z, d in ((0, "diametro_foro_anteriore"), (B, "diametro_foro_posteriore")):
        o = [0, L, z]
        assert raggio_foro(s["canotti"], o, [1, 0, 0]) == pytest.approx(QB[d], abs=0.1)
        centri.append(z + (colpo(s["canotti"], [0, L + 8, z], [0, 0, 1]) - colpo(s["canotti"], [0, L + 8, z], [0, 0, -1])) / 2)
    assert centri[1] - centri[0] == pytest.approx(B, abs=0.05)
    p = s["perno"].section([1, 0, 0], [-40, 0, 0]).vertices
    assert np.ptp(p[:, 1]) == pytest.approx(QB["diametro_perno"], abs=0.1)
    kg = s["ghisa"].volume * 7100e-9 + (s["perno"].volume + s["canotti"].volume) * 7850e-9 + (s["gomma"].volume + s["cuffia"].volume) * 1200e-9
    print(f"braccio: {kg:.2f} kg")
    a, b = SCHEDE["braccio_ant"]["massa_catalogo_kg"]
    assert a <= kg <= b


def test_testina_e_bielletta():
    t = tutto_di("testina_sterzo_ant")
    assert -t["fusione"].bounds[0][1] == pytest.approx(QT["lunghezza"], abs=0.05)
    kg = (t["fusione"].volume + t["perno"].volume) * 7850e-9
    a, b = SCHEDE["testina_sterzo_ant"]["massa_catalogo_kg"]
    assert a * 0.93 <= kg <= b
    s = tutto_di("bielletta_ant")
    alto, basso = s["perno_alto"], s["perno_basso"]
    assert (alto.bounds[0] + alto.bounds[1])[1] / 2 - (basso.bounds[0] + basso.bounds[1])[1] / 2 == pytest.approx(QL["lunghezza"], abs=0.1)
    v = s["vernice"].vertices
    assert alto.bounds[1][2] - v[v[:, 1] > -30][:, 2].min() == pytest.approx(QL["ingombro_perno"], abs=0.3)
    kb = (s["vernice"].volume + alto.volume + basso.volume) * 7850e-9 + s["gomma"].volume * 1200e-9
    print(f"testina {kg:.3f} kg, bielletta {kb:.3f} kg")
    a, b = SCHEDE["bielletta_ant"]["massa_catalogo_kg"]
    assert a * 0.9 <= kb <= b


def test_sensore():
    s = tutto_di("sensore_abs_ant")
    tutto = trimesh.util.concatenate(list(s.values()))
    assert tutto.bounds[1][1] == pytest.approx(QE["lunghezza"], abs=0.1)
    assert s["plastica"].bounds[1][0] == pytest.approx(13 + QE["profondita_montaggio"], abs=0.05)


@pytest.mark.parametrize("corsa,variante", [(0, 0), (0, 1), (CORSA / 2, 0), (CORSA, 0), (CORSA, 1)])
def test_montato(fermi, corsa, variante):
    """Niente si tocca, a ruota sollevata, a mezza corsa e a terra."""
    nuovi = {**monta(corsa, variante), **minuteria(corsa)}
    assert urti(nuovi, {**nuovi, **fermi, **gamba_a(corsa)}) == {}


def test_la_ruota_gira(fermi):
    nuovi = {**monta(0), **minuteria(0)}
    ruota = [m for n, m in fermi.items() if n == "gomma" or n.startswith("cerchio")]
    aria = {}
    for n, f in nuovi.items():
        if n in ("semiasse giunto", "dado semiasse"):
            continue
        p = trimesh.sample.sample_surface(f, 20000, seed=1)[0]
        for r in ruota:
            v = trimesh.sample.sample_surface(r, 60000, seed=2)[0]
            d, _ = trimesh.proximity.cKDTree(np.c_[np.hypot(v[:, 0], v[:, 2]), v[:, 1]]).query(np.c_[np.hypot(p[:, 0], p[:, 2]), p[:, 1]])
            aria[n] = min(aria.get(n, np.inf), d.min())
    n = min(aria, key=aria.get)
    print(f"aria minima con la ruota: {aria[n]:.1f} mm ({n})")
    assert aria[n] > 3


def test_accoppiamenti(fermi):
    """Ogni pezzo e' davvero nella sua sede: spostato di poco, tocca."""
    t, m = monta(0), minuteria(0)
    mont = fermi["montante"]
    sp = lambda x, *d: x.copy().apply_translation(d)  # noqa: E731
    assert compenetrazione(sp(t["braccio perno"], 0, 0.6, 0), mont) > 5, "perno nel morsetto"
    assert compenetrazione(sp(t["testina perno"], 0.3, 0, 0), mont) > 5, "il cono si ferma"
    assert compenetrazione(sp(m["dado testina"], 0, 0.4, 0), t["testina perno"]) > 0.5
    assert compenetrazione(sp(m["dado testina"], -0.3, 0, 0), mont) > 5
    assert compenetrazione(sp(m["dado sfera"], 0.4, 0, 0), m["bullone sfera"]) > 0.5
    assert compenetrazione(sp(m["dado bielletta alto"], 0.4, 0, 0), t["bielletta perno_alto"]) > 0.5
    assert compenetrazione(sp(t["barra vernice"], 0.8, 0, 0), t["bielletta perno_basso"]) > 1, "perno basso nell'occhio"
    assert compenetrazione(sp(m["vite sensore"], 0, 0.4, 0), mont) > 0.5, "vite nel suo foro"
    assert compenetrazione(sp(m["sensore"], 0, 0.5, 0), mont) > 5, "sonda nella finestra"
    for b in ("bullone_braccio_ant", "bullone_braccio_ant_post"):
        assert compenetrazione(sp(m[b], 0.4, 0, 0), t["culla"]) > 0.5, "dado saldato"
        assert compenetrazione(sp(m[b], 1.0, 0, 0), t["braccio canotti"]) > 5


def test_il_sensore_legge_l_anello(fermi):
    punta = minuteria(0)["sensore"]
    a = np.radians(60)
    cima = np.array([-np.sin(a), 0, np.cos(a)]) * (70 - 13 - QE["profondita_montaggio"]) + [0, -20.5, 0]
    d = trimesh.proximity.closest_point(fermi["cuscinetto anello_magnetico"], [cima])[1][0]
    print(f"traferro: {d:.1f} mm dal centro della punta")
    assert punta.contains([cima * 1.02 + [0, 0.4, 0]])[0] and d < 8


def test_cinematica():
    """Il braccio non cambia lunghezza e la cima resta sullo stelo; a terra il braccio e' quasi piano."""
    for c in np.linspace(0, CORSA, 5):
        sc, a = scocca(c)
        assert np.linalg.norm((sc @ [*BOCCOLA, 1])[:3] - SFERA) == pytest.approx(QB["lunghezza"], abs=0.01)
        assert abs(np.degrees(a)) < 2
    assert abs((sc @ [*BOCCOLA, 1])[0] - SFERA[0]) < 15


def test_molla_a_terra():
    lunga = QMO["lunghezza_montata"] - CORSA
    m = molla(lunga)
    assert m.is_watertight and m.volume == pytest.approx(molla().volume, rel=0.02)
    fili = []
    for a in np.radians(np.arange(3, 180, 20)):
        c = np.array([q.mean(axis=0) for q in m.section([np.sin(a), 0, np.cos(a)], [0, 0, 0]).discrete])
        fili.append((np.linalg.norm(c[:, None] - c[None], axis=2) + np.eye(len(c)) * 999).min())
    assert min(fili) > QMO["diametro_filo"] + 0.5, "le spire non si toccano"
    k = QMO["modulo_taglio"] * QMO["diametro_filo"] ** 4 / (8 * (QMO["diametro_esterno"] - QMO["diametro_filo"]) ** 3 * (QMO["spire"] - 2 * QMO["spire_appoggio"]))
    spinta = k * (QMO["lunghezza_libera"] - lunga)
    print(f"a terra la molla spinge {spinta:.0f} N")
    assert 1900 < spinta < 2500, "un quarto dell'auto, meno ruota e freno"


def test_percorsi(fermi):
    """Stesso ordine del gioco: sensore, bielletta, gamba via, testina, dado, bullone della sfera, montante."""
    t, m = monta(0), minuteria(0)
    sp = lambda x, d: x.copy().apply_translation(d)  # noqa: E731
    senza_ruota = {n: x for n, x in fermi.items() if n in ("montante", "anello", "mozzo") or n.startswith("cuscinetto")}
    g = gamba_a(0)
    a = np.radians(60)
    uu = np.array([-np.sin(a), 0, np.cos(a)])
    for d in np.linspace(2, 45, 10):
        assert urti({"sensore": sp(m["sensore"], uu * d)}, {**senza_ruota, **g, **t}) == {}, d
        assert urti({"dado": sp(m["dado bielletta alto"], [0, 0, min(d, 30)])}, {**senza_ruota, "corpo": g["corpo"]}) == {}, d
        assert urti({"dado": sp(m["dado testina"], [d, 0, 0])}, {**senza_ruota, **{n: x for n, x in t.items() if n.startswith("semiasse")}}) == {}, d
        assert urti({"dado": sp(t["dado semiasse"], [0, d, 0])}, senza_ruota) == {}, d
        assert urti({"b": sp(m["bullone sfera"], [0, 0, -d])}, {**senza_ruota, **t}) == {}, d
    # Montante: prima su, fuori dal perno della sfera, poi verso la ruota, fuori dallo scanalato.
    fissi = {n: x for n, x in t.items() if n.startswith("braccio") or n == "culla"}
    giunto = {"semiasse giunto": t["semiasse giunto"]}
    for d in np.linspace(1, 36, 8):
        su = {n: sp(x, [-d, 0, 0]) for n, x in senza_ruota.items()}
        assert urti(su, fissi) == {}, f"su {d:.0f}"
        assert urti({"semiasse giunto": sp(t["semiasse giunto"], [-d, 0, 0])}, fissi) == {}, f"giunto su {d:.0f}"
    for d in np.linspace(5, 100, 14):
        assert urti({n: sp(x, [0, d, 0]) for n, x in senza_ruota.items()}, giunto) == {}, f"fuori {d:.0f}"
        assert urti({n: sp(x, [-36, d, 0]) for n, x in senza_ruota.items()}, fissi) == {}, f"fuori {d:.0f}"


def test_quote_condivise():
    assert QM["diametro_testa_sferica"] == QB["diametro_perno"]
    assert (QM["diametro_foro_testina"], QM["conicita_testina"]) == (QT["diametro_cono"], QT["conicita"])
    assert QM["distanza_vite_sensore"] == QE["distanza_vite"]
    assert Q["tirante_sterzo_ant"]["diametro_filetto"] == QT["diametro_filetto_tirante"]


def test_codici_dei_due_lati():
    """Ogni pezzo con un lato e' destro e, se il codice cambia, dice anche il sinistro."""
    for i in ("pinza_freno_ant", "supporto_pinza_ant", "montante_ant", "ammortizzatore_ant", "braccio_ant", "testina_sterzo_ant"):
        assert scheda(i)["lato"].startswith("destro"), i
    for i in ("pinza_freno_ant", "supporto_pinza_ant"):
        d = scheda(i)
        assert d["codici_sinistro"]["oem"] and not set(d["codici"]["oem"]) & set(d["codici_sinistro"]["oem"]), i
