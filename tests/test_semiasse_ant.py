"""Misura semiasse e dado da 32 e li prova nel mozzo."""
import numpy as np
import pytest
from avantreno import Q, QS, SCHEDE, SPALLAMENTO, monta, tutto_di
from misure import compenetrazione, insieme, scheda, solidi
from test_mozzo_ant import CENTRO, CUSC, FACCIA, MOZZO
from test_pinza_freno_ant import colpi, sposta
from test_supporto_pinza_ant import tutto

QN = Q["dado_semiasse_ant"]


@pytest.mark.parametrize("sx", [False, True])
def test_solidi_e_lunghezza(sx):
    for v in SCHEDE["semiasse_ant"]["varianti"]:
        s = tutto_di("semiasse_ant", v, sx)
        assert set(s) == {"giunto", "albero", "interno", "gomma", "gomma_cambio"}
        for n, m in s.items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, n)
        lunga = max(m.bounds[1][1] for m in s.values()) - min(m.bounds[0][1] for m in s.values())
        assert lunga == pytest.approx(QS["lunghezza_sinistra" if sx else "lunghezza"], abs=0.1)
        p = s["albero"].section([0, 1, 0], [0, -300, 0]).vertices
        assert 2 * np.hypot(p[:, 0], p[:, 2]).max() == pytest.approx(QS["diametro_albero_sinistra" if sx else "diametro_albero"], abs=0.05)


def test_giunto():
    g = tutto_di("semiasse_ant")["giunto"]
    assert g.extents[0] == pytest.approx(QS["diametro_giunto_ruota"], abs=0.1)
    assert g.extents[1] == pytest.approx(QS["lunghezza_giunto_ruota"], abs=0.1)
    a = np.linspace(0, 2 * np.pi, 3600, endpoint=False) + 1e-4
    pieno = g.contains(np.c_[12.1 * np.cos(a), np.full(3600, 20.3), 12.1 * np.sin(a)])
    assert np.count_nonzero(pieno & ~np.roll(pieno, 1)) == QS["denti_ruota"] == scheda("mozzo_ant")["quote"]["denti"]["valore"]


def test_nel_mozzo():
    t = monta()
    g, dado = t["semiasse giunto"], t["dado semiasse"]
    mozzo = sposta(tutto(MOZZO, "nuovo"), y=FACCIA)
    esterno_interno = sposta(solidi(CUSC, "nuovo")["acciaio"], y=FACCIA + CENTRO)
    for a, b in ((g, mozzo), (dado, mozzo), (g, dado), (g, esterno_interno)):
        assert compenetrazione(a, b) < 0.5
    # Lo scanalato trascina: girato di mezzo dente non entra piu'.
    import trimesh
    storto = g.copy().apply_transform(trimesh.transformations.rotation_matrix(np.pi / 22, [0, 1, 0]))
    assert compenetrazione(storto, mozzo) > 100
    # Il dado tira: giunto contro il cuscinetto da dentro, dado contro il mozzo da fuori.
    assert compenetrazione(sposta(g, y=0.3), esterno_interno) > 5 and compenetrazione(sposta(dado, y=-0.3), mozzo) > 5
    assert compenetrazione(sposta(dado, x=0.4), g) > 0.5, "filetti in presa"
    assert SPALLAMENTO == pytest.approx(16.5 - (FACCIA + CENTRO), abs=0.01)


def test_dado():
    for v in SCHEDE["dado_semiasse_ant"]["varianti"]:
        m = insieme(solidi(SCHEDE["dado_semiasse_ant"], v), "zinco")
        assert m.is_watertight and len(m.split()) == 1
        assert m.extents[1] == pytest.approx(QN["altezza"], abs=0.05)
        assert m.extents[2] == pytest.approx(QN["chiave"], abs=0.1)
    assert colpi(m, [0, 7, 0], [0, 0, 1])[0] < QN["diametro_filetto"] / 2


def test_la_bussola_passa_dal_cerchio():
    """Il dado si allenta a ruota montata: una bussola da 32 (esterno circa 44 mm) entra dal foro centrale."""
    assert scheda("cerchio_ant")["quote"]["diametro_foro_centrale"]["valore"] > 44 + 5
