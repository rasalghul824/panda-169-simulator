"""Comandi di frizione e cambio: lunghezze di catalogo, accoppiamenti, griglia delle marce al pomello, nessun contatto in ogni posizione."""
import numpy as np
import pytest
import cambio as C
import comandi as K
from comandi import ATTACCO, ENTRATA, IDS, MOTI, Q, S, SEDI, SNODO, USCITA, Comandi, cambio_nell_auto, montati
from misure import scheda, solidi
from motore import orario, urti  # noqa: F401
from sterzo import P

MARCE = ("1", "2", "3", "4", "5", "R")
SCORRE = ("stelo", "tirante", "fune")


def stato(marcia="", innesto=1.0, pedale=0.0, lento=0.0):
    return Comandi(C.Stato(marcia, innesto, pedale=pedale), lento)


def contatti(m):
    """La fune dentro la sua guaina nella realta' si piega, qui e' dritta: quella coppia non conta."""
    dentro = lambda a, b: any(s in a for s in SCORRE) and ("guaina" in b or "capo_" in b) and a.split()[0] == b.split()[0]  # noqa: E731
    return {k: v for k, v in urti(m).items() if not dentro(*k) and not dentro(*k[::-1])}


@pytest.fixture(scope="module")
def fermo():
    return montati(stato())


@pytest.fixture(scope="module")
def auto():
    from motore import montati as motore
    from test_cambio import tutto_attorno
    return tutto_attorno() | {"motore " + k: x.translate(list(P["motore"])) for k, x in motore(0.0).items()}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, n)


def test_quantita():
    from misure import GAME
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "comandi"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


@pytest.mark.parametrize("k", list(SNODO))
def test_lunghezze_di_catalogo(k):
    """Guaina: volume diviso sezione. Parte scoperta: dalle distanze degli attacchi, com'e' il cavo montato."""
    i = "cavo_" + k
    q, g = Q[i], solidi(S[i], "nuovo")["guaina"]
    sezione = lambda r: 16 / 2 * np.sin(2 * np.pi / 16) * r ** 2  # noqa: E731
    forati = 2 * 46.0 * sezione(q["diametro_fune"] / 2 + 0.6)
    assert (g.volume + forati) / sezione(q["diametro_guaina"] / 2) == pytest.approx(q["lunghezza_guaina"], rel=0.01)
    scoperto = np.linalg.norm(SNODO[k] - USCITA[k]) + np.linalg.norm(ATTACCO[k] - ENTRATA[k]) + q.get("sporgenza_tirante", 0)
    assert scoperto == pytest.approx(q["lunghezza"] - q["lunghezza_guaina"], abs=0.01)


def test_quote():
    q = Q["molletta_cavo"]
    e = solidi(S["molletta_cavo"], "nuova")["acciaio"].extents
    assert e[1] == pytest.approx(q["spessore"], abs=0.02) and e[0] == pytest.approx(q["larghezza"], abs=0.1)
    c, r = C.Q["albero_comando"], C.Q["rinvio_selezione"]
    assert Q["leva_cambio"]["diametro_sfera_innesto"] == c["diametro_sfera"] != r["diametro_sfera"] == Q["leva_cambio"]["diametro_sfera_selezione"], "le due sfere non si scambiano"
    assert Q["registro_frizione"]["diametro_filetto"] == Q["cavo_frizione"]["diametro_filetto"]


def test_pedale():
    """140 mm al piede danno tutta la corsa del reggispinta, e il pedale non arriva alla paratia."""
    c = stato(pedale=1.0)
    assert c.corsa_piede() == pytest.approx(Q["pedale_frizione"]["corsa"], abs=1.5) and C.corsa_frizione(1.0) == pytest.approx(8.1, abs=0.1)
    assert min(montati(c)[f"pedale_frizione {k}"].bounding_box()[2] for k in ("gomma",)) > P["servofreno"][2] + 1
    assert stato().corsa_piede() == pytest.approx(0, abs=1e-6)
    corse = [stato(pedale=p).corsa_piede() for p in np.linspace(0, 1, 6)]
    assert np.diff(corse).min() > 20


