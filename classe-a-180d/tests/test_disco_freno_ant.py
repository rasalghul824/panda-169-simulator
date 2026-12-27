"""Disco freno anteriore: misura il GLB esportato, non lo script."""
import numpy as np
import pytest

import misure as M

D = M.scheda("disco_freno_ant")
Q = {k: v["valore"] for k, v in D["quote"].items()}


@pytest.fixture(scope="module", params=list(D["varianti"]))
def disco(request):
    s = M.solidi(D, request.param)
    return request.param, M.insieme(s, *s)


def spessore_a(m, r, gradi):
    """Dalla faccia di sopra a quella di sotto, compreso il canale dell'aria."""
    a = np.radians(gradi)
    y = m.ray.intersects_location([[r * np.cos(a), 200, r * np.sin(a)]], [[0, -1, 0]])[0][:, 1]
    return y.max() - y.min()


def test_disco_chiuso(disco):
    m = disco[1]
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0 and len(m.split()) == 1


def test_disco_ingombri(disco):
    h = Q["altezza_totale"]
    assert disco[1].extents == pytest.approx([Q["diametro_esterno"], h, Q["diametro_esterno"]], abs=0.05)


def test_disco_spessore(disco):
    nome, m = disco
    for r in (100, 125, 148):
        assert spessore_a(m, r, 5) == pytest.approx(D["varianti"][nome]["spessore"], abs=0.02)
    assert spessore_a(m, 151.7, 5) == pytest.approx(Q["spessore_nuovo"], abs=0.02)  # il bordo non si consuma


def test_disco_fori(disco):
    sez = disco[1].section([0, 1, 0], [0, Q["altezza_totale"] - Q["spessore_flangia"] / 2, 0])
    fori = []
    for c in sez.discrete:
        p = c[:-1][:, [0, 2]]
        centro = (p.max(0) + p.min(0)) / 2
        fori.append((2 * np.hypot(*centro), 2 * np.hypot(*(p - centro).T).max()))
    bulloni = [f for f in fori if abs(f[1] - Q["diametro_fori_bulloni"]) < 0.06]
    assert len(bulloni) == Q["numero_fori_bulloni"]
    assert [f[0] for f in bulloni] == pytest.approx([Q["interasse_fori"]] * 5, abs=0.06)
    assert sum(abs(f[1] - Q["diametro_centraggio"]) < 0.06 for f in fori) == 1


def test_disco_canali(disco):
    """Tagliato a meta' spessore restano tante isole quante alette dice la scheda: in mezzo passa l'aria."""
    sez = disco[1].section([0, 1, 0], [0, Q["spessore_nuovo"] / 2, 0])
    isole = [c for c in sez.discrete if np.hypot(c[:, 0], c[:, 2]).max() > 140]
    assert len(isole) == Q["numero_alette"]
