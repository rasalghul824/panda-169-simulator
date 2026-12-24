"""Alimentazione: litri veri nel serbatoio, pompa che ci sta e pesca, attacchi trattenuti, bocchettone sempre in discesa, nessun contatto con tutta l'auto."""
import manifold3d
import numpy as np
import pytest
import trimesh
import cambio as C
import comandi as K
from alimentazione import ASSI, CONTORNI, IDS, LINEE, LITRI, MOTI, Q, S, SEDI, galleggiante, indicati, litri, livello, montati, pezzi, sezione
from cambio import solido
from freni import davanti, dietro, freno_a_mano
from misure import GAME, scheda, solidi
from motore import montati as motore, urti
from sterzo import P

TUBI = [i for i in IDS if i.startswith("tubo_")]


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def nel_motore():
    return {"motore " + k: x.translate(list(P["motore"])) for k, x in motore(0.0).items()}


@pytest.fixture(scope="module")
def coda():
    return {k: solido(x) for k, x in (dietro() | freno_a_mano() | davanti()).items()}


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in pezzi(id_, v).items():
            assert m.is_watertight and all(k.volume > 0 for k in m.split(only_watertight=False)), (v, n)


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "alimentazione"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


# --- Serbatoio --------------------------------------------------------------------------------------------------------
def test_capacita():
    """I litri si misurano sul vuoto del modello, non sulla tabella: si riempie il serbatoio e si pesa cosa resta fuori dalla plastica."""
    q = Q["serbatoio_benzina"]
    assert LITRI[-1, 1] == pytest.approx(q["capacita"] + q["aria"], abs=0.1)
    plastica = montati()["serbatoio_benzina plastica"]
    b = np.array(plastica.bounding_box())
    dentro_y, dentro_z = -800.0, 1800.0
    for l in (5.0, 20.0, 35.0):
        su = livello(l)
        # Scatola fino al pelo meno la plastica: il pezzo che contiene un punto interno e' la benzina.
        cassa = manifold3d.Manifold.cube([b[3] + 5 + su, b[4] - b[1] + 10, b[5] - b[2] + 10]).translate([-su, b[1] - 5, b[2] - 5])
        pieni = [m for m in (cassa - plastica).decompose() if (m ^ manifold3d.Manifold.cube([2, 2, 2]).translate([-2.0, dentro_y, dentro_z])).volume() > 1]
        assert len(pieni) == 1
        assert pieni[0].volume() / 1e6 == pytest.approx(l, abs=0.1), l


def test_spazio_per_l_aria():
    """A 35 litri il pelo sta sotto la valvola dei vapori, sotto lo sfiato e dentro il corpo: sopra restano 5-7 litri."""
    pieno = livello(MOTI["capacita"])
    assert pieno < MOTI["tetto"] < MOTI["valvola"]
    assert 5 <= LITRI[-1, 1] - MOTI["capacita"] <= 7
    assert -LINEE["sfiato"][0][0] > pieno + 20
    assert livello(1) < livello(5) < livello(20) < pieno and litri(livello(13.0)) == pytest.approx(13.0)


def test_benzina_nel_modello():
    b = solidi(S["serbatoio_benzina"], "nuovo")["benzina"]
    assert -b.bounds[0][0] == pytest.approx(livello(MOTI["litri_modello"]), abs=0.01)
    assert b.volume / 1e6 == pytest.approx(MOTI["litri_modello"], abs=0.2)     # 0,3 mm staccata dalle pareti
    y = sezione(60.0)[:, 0]
    assert y.max() - y.min() == pytest.approx(Q["serbatoio_benzina"]["lunghezza"] - 2 * Q["serbatoio_benzina"]["spessore"] - 0.6, abs=0.1)
    assert all(len(c) == len(CONTORNI[0][1]) for _, c in CONTORNI)


def test_spessore():
    """Parete misurata a meta' altezza, sui quattro fianchi."""
    m = solidi(S["serbatoio_benzina"], "nuovo")["plastica"]
    for d in ([0, -1, 0], [0, 0, 1]):
        p, _, _ = m.ray.intersects_location([[-60.0, -800.0, 1800.0]], [d])
        t = np.sort((p - [-60.0, -800.0, 1800.0]) @ np.array(d))
        assert t[1] - t[0] == pytest.approx(Q["serbatoio_benzina"]["spessore"], abs=0.05), d


# --- Pompa ------------------------------------------------------------------------------------------------------------
def test_pompa():
    s, q = solidi(S["pompa_benzina"], "nuova"), Q["pompa_benzina"]
    fermi = trimesh.util.concatenate([m for k, m in s.items() if k not in ("leva", "galleggiante")])
    assert fermi.extents[0] == pytest.approx(q["altezza"], abs=0.1)
    assert s["flangia"].extents[1] == pytest.approx(q["diametro_flangia"], abs=0.1)
    # Passa dal collo, coi 115 mm di un ricambio come limite; il cestello tocca il fondo e pesca li'.
    assert s["cestello"].extents[2] <= 115 and q["diametro_cestello"] < 120
    assert 0 < -s["cestello"].bounds[1][0] < 0.5
    assert -s["filtro"].bounds[0][0] < livello(5), "in riserva il filtro e' ancora coperto"


