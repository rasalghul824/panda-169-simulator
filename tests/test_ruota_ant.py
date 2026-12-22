"""Misura cerchio, pneumatico e bulloni, e prova la ruota montata sul freno completo."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, insieme, scheda, solidi
from test_mozzo_ant import CORTA, FACCIA, FORI, MOZZO, SPINA
from test_pinza_freno_ant import DISCO, PERNO, PINZA, PIST, STATI, Q, montaggio, sposta
from test_supporto_pinza_ant import COPP, PIN, PUNTA_INFERIORE, PUNTA_PERNO, PUNTA_VITE, QI, RP, SUPP, VITE, XP, YP, pastiglie, tutto

CER, GOM, BUL = (scheda(i) for i in ("cerchio_ant", "pneumatico_ant", "bullone_ruota"))
QC, QG, QB = ({k: v["valore"] for k, v in d["quote"].items()} for d in (CER, GOM, BUL))
Y, CONO = 40.0, 2.92  # faccia esterna del disco; FrenoAnteriore.CONO_BULLONE
MEZZERIA = -QC["campanatura_et"]
R = QC["interasse_fori"] / 2
POSTI = [(R * np.cos(a), -R * np.sin(a)) for a in np.radians([0, 90, 180, 270])]


@pytest.fixture(scope="module")
def cerchio():
    return solidi(CER, "nuovo")


@pytest.fixture(scope="module")
def gomme():
    return {v: insieme(solidi(GOM, v), "battistrada", "fianco") for v in GOM["varianti"]}


def giro(m, gradi):
    return m.copy().apply_transform(trimesh.transformations.rotation_matrix(np.radians(gradi), [0, 1, 0]))


def test_solidi_chiusi(cerchio, gomme):
    for v in CER["varianti"]:
        for nome, m in solidi(CER, v).items():
            assert m.is_watertight and m.volume > 0, (v, nome)
    for v, m in gomme.items():
        assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, v
    for v in BUL["varianti"]:
        m = tutto(BUL, v)
        assert m.is_watertight and len(m.split()) == 1
        assert m.extents[1] == pytest.approx(QB["lunghezza_totale"], abs=0.05)


def raggi(m, y):
    p = m.section([0, 1, 0], [0, y, 0]).vertices
    return np.hypot(p[:, 0], p[:, 2])


def test_canale(cerchio):
    """Larghezza tra i bordi, calettamento e campanatura misurati sul modello."""
    can = max(cerchio["vernice"].split(), key=lambda m: m.extents[1])
    # Faccia dei bordi vista dalla gomma: si cerca lungo l'asse a meta' altezza del bordo.
    r = QC["diametro_calettamento"] / 2 + 8
    o = np.array([[r * np.cos(0.4), MEZZERIA, r * np.sin(0.4)]] * 2)
    p = can.ray.intersects_location(o, [[0, 1, 0], [0, -1, 0]])[0][:, 1]
    su, giu = p[p > MEZZERIA].min(), p[p < MEZZERIA].max()
    assert su - giu == pytest.approx(QC["larghezza_canale"], abs=1.0)
    assert (su + giu) / 2 == pytest.approx(MEZZERIA, abs=0.1), "ET"
    assert 2 * raggi(can, MEZZERIA + QC["larghezza_canale"] / 2 - 3).max() == pytest.approx(QC["diametro_calettamento"], abs=0.3)
    dis = min(cerchio["vernice"].split(), key=lambda m: m.extents[1])
    assert 2 * raggi(dis, 1.0).min() == pytest.approx(QC["diametro_foro_centrale"], abs=0.1)
    assert dis.bounds[0][1] < 0 and compenetrazione(can, dis) < 0.5


def test_fori_di_ventilazione(cerchio):
    dis = min(cerchio["vernice"].split(), key=lambda m: m.extents[1])
    a = np.linspace(0, 2 * np.pi, 1440, endpoint=False) + 1e-3
    o = np.c_[QC["raggio_fori_ventilazione"] * np.cos(a), np.full(1440, 60.0), QC["raggio_fori_ventilazione"] * np.sin(a)]
    pieno = dis.ray.intersects_any(o, np.tile([0, -1, 0], (1440, 1)))
    assert np.count_nonzero(~pieno & np.roll(pieno, 1)) == QC["fori_ventilazione"]


def test_massa(cerchio, gomme):
    kc = cerchio["vernice"].volume * 7850e-9
    kg = gomme["nuovo"].volume * GOM["materiale"]["densita_kg_m3"] * 1e-9
    kb = tutto(BUL, "nuovo").volume * 7850e-9
    print(f"massa cerchio: {kc:.2f} kg, gomma: {kg:.2f} kg, bullone: {kb * 1000:.0f} g")
    assert CER["massa_catalogo_kg"][0] * 0.95 <= kc <= CER["massa_catalogo_kg"][1]
    assert GOM["massa_catalogo_kg"][0] <= kg <= GOM["massa_catalogo_kg"][1]


def battistrada(m, z):
    """Rilievo sul fondo del solco piu' vicino, lontano dagli indicatori."""
    p = m.section([0, 1, 0], [0, MEZZERIA + z, 0]).vertices
    ang = np.degrees(np.arctan2(-p[:, 2], p[:, 0])) % 360
    r = np.hypot(p[:, 0], p[:, 2])
    s = (ang > 12) & (ang < 50) & (r > 250)
    return r[s].max()


