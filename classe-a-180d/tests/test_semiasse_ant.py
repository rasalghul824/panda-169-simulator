"""Semiasse e mozzo: misure, peso, contatti da ruota appesa a tutta corsa, uscita dal mozzo, montante che scende, strada fuori dall'auto."""
import numpy as np
import pytest
import trimesh

import braccio as B
import gamba as G
import misure as M
import semiasse as A
from test_braccio_ant import contatti, fermi, senza
from test_freno_ant import P as PF, Q as QF, occhiello
from tubo import Tubo

TERRA, GIU = G.P["corsa_a_terra"], G.P["abbassa"]
Q = A.Q
VITE = M.scheda("vite_semiasse_ant")


def insieme(v, lato="modello"):
    s = M.solidi_di(M.GAME / A.S["varianti"][v][lato].removeprefix("res://"))
    return s, M.insieme(s, *s)


@pytest.mark.parametrize("lato", ["modello", "modello_sx"])
@pytest.mark.parametrize("v", list(A.S["varianti"]))
def test_chiusa(v, lato):
    _, m = insieme(v, lato)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert min(c.volume for c in m.split(only_watertight=False)) > 20


@pytest.mark.parametrize("v", list(VITE["varianti"]))
def test_vite_chiusa(v):
    s = M.solidi(VITE, v)
    m = M.insieme(s, *s)
    assert m.is_watertight and m.volume > 0


def denti(m, z, r0, r1):
    """Quanti denti si contano nel taglio a quota z, tra due raggi."""
    sez = m.section([0, 0, 1], [0, 0, z])
    for c in sez.discrete:
        r = np.hypot(c[:-1, 0], c[:-1, 1])
        if r.min() > r0 and r.max() < r1:
            alti = r > (r.min() + r.max()) / 2
            return int((alti & ~np.roll(alti, 1)).sum())
    return 0


def test_misure_di_catalogo():
    for lato, n in (("modello", "lunghezza"), ("modello_sx", "lunghezza_sinistra")):
        s, m = insieme("nuova", lato)
        assert m.extents[1] == pytest.approx(Q[n], abs=0.1)
        giunto, interno = G.al_disco(s["giunto"]), G.al_disco(s["interno"])
        assert giunto.extents[0] == pytest.approx(Q["diametro_giunto_ruota"], abs=0.1)
        assert 2 * np.hypot(*interno.vertices[:, :2].T).max() == pytest.approx(Q["diametro_giunto_cambio"], abs=0.1)
        assert denti(giunto, 24, 14, 18) == Q["denti_ruota"]
        assert denti(interno, interno.bounds[0][2] + 15, 12, 16) == Q["denti_cambio"]
    mozzo = G.al_disco(M.solidi(M.scheda("mozzo_ant"), "nuovo")["lavorato"])
    assert denti(mozzo, -30, 15, 18) == Q["denti_ruota"], "trenta denti anche nel mozzo"


def test_peso():
    d = A.S["materiale"]["densita_kg_m3"]
    for lato, vero in (("modello", 7.0), ("modello_sx", 7.84)):
        s, _ = insieme("nuova", lato)
        kg = sum(m.volume * 1e-9 * d[n] for n, m in s.items())
        print(lato, round(kg, 2), "catalogo", vero)
        assert kg == pytest.approx(vero, rel=0.1)


def nessuno(semi, altri, soglia=0.5):
    guai = [(a, b, v) for a, b, v in contatti({**altri, **semi}, set(semi), soglia) if not (a.startswith("semiasse ") and b.startswith("semiasse "))]
    assert not guai, guai


@pytest.mark.parametrize("sinistra", [False, True])
@pytest.mark.parametrize("usato,corsa", [(False, 0.0), (True, 0.0), (False, TERRA), (True, TERRA), (False, 110.0)])
def test_nessun_contatto(usato, corsa, sinistra):
    """Montata, da ruota appesa a fondo corsa. La sinistra si prova con la sua lunghezza nel lato destro: il gioco specchia tutto."""
    semi, s = A.montata(B.Posa(corsa), "strappata" if usato else "nuova", sinistra=sinistra)
    semi["vite semiasse"] = A.vite()
    print(f"corsa {corsa:.0f}: il giunto interno scorre di {s.scorre:.1f} mm e si piega di {s.piega_cambio:.1f} gradi, quello della ruota {s.piega_ruota:.1f}")
    assert abs(s.scorre) < Q["corsa_scorrimento"] and s.piega_cambio < Q["angolo_massimo_cambio"]
    nessuno(semi, {**fermi(usato), **G.montata(usato, corsa), **B.montata(usato, corsa)})


def test_i_suoi_pezzi_non_si_toccano():
    """Albero e rulli dentro i due giunti, cuffie attorno."""
    semi, _ = A.montata(B.Posa(0.0))
    n = list(semi)
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            assert M.compenetrazione(semi[a], semi[b]) < 1.0, (a, b)


