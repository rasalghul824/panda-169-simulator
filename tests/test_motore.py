"""Motore 1.2 8v: quote, accoppiamenti, moto di un ciclo intero senza contatti, fasatura, ingombro nell'auto."""
import manifold3d
import numpy as np
import pytest
import trimesh
from motore import IDS, MOTI, Q, S, SEDI, T, alzata, corpi, montati, orario, spinotto, urti
from misure import insieme, scheda, solidi

R_CIL = Q["blocco_motore"]["alesaggio"] / 2
TESTA = Q["blocco_motore"]["altezza_piano"] + Q["guarnizione_testata"]["spessore"]


def sposta(m, su=0.0, y=0.0, indietro=0.0):
    return m.translate([-su, y, indietro])


@pytest.fixture(scope="module")
def fermo():
    return montati(0.0)


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        s = solidi(S[id_], v)
        m = insieme(s, *s)
        assert m.is_watertight and m.volume > 0, v
        assert all(k.volume > 0 for k in m.split(only_watertight=False)), v


@pytest.mark.parametrize("id_", [i for i in IDS if len(S[i]["varianti"]) > 1])
def test_varianti_intere(id_):
    """Un difetto cambia poco la forma: se una variante perde un pezzo, una booleana e' andata male."""
    a, *altre = [insieme(s, *s) for s in (solidi(S[id_], v) for v in S[id_]["varianti"])]
    for b in altre:
        assert b.volume == pytest.approx(a.volume, rel=0.35) and b.extents == pytest.approx(a.extents, rel=0.07, abs=0.6)


def lato(id_, asse, *materiali):
    s = solidi(S[id_], list(S[id_]["varianti"])[0])
    return insieme(s, *(materiali or s)).extents[asse]


def test_quote():
    """Le misure dei modelli esportati sono quelle delle schede. Assi: 0 = altezza, 1 = lungo l'albero, 2 = avanti-indietro."""
    for id_, asse, quota, materiali in (
        ("pistone", 0, "altezza", ["alluminio", "cielo", "mantello"]), ("pistone", 2, "diametro", []), ("pistone", 1, "lunghezza_spinotto", ["spinotto"]), ("fasce_pistone", 2, "diametro", []),
        ("guarnizione_testata", 0, "spessore", []), ("guarnizione_testata", 1, "lunghezza", []), ("guarnizione_testata", 2, "larghezza", []),
        ("valvola_aspirazione", 0, "lunghezza", []), ("valvola_aspirazione", 2, "diametro_testa", []), ("valvola_scarico", 0, "lunghezza", []), ("valvola_scarico", 2, "diametro_testa", []),
        ("punteria", 0, "altezza", []), ("punteria", 0, "spessore_pastiglia", ["pastiglia"]), ("tenditore", 0, "diametro", ["rullo"]), ("tenditore", 1, "larghezza", ["rullo"]),
        ("cinghia_distribuzione", 1, "larghezza", []), ("cinghia_servizi", 1, "larghezza", []), ("puleggia_albero_motore", 2, "diametro", []), ("puleggia_albero_motore", 1, "spessore", ["mozzo", "gomma", "corona"]),
        ("pompa_acqua", 2, "diametro_girante", ["girante"]), ("filtro_olio", 2, "diametro", []), ("filtro_olio", 1, "altezza", []), ("volano", 2, "diametro_corona", ["corona"]), ("semicuscinetto_biella", 0, "larghezza", []),
    ):
        assert lato(id_, asse, *materiali) == pytest.approx(Q[id_][quota], abs=0.09), (id_, quota)


