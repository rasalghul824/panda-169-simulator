"""Ruota anteriore: cerchio, gomma, bulloni e valvola. Misure, pesi, contatti col freno (nuovo e consumato, a ruota che gira), strada di uscita."""
import itertools

import numpy as np
import pytest
import trimesh
from scipy.spatial import cKDTree

import misure as M
from test_freno_ant import P, Q as QF, al_disco, lungo, montato

IDS = ["cerchio_ant", "pneumatico_ant", "bullone_ruota", "valvola_ruota"]
S = {i: M.scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in S[i]["quote"].items()} for i in IDS}
C, G, B = Q["cerchio_ant"], Q["pneumatico_ant"], Q["bullone_ruota"]
MEZZO = -C["campanatura_et"]
IP = C["interasse_fori"] / 2


def pezzi(i, v):
    return {n: al_disco(m) for n, m in M.solidi(S[i], v).items()}


def tutto(i, v):
    s = M.solidi(S[i], v)
    return al_disco(M.insieme(s, *s))


def gira(m, gradi):
    return m.copy().apply_transform(trimesh.transformations.rotation_matrix(np.radians(gradi), [0, 0, 1]))


def sposta(m, x=0.0, y=0.0, z=0.0):
    return m.copy().apply_translation([x, y, z])


def al_posto(m):
    """La valvola dal suo sistema a quello del cerchio, come in freno_anteriore.gd."""
    r, z, g = P["valvola"]
    m = m.copy().apply_transform(trimesh.transformations.rotation_matrix(-np.radians(g), [0, 1, 0]))
    return sposta(m, r, 0, z)


def bulloni(v="nuovo", z=0.0):
    b = tutto("bullone_ruota", v)
    return [sposta(b, IP * np.cos(a), IP * np.sin(a), P["sede_bullone"] + z) for a in np.radians(72 * np.arange(5))]


@pytest.fixture(scope="module")
def cerchio():
    return pezzi("cerchio_ant", "nuovo")


@pytest.fixture(scope="module")
def gomme():
    return {v: tutto("pneumatico_ant", v) for v in S["pneumatico_ant"]["varianti"]}


@pytest.mark.parametrize("i,v", [(i, v) for i in IDS for v in S[i]["varianti"]])
def test_chiuso(i, v):
    m = tutto(i, v)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert min(c.volume for c in m.split(only_watertight=False)) > 20


def raggi(m, z):
    p = m.section([0, 0, 1], [0, 0, z]).vertices
    return np.hypot(p[:, 0], p[:, 1])


def test_canale(cerchio):
    ferro = cerchio["vernice"]
    r, a = C["diametro_calettamento"] / 2 + 9, 1.1
    o = np.array([[r * np.cos(a), r * np.sin(a), MEZZO]] * 2)
    z = ferro.ray.intersects_location(o, [[0, 0, 1], [0, 0, -1]])[0][:, 2]
    su, giu = z[z > MEZZO].min(), z[z < MEZZO].max()
    assert su - giu == pytest.approx(C["larghezza_canale"], abs=1.2)
    assert (su + giu) / 2 == pytest.approx(MEZZO, abs=0.1), "ET"
    assert 2 * raggi(ferro, MEZZO + C["larghezza_canale"] / 2 - 3).max() == pytest.approx(C["diametro_calettamento"], abs=0.4)
    assert 2 * raggi(ferro, 6.0).min() == pytest.approx(C["diametro_foro_centrale"], abs=0.1)
    assert ferro.vertices[np.hypot(*ferro.vertices[:, :2].T) < 80][:, 2].min() == pytest.approx(0, abs=0.01), "la faccia d'appoggio e' a zero"


def test_fori_dei_bulloni(cerchio):
    giri = [c[:-1][:, :2] for c in cerchio["vernice"].section([0, 0, 1], [0, 0, 3.0]).discrete]
    fori = [p for p in giri if np.ptp(p[:, 0]) < 16.5 and 45 < np.hypot(*p.mean(0)) < 65]
    assert len(fori) == C["numero_fori"]
    assert [2 * np.hypot(*((p.max(0) + p.min(0)) / 2)) for p in fori] == pytest.approx([C["interasse_fori"]] * 5, abs=0.1)


def test_dieci_razze(cerchio):
    a = np.linspace(0, 2 * np.pi, 1440, endpoint=False) + 1e-3
    o = np.c_[130 * np.cos(a), 130 * np.sin(a), np.full(1440, 90.0)]
    pieno = cerchio["vernice"].ray.intersects_any(o, np.tile([0, 0, -1.0], (1440, 1)))
    assert np.count_nonzero(~pieno & np.roll(pieno, 1)) == C["razze"]


