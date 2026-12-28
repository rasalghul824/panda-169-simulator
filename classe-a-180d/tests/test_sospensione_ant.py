"""Gamba molleggiata anteriore: misure, pesi, contatti a ruota sollevata e a terra, catena della spinta, banco, uscita dall'auto, tubo freno con sterzo e molleggio."""
import itertools
import re

import numpy as np
import pytest
import trimesh

import gamba as G
import misure as M
from test_freno_ant import P as PF, Q as QF, S as SF, lungo, montato, occhiello
from test_freno_ant import al_disco as disco, tutto as pezzo
from test_ruota_ant import sposta, tutto as ruota
from tubo import Tubo

TERRA = G.P["corsa_a_terra"]
DENTRO = {"gamba ammortizzatore", "gamba stelo"}  # lo stelo sta dentro il tubo, che e' pieno solo nel modello


def contatti(m, soglia=0.5, solo=None):
    guai = []
    for a, b in itertools.combinations(m, 2):
        if {a, b} == DENTRO or solo and not solo(a, b):
            continue
        if (m[a].bounds[0] < m[b].bounds[1]).all() and (m[b].bounds[0] < m[a].bounds[1]).all():
            v = M.compenetrazione(m[a], m[b])
            if v > soglia:
                guai.append((a, b, round(v, 1)))
    return guai


@pytest.mark.parametrize("i,v", [(i, v) for i in G.IDS for v in G.S[i]["varianti"]])
def test_chiuso(i, v):
    m = G.tutto(i, v)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert min(c.volume for c in m.split(only_watertight=False)) > 20


def test_misure_di_catalogo():
    s, c, t, f = (G.tutto(i, G.variante(i, False)) for i in ("supporto_ammortizzatore_ant", "cuscinetto_ammortizzatore_ant", "tampone_ant", "cuffia_ammortizzatore_ant"))
    assert s.extents == pytest.approx([G.SU["lunghezza"], G.SU["larghezza"], G.SU["altezza"]], abs=2.5)
    assert s.extents[2] == pytest.approx(G.SU["altezza"], abs=0.05)
    r = np.hypot(*s.vertices[:, :2].T)
    assert 2 * r.min() == pytest.approx(G.SU["diametro_foro"], abs=0.05)
    assert 2 * r[s.vertices[:, 2] < s.bounds[0][2] + 0.1].min() == pytest.approx(G.SU["diametro_tazza"], abs=0.1)
    buchi = np.array(G.fori_duomo())
    lati = sorted(np.linalg.norm(buchi[a] - buchi[b]) for a, b in ((0, 1), (0, 2), (1, 2)))
    assert lati == pytest.approx([G.SU["interasse_fori_corto"], G.SU["interasse_fori_lungo"], G.SU["interasse_fori_lungo"]], abs=0.05)
    r = np.hypot(*c.vertices[:, :2].T)
    assert [2 * r.max(), 2 * r.min(), c.extents[2]] == pytest.approx([G.CU["diametro_esterno"], G.CU["diametro_interno"], G.CU["altezza"]], abs=0.05)
    q = G.Q["tampone_ant"]
    assert [t.extents[2], t.extents[0]] == pytest.approx([q["lunghezza"], q["diametro_esterno"]], abs=0.05)
    assert f.extents[2] == pytest.approx(G.Q["cuffia_ammortizzatore_ant"]["lunghezza"], abs=0.05)
    a = G.tutto("ammortizzatore_ant", "nuovo")
    assert a.extents[2] == pytest.approx(G.A["lunghezza_estesa"], abs=0.05)
    assert 2 * a.section([0, 0, 1], [0, 0, 40]).vertices[:, 0].max() == pytest.approx(G.A["diametro_morsetto"], abs=0.1)