def test_fori_e_perni(fermo):
    """Un tampone di poco piu' piccolo entra, uno di poco piu' grande no."""
    def tampone(m, centro, asse, r, lungo):
        c = manifold3d.Manifold.cylinder(lungo, r, r, 96, True)
        c = c.transform(np.array(trimesh.geometry.align_vectors([0, 0, 1], asse))[:3]).translate(centro)
        return (c ^ m).volume()
    blocco = fermo["blocco_motore"]
    for y in MOTI["cilindri"]:
        assert tampone(blocco, [-140, y, 0], [1, 0, 0], R_CIL - 0.03, 60) < 0.5 < tampone(blocco, [-140, y, 0], [1, 0, 0], R_CIL + 0.03, 60)
    b = fermo["biella 0"]
    i = Q["biella"]["interasse"]
    for su, d in ((0, "diametro_testa"), (i, "diametro_piede")):
        c = [-(MOTI["manovella"] + su), MOTI["cilindri"][0], 0]
        assert tampone(b, c, [0, 1, 0], Q["biella"][d] / 2 - 0.03, 60) < 0.5 < tampone(b, c, [0, 1, 0], Q["biella"][d] / 2 + 0.03, 60)
    a = fermo["albero_motore"]
    for y, su, d in ((0, 0, "diametro_banco"), (117, MOTI["manovella"], "diametro_biella"), (39, -MOTI["manovella"], "diametro_biella")):
        r, h = Q["albero_motore"][d] / 2, 18
        assert tampone(a, [-su, y, 0], [0, 1, 0], r - 0.05, h) == pytest.approx(np.pi * (r - 0.05) ** 2 * h, rel=0.05), "pieno, a parte i fori dell'olio"
        assert tampone(a, [-su, y, 0], [0, 1, 0], r + 2, h) < np.pi * r * r * h * 1.001


def test_cilindrata_e_compressione(fermo):
    corsa = spinotto(0) - spinotto(180)
    assert corsa == pytest.approx(78.86)
    cilindrata = np.pi * R_CIL ** 2 * corsa / 1000
    assert cilindrata * 4 == pytest.approx(1242, abs=1)
    # Camera al PMS: cio' che resta vuoto tra stantuffo, canna, testata, valvole e candela.
    c = manifold3d.Manifold.cylinder(20.5, R_CIL + 1.0, R_CIL + 1.0, 128).rotate([0, -90, 0]).translate([-TESTA + 11, MOTI["cilindri"][0], 0])
    for n in ("blocco_motore", "testata", "guarnizione_testata", "pistone 0", "fasce_pistone 0", "valvola a0", "valvola s0", "candela 0"):
        c = c - fermo[n]
    camera = max(p.volume() for p in c.decompose()) / 1000
    rapporto = (cilindrata + camera) / camera
    print(f"camera {camera:.1f} cm3, rapporto {rapporto:.2f}")
    assert rapporto == pytest.approx(Q["testata"]["rapporto_compressione"], abs=0.3)


@pytest.mark.parametrize("gradi", range(0, 720, 45))
def test_gira_senza_toccare(gradi):
    """Tutti i pezzi contro tutti, per un ciclo intero. 15 gradi = un dente di cinghia: la cinghia resta uguale."""
    assert urti(montati(float(gradi))) == {}


def test_cinghia():
    q = Q["cinghia_distribuzione"]
    assert q["denti"] * q["passo_denti"] == q["lunghezza"]
    d = np.array(__import__("motore").DATI["cinghia"])[:, :2]
    assert np.linalg.norm(d - np.roll(d, 1, 0), axis=1).sum() == pytest.approx(q["lunghezza"], abs=0.5)
    assert Q["puleggia_camme"]["denti"] == 2 * Q["ingranaggio_albero_motore"]["denti"]
    # Diametro esterno della puleggia della pompa: 23 denti da 8 mm danno quello di catalogo.
    assert 23 * 8 / np.pi - 2 * 0.686 == pytest.approx(Q["pompa_acqua"]["diametro_puleggia"], abs=0.05)


def test_denti_in_presa(fermo):
    """Girando di mezzo dente una sola ruota, i denti si scontrano: quindi erano nei vani."""
    c = fermo["cinghia_distribuzione"]
    for n, giro in (("ingranaggio_albero_motore", orario(7.5)), ("puleggia_camme", orario(3.75, MOTI["asse_camme"])), ("pompa_acqua puleggia", orario(180 / 23, *MOTI["pompa"]))):
        assert (fermo[n].transform(giro[:3]) ^ c).volume() > 200, n


def a_riposo(v):
    """Camme, testata e la valvola v con l'albero girato dove la punta della camma sta dalla parte opposta."""
    return montati((MOTI["valvole"][v] + 360) % 720, ("albero_camme", "testata", "punteria", "valvola_aspirazione", "valvola_scarico", "pistone"))


