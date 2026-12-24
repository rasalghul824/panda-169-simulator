"""Raffreddamento: misure di catalogo, pesi, manicotti calzati, nessun contatto con tutta l'auto, liquido che resta nella vaschetta."""
import numpy as np
import pytest
import cambio as C
import comandi as K
from misure import GAME, scheda, solidi
from motore import montati as motore, urti
from raffreddamento import IDS, LINEE, MOTI, Q, S, SEDI, SOGLIE, apertura, montati, pezzi, salita
from sterzo import P


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def nel_motore():
    return {"motore " + k: x.translate(list(P["motore"])) for k, x in motore(0.0).items()}


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in pezzi(id_, v).items():
            assert m.is_watertight and all(k.volume > 0 for k in m.split(only_watertight=False)), (v, n)


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "raffreddamento"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_radiatore():
    s, q = solidi(S["radiatore"], "nuovo"), Q["radiatore"]
    assert s["tubi"].extents == pytest.approx([q["altezza_massa"], q["larghezza_massa"], q["spessore_massa"]], abs=0.05)
    assert len(s["alette"].split()) == round(q["altezza_massa"] / q["passo_tubi"]) + 1
    lame = s["tubi"].section(plane_origin=[0, s["tubi"].centroid[1], 0], plane_normal=[0, 1, 0])
    assert len(lame.discrete) == round(q["altezza_massa"] / q["passo_tubi"]) + 2, "trenta tubi e due fianchi"


def test_ventola():
    s, q = solidi(S["elettroventola"], "nuova"), Q["elettroventola"]
    g = s["girante"]
    assert g.extents[:2] == pytest.approx([q["diametro_ventola"]] * 2, abs=0.2)
    # Pale contate sulla circonferenza a meta' raggio.
    c, r = np.array(MOTI["ventola"]), 90.0
    a = np.radians(np.arange(0, 360, 0.5))
    z = np.linspace(g.bounds[0][2], g.bounds[1][2], 40)
    p = np.array([[c[0] - r * np.sin(t), c[1] + r * np.cos(t), k] for t in a for k in z])
    pieno = g.contains(p).reshape(len(a), len(z))
    profilo = pieno[:, 20]
    assert (profilo & ~np.roll(profilo, 1)).sum() == q["pale"]
    aria = s["telaio"].bounds
    assert aria[0][0] > solidi(S["radiatore"], "nuovo")["vaschette"].bounds[0][0], "il telaio non sporge sopra il radiatore"


def test_ventola_gira_libera(fermo):
    import trimesh
    altri = {k: m for k, m in fermo.items() if not k.startswith("elettroventola girante")}
    for g in range(0, 52, 13):
        m = trimesh.transformations.rotation_matrix(np.radians(g), [0, 0, 1], MOTI["ventola"])
        assert urti({"girante": fermo["elettroventola girante"].transform(m[:3])}, altri) == {}, g


def test_vaschetta_e_tappo():
    s, q = solidi(S["vaschetta_acqua"], "nuova"), Q["vaschetta_acqua"]
    assert s["plastica"].extents == pytest.approx([q["altezza"], q["lunghezza"], q["larghezza"]], abs=0.1)
    assert MOTI["alto_liquido"] * MOTI["area_vaschetta"] / 1e6 == pytest.approx(q["capacita"], abs=0.005)
    # Il vano c'e' davvero: la plastica e' un guscio sottile.
    assert s["plastica"].volume < 0.25 * np.prod(s["plastica"].extents) / 3
    pelo = -s["liquido"].bounds[0][0]
    assert MOTI["livelli"]["min"] < pelo < MOTI["livelli"]["max"]
    assert -solidi(S["vaschetta_acqua"], "crepata")["liquido"].bounds[0][0] < MOTI["livelli"]["min"]
    t = solidi(S["tappo_vaschetta"], "nuovo")["tappo"]
    assert t.extents == pytest.approx([Q["tappo_vaschetta"]["diametro"], Q["tappo_vaschetta"]["altezza"], Q["tappo_vaschetta"]["diametro"]], abs=0.3)


@pytest.mark.parametrize("id_", ["manicotto_superiore", "tubo_vaschetta", "tubo_acqua"])
def test_massa_di_catalogo(id_):
    s = solidi(S[id_], "nuovo")
    m = max(s.values(), key=lambda x: x.volume)
    grammi = m.volume * S[id_]["materiale"]["densita_kg_m3"] * 1e-6
    assert grammi == pytest.approx(Q[id_]["massa"], rel=0.04)


@pytest.mark.parametrize("id_,linea", [("manicotto_superiore", "calda"), ("manicotto_inferiore", None), ("tubo_vaschetta", None)])
def test_lunghezza_e_curve(id_, linea):
    """Linea d'asse ricavata dal modello: 48 vertici fuori e 48 dentro per ogni anello, in ordine."""
    import json
    import subprocess
    import sys
    codice = f"import sys; sys.path.insert(0, 'blender')\nimport raffreddamento as R, json\nprint('LINEA', json.dumps([list(p) for p in R.linea('{id_}')]))"
    riga = [r for r in subprocess.run([sys.executable, "-c", codice], cwd=GAME.parent, capture_output=True, text=True, check=True).stdout.splitlines() if r.startswith("LINEA")][0]
    p = np.array(json.loads(riga[6:]))
    passi = np.linalg.norm(np.diff(p, axis=0), axis=1)
    assert passi.sum() == pytest.approx(Q[id_]["lunghezza"], abs=0.2)
    if linea:
        assert LINEE[linea] == pytest.approx(p, abs=0.01)
    u, v = np.diff(p, axis=0)[:-1], np.diff(p, axis=0)[1:]
    curva = 2 * np.linalg.norm(np.cross(u, v), axis=1) / (passi[:-1] * passi[1:] * np.linalg.norm(p[2:] - p[:-2], axis=1))
    fuori = max(Q[id_].get("diametro_radiatore", 0), Q[id_].get("diametro_interno", 0)) / 2 + Q[id_]["spessore"]
    assert 1 / curva.max() > 1.8 * fuori, "la gomma non si piega a gomito"
    # Il modello segue davvero quella linea.
    m = solidi(S[id_], "nuovo")["gomma"]
    sezione = np.pi * ((m.volume / passi.sum()) / np.pi)
    assert 0.8 < sezione / (np.pi * Q[id_]["spessore"] * (2 * fuori - Q[id_]["spessore"])) < 1.1


