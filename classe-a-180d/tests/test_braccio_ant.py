"""Braccio, sfera, barra, biellette e telaietto: misure, pesi, contatti da ruota appesa a tutta corsa, uscita dei pezzi, spazio per la ruota sterzata."""
import itertools

import numpy as np
import pytest
import trimesh

import braccio as B
import gamba as G
import misure as M
from test_freno_ant import P as PF, montato
from test_ruota_ant import tutto as ruota

TERRA = G.P["corsa_a_terra"]


def contatti(m, nuovi, soglia=0.5):
    guai = []
    for a, b in itertools.combinations(m, 2):
        if a not in nuovi and b not in nuovi or B.stesso(a, b):
            continue
        if (m[a].bounds[0] < m[b].bounds[1]).all() and (m[b].bounds[0] < m[a].bounds[1]).all():
            v = M.compenetrazione(m[a], m[b])
            if v > soglia:
                guai.append((a, b, round(v, 1)))
    return guai


def fermi(usato):
    """Freno e montante: quello che non si muove con l'auto."""
    g = G.montata(usato)
    return {n: x for n, x in montato(usato).items() if n not in g and n not in ("raccordo", "tubo")}


@pytest.mark.parametrize("i,v", [(i, v) for i in B.IDS for v in B.S[i]["varianti"]])
def test_chiuso(i, v):
    s = M.solidi(B.S[i], v)
    m = M.insieme(s, *s)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert min(c.volume for c in m.split(only_watertight=False)) > 20


def test_misure_di_catalogo():
    b = G.al_disco(M.insieme(*[lambda s: (s, *s)][0](M.solidi(B.S["braccio_ant"], "nuovo"))))
    q = B.Q["braccio_ant"]
    assert np.linalg.norm(B.SILENT - B.SFERA) == pytest.approx(q["lunghezza"], abs=0.05)
    assert b.extents[2] == pytest.approx(q["ingombro_lungo"], rel=0.02) and b.extents[1] == pytest.approx(q["ingombro_largo"], rel=0.06)
    assert np.linalg.norm(B.ALTO - B.BASSO) == pytest.approx(B.Q["bielletta_ant"]["lunghezza"], abs=0.05)
    t = G.al_disco(M.solidi(B.S["barra_ant"], "nuova")["vernice"])
    assert t.extents[2] == pytest.approx(B.Q["barra_ant"]["larghezza"], abs=2)
    assert np.hypot(*t.extents[:2]) == pytest.approx(B.Q["barra_ant"]["profondita"], rel=0.05)
    s = M.solidi(B.S["braccio_ant"], "nuovo")
    ferro = G.al_disco(s["acciaio"])
    davanti = ferro.vertices[ferro.vertices[:, 1] > -60]
    assert np.ptp(davanti[:, 1]) == pytest.approx(q["lunghezza_silent_ant"], abs=0.1)


def test_pesi():
    def kg(i, v):
        d = B.S[i]["materiale"]["densita_kg_m3"]
        return {n: m.volume * 1e-9 * (d[n] if isinstance(d, dict) else d) for n, m in M.solidi(B.S[i], v).items()}
    b = sum(kg("braccio_ant", "nuovo").values())
    l = sum(kg("bielletta_ant", "nuova").values())
    r = kg("barra_ant", "nuova")
    q = B.Q["barra_ant"]
    r["vernice"] *= 1 - (1 - 2 * q["spessore_tubo"] / q["diametro"]) ** 2  # nel modello e' piena, quella vera e' un tubo
    s = M.solidi(B.S["telaietto_ant"], "nuovo")
    t = M.insieme(s, *s).area * B.Q["telaietto_ant"]["spessore_lamiera"] * 7.85e-6  # due lamiere: la pelle del modello
    print(f"braccio {b:.2f}, bielletta {l:.2f}, barra {sum(r.values()):.2f}, telaietto {t:.1f}")
    for i, p, scarto in (("braccio_ant", b, 0.2), ("bielletta_ant", l, 0.2), ("barra_ant", sum(r.values()), 0.1), ("telaietto_ant", t, 0.15)):
        assert p == pytest.approx(B.S[i]["massa_catalogo_kg"], rel=scarto), i