def test_registro():
    """Due millimetri persi al dado sono 2 cm di pedale; il dado resta contro la leva."""
    c = stato(lento=2.0)
    assert c.corsa_piede() == pytest.approx(20, abs=1)
    m, g = montati(c), cambio_nell_auto(c.st)
    assert (m["registro_frizione bussola"].translate([0, 0, 0.4]) ^ g["forcella_frizione"]).volume() > 5


def test_griglia_delle_marce():
    """1, 3 e 5 avanti; 1 e 2 a sinistra, 5 e retro a destra: come sul pomello."""
    p = {k: stato(k).pomello() for k in MARCE}
    for k in MARCE:
        assert (p[k][2] < -45) == (k in "135") and (p[k][2] > 45) == (k in "24R"), k
        assert np.sign(round(p[k][1])) == {"1": -1, "2": -1, "3": 0, "4": 0, "5": 1, "R": 1}[k], k
    assert np.linalg.norm(stato().pomello()) < 1e-4
    for k in "34":   # nel piano centrale il cavo di selezione non si muove
        assert abs(stato(k).esce["selezione"]) < 1e-9


@pytest.mark.parametrize("marcia", ("",) + MARCE)
def test_i_cavi_non_si_allungano(marcia):
    for innesto in (0.1, 0.5, 1.0):
        c = stato(marcia, innesto, 1.0)
        for k in SNODO:
            prima = np.linalg.norm(SNODO[k] - USCITA[k]) + np.linalg.norm(ATTACCO[k] - ENTRATA[k])
            ora = np.linalg.norm(c.snodo[k] - USCITA[k]) + np.linalg.norm(c.attacco[k] - ENTRATA[k])
            assert ora == pytest.approx(prima, abs=1e-3), k


@pytest.mark.parametrize("marcia,innesto,pedale", [("", 0, 0), ("", 0, 0.5), ("", 0, 1)] + [(m, i, 1) for m in MARCE for i in (0.1, 0.5, 1)])
def test_nessun_contatto(marcia, innesto, pedale):
    c = stato(marcia, innesto, pedale)
    m, g = montati(c), cambio_nell_auto(c.st)
    assert contatti(m) == {} and urti(m, g) == {}
    mobili = {k: x for k, x in g.items() if k.startswith(("rinvio_selezione", "albero_comando", "forcella_frizione"))}
    fermi = {k: x for k, x in g.items() if k.startswith(("staffa", "vite_staffa", "scatola_cambio", "campana", "vite_cambio", "supporto", "vite_supporto"))}
    assert urti(mobili, fermi) == {} and urti(mobili) == {}


@pytest.mark.parametrize("marcia", ("",) + MARCE)
def test_nell_auto(marcia, auto):
    c = stato(marcia, 1, 1.0 if marcia else 0.0)
    g = {k: x for k, x in cambio_nell_auto(c.st).items() if k.startswith(("staffa", "vite_staffa", "rinvio", "albero_comando", "forcella_frizione", "scatola_cambio"))}
    assert urti(montati(c), auto) == {} and urti(g, auto) == {}


def test_varianti_senza_contatti():
    m = montati(stato(), 1)
    assert contatti(m) == {} and urti(m, cambio_nell_auto(C.Stato())) == {}


