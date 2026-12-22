"""Misura tubo flessibile e raccordo, e li avvita alla pinza. La piega e' provata nei test del gioco."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, insieme, scheda, solidi
from test_pinza_freno_ant import PINZA, colpi, sposta

TUBO, RACC = scheda("tubo_freno_ant"), scheda("raccordo_tubo_freno_ant")
Q, QR = ({k: v["valore"] for k, v in d["quote"].items()} for d in (TUBO, RACC))
ATTACCO, VERSO, AVVITATO = np.array([-25.17, -62.75, -6.0]), np.array([-0.8662, -0.4997, 0.0]), 9.1  # come FrenoAnteriore


@pytest.mark.parametrize("d", [TUBO, RACC], ids=lambda d: d["id"])
def test_solidi_chiusi(d):
    for v in d["varianti"]:
        for nome, m in solidi(d, v).items():
            assert m.is_watertight and m.volume > 0, (v, nome)


def test_misure_tubo():
    s = solidi(TUBO, "nuovo")
    tutto = trimesh.util.concatenate(list(s.values()))
    assert tutto.extents == pytest.approx([Q["diametro_gommino"], Q["lunghezza"], Q["diametro_gommino"]], abs=0.05)
    for y, chiave in ((18, "chiave_maschio"), (453, "chiave_femmina")):
        p = s["zinco"].section([0, 1, 0], [0, y, 0]).vertices
        piatto = min(np.ptp(p @ [np.cos(a), 0, np.sin(a)]) for a in np.radians(range(0, 180, 1)))
        assert piatto == pytest.approx(Q[chiave], abs=0.05)
    assert 2 * colpi(s["gomma"], [0, 300, 0], [1, 0, 0])[0] == pytest.approx(Q["diametro_esterno"], abs=0.05)


def test_rigonfiamento_visibile():
    p = solidi(TUBO, "gonfio")["gomma"].section([0, 1, 0], [0, 120, 0])
    assert np.ptp(p.vertices[:, 0]) > Q["diametro_esterno"] + 5


def test_massa():
    s = solidi(TUBO, "nuovo")
    kg = 1e-9 * (s["gomma"].volume * 1250 + s["zinco"].volume * 7850)
    print(f"massa tubo: {kg:.3f} kg")
    lo, hi = TUBO["massa_catalogo_kg"]
    assert lo * 0.85 <= kg <= hi * 1.1


def test_avvitato_alla_pinza():
    maschio = solidi(TUBO, "nuovo")["zinco"]
    m = maschio.copy().apply_transform(trimesh.geometry.align_vectors([0, 1, 0], VERSO)).apply_translation(ATTACCO)
    corpo = insieme(solidi(PINZA, "nuova"), "fusione", "lavorato")
    assert compenetrazione(corpo, m) < 0.5
    # Il filetto deve essere davvero in presa: spostato di lato di 0,3 mm urta.
    assert compenetrazione(corpo, sposta(m, z=0.3)) > 1
    fuori = sposta(m, *(VERSO * -3))
    assert compenetrazione(corpo, fuori) > 1, "a fondo corsa si ferma"


def test_raccordo_nella_femmina():
    femmina = solidi(TUBO, "nuovo")["zinco"]
    s = solidi(RACC, "nuovo")
    for m in s.values():
        assert compenetrazione(femmina, sposta(m, y=Q["lunghezza"] - AVVITATO)) < 0.5
    assert compenetrazione(femmina, sposta(s["zinco"], x=0.3, y=Q["lunghezza"] - AVVITATO)) > 1
    assert compenetrazione(s["zinco"], s["tubo_rigido"]) < 0.5