def test_gioco_valvole():
    """A valvola chiusa tra camma e pastiglia passa lo spessimetro giusto e non quello piu' grosso; aperta, si toccano."""
    for v in MOTI["valvole"]:
        chiusa = a_riposo(v)
        camme = chiusa["albero_camme"]
        g = MOTI["gioco"][v[0]]
        assert (sposta(chiusa["punteria " + v], g - 0.03) ^ camme).volume() < 0.01 < (sposta(chiusa["punteria " + v], g + 0.03) ^ camme).volume(), v
        aperta = montati(MOTI["valvole"][v], ("albero_camme", "punteria"))
        assert alzata(MOTI["valvole"][v], v) == pytest.approx(Q["albero_camme"]["alzata"] - g)
        assert (sposta(aperta["punteria " + v], 0.04) ^ aperta["albero_camme"]).volume() > 0.005, v


def test_valvole_in_sede():
    for v in MOTI["valvole"]:
        chiusa = a_riposo(v)
        assert (sposta(chiusa["valvola " + v], 0.15) ^ chiusa["testata"]).volume() > 3, f"{v}: chiude sulla sede"
        assert (sposta(chiusa["valvola " + v], 0.3) ^ chiusa["punteria " + v]).volume() > 0.5, f"{v}: la spinge la punteria"


def test_ordine_di_scoppio():
    """1-3-4-2, un cilindro ogni mezzo giro; allo scoppio lo stantuffo e' in alto e le valvole sono chiuse."""
    assert [int(i) + 1 for i in np.argsort(MOTI["scoppi"])] == [1, 3, 4, 2]
    for i, g in enumerate(MOTI["scoppi"]):
        assert spinotto(g + MOTI["fase_cilindri"][i]) == pytest.approx(spinotto(0))
        assert alzata(g, f"a{i}") == alzata(g, f"s{i}") == 0
        assert alzata(g + 90, f"a{i}") == alzata(g + 90, f"s{i}") == 0, "scoppio: tutto chiuso"
        assert alzata(g + 270, f"s{i}") > 5 and alzata(g + 450, f"a{i}") > 5


def test_valvole_e_stantuffi_a_cinghia_rotta(fermo):
    """Nel modello una valvola tutta aperta non arriva allo stantuffo al PMS: motore libero. Da confermare sul motore vero."""
    for v in MOTI["valvole"]:
        i = int(v[1])
        su = spinotto(0) - spinotto(MOTI["fase_cilindri"][i])
        giu = sposta(a_riposo(v)["valvola " + v], -(Q["albero_camme"]["alzata"] - MOTI["gioco"][v[0]]))
        assert (giu ^ sposta(fermo[f"pistone {i}"], su)).volume() == 0, v


def test_smontabile(fermo):
    """Biella e pistone escono dall'alto, l'albero a camme scende libero nei supporti, la punteria sta nel suo pozzetto."""
    for n in ("corpo", "cappello"):
        v = solidi(S["biella"], "nuova")[n].vertices
        if n == "corpo":
            assert np.hypot(v[:, 1], v[:, 2]).max() < R_CIL
    blocco = fermo["blocco_motore"]
    corpo = solidi(S["biella"], "nuova")["corpo"]
    m = manifold3d.Manifold(manifold3d.Mesh(np.asarray(corpo.vertices, np.float32), np.asarray(corpo.faces, np.uint32)))
    for su in (60, 120, 200):
        assert (m.translate([-(MOTI["manovella"] + su), 117, 0]) ^ blocco).volume() < 0.5 and (sposta(fermo["pistone 0"], su) ^ blocco).volume() < 0.5
    for su in (5, 20, 60):
        assert (sposta(fermo["albero_camme"], su) ^ fermo["testata"]).volume() < 0.5