def test_nessun_contatto(fermo, nel_motore):
    c = K.Comandi(C.Stato())
    assert urti(fermo) == {}
    assert urti(fermo, nel_motore) == {}
    assert urti(fermo, K.cambio_nell_auto(C.Stato()) | K.montati(c)) == {}


def test_nell_auto(fermo):
    from test_cambio import tutto_attorno
    assert urti(fermo, tutto_attorno()) == {}


def test_varianti_senza_contatti():
    m = montati(1)
    urti_ = {k: v for k, v in urti(m).items() if not any("gommino" in x for x in k)}
    assert urti_ == {}


def test_manicotti_calzati(fermo, nel_motore):
    """Il bordino trattiene il manicotto e la fascetta: spostando la gomma lungo il bocchettone o di lato si tocca."""
    termostato, vaschette = nel_motore["motore termostato"], fermo["radiatore vaschette"]
    alto, basso, vaso = (fermo[k + " gomma"] for k in ("manicotto_superiore", "manicotto_inferiore", "tubo_vaschetta"))
    for a, b, v in ((alto, termostato, (0, 0.5, 0)), (alto, vaschette, (0, 0.5, 0)), (alto, vaschette, (0, 0, 2.0)), (basso, vaschette, (0, 0.5, 0)), (basso, vaschette, (0, 0, 2.0)),
                    (basso, fermo["tubo_acqua ferro"], (0, 0, 0.5)), (vaso, vaschette, (0.5, 0, 0)), (vaso, fermo["vaschetta_acqua plastica"], (0, 0.5, 0))):
        assert tocca(a, b, *v) > 5, v
    for n, m in fermo.items():      # ogni fascetta stringe il suo manicotto, dietro il bordino
        if n.startswith("fascetta"):
            gomma = fermo[n.split()[1] + " gomma"]
            assert sum(tocca(m, gomma, *v) > 1 for v in np.eye(3) * 0.4) >= 2, n


def test_accoppiamenti(fermo, nel_motore):
    blocco = nel_motore["motore blocco_motore"]
    assert tocca(fermo["tubo_acqua ferro"], blocco, 0, 0, 0.4) > 20, "la staffa appoggia al basamento"
    assert tocca(fermo["tubo_acqua guarnizione"], blocco, 0.4, 0, 0) > 1, "la guarnizione sta nel foro"
    for a, b, v in (("vite_tubo_acqua zinco", blocco, (0, 0, -0.4)), ("vite_spurgo_radiatore zinco", fermo["radiatore vaschette"], (-0.5, 0, 0)), ("tappo_vaschetta tappo", fermo["vaschetta_acqua plastica"], (-1.0, 0, 0)),
                    ("tappo_vaschetta guarnizione", fermo["vaschetta_acqua plastica"], (0.4, 0, 0)), ("tappo_vaschetta guarnizione", fermo["tappo_vaschetta tappo"], (-0.4, 0, 0))):
        assert tocca(fermo[a], b, *v) > 2, a
    vaschette = fermo["radiatore vaschette"]
    for k in range(4):
        assert tocca(fermo[f"vite_ventola {k} zinco"], vaschette, 0, 0, 0.4) > 1, "vite in presa nella plastica"
        assert tocca(fermo[f"vite_ventola {k} zinco"], fermo["elettroventola telaio"], 0, 0, -0.4) > 5, "la testa tiene il telaio"
        assert tocca(fermo[f"gommino_radiatore {k} gomma"], vaschette, 0, 0, 0.4) > 1, "gommino sul suo piolo"
    # La bocca del tubo arriva nella camera della pompa: un'asta passa dal tubo alla girante.
    import manifold3d
    p = P["motore"] + np.array([-86, 146 + 6, -120 + 30])
    sonda = manifold3d.Manifold.cylinder(24, 3).translate([p[0], p[1], p[2] - 12])
    assert (sonda ^ blocco).volume() < 0.01


def test_vaschetta_in_alto(fermo):
    """Il livello minimo sta sopra il radiatore e sopra il termostato: l'aria sale li' da sola."""
    alto_radiatore = -fermo["radiatore tubi"].bounding_box()[0]
    assert MOTI["livelli"]["min"] > alto_radiatore + 20
    assert MOTI["livelli"]["min"] > -LINEE["calda"][0][0]


def test_temperature():
    assert apertura(20) == apertura(SOGLIE["apre"]) == 0 and apertura(SOGLIE["aperto"]) == 1
    assert SOGLIE["apre"] < SOGLIE["ventola_ferma"] < SOGLIE["ventola"] < SOGLIE["ventola_forte"], "la ventola aiuta il termostato gia' aperto"
    freddo = -solidi(S["vaschetta_acqua"], "nuova")["liquido"].bounds[0][0]
    assert 5 < salita(90) < 15
    assert freddo + salita(110) < MOTI["fondo_liquido"] + MOTI["alto_liquido"] - 5, "a caldo non trabocca"