@pytest.mark.parametrize("v,centro,bordo", [("nuovo", 8.0, 8.0), ("consumato", 1.5, 1.5), ("bordi", 6.0, 1.8), ("centro", 1.8, 6.0)])
def test_battistrada(gomme, v, centro, bordo):
    """La profondita' scritta nel gioco e' quella vera del modello."""
    m, n = gomme[v], gomme["nuovo"]
    for z, atteso in ((3, centro), (47, bordo)):
        assert battistrada(m, z) - (battistrada(n, z) - QG["battistrada_nuovo"]) == pytest.approx(atteso, abs=0.15)
    # Il fondo dei solchi non cambia con l'usura.
    assert battistrada(m, 11) == pytest.approx(battistrada(n, 11), abs=0.05)
    assert battistrada(n, 3) - battistrada(n, 11) == pytest.approx(QG["battistrada_nuovo"], abs=0.35)


def test_indicatori_di_usura(gomme):
    """A gomma finita gli indicatori da 1,6 mm sono a filo: il solco sparisce in 6 punti del giro."""
    for v, atteso in (("nuovo", 1.6), ("consumato", 1.5)):
        p = gomme[v].section([0, 1, 0], [0, MEZZERIA + 11, 0]).vertices
        ang = np.degrees(np.arctan2(-p[:, 2], p[:, 0])) % 60
        r = np.hypot(p[:, 0], p[:, 2])
        fuori = r > 250
        assert r[fuori & (ang > 1) & (ang < 3)].max() - r[fuori & (ang > 12) & (ang < 50)].max() == pytest.approx(atteso, abs=0.1)


def test_gomma_sul_cerchio(cerchio, gomme):
    for v, g in gomme.items():
        for nome, m in cerchio.items():
            assert compenetrazione(g, m) < 0.5, (v, nome)
    # Il tallone e' trattenuto: la gomma non si sfila di lato.
    for d in (4, -4):
        assert compenetrazione(sposta(gomme["nuovo"], y=d), cerchio["vernice"]) > 50
    r = 2 * np.hypot(gomme["nuovo"].vertices[:, 0], gomme["nuovo"].vertices[:, 2]).max()
    assert r == pytest.approx(QG["diametro_esterno"], abs=0.5)


def test_valvola_in_linea_con_un_bullone(cerchio):
    c = cerchio["tappo"].centroid
    assert abs(c[0]) < 0.5 and c[2] > 100, "la valvola sta a -Y di Blender, dove c'e' un foro"


def bulloni(y=Y):
    return [sposta(tutto(BUL, "nuovo"), x=x, y=y + CONO, z=z) for x, z in POSTI]


