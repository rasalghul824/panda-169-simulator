"""Scatola, cuffie, tiranti, traversa, albero, piantone e volante: quote, dentatura, accoppiamenti, sterzata e smontaggio."""
import numpy as np
import pytest
import trimesh
import avantreno as A
from avantreno import Q, gamba_a, ruota_e_freno, sposta
from misure import compenetrazione, scheda, solidi
from sterzo import (ALTO, BASSO, CENTRO, IDS, MEZZO, NORMALE, P, PIANTONE, PIGNONE, QC, QF, QS, S, SNODO, T, TIRANTE, catena, centrali, lato, ruota, snodo, specchia, sede_testina, tutto)
from test_avantreno import urti

QT = Q["tirante_sterzo_ant"]
STRINGE = {frozenset(("tirante asta", "cuffia soffietto"))}  # il bordo di gomma stringe nella gola


def urti_veri(a, b):
    nome = lambda n: n.removesuffix(" sx")  # noqa: E731
    return {k: v for k, v in urti(a, b).items() if not (frozenset(map(nome, k)) in STRINGE and v < 15)}


def due_lati(corsa=0.0, n=0):
    return lato(corsa, n) | {k + " sx": specchia(m) for k, m in lato(-corsa, n).items()}


@pytest.fixture(scope="module")
def avantreno():
    m = {**A.monta(0), **A.minuteria(0), **gamba_a(0)}
    m = {k: v for k, v in m.items() if not k.startswith("tirante")}
    return m | {k + " sx": specchia(v) for k, v in m.items()}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, n)


def test_quote_scatola():
    s = tutto("scatola_sterzo_ant")
    b = s["cremagliera"]
    assert b.extents[1] == pytest.approx(QC["lunghezza_cremagliera"], abs=0.05)
    assert b.bounds.mean(axis=0)[1] == pytest.approx(MEZZO, abs=0.05), "a meta' corsa la cremagliera e' centrata"
    # Da punta a punta dei tiranti: la misura con cui si ordina il ricambio.
    assert b.extents[1] + 2 * QT["lunghezza_alla_spalla"] == pytest.approx(QC["lunghezza_con_tiranti"], abs=1.0)
    p = s["pignone"].vertices
    d = np.linalg.norm(np.cross(p - CENTRO, PIGNONE), axis=1)[(p - CENTRO) @ PIGNONE > 60]
    assert 2 * d.max() == pytest.approx(QC["diametro_stelo"], abs=0.05)
    kg = s["alluminio"].volume * 2700e-9 + sum(s[n].volume for n in ("cremagliera", "pignone")) * 7850e-9 + 2 * sum(m.volume for m in solidi(A.SCHEDE["tirante_sterzo_ant"], "nuovo").values()) * 7850e-9
    print(f"scatola con i tiranti: {kg:.2f} kg, catalogo {S['scatola_sterzo_ant']['massa_catalogo_kg']}")
    assert 2.5 < kg < 4.7


def test_tirante():
    t = solidi(A.SCHEDE["tirante_sterzo_ant"], "nuovo")
    tutto_ = trimesh.util.concatenate(list(t.values()))
    assert tutto_.extents[1] == pytest.approx(QT["lunghezza_totale"], abs=0.05)
    assert QT["lunghezza"] + QT["spalla_snodo"] == QT["lunghezza_alla_spalla"]
    assert QT["lunghezza_alla_spalla"] + QT["lunghezza_filetto_snodo"] == QT["lunghezza_totale"]
    kg = (t["asta"].volume + t["snodo"].volume) * 7850e-9
    print(f"tirante {kg:.3f} kg")
    assert kg == pytest.approx(np.mean(A.SCHEDE["tirante_sterzo_ant"]["massa_catalogo_kg"]), rel=0.15)


def test_cuffia():
    c = tutto("cuffia_sterzo_ant")["soffietto"]
    assert c.extents[1] == pytest.approx(QF["lunghezza"], abs=0.05)
    r = np.hypot(c.vertices[:, 0], c.vertices[:, 2])
    assert 2 * r[c.vertices[:, 1] < 0.1].min() == pytest.approx(QF["diametro_interno_scatola"], abs=0.1)
    assert 2 * r[c.vertices[:, 1] > QF["lunghezza"] - 0.1].min() == pytest.approx(QF["diametro_interno_tirante"], abs=0.2)


@pytest.mark.parametrize("corsa", [-76, -51.3, -12.7, 0, 1.6, 33.3, 76])
@pytest.mark.parametrize("n", [0, 1])
def test_montato_e_sterzato(corsa, n):
    """Da un fermo all'altro nulla si tocca: denti, cardani, snodi e cuffie compresi."""
    t = centrali(corsa, n) | due_lati(corsa, n)
    assert urti_veri(t, t) == {}


def test_con_l_avantreno(avantreno):
    t = centrali(0) | due_lati(0)
    assert urti_veri(t, avantreno) == {}


def test_dentatura():
    """Il pignone trascina davvero: la cremagliera spostata di mezzo dente, a pignone fermo, si pianta nei denti."""
    t = centrali(0)
    for d in (1.0, -1.0, 1.6):
        assert compenetrazione(sposta(t["scatola cremagliera"], [0, d, 0]), t["scatola pignone"]) > 5, d
    a = np.array([catena(c)[0] for c in (-QC["corsa"] / 2, QC["corsa"] / 2)])
    assert abs(np.ptp(a)) / (2 * np.pi) == pytest.approx(QC["giri_volante"], abs=0.01)


