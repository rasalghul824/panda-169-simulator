"""Misura montante, anello elastico, ammortizzatore e bulloni, e li prova montati con freno e ruota."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, scheda, solidi
from test_mozzo_ant import CENTRO, CUSC, FACCIA, MOZZO
from test_pinza_freno_ant import DISCO, PERNO, PINZA, colpi, montaggio, sposta
from test_ruota_ant import CER, GOM, Y
from test_supporto_pinza_ant import PUNTA_PERNO, PUNTA_VITE, QS, RP, SUPP, VITE, pinza_montata, tutto

MONT, ANELLO, AMM, BUL, DADO = (scheda(i) for i in ("montante_ant", "anello_cuscinetto_ant", "ammortizzatore_ant", "bullone_montante_ant", "dado_montante_ant"))
QM, QN, QA, QB, QD = ({k: v["valore"] for k, v in d["quote"].items()} for d in (MONT, ANELLO, AMM, BUL, DADO))
ALFA = np.radians(QM["inclinazione"])
SU, FUORI = np.array([-np.cos(ALFA), -np.sin(ALFA), 0]), np.array([-np.sin(ALFA), np.cos(ALFA), 0])
ALTO = np.array([-QM["altezza_bullone_superiore"], -QM["rientro_bullone_superiore"], 0])
# Come FrenoAnteriore._posa_gamba: colonne = lato ruota, alto, indietro.
GAMBA = np.eye(4)
GAMBA[:3, :3] = np.c_[FUORI, SU, [0, 0, 1]]
GAMBA[:3, 3] = ALTO - FUORI * QA["distanza_bulloni"]
MEZZA = QA["luce_staffa"] / 2 + QA["spessore_staffa"] + 0.02


def gamba(m, x=0, y=0):
    """Dal sistema dell'ammortizzatore a quello della ruota, dopo uno spostamento lungo i suoi assi."""
    return m.copy().apply_translation([x, y, 0]).apply_transform(GAMBA)


def fissaggio(m, livello, z):
    """Bullone o dado girati con l'asse avanti-indietro."""
    giro = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])
    return gamba(m.copy().apply_transform(giro).apply_translation([QA["distanza_bulloni"], -livello * QA["interasse_bulloni"], z]))


@pytest.fixture(scope="module")
def montante():
    return tutto(MONT, "nuovo")


@pytest.fixture(scope="module")
def corpo():
    return tutto(AMM, "nuovo")


@pytest.fixture(scope="module")
def fissaggi():
    return [fissaggio(tutto(BUL, "nuovo"), i, -MEZZA) for i in (0, 1)], [fissaggio(tutto(DADO, "nuovo"), i, MEZZA) for i in (0, 1)]


@pytest.mark.parametrize("d", [MONT, ANELLO, BUL, DADO], ids=lambda d: d["id"])
def test_solidi_chiusi_e_in_un_pezzo(d):
    for v in d["varianti"]:
        m = tutto(d, v)
        assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, v


def test_ammortizzatore_chiuso_in_ogni_variante():
    for v in AMM["varianti"]:
        s = solidi(AMM, v)
        assert set(s) == {"vernice", "zinco", "cromo"}
        for nome, m in s.items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, nome)
        for a, b in (("vernice", "zinco"), ("vernice", "cromo"), ("zinco", "cromo")):
            assert compenetrazione(s[a], s[b]) < 0.5, (v, a, b)


def raggi(m, y, passo=1.0):
    p = m.section([0, 1, 0], [0, y, 0]).vertices
    return np.hypot(p[:, 0], p[:, 2])