def test_accoppiamenti(fermo):
    """Spostando un poco un pezzo tocca quello che lo guida: quindi erano a contatto."""
    g = cambio_nell_auto(C.Stato())
    tocca = lambda a, b, *v: (a.translate(list(v)) ^ b).volume()  # noqa: E731
    assert tocca(fermo["registro_frizione dado"], fermo["registro_frizione bussola"], 0, 0, 0.3) > 2, "dado contro la bussola"
    assert tocca(fermo["registro_frizione dado"], fermo["cavo_frizione tirante"], 0, 0, 0.4) > 1, "dado in presa sul tirante"
    assert tocca(fermo["registro_frizione bussola"], g["forcella_frizione"], 0, 0, 0.4) > 5, "bussola nella leva"
    assert tocca(fermo["cavo_frizione fune_pedale"], fermo["pedale_frizione braccio"], 0, 0, -0.4) > 2, "capocorda nel gancio"
    for k, sul_cambio, in_leva in (("innesto", "albero_comando", "leva_cambio leva"), ("selezione", "rinvio_selezione leva", "leva_cambio squadretta")):
        for v in ((0, 0, 0.4), (0, 0, -0.4), (0, 0.4, 0)):
            assert tocca(fermo[f"cavo_{k} terminale_cambio"], g[sul_cambio], *v) > 2, (k, v)
            assert tocca(fermo[f"cavo_{k} terminale_leva"], fermo[in_leva], *v) > 2, (k, v)
        for verso in (0.4, -0.4):   # molletta e staffa bloccano la guaina nei due versi
            cambio, leva = f"cavo_{k} capo_cambio", f"cavo_{k} capo_leva"
            assert tocca(fermo[cambio], g["staffa_cavi"], 0, 0, verso) + tocca(fermo[cambio], fermo[f"molletta_cavo {k} cambio acciaio"], 0, 0, verso) > 1
            assert tocca(fermo[leva], fermo["leva_cambio telaio"], 0, 0, verso) + tocca(fermo[leva], fermo[f"molletta_cavo {k} leva acciaio"], 0, 0, verso) > 1
    assert tocca(fermo["leva_cambio leva"], fermo["leva_cambio telaio"], 0.4, 0, 0) > 5 and tocca(fermo["leva_cambio leva"], fermo["leva_cambio telaio"], -0.4, 0, 0) > 5, "la sfera non esce dal telaio"
    assert tocca(g["rinvio_selezione leva"], g["albero_comando"], 0.4, 0, 0) > 1 and tocca(g["rinvio_selezione leva"], g["albero_comando"], -0.4, 0, 0) > 1, "i pioli muovono il collare nei due versi"
    assert tocca(g["vite_staffa_cavi 0"], g["scatola_cambio"], -0.4, 0, 0) > 2, "viti in presa"


def test_curve_larghe():
    """Le guaine non fanno pieghe strette: raggio minimo 60 mm. Linea d'asse presa dai vertici, 16 per anello."""
    import sys
    from pathlib import Path
    import subprocess
    radice = Path(__file__).resolve().parent.parent
    codice = ("import sys; sys.path.insert(0, 'blender')\nimport comandi as K, json\n"
              "print('LINEE', json.dumps({k: [list(p) for p in K.guaina(k)] for k in K.CAVI}))")
    import json
    riga = [r for r in subprocess.run([sys.executable, "-c", codice], cwd=radice, capture_output=True, text=True, check=True).stdout.splitlines() if r.startswith("LINEE")][0]
    for k, p in json.loads(riga[6:]).items():
        p = np.array(p)
        u, v = np.diff(p, axis=0)[:-1], np.diff(p, axis=0)[1:]
        curva = np.linalg.norm(np.cross(u, v), axis=1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) * np.linalg.norm(p[2:] - p[:-2], axis=1)) * 2
        lunga = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        assert 1 / curva.max() > 60 and lunga == pytest.approx(Q["cavo_" + k]["lunghezza_guaina"], abs=0.1), k


def test_perni_condivisi():
    assert (MOTI["perno_pedale"] == P["frizione_perno"]).all() and (MOTI["perno_leva"] == P["leva_cambio_perno"]).all()
    assert C.MOTI["rinvio_selezione"]["braccio"] == C.Q["rinvio_selezione"]["braccio_forca"] and K.MOTORE is P["motore"]