def test_si_appoggia():
    """La spalla preme sul mozzo, la vite pure, i filetti sono in presa e i denti trascinano."""
    semi, _ = A.montata(B.Posa(0.0))
    f, v, g = fermi(False), A.vite(), semi["semiasse giunto"]
    assert M.compenetrazione(g.copy().apply_translation([0, 0, 0.5]), f["mozzo"]) > 5
    assert M.compenetrazione(v.copy().apply_translation([0, 0, -0.5]), f["mozzo"]) > 5
    assert M.compenetrazione(v.copy().apply_translation([0, 0.6, 0]), g) > 1
    gira = trimesh.transformations.rotation_matrix(np.radians(2), [0, 0, 1])
    assert M.compenetrazione(g.copy().apply_transform(gira), f["mozzo"]) > 20


def scena(giu, fuori, scostata, *via):
    """Tutto il resto con la sfera staccata, il montante tirato in fuori e abbassato."""
    g = {n: x.copy().apply_translation(G.SU_ * giu) for n, x in G.montata(False).items() if n not in ("vite morsetto", "staffa_tubo")}
    b = senza(B.montata(False, 0.0, giu, 1.0, scostata, 0.0, fuori), "dado sfera", *(["dado bielletta alto"] if scostata else []))
    return {**fermi(False), "staffa_tubo": G.montata(False)["staffa_tubo"], **g, **b}


@pytest.mark.parametrize("scostata", [0.0, 1.0])
def test_esce_dal_mozzo(scostata):
    """Tirando in fuori il montante di 7 gradi il codolo esce diritto. Con la bielletta attaccata (viste Semiasse e Mozzo) e staccata (Sospensione)."""
    for fuori in np.linspace(0.1, 1, 7):
        p = B.Posa(0.0, 0.0, 1.0, scostata, 0.0, fuori)
        semi, s = A.montata(p, fuori=fuori)
        m = scena(0.0, fuori, scostata)
        nessuno(semi, m, 1.0)
        auto = {n for n in m if n.startswith(("braccio", "barra", "bielletta", "telaietto", "longherone", "vite b", "vite s"))}
        guai = [x for x in contatti(m, auto, 1.0) if not (x[0] in auto and x[1] in auto)]
        assert not guai, (fuori, guai)
        assert s.piega_cambio < Q["angolo_massimo_cambio"] and -s.scorre < Q["corsa_scorrimento"]
    punta = semi["semiasse giunto"].bounds[1][2]
    print(f"la punta del codolo sta {G.P['semiasse']['battuta'] - punta:.0f} mm dietro il mozzo")
    assert punta < G.P["semiasse"]["battuta"] - 25


def test_attaccata_non_lascia_scendere():
    """Il motivo per cui si sfila: col codolo nel mozzo il giunto interno dovrebbe piegarsi oltre il suo limite."""
    x = G.P["semiasse"]["interno"][0]
    gradi = np.degrees(np.arctan2(-x - (G.SU_ * GIU)[0], np.sqrt(A.corda() ** 2 - x ** 2)))
    print(f"il giunto interno si piegherebbe di {gradi:.0f} gradi, il limite stimato e' {Q['angolo_massimo_cambio']:.0f}")
    assert gradi > Q["angolo_massimo_cambio"] + 5


def test_montante_scende():
    """Legata dietro la gamba, non tocca niente fino in fondo, e la gamba esce."""
    for giu in np.linspace(0, GIU, 18):
        semi, s = A.montata(B.Posa(0.0, giu, 1.0, 1.0, 0.0, 1.0), fuori=1.0, giu=giu)
        assert s.piega_cambio < Q["angolo_massimo_cambio"] and s.piega_ruota < 40
        nessuno(semi, scena(giu, 1.0, 1.0), 1.0)
    gamba = {n: x for n, x in G.montata(False).items() if n.startswith("gamba ")}
    p = np.array(G.P["percorsi"]["gamba"], float)
    for q in np.vstack([np.linspace(p[0], p[1], 5), np.linspace(p[1], p[2], 16)]):
        v = G.SU_ * (GIU + q[2]) + G.RUOTA * q[0]
        nessuno(semi, {n: x.copy().apply_translation(v) for n, x in gamba.items()}, 1.0)


def capo(giu, fuori):
    p = B.Posa(0.0, giu, 1.0, 0.0, 0.0, fuori)
    return B.porta(p.attacco, PF["tubo"]["capo"]), p.attacco[:3, :3] @ np.array(PF["tubo"]["verso_capo"], float)


def test_tubo_col_montante_in_fuori():
    q = QF["tubo_freno_ant"]
    for giu, fuori in [(0, 0.5), (0, 1), (30, 1), (60, 1), (100, 1), (GIU, 1)]:
        t = Tubo(q, PF, occhiello(), *capo(giu, fuori), 1.0)
        assert t.tensione < 0.96 and t.raggio_minimo() > 40, (giu, fuori)
    legato = Tubo(q, PF, occhiello(), *capo(0, 1)).tensione
    print(f"agganciato alla staffa: {legato:.2f}")
    assert legato > 0.98, "agganciato e' teso come una corda, oltre il limite di 0,96 usato dappertutto: il passo serve"