def test_sede_del_cuscinetto(montante):
    fondo = FACCIA + CENTRO - 16.5
    assert 2 * raggi(montante, 2).min() == pytest.approx(QM["diametro_sede_cuscinetto"], abs=0.1)
    assert 2 * raggi(montante, FACCIA + CENTRO + 17.5).min() == pytest.approx(QM["diametro_battuta"], abs=0.05)
    # Gola: lungo l'asse, subito fuori dalla sede, tra le due spalle.
    r = QM["diametro_sede_cuscinetto"] / 2 + 0.7
    y = fondo - QM["larghezza_gola_anello"] / 2
    o = [r * np.cos(1.0), y, r * np.sin(1.0)]
    assert colpi(montante, o, [0, 1, 0])[0] + colpi(montante, o, [0, -1, 0])[0] == pytest.approx(QM["larghezza_gola_anello"], abs=0.05)
    assert 2 * raggi(montante, y).min() == pytest.approx(QM["diametro_gola_anello"], abs=0.1)


def test_fori(montante):
    zi = -14 - QM["spessore_orecchie"] / 2
    centri = []
    for x in (-50, 50):
        a, b = (colpi(montante, [x, zi, -QM["distanza_pinza"]], [s, 0, 0])[0] for s in (1, -1))
        assert a + b == pytest.approx(QM["diametro_foro_pinza"], abs=0.1)
        centri.append(x + (a - b) / 2)
    assert centri[1] - centri[0] == pytest.approx(QM["interasse_pinza"], abs=0.05)
    assert (QM["interasse_pinza"], QM["distanza_pinza"]) == (QS["interasse_viti"], QS["raggio_viti_y"]), "montante e supporto devono usare le stesse quote"
    for i in (0, 1):
        o = ALTO - SU * QM["interasse_bulloni"] * i
        d = [colpi(montante, o, v)[0] for v in (SU, -SU)]
        assert sum(d) == pytest.approx(QM["diametro_foro_bulloni"], abs=0.1) and abs(d[0] - d[1]) < 0.1


def test_misure_ammortizzatore():
    for v, lungo in (("nuovo", QA["lunghezza_estesa"]), ("scarico", QA["lunghezza_compressa"])):
        s = solidi(AMM, v)
        assert tutto(AMM, v).extents[1] == pytest.approx(lungo, abs=0.05)
        cima = s["zinco"].bounds[1][1]
        assert cima - s["vernice"].bounds[0][1] == pytest.approx(QA["lunghezza_corpo"], abs=0.05)
        assert 2 * raggi(s["cromo"], cima + 4).max() == pytest.approx(QA["diametro_stelo"], abs=0.05)
    p = solidi(AMM, "nuovo")["vernice"].section([0, 1, 0], [0, 60, 0]).vertices
    assert np.ptp(p[:, 0]) == pytest.approx(QA["diametro_corpo"], abs=0.05)
    corsa = QA["lunghezza_estesa"] - QA["lunghezza_compressa"]
    assert corsa < QA["lunghezza_corpo"] - 60, "lo stelo rientrato deve stare nel tubo"


def test_massa_ammortizzatore():
    """Il modello e' pieno: la massa si ricostruisce con tubi, stelo e olio di spessori tipici (stimati)."""
    s = solidi(AMM, "nuovo")
    cima, fondo = s["zinco"].bounds[1][1], s["vernice"].bounds[0][1]
    tubo = np.pi / 4 * QA["diametro_corpo"] ** 2 * (QA["lunghezza_corpo"] - 10)
    lamiere = s["vernice"].volume - tubo
    guscio = np.pi / 4 * (45 ** 2 - 40.6 ** 2) * QA["lunghezza_corpo"] + np.pi / 4 * (32.4 ** 2 - 30 ** 2) * 290
    stelo = s["cromo"].volume + np.pi / 4 * 20 ** 2 * 80
    kg = (lamiere + guscio + stelo + s["zinco"].volume * 0.5) * 7850e-9 + 0.25 + 0.15  # olio, pistone e valvole
    print(f"ammortizzatore: {kg:.2f} kg, lamiere {lamiere * 7850e-9:.2f} kg, corpo {cima - fondo:.0f} mm")
    assert kg == pytest.approx(AMM["massa_catalogo_kg"][0], rel=0.2), "spessori e olio sono ipotesi: basta l'ordine di grandezza"