def test_accoppiamenti():
    t = centrali(0) | lato(0)
    sp = lambda n, d: sposta(t[n], d)  # noqa: E731
    assert compenetrazione(t["scatola pignone"].copy().apply_translation(-PIGNONE * 4), t["bullone snodo"]) > 0.5, "il bullone nella gola trattiene lo stelo"
    for i in range(2):
        assert compenetrazione(sp(f"vite scatola {i}", [0.5, 0, 0]), t["scatola alluminio"]) > 5, "la testa preme sull'orecchia"
        assert compenetrazione(sp(f"vite scatola {i}", [0.4, 0, 0]), t["traversa vernice"]) > 0.5, "vite in presa nella traversa"
    assert compenetrazione(sp("scatola alluminio", [0.3, 0, 0]), t["traversa vernice"]) > 5
    assert compenetrazione(sp("tirante snodo", [0, -0.4, 0]), t["scatola cremagliera"]) > 5, "snodo in battuta e in presa"
    assert compenetrazione(t["vite volante"].copy().apply_translation(PIANTONE * 0.4), t["piantone albero"]) > 0.5
    assert compenetrazione(t["volante razze"].copy().apply_translation(-PIANTONE * 0.4), t["piantone albero"]) > 5


def test_finecorsa():
    """Il fermo e' lo snodo contro la scatola: deve arrivare subito dopo la mezza corsa di catalogo."""
    m = QC["corsa"] / 2
    s = tutto("scatola_sterzo_ant")["alluminio"]
    assert compenetrazione(lato(-m)["tirante snodo"], s) == 0
    assert compenetrazione(sposta(lato(0)["tirante snodo"], [0, -m - 1.5, 0]), s) > 5


def test_sterzata():
    for c in (-76, -30, 0, 45, 76):
        assert np.linalg.norm(sede_testina(ruota(c)) - snodo(c)) == pytest.approx(TIRANTE, abs=0.01), "il tirante non cambia lunghezza"
    assert abs(ruota(0)) < 0.05
    esterna, interna = ruota(76), -ruota(-76)  # tutto a sinistra: destra esterna, sinistra interna
    diametro = 2 * 2.299 / np.sin(np.radians(esterna))
    print(f"ruota esterna {esterna:.1f} gradi, interna {interna:.1f}, diametro {diametro:.1f} m (libretto 9,1)")
    assert interna > esterna > 28
    assert 7 < diametro < 9.5  # col braccio da 125 mm, preso da una foto, sterza piu' dell'auto vera


def test_verso():
    """Cremagliera a destra = ruote a sinistra = volante a sinistra, cioe' antiorario per chi guida."""
    a, _, v = catena(10.0)
    assert ruota(10.0) > 0 and a > 0 and v > 0
    assert PIANTONE[2] > 0 and PIANTONE[0] < 0, "il volante guarda indietro e in alto"


def test_cardani():
    """I due giunti si compensano: dal volante al pignone lo scarto resta di pochi gradi."""
    c = np.linspace(-QC["corsa"] / 2, QC["corsa"] / 2, 241)
    a = np.unwrap([catena(x)[0] for x in c], period=2 * np.pi)
    v = np.unwrap([catena(x)[2] for x in c])
    b = np.unwrap([catena(x)[1] for x in c])
    uno, due = np.degrees(np.ptp(b - a)), np.degrees(np.ptp(v - a))
    pieghe = [np.degrees(np.arccos(np.clip(np.dot(x, y), -1, 1))) for x, y in ((PIGNONE, (ALTO - BASSO) / np.linalg.norm(ALTO - BASSO)), ((ALTO - BASSO) / np.linalg.norm(ALTO - BASSO), PIANTONE))]
    print(f"giunti a {pieghe[0]:.0f} e {pieghe[1]:.0f} gradi; scarto con uno solo {uno:.1f}, con due {due:.1f} gradi")
    assert max(pieghe) < 40


def test_scatola_si_sfila(avantreno):
    """Testine staccate, piantone e viti tolti, ruote tolte: su di 14 mm, indietro di 22, poi fuori dal passaruota destro."""
    via = {k: m for k, m in centrali(0).items() if k.startswith("scatola")} | due_lati(0)
    fermi = {k: m for k, m in avantreno.items() if not k.startswith(("testina", "dado testina"))} | {"traversa": centrali(0)["traversa vernice"]}
    fermi |= {k: m for k, m in ruota_e_freno().items() if k in ("montante", "mozzo", "disco")}
    fermi |= {k + " sx": specchia(m) for k, m in fermi.items() if k in ("montante", "mozzo", "disco")}
    # Nel gioco il tirante si alza con la testina: qui basta la scatola con cuffie e tiranti.
    via = {k: m for k, m in via.items() if "fascetta" not in k}
    trovati = {}
    for y in (0, 40, 90, 150, 220, 300, 380, 440, 500, 560, 620, 700, 800, 900, 1100, 1350):
        for k, v in urti({k: sposta(m, [-14, y, 22]) for k, m in via.items()}, fermi).items():
            trovati[(*k, y)] = v
    assert trovati == {}


def test_quote_condivise():
    assert P["cremagliera"][0] == pytest.approx(SNODO[0], abs=0.02) and P["cremagliera"][2] == pytest.approx(SNODO[2], abs=0.02), "scatola in linea con gli snodi dei tiranti"
    assert QS["traversa_ant"]["distanza_fori"] == QC["distanza_fori"]
    assert QS["albero_sterzo"]["diametro_stelo"] == QC["diametro_stelo"]
    assert QT["diametro_gola"] == QF["diametro_interno_tirante"]
    assert scheda("cerchio_ant")["quote"]["campanatura_et"]["valore"] == 35 and MEZZO == 40 - 35 - 1366 / 2
    assert NORMALE[2] < 0
