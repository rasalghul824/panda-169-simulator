"""Misura supporto, viti, perno inferiore e coppiglia, e li prova montati con disco, pastiglie e pinza."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, insieme, scheda, solidi
from test_pinza_freno_ant import DISCO, PAST, PERNO, PINZA, PIST, STATI, Q, QPA, colpi, montaggio, sposta

SUPP, VITE, PIN, COPP = (scheda(i) for i in ("supporto_pinza_ant", "vite_supporto_ant", "perno_inferiore_pinza_ant", "coppiglia_pinza_ant"))
QS, QV, QI, QC = ({k: v["valore"] for k, v in d["quote"].items()} for d in (SUPP, VITE, PIN, COPP))
# Posizioni usate anche da game/script/freno_anteriore.gd
PUNTA_PERNO, PUNTA_VITE, PUNTA_INFERIORE = -3.0, -2.5, 26.9
APPESA, SUPP_VIA = (-75, -16.2, -60), -105  # GUIDA_INDIETRO e LEGATA; SUPPORTO_FUORI
RP, RM = Q["raggio_asse_pistoncino"], QPA["raggio_montaggio"]
XP, YP = QS["raggio_perno_inferiore_x"], QS["raggio_perno_inferiore_y"]


def tutto(d, variante):
    s = solidi(d, variante)
    return insieme(s, *s)


@pytest.fixture(scope="module")
def supporto():
    return tutto(SUPP, "nuovo")


@pytest.fixture(scope="module")
def minuteria():
    pin = sposta(tutto(PIN, "nuovo"), x=XP, y=PUNTA_INFERIORE, z=-YP)
    cop = sposta(tutto(COPP, "nuova"), x=XP, y=PUNTA_INFERIORE - QI["distanza_foro_coppiglia"], z=-YP)
    viti = [sposta(tutto(VITE, "nuova"), x=x, y=PUNTA_VITE, z=-QS["raggio_viti_y"]) for x in (-50, 50)]
    return pin, cop, viti


def pinza_montata(sd, sp, gradi=0):
    m = sposta(insieme(solidi(PINZA, "nuova"), "fusione", "lavorato"), y=montaggio(sd, sp)[2], z=-RP)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(gradi), [0, 1, 0], [-Q["distanza_guida"], 0, -RP]))
    return m


def pastiglie(sd, sp, scosta=0):
    y_int, y_est, _ = montaggio(sd, sp)
    giro = trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1])
    out = []
    for m in solidi(PAST, sp).values():
        out += [sposta(m, y=y_int - scosta, z=-RM), sposta(m.copy().apply_transform(giro), y=y_est + scosta, z=-RM)]
    return out


@pytest.mark.parametrize("d", [SUPP, VITE, PIN, COPP], ids=lambda d: d["id"])
def test_solidi_chiusi_e_in_un_pezzo(d):
    for v in d["varianti"]:
        m = tutto(d, v)
        assert m.is_watertight and m.volume > 0
        assert len(m.split()) == 1


def test_orecchie_lontane_da_mozzo_e_cuscinetto(supporto):
    """Il montante deve poter passare tra le orecchie e il cuscinetto."""
    r = np.hypot(supporto.vertices[:, 0], supporto.vertices[:, 2]).min()
    assert r > 33 + 12, f"minimo {r:.1f} mm dall'asse"


def test_quote_supporto(supporto):
    # Fori delle viti: interasse e diametro misurati a meta' spessore.
    centri = []
    for x in (-50, 50):
        o = [x, -7.8, -QS["raggio_viti_y"]]
        a, b = colpi(supporto, o, [1, 0, 0])[0], colpi(supporto, o, [-1, 0, 0])[0]
        assert QS["diametro_filetto_viti"] - 1.4 <= a + b <= QS["diametro_filetto_viti"] + 0.1
        centri.append(x + (a - b) / 2)
    assert centri[1] - centri[0] == pytest.approx(QS["interasse_viti"], abs=0.05)
    # Luce tra le orecchie, lungo una retta parallela al perno.
    y = colpi(supporto, [XP, 6, -YP - 3.2], [0, 1, 0])[0] + colpi(supporto, [XP, 6, -YP - 3.2], [0, -1, 0])[0]
    assert y == pytest.approx(QS["luce_orecchie"], abs=0.4)


def test_minuteria_misure():
    assert tutto(VITE, "nuova").extents[1] == pytest.approx(QV["lunghezza"] + QV["altezza_testa"], abs=0.05)
    assert tutto(PIN, "nuovo").extents == pytest.approx([QI["diametro_testa"], QI["lunghezza"], QI["diametro_testa"]], abs=0.05)
    assert tutto(COPP, "nuova").extents[2] == pytest.approx(QC["lunghezza"], abs=0.3)
    print("masse kg:", {d["id"]: round(tutto(d, list(d["varianti"])[0]).volume * 1e-9 * d["materiale"]["densita_kg_m3"], 3) for d in (SUPP, VITE, PIN, COPP)})


@pytest.mark.parametrize("sd,sp", STATI)
def test_montato_senza_compenetrazioni(supporto, minuteria, sd, sp):
    pin, cop, viti = minuteria
    y_int = montaggio(sd, sp)[0]
    disco, pinza = tutto(DISCO, sd), pinza_montata(sd, sp)
    guida = sposta(tutto(PERNO, "nuovo"), x=-Q["distanza_guida"], y=PUNTA_PERNO, z=-RP)
    pist = sposta(tutto(PIST, "nuovo"), y=y_int, z=-RP)
    gomma = sposta(solidi(PINZA, "nuova")["gomma"], y=montaggio(sd, sp)[2], z=-RP)
    past = pastiglie(sd, sp)
    for nome, a, altri in [("supporto", supporto, [disco, pinza, guida, pist, gomma, pin, cop, *viti, *past]),
                           ("perno", pin, [disco, pinza, cop, *past]), ("coppiglia", cop, [pinza, *past]), ("viti", viti[1], [disco, pinza])]:
        for i, b in enumerate(altri):
            assert compenetrazione(a, b) < 0.5, f"{nome} contro il pezzo {i}"


def test_viti_del_supporto_in_presa(supporto, minuteria):
    for v in minuteria[2]:
        assert compenetrazione(supporto, sposta(v, x=0.3)) > 0.5


@pytest.mark.parametrize("sd,sp", STATI)
def test_il_perno_inferiore_blocca_la_pinza(minuteria, sd, sp):
    """Il perno passa nella forcella in ogni stato di usura e, se non lo togli, la pinza non si apre."""
    y_pinza = montaggio(sd, sp)[2]
    assert -5.5 < y_pinza + 26 and y_pinza + 37 < 18.5, "la linguetta resta tra le orecchie"
    assert compenetrazione(minuteria[0], pinza_montata(sd, sp, 2)) > 5


@pytest.mark.parametrize("sd,sp", [("nuovo", "nuova"), ("usurato", "usurata")])
@pytest.mark.parametrize("gradi", [3, 8, 15, 30, 45, 60, 75])
def test_apertura_libera_senza_perno(supporto, sd, sp, gradi):
    assert compenetrazione(supporto, pinza_montata(sd, sp, gradi)) < 0.5


def uscita(t, y_int):
    """Percorso della pastiglia interna (x, y, z), come in FrenoAnteriore.monta: 0 = in sede, 3 = fuori.

    Prima arretra finche' le ali escono dalle guide (dorso a Y = -24 mm): piu' e' consumata, piu' strada fa.
    """
    y = -24 - y_int
    tappe = np.array([[0, 0, 0], [0, y, 0], [4, y, -6], [4, -50, -6]], float)
    i = min(int(t), 2)
    return tappe[i] + (tappe[i + 1] - tappe[i]) * (t - i)


@pytest.mark.parametrize("sd,sp", [("nuovo", "nuova"), ("usurato", "usurata")])
def test_pastiglie_escono_dal_supporto(supporto, sd, sp):
    ostacoli = [supporto, pinza_montata(sd, sp, 75), tutto(DISCO, sd)]
    for t in np.linspace(0, 3, 25):
        for i, p in enumerate(pastiglie(sd, sp)):
            p = sposta(p, *uscita(t, montaggio(sd, sp)[0])) if i % 2 == 0 else sposta(p, y=50 * min(t / 1.5, 1), z=-90 * max(t / 1.5 - 1, 0))
            for o in ostacoli:
                assert compenetrazione(o, p) < 0.5, f"tappa {t:.2f}, pezzo {i}"


def test_le_pastiglie_sono_trattenute(supporto):
    """Il disco le trascina: il supporto deve fermarle in entrambi i versi e verso il centro."""
    for dx, dz in ((2, 0), (-2, 0), (0, 2)):
        for p in pastiglie("nuovo", "nuova")[:2]:
            assert compenetrazione(supporto, sposta(p, x=dx, z=dz)) > 5, f"libera verso {dx, dz}"


@pytest.mark.parametrize("sd,sp", [("nuovo", "nuova"), ("usurato", "usurata")])
def test_la_pinza_va_via_da_sola(supporto, sd, sp):
    """FrenoAnteriore.guida_tolta e pinza_tolta: supporto e pastiglie restano dove sono."""
    pinza = pinza_montata(sd, sp, 75)
    guida = sposta(tutto(PERNO, "nuovo"), x=-Q["distanza_guida"], y=PUNTA_PERNO, z=-RP)
    # Finche' il perno e' dentro la bussola del supporto (8,9 mm) trattiene la pinza.
    assert compenetrazione(sposta(guida, y=-5, x=-7.5, z=-6), supporto) > 5
    fermi = [supporto, tutto(DISCO, sd), *pastiglie(sd, sp)]
    y = APPESA[1]
    for p in [(0, y * t, 0) for t in np.linspace(0.1, 1, 10)] + [(APPESA[0] * t, y, APPESA[2] * t) for t in np.linspace(0.05, 1, 16)]:
        for m in (pinza, guida):
            for o in fermi:
                assert compenetrazione(sposta(m, *p), o) < 0.5, p


def test_supporto_si_sfila_dal_disco(supporto):
    """FrenoAnteriore.SUPPORTO_FUORI: esce in avanti da solo, con la pinza gia' appesa."""
    pinza = sposta(pinza_montata("nuovo", "nuova", 75), *APPESA)
    y_int = montaggio("nuovo", "nuova")[0]
    fuori = [sposta(p, *uscita(3, y_int)) if i % 2 == 0 else sposta(p, y=50, z=-90) for i, p in enumerate(pastiglie("nuovo", "nuova"))]
    for t in np.linspace(0, 1, 13):
        m = sposta(supporto, y=0.9, z=SUPP_VIA * t)
        for o in (tutto(DISCO, "nuovo"), pinza, *fuori):
            assert compenetrazione(m, o) < 0.5, t


def test_supporto_tolto_libera_il_disco(supporto):
    """Il disco deve poter uscire dritto verso la ruota."""
    for m in (sposta(supporto, y=0.9, z=SUPP_VIA), sposta(pinza_montata("nuovo", "nuova", 75), *APPESA)):
        for d in range(5, 100, 10):
            assert compenetrazione(m, sposta(tutto(DISCO, "nuovo"), y=d)) < 0.5


def test_perno_e_coppiglia_si_sfilano(supporto, minuteria):
    pin, cop, _ = minuteria
    for d in (5, 20, 40, 55):
        assert compenetrazione(supporto, sposta(pin, y=-d)) < 0.5
        assert compenetrazione(supporto, sposta(cop, z=-d)) < 0.5
    # Con la coppiglia montata il perno non esce: il foro la trascina contro l'orecchia.
    assert compenetrazione(cop, sposta(pin, y=-0.5)) > 0.1
    assert compenetrazione(supporto, sposta(cop, y=-1.5)) > 0.1