def test_masse(montante):
    kg = montante.volume * 7100e-9
    print(f"montante: {kg:.2f} kg, anello {tutto(ANELLO, 'nuovo').volume * 7850e-6:.1f} g, bullone {tutto(BUL, 'nuovo').volume * 7850e-6:.0f} g")
    assert 1.5 < kg < 4, "nessun dato di catalogo: solo un controllo di plausibilita'"


def anello_montato(giro=0):
    m = tutto(ANELLO, "nuovo").copy().apply_transform(trimesh.transformations.rotation_matrix(-np.radians(150 + giro), [0, 1, 0]))
    return sposta(m, y=FACCIA + CENTRO - 16.5 - QN["spessore"] / 2 - 0.05)


def test_anello_e_battuta_bloccano_il_cuscinetto(montante):
    cusc = [sposta(m, y=FACCIA + CENTRO) for m in solidi(CUSC, "nuovo").values()]
    anello = anello_montato()
    for c in cusc:
        assert compenetrazione(montante, c) < 0.5 and compenetrazione(anello, c) < 0.5
    assert compenetrazione(montante, anello) < 0.5
    esterno = sposta(solidi(CUSC, "nuovo")["acciaio"], y=FACCIA + CENTRO)
    assert compenetrazione(montante, sposta(esterno, y=0.2)) > 5, "verso la ruota lo ferma la battuta"
    assert compenetrazione(anello, sposta(esterno, y=-0.3)) > 5, "verso il centro lo ferma l'anello"
    assert compenetrazione(montante, sposta(anello, y=-0.5)) > 5, "la gola trattiene l'anello"


def test_apertura_dell_anello_davanti_al_sensore(montante):
    """Dal foro del sensore si deve vedere l'anello magnetico: niente anello elastico in mezzo."""
    a = np.radians(60)
    d = np.array([-np.sin(a), 0, np.cos(a)])
    y = FACCIA + CENTRO - 16.5 - 1.3
    m = anello_montato()
    assert not m.contains([d * 32.5 + [0, y, 0]])[0] and m.contains([-d * 32.5 + [0, y, 0]])[0]
    assert len(colpi(montante, d * 25 + [0, -20.5, 0], d)) == 0, "il foro e' passante"


def test_montante_con_freno(montante):
    y_n = montaggio("nuovo", "nuova")
    viti = [sposta(tutto(VITE, "nuova"), x=x, y=PUNTA_VITE, z=-QS["raggio_viti_y"]) for x in (-50, 50)]
    guida = sposta(tutto(PERNO, "nuovo"), x=-scheda("pinza_freno_ant")["quote"]["distanza_guida"]["valore"], y=PUNTA_PERNO, z=-RP)
    altri = {"mozzo": sposta(tutto(MOZZO, "nuovo"), y=FACCIA), "disco": tutto(DISCO, "nuovo"), "disco usurato": tutto(DISCO, "usurato"), "supporto": tutto(SUPP, "nuovo"),
             "vite alta": viti[0], "vite bassa": viti[1], "guida": guida, "pinza": pinza_montata("nuovo", "nuova"), "pinza usurata": pinza_montata("usurato", "usurata"),
             "pinza aperta": pinza_montata("nuovo", "nuova", 75), "gomma pinza": sposta(solidi(PINZA, "nuova")["gomma"], y=y_n[2], z=-RP)}
    for nome, m in altri.items():
        assert compenetrazione(montante, m) < 0.5, nome
    # Il supporto appoggia davvero sulle orecchie e la testa della vite stringe dall'altra parte.
    assert compenetrazione(montante, sposta(altri["supporto"], y=-0.3)) > 20
    assert compenetrazione(montante, sposta(viti[0], y=0.3)) > 20


