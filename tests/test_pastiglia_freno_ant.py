"""Misura la pastiglia esportata e ne controlla l'accoppiamento col disco."""
import numpy as np
import pytest
from misure import scheda, solidi

D, DISCO = scheda("pastiglia_freno_ant"), scheda("disco_freno_ant")
Q = {k: v["valore"] for k, v in D["quote"].items()}
QD = {k: v["valore"] for k, v in DISCO["quote"].items()}


@pytest.fixture(scope="module", params=list(D["varianti"]))
def var(request):
    return D["varianti"][request.param]["spessore"], solidi(D, request.param)


def test_tre_solidi_chiusi(var):
    assert set(var[1]) == {"vernice_nera", "attrito", "lamierino"}
    for nome, m in var[1].items():
        assert m.is_watertight and m.volume > 0, nome


def test_ingombro_piastra(var):
    x, y, z = var[1]["vernice_nera"].extents
    assert (x, z, y) == pytest.approx((Q["larghezza"], Q["altezza"], Q["spessore_piastra"]), abs=0.03)


def test_spessori(var):
    s, m = var
    assert m["attrito"].extents[1] == pytest.approx(s, abs=0.01)
    assert m["attrito"].bounds[1][1] == pytest.approx(Q["spessore_lamierino"] + Q["spessore_piastra"] + s, abs=0.01)


def test_spessore_totale_nuova():
    m = solidi(D, "nuova")
    assert max(x.bounds[1][1] for x in m.values()) - min(x.bounds[0][1] for x in m.values()) == pytest.approx(Q["spessore_totale"], abs=0.01)


def test_guarnizione_appoggiata_sulla_piastra(var):
    """In pianta la guarnizione non deve sporgere dall'acciaio che la sostiene."""
    m = var[1]
    y = Q["spessore_lamierino"] + Q["spessore_piastra"] - 1
    piastra = m["vernice_nera"].section([0, 1, 0], [0, y, 0])
    from shapely.geometry import Polygon
    sagoma = max((Polygon(c[:, [0, 2]]) for c in piastra.discrete), key=lambda p: p.area)
    appoggio = Polygon(m["attrito"].section([0, 1, 0], [0, y + 1.5, 0]).discrete[0][:, [0, 2]])
    assert appoggio.within(sagoma)


def test_fori_delle_ali(var):
    y = Q["spessore_lamierino"] + Q["spessore_piastra"] / 2
    fori = [c for c in var[1]["vernice_nera"].section([0, 1, 0], [0, y, 0]).discrete if np.ptp(c[:, 0]) < 10]
    assert len(fori) == 2
    centri = sorted((c[:, 0].max() + c[:, 0].min()) / 2 for c in fori)
    assert centri[1] - centri[0] == pytest.approx(Q["interasse_fori"], abs=0.05)
    assert [np.ptp(c[:, 0]) for c in fori] == pytest.approx([Q["diametro_fori"]] * 2, abs=0.05)


def test_scanalatura_sparisce_con_l_usura():
    for nome, v in D["varianti"].items():
        m = solidi(D, nome)["attrito"]
        colpi = m.ray.intersects_location([[0, 50, 0]], [[0, -1, 0]])[0][:, 1]
        fondo = colpi.max() - (Q["spessore_lamierino"] + Q["spessore_piastra"])
        assert fondo == pytest.approx(min(v["spessore"], Q["fondo_scanalatura"]), abs=0.02), nome


def test_massa_serie_come_catalogo():
    dens = D["materiale"]["densita_kg_m3"]
    m = solidi(D, "nuova")
    kg = 4e-9 * (m["vernice_nera"].volume * dens["piastra"] + m["attrito"].volume * dens["guarnizione"]
                 + m["lamierino"].volume * dens["lamierino"])
    print(f"massa serie: {kg:.3f} kg")
    lo, hi = D["massa_catalogo_kg"]
    assert lo <= kg <= hi, f"{kg:.3f} kg"


def raggi(m):
    """Distanza dall'asse ruota con la pastiglia montata (in Godot il bordo del disco e' verso -Z)."""
    return np.hypot(m.vertices[:, 0], m.vertices[:, 2] - Q["raggio_montaggio"])


def test_guarnizione_dentro_la_pista_del_disco(var):
    r = raggi(var[1]["attrito"])
    assert QD["diametro_interno_usura"] / 2 <= r.min() and r.max() <= QD["diametro_esterno_pista"] / 2 + 0.05


def test_usura_del_disco_segue_la_pastiglia(var):
    r = raggi(var[1]["attrito"])
    assert r.min() - QD["diametro_interno_usura"] / 2 < 1.5
    assert QD["diametro_esterno_pista"] / 2 - r.max() < 1.5


def test_non_tocca_la_campana(var):
    assert min(raggi(m).min() for m in var[1].values()) > QD["diametro_esterno_campana"] / 2 + 3