def test_pompa_si_sfila(fermo):
    """Senza galleggiante, che si inclina, il gruppo esce dritto dal collo."""
    parti = {k: m for k, m in fermo.items() if k.startswith("pompa_benzina") and k.split()[1] not in ("leva", "galleggiante")}
    # La staffa del galleggiante sporge dal cestello: li' il collo la tocca, sull'auto si inclina il gruppo.
    for su in (20, 60, 120, 200):
        for n, m in parti.items():
            v = tocca(m, fermo["serbatoio_benzina plastica"], -su, 0, 0)
            assert v < (1 if "cestello" not in n else 1500), (n, su)


def test_galleggiante(fermo):
    """Mezzo immerso a ogni livello, senza toccare niente nel serbatoio."""
    p, a0 = MOTI["perno_galleggiante"], MOTI["angolo_modello"]
    altri = {k: m for k, m in fermo.items() if k.split()[1] not in ("leva", "galleggiante") and k.startswith(("serbatoio", "pompa"))}
    for l in (0.5, 5, 12, 20, 28, 35):
        g = galleggiante(l)
        t = trimesh.transformations.rotation_matrix(np.radians(a0 - g), [0, 0, 1], p)[:3]
        m = {k: fermo[f"pompa_benzina {k}"].transform(t) for k in ("leva", "galleggiante")}
        b = m["galleggiante"].bounding_box()
        assert -(b[0] + b[3]) / 2 == pytest.approx(max(livello(l), MOTI["corsa_galleggiante"][0]), abs=0.6), l
        assert urti(m, altri) == {}, l
    assert indicati(20) == pytest.approx(20, abs=0.05) and indicati(35) == pytest.approx(35, abs=0.05)
    assert indicati(0.5) > 2, "sotto pochi litri il galleggiante e' gia' appoggiato"


def test_tenuta_della_pompa(fermo):
    """Collo, guarnizione, flangia, ghiera: ognuno tocca il successivo e il filetto e' in presa."""
    collo, guar, fl, gh = (fermo[k] for k in ("serbatoio_benzina plastica", "guarnizione_pompa gomma", "pompa_benzina flangia", "ghiera_pompa plastica"))
    assert tocca(guar, collo, 0.2, 0, 0) > 50 and tocca(fl, guar, 0.2, 0, 0) > 50 and tocca(gh, fl, 0.2, 0, 0) > 50
    assert tocca(gh, collo, -0.8, 0, 0) > 100, "la ghiera non si sfila senza svitarla"
    q, g = Q["ghiera_pompa"], solidi(S["ghiera_pompa"], "nuova")["plastica"]
    assert g.extents[[0, 2]] == pytest.approx([q["diametro_esterno"]] * 2, abs=0.4)
    s = solidi(S["guarnizione_pompa"], "nuova")["gomma"]
    r = np.hypot(s.vertices[:, 0], s.vertices[:, 2])
    assert 2 * r.min() == pytest.approx(Q["guarnizione_pompa"]["diametro_interno"], abs=0.05) and s.extents[1] == pytest.approx(6.0, abs=0.05)


# --- Bocchettone e tubi -----------------------------------------------------------------------------------------------
def test_bocchettone_sempre_in_discesa():
    """Dalla bocca al serbatoio la benzina non trova conche; entra sopra il pelo del pieno."""
    su = -LINEE["pieno"][:, 0]
    assert (np.diff(su) < 0.01).all()
    q = Q["bocchettone_benzina"]
    assert su[-2] - Q["serbatoio_benzina"]["diametro_bocchettone"] / 2 > livello(MOTI["capacita"])
    s = solidi(S["bocchettone_benzina"], "nuovo")["bocca"]
    # Foro stretto: passa un'asta da 21, la pistola della benzina, non una da 25, quella del gasolio.
    c, v = np.array(MOTI["bocca"]), LINEE["pieno"][0] - LINEE["pieno"][1]
    v /= np.linalg.norm(v)
    t = trimesh.geometry.align_vectors([0, 0, 1], -v)
    t[:3, 3] = c + v * 5
    for d, passa in ((21.0, True), (25.0, False)):
        asta = manifold3d.Manifold.cylinder(60, d / 2, d / 2, 64).transform(t[:3])
        assert ((asta ^ solido(s)).volume() < 0.5) == passa, d
    assert q["foro_verde"] < 25