def test_pesi(cerchio, gomme):
    kc = cerchio["vernice"].volume * S["cerchio_ant"]["materiale"]["densita_kg_m3"] * 1e-9
    kg = gomme["nuovo"].volume * S["pneumatico_ant"]["materiale"]["densita_kg_m3"] * 1e-9
    kb = tutto("bullone_ruota", "nuovo").volume * 7850e-9
    print(f"cerchio {kc:.2f} kg, gomma {kg:.2f} kg, bullone {kb * 1000:.0f} g")
    assert kc == pytest.approx(S["cerchio_ant"]["massa_catalogo_kg"], rel=0.05)
    assert kg == pytest.approx(S["pneumatico_ant"]["massa_catalogo_kg"], rel=0.12)
    assert kb == pytest.approx(S["bullone_ruota"]["massa_catalogo_kg"], rel=0.12)


def test_bullone():
    m = tutto("bullone_ruota", "nuovo")
    assert m.extents[2] == pytest.approx(B["lunghezza_totale"], abs=0.05)
    assert 2 * np.hypot(*m.vertices[:, :2].T).max() == pytest.approx(B["diametro_collare"], abs=0.1)
    assert -m.bounds[0][2] == pytest.approx(B["lunghezza"], abs=0.05)


def rilievo(m, z):
    """Altezza della costa, lontano da intagli e indicatori."""
    p = m.section([0, 0, 1], [0, 0, MEZZO + z]).vertices
    r = np.hypot(p[:, 0], p[:, 1])
    return r[r > 280].max()


@pytest.mark.parametrize("v,centro,bordo", [("nuovo", 8.0, 8.0), ("consumato", 1.5, 1.5), ("bordi", 6.0, 1.8), ("centro", 1.8, 6.0)])
def test_battistrada(gomme, v, centro, bordo):
    """La profondita' scritta nel gioco e' quella vera del modello."""
    for z, atteso in ((4, centro), (74, bordo)):
        assert rilievo(gomme[v], z) - rilievo(gomme["nuovo"], z) + G["battistrada_nuovo"] == pytest.approx(atteso, abs=0.15)
    assert 2 * np.hypot(*gomme["nuovo"].vertices[:, :2].T).max() == pytest.approx(G["diametro_esterno"], abs=0.5)
    assert gomme["nuovo"].extents[2] == pytest.approx(G["larghezza_gonfio"], abs=0.5)


def test_indicatori_di_usura(gomme):
    """A gomma finita gli indicatori da 1,6 mm sono a filo: il solco sparisce in sei punti del giro."""
    for v, atteso in (("nuovo", 1.6), ("consumato", 1.5)):
        p = gomme[v].section([0, 0, 1], [0, 0, MEZZO + 17.5]).vertices
        r, a = np.hypot(p[:, 0], p[:, 1]), np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 60
        f = r > 300
        assert r[f & (a > 0.5) & (a < 3)].max() - r[f & (a > 12) & (a < 50)].max() == pytest.approx(atteso, abs=0.1)


def test_gomma_e_valvola_sul_cerchio(cerchio, gomme):
    ferro = cerchio["vernice"]
    v = al_posto(tutto("valvola_ruota", "nuova"))
    for n, g in gomme.items():
        assert M.compenetrazione(g, ferro) < 0.5, n
        assert M.compenetrazione(g, v) < 0.5, n
    assert M.compenetrazione(v, ferro) < 0.5
    for d in (4, -4):
        assert M.compenetrazione(sposta(gomme["nuovo"], z=d), ferro) > 50, "il tallone la trattiene"
    c = al_posto(pezzi("valvola_ruota", "nuova")["tappo"]).centroid
    assert np.hypot(*c[:2]) == pytest.approx(C["raggio_valvola"], abs=6) and abs(c[1]) < 0.2 and c[0] > 0


@pytest.mark.parametrize("usato", [False, True])
def test_bulloni_in_sede(cerchio, usato):
    freno, ferro = montato(usato), sposta(cerchio["vernice"], z=P["ruota"])
    vicini = {n: freno[n] for n in ("mozzo", "disco_freno_ant", "vite disco", "montante_ant", *[n for n in freno if n.startswith("vite mozzo")])} | {"cerchio": ferro, "tappo": sposta(cerchio["tappo"], z=P["ruota"])}
    for b in bulloni(z=P["ruota"]):
        for n, o in vicini.items():
            assert M.compenetrazione(b, o) < 0.5, n
        assert M.compenetrazione(ferro, sposta(b, z=-0.15)) > 1, "la sfera preme sulla sede"
        assert M.compenetrazione(ferro, sposta(b, x=0.3)) > 1, "la sfera centra la ruota"
        assert M.compenetrazione(freno["mozzo"], sposta(b, x=0.5)) > 1, "filetto in presa"
        punta = b.bounds[0][2] - P["mozzo"]
        assert -QF["mozzo_ant"]["spessore_flangia"] - 3 < punta < -QF["mozzo_ant"]["spessore_flangia"], "prende tutta la flangia e sporge poco"