def test_tubo_e_semiasse_non_si_toccano():
    """Il tubo passa sopra il giunto: agganciato mentre la ruota lavora, sganciato mentre la semiasse esce e il montante scende."""
    disteso = G.al_disco(M.insieme(*(lambda s: (s, *s))(M.solidi(M.scheda("tubo_freno_ant"), "nuovo"))))
    for corsa in (0.0, 40.0, TERRA, 110.0):
        t = Tubo(QF["tubo_freno_ant"], PF, occhiello(), np.array(PF["tubo"]["capo"]) - G.SU_ * corsa)
        g, semi = t.piega(disteso), A.montata(B.Posa(corsa))[0]
        nessuno(semi, {"tubo": g}, 1.0)
        punti = trimesh.sample.sample_surface(trimesh.util.concatenate(list(semi.values())), 60000, seed=1)[0]
        aria = trimesh.proximity.cKDTree(punti).query(trimesh.sample.sample_surface(g, 20000, seed=1)[0])[0].min()
        print(f"corsa {corsa:.0f}: tra tubo del freno e semiasse {aria:.0f} mm")
        assert aria > 7
    for giu, fuori in [(0, 0.5), (0, 1), (16, 1), (32, 1), (60, 1), (100, 1), (GIU, 1)]:
        t = Tubo(QF["tubo_freno_ant"], PF, occhiello(), *capo(giu, fuori), 1.0)
        semi, _ = A.montata(B.Posa(0.0, giu, 1.0, 0.0, 0.0, fuori), fuori=fuori, giu=giu)
        nessuno(semi, {"tubo": t.piega(disteso)}, 1.0)


def test_esce_dall_auto():
    """Si sfila dall'albero intermedio e poi esce in basso e in avanti. Dove ci sara' il motore non passa."""
    p = B.Posa(0.0, 0.0, 1.0, 0.0, 0.0, 1.0)
    altri = scena(0.0, 1.0, 0.0)
    for sinistra in (False, True):
        semi, s = A.montata(p, fuori=1.0, sinistra=sinistra)
        fondo = B.porta(s.barra, [0, 0, -Q["centro_giunto_ruota"] - s.corda])
        mezzo = (B.porta(s.barra, [0, 0, -Q["centro_giunto_ruota"]]) + fondo) / 2
        tappe = np.array(G.P["semiasse"]["esce_sinistra" if sinistra else "esce"], float)
        for a, b in zip(tappe, tappe[1:]):
            for k in np.linspace(0, 1, 9):
                t = A.esce(a + (b - a) * k, mezzo)
                assert B.porta(t, fondo)[2] > fondo[2] - 1.0, "non deve rientrare verso il motore"
                nessuno({n: m.copy().apply_transform(t) for n, m in semi.items()}, altri, 1.0)


def test_mozzo_e_viti_escono():
    f = {n: x for n, x in fermi(False).items() if not n.startswith(("disco", "supporto", "interna", "esterna", "pinza", "pistoncino", "perno", "cuffia", "vite pinza", "vite supporto", "vite disco", "spia", "rondella", "vite tubo"))}
    semi, _ = A.montata(B.Posa(0.0, 0.0, 1.0, 0.0, 0.0, 1.0), fuori=1.0)
    resto = {**f, **semi, **senza(B.montata(False, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0), "dado sfera")}
    viti = {n: resto.pop(n) for n in list(resto) if n.startswith("vite mozzo")}
    assert len(viti) == 4
    for z in np.arange(0, 51, 1.5):
        assert not contatti({**resto, **{n: x.copy().apply_translation([0, 0, -z]) for n, x in viti.items()}}, set(viti), 1.0), z
    mozzo = {"mozzo": resto.pop("mozzo")}
    for z in np.linspace(0, PF["percorsi"]["mozzo"][-1][2], 25):
        assert not contatti({**resto, "mozzo": mozzo["mozzo"].copy().apply_translation([0, 0, z])}, {"mozzo"}, 1.0), z


def test_numeri_uguali_al_gioco():
    """Gli stessi valori li controlla esegui_test.gd."""
    s = A.Semiasse(B.Posa(TERRA))
    l = A.Semiasse(B.Posa(0.0, GIU, 1.0, 1.0, 0.0, 1.0), 1.0, GIU)
    assert [s.scorre, s.piega_ruota, s.piega_cambio] == pytest.approx([-3.56, 0.39, 1.55], abs=0.02)
    assert [l.piega_ruota, l.piega_cambio] == pytest.approx([30.20, 20.75], abs=0.02)
    assert B.porta(l.giunto, [0, 0, -Q["centro_giunto_ruota"]]) == pytest.approx([-228.41, -108.24, -122.85], abs=0.05)
