"""Scocca anteriore e pianale: solidi chiusi, viti in presa, ogni pezzo retto davvero, nessun contatto con tutta l'auto ferma e in moto, smontaggio possibile."""
import numpy as np
import pytest
import elettrico as E
import raffreddamento as W
import scarico as Z
from alimentazione import SEDI as DELLA_BENZINA, montati as benzina
from cambio import solido
from misure import GAME, scheda, solidi
from motore import urti
from scocca import IDS, Q, S, SEDI, montati, pezzo, ruota_sterzata
from sterzo import specchia

# Vite -> pezzo che porta il dado saldato.
PORTA = {"vite_scocca_m10 0": "longherone_ant destro", "vite_scocca_m10 2": "longherone_ant sinistro", "vite_scocca_m8 traversa 0": "longherone_ant destro", "vite_scocca_m8 traversa 2": "longherone_ant sinistro",
         "vite_scocca_m8 supporto 0": "longherone_ant sinistro", "vite_scocca_m8 batteria": "supporto_batteria", "vite_scocca_m6 radiatore 0": "traversa_superiore_ant", "vite_scocca_m6 radiatore 1": "traversa_superiore_ant",
         "vite_scocca_m6 vaschetta 0": "staffa_vaschetta", "vite_scocca_m6 vaschetta 1": "staffa_vaschetta", "vite_scocca_m6 piede 0": "longherone_ant sinistro"}


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def auto():
    return {k: m for k, m in E.vicini().items() if not k.startswith("scocca ")}


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


def su(m):
    """Altezza minima e massima."""
    b = m.bounding_box()
    return -b[3], -b[0]


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    n = max(len(S[id_]["varianti"]), 1)
    for k in range(n):
        for sx in (False, True):
            m = pezzo(id_, k, sx)
            assert m.is_watertight and m.volume > 0
            # Gli scatolati hanno un vuoto dentro: una pelle fuori, le altre rovesciate.
            parti = m.split(only_watertight=False)
            fuori = [p for p in parti if p.volume > 0]
            assert len(fuori) == 1, "un pezzo solo"
            vuoti = [p.centroid for p in parti if p.volume < 0]
            assert all((p > fuori[0].bounds[0]).all() and (p < fuori[0].bounds[1]).all() for p in vuoti)
            assert solido(m).volume() == pytest.approx(m.volume, rel=1e-3), "niente parti rovesciate"


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "scocca"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_nessun_contatto(fermo, auto):
    assert urti(fermo) == {}
    assert urti(fermo, auto) == {}
    assert urti(fermo, E.montati()) == {}


def test_in_moto(fermo):
    """Pedali, marce e freno a mano."""
    assert urti(E.in_moto(), fermo) == {}


@pytest.mark.parametrize("variante", (0, 1))
def test_varianti_senza_contatti(variante, auto):
    m = montati(variante)
    assert urti(m) == {} and urti(m, auto) == {}


@pytest.mark.parametrize("gradi", (0, 4, 8, 12, 15))
def test_escursione_dell_assale(fermo, gradi):
    from freni import dietro
    assert urti(fermo, {k: solido(x) for k, x in dietro(gradi).items()}) == {}


@pytest.mark.parametrize("gradi", (-38, -25, -12, 0, 12, 25, 38))
def test_ruota_sterzata(fermo, gradi):
    """La gomma girata non tocca il puntone, da nessuno dei due lati."""
    r = ruota_sterzata(gradi)
    assert urti({"ruota": solido(r), "ruota sx": solido(specchia(r))}, fermo) == {}


@pytest.mark.parametrize("gradi", (-Z.DONDOLIO, Z.DONDOLIO))
def test_motore_che_dondola(fermo, auto, gradi):
    giro = Z.dondola(gradi)[:3]
    mobili = {k: m.transform(giro) for k, m in auto.items() if k.startswith(("motore ", "cambio ")) and "supporto" not in k}
    assert len(mobili) > 50 and urti(fermo, mobili) == {}
    assert urti(fermo, Z.montati(gradi)) == {}


@pytest.mark.parametrize("vite", PORTA)
def test_filetti_in_presa(fermo, vite):
    asse = np.array(SEDI[vite]["base"][1])
    assert tocca(fermo[vite], fermo[PORTA[vite]], *(asse * 0.4)) > 1.0


def test_dadi_del_serbatoio(fermo):
    """Le quattro viti del serbatoio si avvitano davvero nel pianale, e l'orecchia ci appoggia contro."""
    b = benzina()
    viti = [k for k in b if k.startswith("vite_serbatoio")]
    assert len(viti) == 4
    for k in viti:
        assert tocca(b[k], fermo["pianale"], 0.4, 0, 0) > 1.0, k
    assert tocca(b["serbatoio_benzina plastica"], fermo["pianale"], -0.3, 0, 0) > 50
    for v in DELLA_BENZINA.values():        # quattro appoggi separati, uno per vite
        if v["id"] == "vite_serbatoio":
            import manifold3d
            zona = manifold3d.Manifold.cube([40, 60, 60], True).translate([v["p"][0] - 20, v["p"][1], v["p"][2]])
            assert ((b["serbatoio_benzina plastica"].translate([-0.3, 0, 0]) ^ fermo["pianale"]) ^ zona).volume() > 5, v["nome"]