def test_supporto_e_pinza_si_spostano(montante, corpo):
    """Percorso di FrenoAnteriore.LEGATA: prima si stacca di 0,9 mm dalle orecchie (STACCO), poi scorre."""
    for t in [0.05, *np.linspace(0.1, 1, 10)]:
        for m in (tutto(SUPP, "nuovo"), pinza_montata("nuovo", "nuova", 75)):
            m = sposta(m, x=-32 * t, y=0.9, z=-74 * t)
            assert compenetrazione(tutto(DISCO, "nuovo"), m) < 0.5
            assert compenetrazione(montante, m) < 0.5 and compenetrazione(gamba(corpo), m) < 0.5, f"a {t:.1f}"


def test_ammortizzatore_sul_montante(montante, corpo, fissaggi):
    bulloni, dadi = fissaggi
    g = gamba(corpo)
    assert compenetrazione(g, montante) < 0.5
    for m in bulloni + dadi:
        assert compenetrazione(g, m) < 0.5 and compenetrazione(montante, m) < 0.5
    for b, d in zip(bulloni, dadi):
        assert compenetrazione(b, d) < 0.5
        assert compenetrazione(b, sposta(d, x=0.4)) > 0.5, "filetti in presa"
        assert b.bounds[1][2] > d.bounds[1][2] + 1, "il bullone sporge dal dado"
    # Con i bulloni infilati l'ammortizzatore non si sfila e non ruota.
    assert compenetrazione(gamba(corpo, x=-1), bulloni[0]) > 5
    freno = [pinza_montata("nuovo", "nuova"), pinza_montata("usurato", "usurata"), pinza_montata("nuovo", "nuova", 75), tutto(DISCO, "nuovo"), tutto(SUPP, "nuovo")]
    for m in freno:
        for a in [g, *bulloni, *dadi]:
            assert compenetrazione(a, m) < 0.5


def test_ammortizzatore_si_sfila(montante, corpo, fissaggi):
    """Percorso di FrenoAnteriore.AMMORTIZZATORE_FUORI, con i bulloni gia' tolti."""
    fuori = [sposta(b, z=-75) for b in fissaggi[0]] + [sposta(d, z=50) for d in fissaggi[1]]
    pinza = sposta(pinza_montata("nuovo", "nuova", 75), x=-32, z=-74)
    for x, y in [(-60 * t, 0) for t in np.linspace(0, 1, 13)] + [(-60, 130 * t) for t in np.linspace(0.1, 1, 10)]:
        g = gamba(corpo, x=x, y=y)
        for i, m in enumerate([montante, pinza, *fuori]):
            assert compenetrazione(g, m) < 0.5, (x, y, i)


def test_i_bulloni_escono(montante, corpo, fissaggi):
    pinza = [sposta(m, x=-32, z=-74) for m in (pinza_montata("nuovo", "nuova", 75), tutto(SUPP, "nuovo"))]
    for d in np.linspace(5, 75, 15):
        for b in fissaggi[0]:
            for m in [gamba(corpo), montante, *pinza]:
                assert compenetrazione(sposta(b, z=-d), m) < 0.5


def test_ruota_libera(montante, corpo, fissaggi):
    """La ruota gira senza toccare: qualche millimetro d'aria anche con la gomma piu' larga."""
    fermi = [montante, gamba(corpo), *fissaggi[0], *fissaggi[1]]
    ruota = [sposta(m, y=Y) for m in solidi(CER, "nuovo").values()] + [sposta(tutto(GOM, "nuovo"), y=Y)]
    aria = np.inf
    for f in fermi:
        for r in ruota:
            assert compenetrazione(f, r) < 0.5
        # Pezzi di rivoluzione: basta confrontare raggio e quota, a qualsiasi angolo della ruota.
        p = trimesh.sample.sample_surface(f, 40000, seed=1)[0]
        for r in ruota:
            v = trimesh.sample.sample_surface(r, 40000, seed=2)[0]
            d, _ = trimesh.proximity.cKDTree(np.c_[np.hypot(v[:, 0], v[:, 2]), v[:, 1]]).query(np.c_[np.hypot(p[:, 0], p[:, 2]), p[:, 1]])
            aria = min(aria, d.min())
    print(f"aria minima tra ruota e sospensione: {aria:.1f} mm")
    assert aria > 3