def test_pesi():
    """Contro il catalogo, dove c'e'. L'ammortizzatore e' pieno nel modello: si contano tubi con le grossezze ipotizzate qui."""
    def kg(i, densita):
        s = M.solidi(G.S[i], G.variante(i, False))
        chiusa = M.insieme(s, *s)
        if not isinstance(densita, dict):
            return chiusa.volume * densita * 1e-9
        ferro = s["acciaio"].volume + 0.0
        gomma = s["gomma"].volume
        return (ferro * densita["acciaio"] + gomma * densita["gomma"] + (chiusa.volume - ferro - gomma) * densita["alluminio"]) * 1e-9

    for i, scarto in (("supporto_ammortizzatore_ant", 0.2), ("cuscinetto_ammortizzatore_ant", 0.4), ("tampone_ant", 0.2), ("cuffia_ammortizzatore_ant", 0.2)):
        p = kg(i, G.S[i]["materiale"]["densita_kg_m3"])
        print(i, round(p, 3), G.S[i]["massa_catalogo_kg"])
        assert p == pytest.approx(G.S[i]["massa_catalogo_kg"], rel=scarto)
    a = G.A
    acciaio = 7.85e-6

    def tubo(d, s, n):
        return np.pi * (d - s) * s * n * acciaio
    stelo = np.pi / 4 * a["diametro_stelo"] ** 2 * (a["lunghezza_estesa"] - a["lunghezza_corpo"] + 60) * acciaio
    piatto = np.pi / 4 * (a["diametro_piattello"] ** 2 - a["diametro_corpo"] ** 2) * 2.6 * acciaio
    totale = tubo(a["diametro_corpo"], 2.5, a["lunghezza_corpo"]) + tubo(39, 1.5, 300) + stelo + piatto + 0.25 + 0.30 + 0.35  # fondi e cappello, pistone e valvole, olio
    print(f"ammortizzatore, stima {totale:.2f} kg, catalogo 4,26")
    assert totale == pytest.approx(G.S["ammortizzatore_ant"]["massa_catalogo_kg"], rel=0.15)


def test_montante():
    s = M.scheda("montante_ant")
    m = M.solidi(s, "nuovo")
    kg = M.insieme(m, *m).volume * 2.7e-6
    print("montante", round(kg, 2))
    assert kg == pytest.approx(s["massa_catalogo_kg"], abs=0.5), "il negozio della casa scrive 2 kg, arrotondato"
    corpo = disco(M.insieme(m, *m)).apply_transform(np.linalg.inv(G.matrice()))
    sez = corpo.section([0, 0, 1], [0, 0, 60])
    r = np.hypot(sez.vertices[:, 0], sez.vertices[:, 1])
    assert 2 * r.min() == pytest.approx(s["quote"]["diametro_morsetto"]["valore"], abs=0.3)


@pytest.mark.parametrize("lunga", [G.MO["lunghezza_libera"], G.lunghezza_molla(), G.MO["lunghezza_banco"], G.lunghezza_molla(TERRA)])
def test_molla(lunga):
    m = G.molla(lunga)
    assert m.is_watertight and m.extents[2] == pytest.approx(lunga, abs=0.2)
    minimo = np.inf
    for a in np.radians(np.arange(3, 180, 12)):  # in ogni piano per l'asse i centri del filo distano piu' di un filo
        c = np.array([q.mean(axis=0) for q in m.section([np.sin(a), np.cos(a), 0], [0, 0, 0]).discrete])
        minimo = min(minimo, (np.linalg.norm(c[:, None] - c[None], axis=2) + np.eye(len(c)) * 999).min())
    assert minimo > G.MO["diametro_filo"] + 0.5, f"spire a contatto a {lunga}"


def test_spinta():
    """La molla regge il quarto davanti dell'auto alla corsa scritta nei dati. 1530 kg da catalogo; ripartizione e masse non sospese stimate."""
    q = G.MO
    k = q["modulo_taglio"] * q["diametro_filo"] ** 4 / (8 * (q["diametro_esterno"] - q["diametro_filo"]) ** 3 * (q["spire"] - 2 * q["spire_appoggio"]))
    appesa = k * (q["lunghezza_libera"] - G.lunghezza_molla())
    peso = ((1530 + 75) * 0.61 / 2 - 42) * 9.81
    corsa = (peso - appesa) / k
    print(f"rigidezza {k:.1f} N/mm, spinta a ruota appesa {appesa:.0f} N, a terra {peso:.0f} N dopo {corsa:.0f} mm")
    assert corsa == pytest.approx(TERRA, abs=12)
    assert q["lunghezza_montata"] == pytest.approx(G.lunghezza_molla(), abs=1.5)
    libero = G.SPALLA - TERRA - 12.05 - G.Q["tampone_ant"]["lunghezza"] - G.A["lunghezza_corpo"]
    print(f"prima del tampone restano {libero:.0f} mm")
    assert libero > 15


@pytest.mark.parametrize("usato,corsa", [(False, 0.0), (True, 0.0), (False, TERRA), (True, TERRA), (False, 100.0)])
def test_nessun_contatto(usato, corsa):
    m = G.montata(usato, corsa)
    m["montante"] = disco(pezzo("montante_ant", ["nuovo", "usato"][usato]))
    assert not contatti(m)