VITI = {"vite_banco 0": "blocco_motore", "vite_testata 0": "blocco_motore", "vite_biella 0 0": "biella 0", "vite_camme 0 0": "testata", "vite_volano 0": "albero_motore", "vite_ingranaggio": "albero_motore",
        "vite_puleggia_camme": "albero_camme", "vite_puleggia 0": "ingranaggio_albero_motore", "candela 0": "testata", "tappo_coppa": "coppa_olio", "sonda_lambda": "collettore_scarico", "filtro_olio": "blocco_motore",
        "dado_tenditore": "tenditore", "dado_collettore 0": "testata"}


@pytest.mark.parametrize("vite", VITI)
def test_filetti_in_presa(fermo, vite):
    """Tirata di 0,4 mm senza girare, la vite si aggancia alle creste del foro."""
    asse = np.array(SEDI[vite]["base"][1])
    assert (fermo[vite].translate(asse * 0.4) ^ fermo[VITI[vite]]).volume() > 2


def _tubo(punti, r):
    """Tubo a 16 facce lungo una spezzata: cilindri e sfere uniti."""
    m = manifold3d.Manifold()
    for a, b in zip(punti, punti[1:]):
        a, b = np.array(a), np.array(b)
        n = np.linalg.norm(b - a)
        c = manifold3d.Manifold.cylinder(n, r, r, 16).transform(trimesh.geometry.align_vectors([0, 0, 1], (b - a) / n)[:3])
        m = m + c.translate(list(a)) + manifold3d.Manifold.sphere(r, 16).translate(list(b))
    return m


@pytest.mark.parametrize("c", MOTI["condotti_olio"], ids=lambda c: c["nome"])
def test_condotti_dell_olio(fermo, c):
    """Ogni condotto e' aperto (ci passa un tondino) e tutto dentro il metallo: attorno resta almeno un millimetro, tranne dove sbocca o ne incontra un altro."""
    p = np.array(c["punti"])
    getto = sum((fermo[k] for k in {"blocco_motore", *c["pezzi"]}), manifold3d.Manifold())
    if c["nome"] == "canale":
        p[:, 1] += [12, -3]         # il fondo e' chiuso dal suo tappo
    assert (_tubo(p, c["raggio"] * 0.25) ^ getto).volume() < 0.5, "condotto chiuso"
    for a, b in zip(p, p[1:]):      # tratti dritti, senza le curve
        v = (b - a) / np.linalg.norm(b - a) * 5
        if np.linalg.norm(b - a) > 12:
            assert (_tubo([a + v, b - v], c["raggio"] * 0.8) ^ getto).volume() < 0.5, "condotto strozzato"
    guaina = _tubo(p, c["raggio"] + 1.0) - _tubo(p, c["raggio"] + 0.2)
    pieno = (guaina ^ getto).volume() / guaina.volume()
    print(c["nome"], round(pieno, 2))
    assert pieno > {"pompa": 0.65, "dal filtro": 0.62, "pressostato": 0.7}.get(c["nome"], 0.8)


def test_olio_fino_ai_perni(fermo):
    """Foro del semicuscinetto davanti al condotto; dall'albero alla biella; camme cave aperte sui tre supporti."""
    aperto = lambda a, b, r, *nomi: (_tubo([a, b], r) ^ sum((fermo[n] for n in nomi), manifold3d.Manifold())).volume()  # noqa: E731
    r, corsa = MOTI["asse_camme"], MOTI["manovella"]
    banco = [c["punti"][0][1] for c in MOTI["condotti_olio"] if c["nome"].startswith("banco")]
    for k, y in enumerate(banco):
        assert aperto([-32, y, -16], [-20.9, y, -10.45], 1.8, "blocco_motore", f"semicuscinetto_banco alto {k}") < 0.5, "il foro del guscio sta sul condotto"
        assert aperto([0, y, 0], [0, y, -30], 2.0, "albero_motore") < 0.5
    for i in range(4):
        su = corsa * np.cos(np.radians(MOTI["fase_cilindri"][i]))
        a, b = np.array([0, banco[i], 0]), np.array([-su, MOTI["cilindri"][i], 0])
        assert aperto(a, a + (b - a) * 0.93, 2.0, "albero_motore") < 0.5, "dal banco alla biella"
    for y in (-156, 0, 156):
        assert aperto([-r, y, 0], [-r + 16, y, 0], 1.2, "albero_camme") < 0.5
    assert aperto([-r, -156, 0], [-r, 156, 0], 3.0, "albero_camme") < 0.5
    # La vite della testata lascia una corona libera: e' da li' che l'olio sale.
    assert aperto([-189, 0, 37.8], [-226, 0, 37.8], 0.55, "blocco_motore", "testata", "guarnizione_testata", "vite_testata 5") < 0.5