@pytest.mark.parametrize("corsa", [0.0, 30.0, TERRA, 110.0])
def test_il_braccio_non_si_allunga(corsa):
    p = B.Posa(corsa)
    assert np.linalg.norm(B.porta(p.auto, B.SILENT)[[0, 2]] - B.SFERA[[0, 2]]) == pytest.approx(B.RAGGIO, abs=1e-6)
    assert B.porta(p.braccio, B.SILENT) == pytest.approx(B.porta(p.auto, B.SILENT), abs=1e-6)
    assert np.linalg.norm(B.porta(p.barra, B.BASSO) - B.ALTO) == pytest.approx(B.LUNGA, abs=1e-6)
    giu = B.porta(p.auto, B.SILENT)[0] - B.SILENT[0]
    print(f"corsa {corsa:.0f}: l'auto scende di {giu:.0f} mm, si inclina di {np.degrees(p.inclina):.2f} gradi, la barra gira di {np.degrees(p.barra_gira):.1f}")
    assert abs(np.degrees(p.inclina)) < 3
    perno = np.degrees(np.arctan2(p.braccio[2, 0], p.braccio[0, 0]))
    assert abs(perno) < 18, "la sfera non arriva a fine corsa"


def test_numeri_uguali_al_gioco():
    """Gli stessi valori li controlla esegui_test.gd."""
    p = B.Posa(TERRA)
    assert [np.degrees(p.inclina), np.degrees(np.arctan2(p.braccio[2, 0], p.braccio[0, 0])), np.degrees(p.barra_gira)] == pytest.approx([-1.93, 9.93, 14.43], abs=0.02)


@pytest.mark.parametrize("usato,corsa", [(False, 0.0), (True, 0.0), (False, TERRA), (True, TERRA), (False, 110.0)])
def test_nessun_contatto(usato, corsa):
    nuovi = B.montata(usato, corsa)
    assert not contatti({**fermi(usato), **G.montata(usato, corsa), **nuovi}, nuovi)


def test_si_appoggiano():
    """Cono contro bussola, bussola contro montante, dadi e viti nei loro filetti, gommini sul telaietto."""
    m = {**fermi(False), **G.montata(False), **B.montata(False)}

    def spinto(a, b, v, minimo=0.5):
        assert M.compenetrazione(m[a].copy().apply_translation(v), m[b]) > minimo, (a, b)
    spinto("braccio perno", "bussola sfera", B.PERNO * 0.9)
    spinto("bussola sfera", "montante_ant", B.PERNO * 0.5)
    spinto("dado sfera", "montante_ant", -B.PERNO * 0.5)
    spinto("dado sfera", "braccio perno", B.PERNO * 0.5)
    spinto("bielletta alto", "gamba ammortizzatore", G.RUOTA * 0.5)
    spinto("bielletta basso", "barra", [0, 0, -0.5])
    spinto("dado bielletta alto", "bielletta alto", [0, 0.5, 0])
    spinto("dado bielletta basso", "barra", [0, 0, 0.5])
    spinto("barra staffe", "telaietto", [0.5, 0, 0])
    spinto("braccio staffa", "telaietto", [-0.5, 0, 0])
    spinto("vite braccio", "telaietto", [0, 0.6, 0])
    for k in range(3):
        spinto(f"vite staffa {k}", "telaietto", [0, 0.5, 0])


def senza(m, *nomi):
    return {n: x for n, x in m.items() if not n.startswith(nomi)}


def test_montante_scende_col_braccio_staccato():
    """Prima la bielletta gira via, poi esce la sfera, poi sale l'auto: nessuno si tocca."""
    freno = senza(fermi(False), "tubo")
    gamba = {n: x for n, x in G.montata(False).items() if n not in ("vite morsetto", "staffa_tubo")}
    for staccata, giu, scostata in [(0, 0, k / 6) for k in range(1, 7)] + [(k / 8, 0, 1) for k in range(1, 9)] + [(1, k * G.P["abbassa"] / 10, 1) for k in range(1, 11)]:
        nuovi = senza(B.montata(False, 0.0, giu, staccata, scostata), "dado bielletta alto", *(["dado sfera"] if staccata else []))
        g = {n: x.copy().apply_translation(G.SU_ * giu) for n, x in gamba.items()}
        assert not contatti({**freno, **g, **nuovi}, nuovi, 1.0), (staccata, giu, scostata)