def test_ganci_saldati(fermo):
    """Ogni gancio di scarico arriva al pianale: la piastra ci poggia contro."""
    ganci = {k: m for k, m in Z.montati().items() if k.startswith("gancio_scarico")}
    assert len(ganci) == 4
    for k, m in ganci.items():
        assert tocca(m, fermo["pianale"], -0.3, 0, 0) > 100, k


def test_radiatore_retto(fermo):
    """Ogni gommino e' trattenuto nei due versi dalla sua lamiera, e il radiatore non esce verso l'alto."""
    acqua = W.montati()
    dove = {0: "staffa_radiatore 0", 1: "staffa_radiatore 1", 2: "traversa_rinforzo_ant", 3: "traversa_rinforzo_ant"}
    for k, p in dove.items():
        g = acqua[f"gommino_radiatore {k} gomma"]
        assert tocca(g, fermo[p], 1.5, 0, 0) > 5 and tocca(g, fermo[p], -1.5, 0, 0) > 5, k
        assert tocca(g, fermo[p], 0, 0.5, 0) > 0.5 and tocca(g, fermo[p], 0, 0, 0.5) > 0.5, k
    for k in (0, 1):
        assert tocca(fermo[f"staffa_radiatore {k}"], fermo["traversa_superiore_ant"], 0, 0, -0.3) > 50


def test_vaschetta_retta(fermo):
    v = W.montati()["vaschetta_acqua plastica"]
    assert tocca(v, fermo["staffa_vaschetta"], 0.3, 0, 0) > 50
    for k in (0, 1):
        assert tocca(fermo[f"vite_scocca_m6 vaschetta {k}"], v, 0.3, 0, 0) > 5, "la testa stringe l'orecchia"
    assert tocca(fermo["staffa_vaschetta"], fermo["longherone_ant sinistro"], 0.3, 0, 0) > 100


def test_batteria_ferma(fermo):
    """Il supporto regge la vaschetta, la fascia trattiene la batteria verso l'alto ed e' agganciata sotto."""
    e = {k: E.montati(senza=E.CABLAGGI)[k] for k in ("batteria coperchio", "batteria cassa", "vaschetta_batteria lamiera")}
    assert tocca(e["vaschetta_batteria lamiera"], fermo["supporto_batteria"], 0.3, 0, 0) > 1000
    assert tocca(e["batteria coperchio"], fermo["staffa_batteria"], -0.4, 0, 0) > 5
    assert tocca(fermo["staffa_batteria"], fermo["supporto_batteria"], -0.4, 0, 0) > 20, "il gancio prende sotto il piano"
    assert tocca(fermo["supporto_batteria"], fermo["longherone_ant sinistro"], 0.3, 0, 0) > 100


def test_fusibili_davanti():
    """Visto sull'auto dell'utente: la centralina sta davanti alla batteria."""
    m = E.montati(senza=E.CABLAGGI)
    assert m["centralina_vano_motore scatola"].bounding_box()[5] < m["batteria cassa"].bounding_box()[2]


def test_si_smonta(fermo, auto):
    """Tolti staffe e traversa superiore il radiatore sale dritto; il serbatoio scende dai suoi appoggi."""
    acqua = {k: m for k, m in W.montati().items() if k.startswith(("radiatore", "elettroventola"))}
    resto = {k: m for k, m in fermo.items() if not k.startswith(("staffa_radiatore", "traversa_superiore", "vite_scocca_m6 radiatore", "vite_scocca_m8 traversa"))}
    for x in (5, 30, 80, 160, 300):
        assert urti({k: m.translate([-x, 0, 0]) for k, m in acqua.items()}, resto) == {}, x
    assert urti({k: m.translate([-30, 0, 0]) for k, m in acqua.items()}, fermo) != {}, "con la traversa montata non esce"
    b = {k: m for k, m in benzina().items() if k.startswith(("serbatoio_benzina", "pompa_benzina", "ghiera", "guarnizione"))}
    for x in (5, 40, 120, 300):
        assert urti({k: m.translate([x, 0, 0]) for k, m in b.items()}, fermo) == {}, x


def test_pompa_dal_foro(fermo):
    """Dal foro sotto il sedile passano ghiera e pompa: si cambia senza calare il serbatoio."""
    b = {k: m for k, m in benzina().items() if k.startswith("ghiera_pompa")}
    for x in (10, 30, 60, 120):
        assert urti({k: m.translate([-x, 0, 0]) for k, m in b.items()}, fermo) == {}, x


def test_luce_da_terra(fermo):
    """Auto a terra: niente della scocca sotto lo scarico."""
    assert min(su(m)[0] for m in fermo.values()) > -90


def test_quote():
    for i, chi in (("pianale", "spessore"), ("staffa_radiatore", "spessore"), ("supporto_batteria", "spessore")):
        assert 0.8 <= Q[i][chi] <= 3.0
    b = pezzo("staffa_batteria").bounds
    assert b[1][1] - b[0][1] == pytest.approx(Q["staffa_batteria"]["larghezza"], abs=0.05)
    f = pezzo("pianale").section(plane_origin=[-255.6, 0, 0], plane_normal=[1, 0, 0])
    cerchi = [np.ptp(np.array(p), axis=0) for p in f.discrete]
    assert any(np.allclose(c[1:], Q["pianale"]["foro_pompa"], atol=0.5) for c in cerchi), "foro della pompa"