@pytest.mark.parametrize("usato", [False, True])
def test_la_ruota_gira_libera(cerchio, gomme, usato):
    """Nessun pezzo fermo tocca cerchio, gomma o valvola, in ogni posizione della ruota."""
    freno = montato(usato)
    ferro, tappo = sposta(cerchio["vernice"], z=P["ruota"]), sposta(cerchio["tappo"], z=P["ruota"])
    v = sposta(al_posto(tutto("valvola_ruota", "nuova")), z=P["ruota"])
    gomma = sposta(gomme["consumato" if usato else "nuovo"], z=P["ruota"])
    for n, m in freno.items():
        assert M.compenetrazione(gomma, m) < 0.5, n
        giri = [0] if n in ("mozzo", "disco_freno_ant", "vite disco") else range(0, 72, 6)
        for g in giri:
            for nome, r in (("cerchio", ferro), ("tappo", tappo)):
                assert M.compenetrazione(gira(r, g), m) < 0.5, (g, nome, n)
        for g in giri if len(giri) == 1 else range(0, 360, 10):
            assert M.compenetrazione(gira(v, g), m) < 0.5, (g, "valvola", n)


def test_aria_tra_pinza_e_cerchio(cerchio):
    """Distanza vera in ogni posizione: si confrontano i profili (raggio, z)."""
    for usato in (False, True):
        fr = montato(usato)
        pp = np.vstack([trimesh.sample.sample_surface(fr[n], 60000, seed=1)[0] for n in ("pinza", "supporto_pinza_ant")] + [fr["pinza"].vertices, fr["supporto_pinza_ant"].vertices])
        for nome, m in (("cerchio", cerchio["vernice"]), ("valvola", al_posto(tutto("valvola_ruota", "nuova")))):
            pc = np.vstack([trimesh.sample.sample_surface(m, 200000, seed=1)[0], m.vertices]) + [0, 0, P["ruota"]]
            d = cKDTree(np.c_[np.hypot(pc[:, 0], pc[:, 1]), pc[:, 2]]).query(np.c_[np.hypot(pp[:, 0], pp[:, 1]), pp[:, 2]])[0].min()
            print(f"usato={usato}: aria minima pinza-{nome} {d:.1f} mm")
            assert d > 2.5


def test_strada_di_uscita(cerchio, gomme):
    """Tolti i bulloni la ruota esce dritta senza toccare niente; il bullone esce dalla sua sede."""
    freno = montato(False)
    ruota = {"cerchio": cerchio["vernice"], "tappo": cerchio["tappo"], "gomma": gomme["nuovo"], "valvola": al_posto(tutto("valvola_ruota", "nuova"))}
    for d in lungo(P["percorsi"]["ruota"], 40):
        for (a, r), (n, m) in itertools.product(ruota.items(), freno.items()):
            h = sposta(r, *(d + [0, 0, P["ruota"]]))
            if (h.bounds[0] < m.bounds[1]).all() and (m.bounds[0] < h.bounds[1]).all():
                assert M.compenetrazione(h, m) < 0.5, (a, n, d)
    for z in np.linspace(1.5, 60, 14) // 1.5 * 1.5:
        for b in bulloni(z=z):
            assert M.compenetrazione(b, cerchio["vernice"]) < 0.5 and M.compenetrazione(b, cerchio["tappo"]) < 0.5, z


@pytest.mark.parametrize("bussola", [24.1, 27.6])
def test_entra_la_bussola(cerchio, bussola):
    """Bussola da 17 normale e da avvitatore (dati/attrezzi.json) nel pozzetto del bullone."""
    c = trimesh.creation.cylinder(radius=bussola / 2, height=60, sections=48)
    for a in np.radians(72 * np.arange(5)):
        assert M.compenetrazione(sposta(c, IP * np.cos(a), IP * np.sin(a), P["sede_bullone"] + 12.5 + 30), cerchio["vernice"]) < 0.5


def test_la_ruota_poggia_a_terra(gomme):
    assert np.hypot(*gomme["nuovo"].vertices[:, :2].T).max() == pytest.approx(QF["cavalletto_freno"]["altezza_asse"], abs=0.3)