def test_col_braccio_attaccato_non_scende():
    """Il motivo per cui si stacca la sfera: abbassando il montante lungo lo stelo, il silent block si allontana piu' di quanto e' lungo il braccio."""
    giu = np.linalg.norm((B.SILENT + G.SU_ * G.P["abbassa"] - B.SFERA)[[0, 2]])
    print(f"servirebbe un braccio di {giu:.0f} mm invece di {B.RAGGIO:.0f}")
    assert giu > B.RAGGIO + 40


def test_la_gamba_esce_col_braccio_giu():
    nuovi = senza(B.montata(False, 0.0, G.P["abbassa"], 1.0, 1.0), "dado bielletta alto", "dado sfera")
    gamba = {n: x for n, x in G.montata(False).items() if n.startswith("gamba ")}
    p = np.array(G.P["percorsi"]["gamba"], float)
    for q in np.vstack([np.linspace(p[0], p[1], 5), np.linspace(p[1], p[2], 16)]):
        v = G.SU_ * (G.P["abbassa"] + q[2]) + G.RUOTA * q[0]
        g = {n: x.copy().apply_translation(v) for n, x in gamba.items()}
        assert not contatti({**g, **nuovi}, nuovi, 1.0), q


def test_bielletta_e_braccio_escono():
    freno, gamba = senza(fermi(False), "tubo"), G.montata(False)
    for v in np.linspace(0.02, 1, 26):
        m = senza(B.montata(False, sfilata=v), "dado bielletta")
        nuovi = {n for n in m if n.startswith("bielletta")}
        assert not contatti({**freno, **gamba, **m}, nuovi, 1.0), v
    m = senza(B.montata(False, staccata=1.0, sfilata=1.0), "bielletta", "dado", "vite braccio", "vite staffa")
    mossi = {n: x for n, x in m.items() if n.startswith("braccio")}
    resto = {**freno, **gamba, **{n: x for n, x in m.items() if n not in mossi}}
    for v in np.linspace(0, 1, 26):
        g = {n: x.copy().apply_translation(B.percorso("braccio", v)) for n, x in mossi.items()}
        assert not contatti({**resto, **g}, set(g), 1.0), v


@pytest.mark.parametrize("corsa", [0.0, TERRA, 110.0])
def test_spazio_per_la_ruota(corsa):
    """Aria tra ruota e pezzi fissi con sterzo fino a 36 gradi (stimato). La bielletta gira con l'ammortizzatore: si guarda solo a ruote dritte."""
    v = np.vstack([trimesh.sample.sample_surface(ruota(i, "nuovo").apply_translation([0, 0, PF["ruota"]]), 60000, seed=1)[0] for i in ("cerchio_ant", "pneumatico_ant")])
    profilo = trimesh.proximity.cKDTree(np.c_[np.hypot(v[:, 0], v[:, 1]), v[:, 2]])
    asse = G.punto(G.SPALLA) - B.SFERA
    m = senza(B.montata(False, corsa), "bussola", "dado sfera", "braccio perno", "braccio cuffia")
    for sterzo in (-36, -18, 0, 18, 36):
        r = np.linalg.inv(trimesh.transformations.rotation_matrix(np.radians(sterzo), asse, B.SFERA))
        aria = {}
        for n, x in m.items():
            if sterzo and "bielletta" in n and n != "dado bielletta basso":
                continue
            p = trimesh.transform_points(trimesh.sample.sample_surface(x, 5000, seed=1)[0], r)
            raggio = np.hypot(p[:, 0], p[:, 1])
            assert not ((raggio > 215) & (raggio < 325) & (abs(p[:, 2] + 7) < 100)).any(), (n, "dentro la gomma")
            aria[n] = profilo.query(np.c_[raggio, p[:, 2]])[0].min()
        n = min(aria, key=aria.get)
        print(f"corsa {corsa:.0f}, sterzo {sterzo}: il piu' vicino e' {n}, {aria[n]:.0f} mm")
        assert aria[n] > 10
