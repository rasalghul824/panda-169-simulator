"""Misura i pezzi del freno posteriore e li prova montati, mentre si smontano e mentre frenano."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, scheda, solidi
from posteriore import FACCIA_RUOTA, IDS, MEZZO, PUNTA_RACCORDO, Q, S, SEDE_DADO, monta, pezzi, ruota_e_viti, sp, var
from test_pinza_freno_ant import colpi

QT, QG, QC, QM, QR = (Q[i] for i in ("tamburo_post", "ganascia_post", "cilindretto_post", "mozzo_post", "registro_post"))
PIU_SOLIDI = {"cilindretto_post": {"pistoncini": 2, "gomma": 2}, "piatto_post": {"zinco": 4}}


def urti(a, b, soglia=0.5):
    out = {}
    for n, x in a.items():
        for m, y in b.items():
            if n != m and (x.bounds[0] < y.bounds[1]).all() and (y.bounds[0] < x.bounds[1]).all():
                v = compenetrazione(x, y)
                if v > soglia:
                    out[n, m] = round(v, 1)
    return out


@pytest.fixture(scope="module")
def nuovi():
    return monta(0)


@pytest.fixture(scope="module")
def intorno():
    return ruota_e_viti()


def scegli(t, *inizio):
    return {n: m for n, m in t.items() if n.startswith(inizio)}


def senza(t, *inizio):
    return {n: m for n, m in t.items() if not n.startswith(inizio)}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            if id_ != "tamburo_post":  # corpo e pista del tamburo sono un solido solo: vedi test_tamburo
                assert m.is_watertight and m.volume > 0, (v, n)
                assert len(m.split()) == PIU_SOLIDI.get(id_, {}).get(n, 1), (v, n)


def test_tamburo(nuovi):
    fondo = QT["spessore_flangia"] - QT["altezza_totale"]
    for i, d in enumerate((180.0, 181.5)):
        t = monta(i)["tamburo"]
        assert t.is_watertight and len(t.split()) == 1
        assert t.extents == pytest.approx([QT["diametro_esterno"], QT["altezza_totale"], QT["diametro_esterno"]], abs=0.1)
        assert colpi(t, [0, fondo + 20, 0], [1, 0, 0])[0] + colpi(t, [0, fondo + 20, 0], [-1, 0, 0])[0] == pytest.approx(d, abs=0.1)
        kg = t.volume * 7200e-9
        print(f"tamburo {kg:.2f} kg")
    assert colpi(nuovi["tamburo"], [0, 3.5, 0], [1, 0, 0])[0] * 2 == pytest.approx(QT["diametro_centraggio"], abs=0.05)
    assert nuovi["tamburo"].volume * 7200e-9 == pytest.approx(S["tamburo_post"]["massa_catalogo_kg"][0], rel=0.07)
    assert QT["diametro_interno"] < QT["diametro_massimo"] < 181.5, "la variante usurata e' davvero oltre il limite"


def test_ganascia():
    r = QT["diametro_interno"] / 2 - QG["gioco"]
    for i in (0, 1):
        s = pezzi("ganascia_post", i)
        g = S["ganascia_post"]["varianti"][var("ganascia_post", i)]["misura"]
        p = np.hypot(s["attrito"].vertices[:, 0], s["attrito"].vertices[:, 2])
        assert p.max() == pytest.approx(r - QG["spessore_nuovo"] + g, abs=0.05)
        assert s["attrito"].extents[1] == pytest.approx(QG["larghezza"], abs=0.05)
        # Davanti all'asse, il raggio incontra la guarnizione per tutto il suo spessore.
        assert np.diff(colpi(s["attrito"], [0, MEZZO + 10, 0], [0, 0, -1])[:2])[0] == pytest.approx(g, abs=0.1)


def test_cilindretto_e_mozzo(nuovi):
    s = pezzi("cilindretto_post")
    a = s["pistoncini"]
    assert a.bounds[1][2] - a.bounds[0][2] == pytest.approx(QC["apertura_a_riposo"], abs=0.05)
    sez = a.section([0, 0, 1], [0, 0, 20]).vertices
    assert np.ptp(sez[:, 1]) == pytest.approx(QC["diametro_pistoncini"], abs=0.1)
    kg = s["ghisa"].volume * 7200e-9 + (a.volume + s["zinco"].volume) * 7850e-9
    assert s["ghisa"].volume * 7200e-9 < S["cilindretto_post"]["massa_catalogo_kg"][0] < kg * 1.15
    m = pezzi("mozzo_post")
    assert m["acciaio"].bounds[1][1] - m["anello"].bounds[0][1] == pytest.approx(QM["altezza_totale"], abs=0.05)
    assert 2 * np.hypot(*m["anello"].vertices[:, [0, 2]].T).min() == pytest.approx(QM["diametro_interno"], abs=0.05)
    assert m["acciaio"].extents[0] == pytest.approx(QM["diametro_flangia"], abs=0.1)
    # Il cuscinetto e' vuoto dentro: sfere e gabbia non modellate, quindi il peso puo' solo stare un po' sotto o vicino.
    km = (m["acciaio"].volume + m["anello"].volume) * 7850e-9
    print(f"cilindretto {kg:.2f} kg, mozzo {km:.2f} kg")
    assert km == pytest.approx(S["mozzo_post"]["massa_catalogo_kg"][0], rel=0.1)


@pytest.mark.parametrize("n", [0, 1])
def test_montato(intorno, n):
    t = monta(n)
    assert urti(t, t) == {}
    assert urti(t, intorno) == {}


def test_filetti_e_appoggi(nuovi, intorno):
    t, r = nuovi, intorno
    for a, b, d in (("dado zinco", "fuso vernice_scocca", (0.4, 0, 0)), ("vite cil 0 zinco", "cilindretto ghisa", (0.4, 0, 0)), ("vite cil 1 zinco", "cilindretto ghisa", (0.4, 0, 0))):
        assert compenetrazione(sp(t[a], *d), t[b]) > 0.5, (a, "in presa")
    for a, b in (("raccordo zinco", "cilindretto ghisa"), ("bullone 0", "mozzo acciaio"), ("vite vite_disco_ant", "mozzo acciaio"), ("vite vite_spina_disco_ant", "mozzo acciaio")):
        assert compenetrazione(sp(r[a], 0.4), t[b]) > 0.5, (a, "in presa")
    assert compenetrazione(sp(t["dado zinco"], 0, -0.3), t["mozzo anello"]) > 5, "il dado stringe l'anello interno"
    assert compenetrazione(sp(t["mozzo anello"], 0, -0.3), t["fuso vernice_scocca"]) > 5, "l'anello poggia sulla spalla"
    assert compenetrazione(sp(t["tamburo"], 0, -0.3), t["mozzo acciaio"]) > 5, "il tamburo poggia sul mozzo"
    assert compenetrazione(sp(t["tamburo"], 0.4), t["mozzo acciaio"]) > 0.5, "ed e' centrato"
    assert compenetrazione(sp(t["coperchietto zinco"], 0.3), t["mozzo acciaio"]) > 1
    assert compenetrazione(sp(t["dado zinco"], 0, 0, 0), t["mozzo acciaio"]) < 0.5, "il dado non tocca la parte che gira"


def test_frena(nuovi):
    """Pistoncini fuori di 0,6 mm: le ganasce toccano il tamburo; a riposo no."""
    t = nuovi
    for lato, s in (("ganascia davanti", -1), ("ganascia dietro", 1)):
        assert compenetrazione(t[lato + " attrito"], t["tamburo"]) < 0.5
        assert compenetrazione(sp(t[lato + " attrito"], z=0.6 * s), t["tamburo"]) > 5
    # I pistoncini spingono l'anima delle ganasce, che in basso si appoggia al piatto.
    assert compenetrazione(t["ganascia davanti vernice"], sp(t["cilindretto pistoncini"], z=-0.3)) > 0.5
    assert compenetrazione(t["ganascia dietro vernice"], sp(t["cilindretto pistoncini"], z=0.3)) > 0.5
    assert compenetrazione(sp(t["ganascia davanti vernice"], z=0.4), t["piatto vernice"]) > 0.5
    # Freno a mano: la leva gira attorno al perno e spinge il puntone in avanti.
    perno = [-54.0, 0, 51.0]
    a = np.radians(3)
    leva = t["leva zinco"].copy().apply_transform(trimesh.transformations.rotation_matrix(a, [0, 1, 0], perno))
    leva2 = t["leva zinco"].copy().apply_transform(trimesh.transformations.rotation_matrix(-a, [0, 1, 0], perno))
    avanti = leva if leva.centroid[2] < t["leva zinco"].centroid[2] else leva2
    assert compenetrazione(avanti, t["registro zinco"]) > 1
    assert compenetrazione(sp(t["registro acciaio"], z=-0.5), t["ganascia davanti vernice"]) > 0.5


def test_smontaggio(nuovi, intorno):
    """Stesso ordine del gioco. Ogni pezzo esce senza toccare quello che resta."""
    t = dict(nuovi)
    resta = {**t, **scegli(intorno, "raccordo")}

    def esce(nomi, percorso, gomma=()):
        via = scegli(resta, *nomi)
        assert via, nomi
        for n in via:
            resta.pop(n)
        for p in percorso:
            u = urti({n: sp(m, *p) for n, m in via.items()}, resta)
            u = {k: v for k, v in u.items() if not set(k) & set(gomma)}
            assert u == {}, (nomi, p)

    fuori = [(0, y, 0) for y in (0.5, 2, 5, 10, 20, 35, 55, 80)]
    esce(["tamburo"], fuori)
    esce(["coperchietto"], fuori)
    esce(["dado"], fuori[4:])  # prima si svita
    esce(["mozzo"], fuori)
    esce(["molla bassa"], fuori[5:])  # si sgancia piegandola: conta che poi sia libera
    for f in ("fermo davanti", "fermo dietro"):
        esce([f + " molla", f + " zinco"], fuori[2:])
        esce([f + " perno"], [(0, -y, 0) for y in (1, 5, 20, 40, 60)])
    esce(["cavo"], [(0, -y, 0) for y in (4.5,)], gomma=("piatto vernice",))
    # Ganasce con puntone, leva e molla alta: dritte verso la ruota, scostate dai pistoncini.
    esce(["ganascia", "registro", "leva", "molla alta"], [(0, y, 0) for y in (0.5, 2, 5, 10, 20, 30, 45, 60)])
    for v in ("vite cil 0", "vite cil 1"):
        esce([v], [(0, -y, 0) for y in (11.5, 20, 30)])
    esce(["raccordo"], [(0, -y, 0) for y in (9.5, 15, 30)])
    esce(["cilindretto"], fuori)


def test_pezzi_in_comune():
    """Bulloni ruota, viti da 12 e raccordo sono quelli dell'anteriore: le quote devono restare uguali."""
    a, d = ({k: v["valore"] for k, v in scheda(i)["quote"].items()} for i in ("mozzo_ant", "disco_freno_ant"))
    assert (a["diametro_filetto_ruota"], a["passo_filetto_ruota"], a["diametro_filetto_disco"]) == (QM["diametro_filetto_ruota"], QM["passo_filetto_ruota"], QM["diametro_filetto_viti"])
    assert (d["spessore_flangia"], d["interasse_fori"]) == (FACCIA_RUOTA, QT["interasse_fori"])
    assert QG["diametro_tamburo"] == QT["diametro_interno"]
    assert PUNTA_RACCORDO < 0 and SEDE_DADO < 0