def test_bulloni_in_sede(cerchio):
    mozzo, disco = sposta(insieme(solidi(MOZZO, "nuovo"), "tornito", "lavorato"), y=FACCIA), tutto(DISCO, "nuovo")
    ferro = sposta(cerchio["vernice"], y=Y)
    for b in bulloni():
        for o in (mozzo, disco, ferro):
            assert compenetrazione(b, o) < 0.5
        assert compenetrazione(ferro, sposta(b, y=-0.15)) > 1, "il cono preme sull'appoggio"
        assert compenetrazione(ferro, sposta(b, x=0.3)) > 1, "il cono centra la ruota"
        assert compenetrazione(mozzo, sposta(b, x=0.3)) > 1, "filetto in presa"
        assert FACCIA - 10 - 5 < b.bounds[0][1] < FACCIA - 10, "attraversa tutta la flangia senza sporgere troppo"


@pytest.mark.parametrize("sd,sp", STATI)
def test_ruota_gira_senza_toccare_il_freno(cerchio, gomme, sd, sp):
    y_int, _, y_pinza = montaggio(sd, sp)
    p = solidi(PINZA, "nuova")
    cop = giro(tutto(COPP, "nuova"), -110)
    fermi = {"pinza": sposta(insieme(p, "fusione", "lavorato"), y=y_pinza, z=-RP), "gomme": sposta(p["gomma"], y=y_pinza, z=-RP), "spurgo": sposta(p["zinco"], y=y_pinza, z=-RP),
             "supporto": tutto(SUPP, "nuovo"), "guida": sposta(tutto(PERNO, "nuovo"), x=-Q["distanza_guida"], y=PUNTA_PERNO, z=-RP),
             "pistoncino": sposta(tutto(PIST, "nuovo"), y=y_int, z=-RP), "perno": sposta(tutto(PIN, "nuovo"), x=XP, y=PUNTA_INFERIORE, z=-YP),
             "coppiglia": sposta(cop, x=XP, y=PUNTA_INFERIORE - QI["distanza_foro_coppiglia"], z=-YP),
             "viti": sposta(tutto(VITE, "nuova"), x=50, y=PUNTA_VITE, z=-43)}
    for i, m in enumerate(pastiglie(sd, sp)):
        fermi[f"pastiglia{i}"] = m
    for g in (0, 11, 30, 45):
        ferro = giro(sposta(cerchio["vernice"], y=Y), g)
        for nome, m in fermi.items():
            assert compenetrazione(ferro, m) < 0.5, (g, nome)
            assert compenetrazione(gomme["nuovo"].copy().apply_translation([0, Y, 0]), m) < 0.5, nome


def test_aria_tra_pinza_e_cerchio(cerchio):
    """Nessun punto della pinza a meno di 2 mm dal cerchio, in ogni posizione della ruota."""
    ferro = sposta(cerchio["vernice"], y=Y)
    pinza = sposta(insieme(solidi(PINZA, "nuova"), "fusione", "lavorato"), y=montaggio("nuovo", "nuova")[2], z=-RP)
    # Il canale e' un solido di rotazione: basta il profilo (raggio, y).
    pc = np.c_[np.hypot(ferro.vertices[:, 0], ferro.vertices[:, 2]), ferro.vertices[:, 1]]
    seg = trimesh.sample.sample_surface(ferro, 60000, seed=1)[0]
    pc = np.r_[pc, np.c_[np.hypot(seg[:, 0], seg[:, 2]), seg[:, 1]]]
    pp = np.c_[np.hypot(pinza.vertices[:, 0], pinza.vertices[:, 2]), pinza.vertices[:, 1]]
    from scipy.spatial import cKDTree
    d = cKDTree(pc).query(pp)[0].min()
    print(f"aria minima pinza-cerchio: {d:.1f} mm")
    assert d > 2


def test_ruota_si_infila_sulla_spina(cerchio, gomme):
    viti = [sposta(tutto(d, "nuova"), x=x, y=QDISCO, z=z) for d, (x, z) in zip((SPINA, CORTA), FORI)]
    mozzo = sposta(insieme(solidi(MOZZO, "nuovo"), "tornito", "lavorato"), y=FACCIA)
    freno = [*viti, mozzo, tutto(SUPP, "nuovo"), sposta(insieme(solidi(PINZA, "nuova"), "fusione", "lavorato"), y=montaggio("nuovo", "nuova")[2], z=-RP)]
    for d in (0, 5, 15, 30, 60, 120, 200):
        for i, m in enumerate(freno):
            assert compenetrazione(sposta(cerchio["vernice"], y=Y + d), m) < 0.5, (d, i)


QDISCO = 40.0