def test_catena_della_spinta():
    """Molla, cuscinetto, supporto, duomo e viti: ogni pezzo preme sul successivo. Il gradino ferma l'ammortizzatore, il filetto e' in presa."""
    m = G.montata()
    su = G.SU_
    for sotto, sopra in (("gamba molla", "gamba cuscinetto"), ("gamba cuscinetto", "gamba supporto"), ("gamba supporto", "duomo"), ("gamba supporto", "gamba dado"), ("gamba tampone", "gamba supporto")):
        assert M.compenetrazione(sposta(m[sotto], *(su * 0.6)), m[sopra]) > 1, (sotto, sopra)
    montante = disco(pezzo("montante_ant", "nuovo"))
    assert M.compenetrazione(sposta(m["gamba ammortizzatore"], *(su * -0.6)), montante) > 5, "il gradino appoggia sul morsetto"
    assert M.compenetrazione(sposta(m["gamba dado"], y=0.5), m["gamba stelo"]) > 0.5
    for k in range(3):
        assert M.compenetrazione(sposta(m[f"vite duomo {k}"], y=0.5), m["gamba supporto"]) > 0.5
    assert M.compenetrazione(sposta(m["vite morsetto"], *(su * 0.5)), montante) > 0.5


def test_la_molla_ha_il_fermo():
    p = G.pezzi()
    urti = []
    for g in (-5, 5):
        urti.append(M.compenetrazione(p["molla"].copy().apply_transform(trimesh.transformations.rotation_matrix(np.radians(g), [0, 0, 1])), p["ammortizzatore"]))
    assert min(urti) < 0.5 and max(urti) > 5, "la punta bassa si ferma in un verso solo"


def test_al_banco():
    """L'ordine di gamba_molleggiata.gd: molla stretta, dado, supporto col cuscinetto, molla allentata e via, tampone e cuffia."""
    p = G.pezzi(lunga=G.MO["lunghezza_banco"])
    assert p["molla"].bounds[1][2] < G.pezzi()["molla"].bounds[1][2] - 15, "la molla stretta non preme piu' sul cuscinetto"
    p["molla libera"] = G.molla(G.MO["lunghezza_libera"]).apply_translation([0, 0, G.APPOGGIO])
    fermi = ["ammortizzatore", "stelo", "molla", "cuffia"]
    for nomi, alto in ((["dado"], 40), (["supporto", "cuscinetto"], 95), (["molla libera"], 330), (["tampone"], 160), (["cuffia"], 290)):
        fermi = [f for f in fermi if f not in nomi and not (nomi == ["molla libera"] and f == "molla")]
        for n in nomi:
            for z in np.round(np.linspace(0, alto, 16) / 1.5) * 1.5:  # a passi di filetto, come svitando
                for f in fermi:
                    assert M.compenetrazione(sposta(p[n], z=z), p[f]) < 0.5, (n, f, z)


def test_la_gamba_esce():
    """Prima scende il montante (qui sale tutto il resto), poi la gamba cala dal duomo ed esce verso chi lavora."""
    freno = montato(False)
    fuori = [n for n in freno if n.startswith("gamba ")]
    gamba = {n: freno.pop(n) for n in fuori}
    scocca = {n: freno.pop(n) for n in list(freno) if n in ("duomo", "raccordo") or n.startswith("vite duomo")}
    for n in ("tubo", "vite morsetto"):
        freno.pop(n)
    for d in np.linspace(0, G.P["abbassa"], 14):
        for (a, x), (b, y) in itertools.product({**gamba, **scocca}.items(), freno.items()):
            h = sposta(x, *(G.SU_ * d))
            if (h.bounds[0] < y.bounds[1]).all() and (y.bounds[0] < h.bounds[1]).all():
                assert M.compenetrazione(h, y) < 1.0, (a, b, d)
    scocca = {n: sposta(x, *(G.SU_ * G.P["abbassa"])) for n, x in scocca.items() if not n.startswith("vite")}
    for q in lungo(G.P["percorsi"]["gamba"], 30):
        v = G.SU_ * (G.P["abbassa"] + q[2]) + G.RUOTA * q[0] + np.array([0, q[1], 0])
        for (a, x), (b, y) in itertools.product(gamba.items(), {**scocca, **freno}.items()):
            h = sposta(x, *v)
            if (h.bounds[0] < y.bounds[1]).all() and (y.bounds[0] < h.bounds[1]).all():
                assert M.compenetrazione(h, y) < 1.0, (a, b, q.round())