def test_sfiato_in_alto():
    """Lo sfiato arriva alla bocca salendo: nessuna conca dove si fermerebbe la benzina."""
    su = -LINEE["sfiato"][:, 0]
    assert su[-1] > su[0] + 300 and (np.diff(su) > -0.6).all()


@pytest.mark.parametrize("id_", TUBI)
def test_curve(id_):
    """Le curve non strozzano il tubo; il volume conferma lunghezza e spessore."""
    q, m, p = Q[id_], solidi(S[id_], "nuovo")["tubo"], ASSI[id_]
    r, s = q["diametro_esterno"] / 2, q["spessore"]
    passi = np.linalg.norm(np.diff(p, axis=0), axis=1)
    sezione_ = 10 * np.sin(2 * np.pi / 20) * (r ** 2 - (r - s) ** 2)        # poligono di 20 lati
    assert m.volume / sezione_ == pytest.approx(passi.sum(), rel=0.02)
    u, v = np.diff(p, axis=0)[:-1], np.diff(p, axis=0)[1:]
    curva = 2 * np.linalg.norm(np.cross(u, v), axis=1) / (passi[:-1] * passi[1:] * np.linalg.norm(p[2:] - p[:-2], axis=1))
    minimo = np.sort(1 / np.maximum(curva, 1e-9))
    assert minimo[0] > 1.8 * 2 * r, f"raggio minimo {minimo[0]:.0f} mm"


def test_attacchi_trattenuti(fermo, nel_motore):
    """Ogni raccordo rapido prende il bordino: tirandolo via lungo l'attacco si tocca."""
    canister, valvola = fermo["canister plastica"], fermo["valvola_vapori plastica"]
    for tubo, pezzo, v in (("tubo_mandata", fermo["pompa_benzina flangia"], (0, 0, -1.0)), ("tubo_mandata", nel_motore["motore rampa_iniettori"], (-1.0, 0, 0)), ("tubo_vapori_serbatoio", fermo["serbatoio_benzina valvola"], (0, 1.0, 0)),
                           ("tubo_vapori_serbatoio", canister, (0, 0, -1.0)), ("tubo_vapori_motore", canister, (0, 0, -1.0)), ("tubo_vapori_motore", valvola, (0, 1.0, 0)), ("tubo_vapori_aspirazione", valvola, (0, -1.0, 0)),
                           ("tubo_vapori_aspirazione", nel_motore["motore collettore_aspirazione"], (-1.0, 0, 0)), ("tubo_sfiato_serbatoio", fermo["serbatoio_benzina plastica"], (0, 1.0, 0)), ("tubo_sfiato_serbatoio", fermo["bocchettone_benzina acciaio"], (0, 0, -1.0))):
        assert tocca(fermo[tubo + " raccordi"], pezzo, *v) > 1, (tubo, v)


def test_manicotto(fermo):
    gomma = fermo["manicotto_benzina gomma"]
    assert tocca(gomma, fermo["serbatoio_benzina plastica"], 0, 2.0, 0) > 5 and tocca(gomma, fermo["bocchettone_benzina acciaio"], 0, -2.0, 0) > 5, "la gomma prende i bordini"
    for k in range(2):
        assert sum(tocca(fermo[f"fascetta_benzina {k} acciaio"], gomma, *v) > 1 for v in np.eye(3) * 0.4) >= 2, "la fascetta stringe la gomma"


def test_condotti_liberi(fermo, nel_motore):
    """Un filo passa da un pezzo all'altro: gli attacchi sono forati davvero."""
    def filo(p, v, n, r):
        t = trimesh.geometry.align_vectors([0, 0, 1], v)
        t[:3, 3] = p
        return manifold3d.Manifold.cylinder(n, r).transform(t[:3])
    m = LINEE["mandata"]
    assert (filo(m[2], [0, 0, 1], 27, 1.5) ^ fermo["pompa_benzina flangia"]).volume() < 0.01
    # Rampa cava: dall'attacco in giu' e per 200 mm lungo il suo asse, a 291,1 mm sull'albero motore.
    rampa, asse = nel_motore["motore rampa_iniettori"], P["motore"] + [-291.1, -100, 84]
    assert (filo(m[-1], [-1, 0, 0], 25, 1.5) ^ rampa).volume() < 0.01
    lungo = filo(asse, [0, 1, 0], 200, 3.0)
    assert (lungo ^ rampa).volume() < 0.01 and (lungo ^ rampa.translate([4.0, 0, 0])).volume() > 100, "vuota dentro, parete attorno"
    a = LINEE["lavaggio"][-1]
    assert (filo(a, [-1, 0, 0], 70, 1.5) ^ nel_motore["motore collettore_aspirazione"]).volume() < 0.01, "i vapori entrano nel polmone"