def test_acqua_e_olio_separati(fermo):
    """I condotti dell'olio non sbucano nella camicia d'acqua ne' nei cilindri."""
    acqua = sum((manifold3d.Manifold.cylinder(98, 51.5, 51.5, 64).transform(np.array([[0, 0, -1, -86.5], [1, 0, 0, 0], [0, -1, 0, 0]], float)).translate([0, y, 0]) for y in MOTI["cilindri"]), manifold3d.Manifold())
    vuoto = acqua - fermo["blocco_motore"]
    for c in MOTI["condotti_olio"]:
        if "blocco_motore" in c["pezzi"]:
            assert (_tubo(c["punti"], c["raggio"] + 0.8) ^ vuoto).volume() < 0.5, c["nome"]


def test_quote_condivise():
    assert Q["semicuscinetto_biella"]["diametro_esterno"] == Q["biella"]["diametro_testa"] and Q["semicuscinetto_banco"]["diametro_esterno"] == Q["blocco_motore"]["diametro_sede_banco"]
    for guscio, sede, perno in (("semicuscinetto_biella", Q["biella"]["diametro_testa"], Q["albero_motore"]["diametro_biella"]), ("semicuscinetto_banco", Q["blocco_motore"]["diametro_sede_banco"], Q["albero_motore"]["diametro_banco"])):
        gioco = sede - 2 * Q[guscio]["spessore"] - perno
        assert 0.02 < gioco < 0.075, (guscio, gioco)
    f = Q["fasce_pistone"]
    assert [f[f"altezza_{k}"] for k in (1, 2, 3)] == [Q["pistone"][f"gola_{k}"] for k in (1, 2, 3)]
    assert Q["cinghia_servizi"]["nervature"] == Q["puleggia_albero_motore"]["gole"]


def test_masse():
    """Biella: circa 420 g, come quelle a catalogo per motori simili. Albero e volano: valori sensati, da pesare."""
    kg = lambda i: sum(m.volume() for m in corpi_manifold(i)) * S[i]["materiale"]["densita_kg_m3"] / 1e9  # noqa: E731
    assert 0.35 < kg("biella") < 0.55 and 8 < kg("albero_motore") < 13 and 4 < kg("volano") < 7


def corpi_manifold(i):
    from motore import _manifold
    return [_manifold(i, k) for k in corpi(i)]


def test_nell_auto(fermo):
    """Il motore sta nell'avantreno senza toccare semiassi, sterzo, barra, sospensioni, freni e tubi."""
    import avantreno as A
    from freni import davanti
    from sterzo import P, centrali, lato as lato_sterzo, specchia
    m = {**A.monta(0), **A.minuteria(0), **A.gamba_a(0), **A.ruota_e_freno()} | lato_sterzo(0)
    m |= {k + " sx": specchia(x) for k, x in m.items()}
    m |= centrali(0) | davanti()
    vicini = {k: manifold3d.Manifold(manifold3d.Mesh(np.asarray(x.vertices, np.float32), np.asarray(x.faces, np.uint32))) for k, x in m.items()}
    assert sum(x.status() != manifold3d.Error.NoError for x in vicini.values()) == 0
    assert urti({k: x.translate(list(P["motore"])) for k, x in fermo.items()}, vicini) == {}


def test_scheda_motore_aggiornata():
    """motore.json viene da blender/motore.py: ogni id ha la sua scheda e ogni scheda del gruppo sta nel motore."""
    from pathlib import Path
    tutte = {f.stem for f in (Path(__file__).resolve().parent.parent / "game/dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "motore"}
    assert tutte == set(IDS)
    for i in IDS:
        n = sum(v["id"] == i for v in SEDI.values())
        assert n == S[i]["quantita_per_auto"], (i, n)
    assert T([1, 2, 3])[0, 3] == 1