@pytest.mark.parametrize("corsa", [TERRA, 110.0])
def test_la_ruota_non_tocca_la_gamba(corsa):
    g = {n: m for n, m in G.montata(False, corsa).items()}
    ferro, gomma = (ruota(i, "nuovo").apply_translation([0, 0, PF["ruota"]]) for i in ("cerchio_ant", "pneumatico_ant"))
    p = np.vstack([trimesh.sample.sample_surface(m, 40000, seed=1)[0] for m in g.values()])
    v = np.vstack([trimesh.sample.sample_surface(m, 150000, seed=1)[0] for m in (ferro, gomma)] )
    d = trimesh.proximity.cKDTree(np.c_[np.hypot(v[:, 0], v[:, 1]), v[:, 2]]).query(np.c_[np.hypot(p[:, 0], p[:, 1]), p[:, 2]])[0].min()
    print(f"corsa {corsa:.0f}: aria tra ruota e gamba {d:.1f} mm")
    assert d > 4


def scocca(corsa, sterzo, giu=0.0):
    """Capo del tubo e suo verso quando la scocca si sposta: molleggio lungo lo stelo, sterzo attorno all'asse sfera - duomo. Gradi, mm."""
    t = PF["tubo"]
    x, z = G.P["sfera"]
    sotto = np.array([x, 0, z])
    asse = G.punto(G.SPALLA) - sotto
    r = trimesh.transformations.rotation_matrix(np.radians(sterzo), asse, sotto)
    capo = np.array(t["capo"]) + G.SU_ * (giu - corsa)
    return trimesh.transform_points([capo], r)[0], r[:3, :3] @ np.array(t["verso_capo"], float), r


@pytest.mark.parametrize("sterzo", [-36, -18, 0, 18, 36])
def test_tubo_con_sterzo_e_molleggio(sterzo):
    """Il tubo tra staffa e scocca non tira, non si strozza e non tocca gamba, montante e ruota. A fondo sterzo la ruota gira piu' o meno 36 gradi: stimato."""
    q = QF["tubo_freno_ant"]
    disteso = disco(pezzo("tubo_freno_ant", "nuovo"))
    freno = {n: m for n, m in montato(False).items() if n in ("montante_ant", "pinza", "supporto_pinza_ant", "staffa_tubo", "disco_freno_ant", "vite morsetto")}
    gomma = ruota("pneumatico_ant", "nuovo").apply_translation([0, 0, PF["ruota"]])
    for corsa in (0.0, 40.0, TERRA, 110.0):
        capo, verso, r = scocca(corsa, sterzo)
        t = Tubo(q, PF, occhiello(), capo, verso)
        raggio = t.raggio_minimo()
        print(f"sterzo {sterzo}, corsa {corsa:.0f}: teso {t.tensione:.2f}, raggio {raggio:.0f}")
        assert t.tensione < 0.96
        assert raggio > (38 if corsa == TERRA else 25)
        g = t.piega(disteso)
        s = G.montata(False, corsa)
        fermi = {**freno, "gomma": gomma, **{n: m for n, m in s.items() if n.startswith("gamba")}, "duomo": s["duomo"].apply_transform(r)}
        for n, x in fermi.items():
            assert M.compenetrazione(g, x) < 1.0, (n, corsa)


def test_tubo_sganciato():
    """Tolto il gommino dalla staffa, il montante puo' scendere senza strappare il tubo."""
    q = QF["tubo_freno_ant"]
    peggio = 0
    for giu in np.linspace(0, G.P["abbassa"], 6):
        capo, verso, _ = scocca(0.0, 0.0, giu)
        t = Tubo(q, PF, occhiello(), capo, verso, 1.0)
        peggio = max(peggio, t.tensione)
        assert t.raggio_minimo() > 40
    capo, verso, _ = scocca(0.0, 0.0, G.P["abbassa"])
    legato = Tubo(q, PF, occhiello(), capo, verso).tensione
    print(f"sganciato {peggio:.2f}, agganciato {legato:.2f}")
    assert peggio < 0.98 < 1.0 < legato, "agganciato si strappa: il passo serve"


def test_stessi_numeri_nel_gioco():
    t = (M.GAME / "script/gamba_molleggiata.gd").read_text(encoding="utf-8")
    assert float(re.search(r"LABBRO := (-[\d.]+)", t)[1]) == G.LABBRO
    assert float(re.search(r"FONDO_CUFFIA := ([\d.]+)", t)[1]) == G.FONDO_CUFFIA
    assert "sospensione_ant.json" in (M.GAME / "script/avantreno.gd").read_text(encoding="utf-8")
    assert SF["colonna_montante"]["quote"]["altezza_asse"]["valore"] == 326.2