def test_tappo(fermo):
    t, bocca = fermo["tappo_benzina tappo"], fermo["bocchettone_benzina bocca"]
    v = LINEE["pieno"][0] - LINEE["pieno"][1]
    v /= np.linalg.norm(v)
    assert tocca(t, bocca, *(v * 0.8)) > 20, "filetto in presa"
    assert tocca(fermo["tappo_benzina guarnizione"], fermo["bocchettone_benzina acciaio"], *(-v * 0.3)) > 20, "la guarnizione chiude sul bordo"
    assert solidi(S["tappo_benzina"], "nuovo")["tappo"].extents == pytest.approx([70, 46, 70], abs=0.3)


# --- Filtro, valvola, interruttore ------------------------------------------------------------------------------------
def test_canister(fermo, coda):
    scocca = coda["scocca vernice_scocca"]
    assert tocca(fermo["canister plastica"], scocca, 0, -0.4, 0) > 20, "orecchie contro il longherone"
    for k in range(2):
        assert tocca(fermo[f"vite_canister {k} zinco"], scocca, 0, 0.4, 0) > 1, "vite in presa nella scocca"
        assert tocca(fermo[f"vite_canister {k} zinco"], fermo["canister plastica"], 0, -0.4, 0) > 5
    s = solidi(S["canister"], "nuovo")
    assert s["carboni"].volume / 1e6 > 1.0, "piu' di un litro di carboni"


def test_valvola():
    q, m = Q["valvola_vapori"], solidi(S["valvola_vapori"], "nuova")["plastica"]
    assert m.extents[1] == pytest.approx(q["lunghezza"], abs=0.1)
    assert m.extents[0] == pytest.approx(q["altezza"], abs=0.2) and m.extents[2] == pytest.approx(q["larghezza"], abs=0.2)


def test_interruttore():
    a, c = (solidi(S["interruttore_inerziale"], v)["pulsante"].bounds[0][0] for v in ("nuovo", "scattato"))
    assert a - c == pytest.approx(8.0, abs=0.01), "la stessa corsa del gioco"


# --- Contatti ---------------------------------------------------------------------------------------------------------
def test_nessun_contatto(fermo, nel_motore):
    assert urti(fermo) == {}
    assert urti(fermo, nel_motore) == {}
    assert urti(fermo, K.cambio_nell_auto(C.Stato()) | K.montati(K.Comandi(C.Stato()))) == {}


def test_nell_auto(fermo):
    from raffreddamento import montati as raffreddamento
    from test_cambio import tutto_attorno
    assert urti(fermo, tutto_attorno()) == {}
    assert urti(fermo, raffreddamento()) == {}


@pytest.mark.parametrize("gradi", [-14.0, 0.0, 4.1])
def test_dietro(fermo, coda, gradi):
    """Assale abbassato, a ruota sollevata e a terra."""
    altri = coda if gradi == 0 else {k: solido(x) for k, x in dietro(gradi).items()}
    assert urti(fermo, altri) == {}


def test_ruota_libera(fermo):
    """La ruota posteriore destra non tocca filtro e bocchettone, nemmeno molleggiando fino al tampone."""
    raggio, c = 299.0, np.array(P["posteriore"])
    larga = manifold3d.Manifold.cylinder(200, raggio + 5, raggio + 5, 96).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float))
    for su in (0, 40):
        gomma = larga.translate([c[0] - su, c[1] - 85, c[2]])
        for n in ("canister plastica", "bocchettone_benzina acciaio", "tubo_sfiato_serbatoio tubo", "manicotto_benzina gomma"):
            assert (gomma ^ fermo[n]).volume() < 0.5, (n, su)


def test_serbatoio_si_cala(fermo, coda):
    """Tolti i cavi del freno a mano scende dritto, senza toccare assale, scocca e tubi freno."""
    parti = {k: m for k, m in fermo.items() if k.startswith(("serbatoio", "pompa", "ghiera", "guarnizione"))}
    altri = {k: m for k, m in coda.items() if not k.startswith("cavo ")}
    for giu in (30, 90, 180, 330):
        assert urti({k: m.translate([giu, 0, 0]) for k, m in parti.items()}, altri) == {}, giu


@pytest.mark.parametrize("gradi", [-2.0, 0.0, 2.0])
def test_scarico(fermo, gradi):
    """Il tubo caldo passa nell'incavo senza toccare niente, col motore fermo e mentre dondola; attorno al serbatoio restano almeno 12 mm."""
    import scarico
    m = scarico.montati(gradi)
    assert urti(fermo, m) == {}
    serbatoio = fermo["serbatoio_benzina plastica"]
    for n in ("tubo_scarico_centrale", "silenziatore_post"):
        vicino = min(serbatoio.min_gap(x, 60.0) for k, x in m.items() if k.startswith(n))
        assert vicino > 12, (n, vicino)


def test_varianti_senza_contatti():
    assert urti(montati(1)) == {}
