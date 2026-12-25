"""Impianto di scarico: ingombri di catalogo, masse, accoppiamenti, passaggi liberi, nessun contatto col motore che dondola e con l'assale su e giu'."""
import numpy as np
import pytest
import scarico as X
from cambio import solido
from misure import GAME, scheda, solidi
from motore import urti
from scarico import DONDOLIO, IDS, MOTI, MOTORE, Q, S, SEDI, dondola, montati, pezzi

TUBO, SIL = "tubo_scarico_centrale", "silenziatore_post"


def sposta(m, *v):
    return m.translate(list(v))


def tocca(a, b, *v):
    return (sposta(a, *v) ^ b).volume()


def ingombro(id_, asse=2):
    b = np.array([m.bounds for m in pezzi(id_).values()])
    return b[:, 1, asse].max() - b[:, 0, asse].min()


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def motore():
    from motore import montati as motore_montato
    return {k: m.translate(list(MOTORE)) for k, m in motore_montato(0.0).items()}


@pytest.fixture(scope="module")
def auto(motore):
    import cambio as C
    from freni import freno_a_mano
    from test_cambio import tutto_attorno
    cambio = {"cambio " + k: m.translate(list(MOTORE)) for k, m in C.montati(C.Stato()).items()}
    return tutto_attorno() | motore | cambio | {"mano " + k: solido(m) for k, m in freno_a_mano().items()}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == 1, (v, n)


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "scarico"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_ingombri_di_catalogo():
    assert ingombro(TUBO) == pytest.approx(Q[TUBO]["lunghezza"], abs=1.5)
    assert ingombro(SIL) == pytest.approx(Q[SIL]["lunghezza"], abs=1.5)
    e = pezzi("gommino_scarico")["gomma"].extents
    assert np.allclose(e, [Q["gommino_scarico"][k] for k in ("altezza", "spessore", "larghezza")], atol=0.05)


def test_diametri():
    """Misurati sulla mesh, tagliando i tubi di traverso."""
    def raggi(m, z):
        p = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).vertices[:, :2]
        d = np.linalg.norm(p - (p.min(0) + p.max(0)) / 2, axis=1)
        return d.min(), d.max()
    tubo, sil = pezzi(TUBO)["tubo"], pezzi(SIL)["guscio"]
    q = Q[TUBO]
    assert raggi(tubo, 1000)[1] * 2 == pytest.approx(q["diametro_tubo"], abs=0.05)
    assert raggi(tubo, 1000)[0] * 2 == pytest.approx(q["diametro_tubo"] - 2 * q["spessore"], abs=0.25), "tubo a 32 facce"
    capo = raggi(tubo, MOTI["fine_tubo"] - 42)
    assert capo[1] * 2 == pytest.approx(q["diametro_capo"], abs=0.05)
    dentro = raggi(sil, MOTI["fine_tubo"] - 42)
    assert dentro[1] * 2 == pytest.approx(Q[SIL]["diametro_tubo"], abs=0.05)
    assert 0.02 < capo[0] - dentro[1] < 0.3, "il tubo del silenziatore entra nel capo, quasi senza gioco"


@pytest.mark.parametrize("id_,scarto", [(TUBO, 0.2), (SIL, 0.15)])
def test_massa(id_, scarto):
    """Lana di roccia: 100 kg/m3."""
    kg = sum(m.volume * (100 if n == "lana" else 7850) * 1e-9 for n, m in pezzi(id_).items())
    a, b = S[id_]["massa_catalogo_kg"]
    assert a * (1 - scarto) < kg < b * (1 + scarto), kg


def test_nessun_contatto(fermo, auto):
    assert urti(fermo) == {}
    assert urti(fermo, auto) == {}


def test_varianti_senza_contatti(motore):
    from cambio import solido as s
    m = montati(0, 1)
    assert urti(m) == {} and urti(m, motore) == {}
    traversa = {"traversa": s(solidi(scheda("traversa_ant"), "nuova")["vernice"])}
    assert urti(m, traversa) == {}


@pytest.mark.parametrize("gradi", (-DONDOLIO, DONDOLIO))
def test_motore_che_dondola(gradi, motore, auto):
    """Il tubo davanti segue il motore, quello dietro sta fermo, il flessibile resta in mezzo senza toccare."""
    m = montati(gradi)
    assert urti(m) == {}
    giro = dondola(gradi)[:3]
    fermi = {k: x for k, x in auto.items() if k not in motore and not k.startswith(("cambio", "semiasse"))}
    assert urti(m, {k: x.transform(giro) for k, x in motore.items() if k.startswith(("collettore_scarico", "coppa_olio", "blocco", "tappo_coppa", "alternatore", "sonda", "filtro"))} | fermi) == {}


@pytest.mark.parametrize("variante", (0, 1))
def test_accanto_al_raffreddamento(variante):
    """Radiatore, ventola e manicotti stanno davanti al catalizzatore: liberi anche col motore che dondola."""
    import raffreddamento as W
    vicini = W.montati(variante)
    for g in (0, DONDOLIO, -DONDOLIO):
        assert urti(montati(g, variante), vicini) == {}, g


def test_escursione_dell_assale(fermo):
    """Il tubo passa sopra la traversa dell'assale: da tutto giu' fino a piatto della molla contro il tampone (15 gradi)."""
    from freni import dietro
    for g in (0, 4, 8, 12, 15):
        assert urti(fermo, {k: solido(x) for k, x in dietro(g).items()}) == {}, g


def test_luce_da_terra():
    """Auto a terra: la ruota davanti rientra di 39 mm e la gomma sta a 272 mm dal centro."""
    basso = max(m.bounds[1][0] for m in pezzi(TUBO).values())
    assert 272 - 39 - basso > 110


def test_accoppiamenti(fermo, motore):
    """Spostando un poco un pezzo tocca quello che lo guida: quindi erano a contatto."""
    v = np.array(MOTI["verso_flangia"])
    cat = [m for k, m in motore.items() if k.startswith("collettore_scarico")][0]
    guarnizione, davanti = fermo["guarnizione_scarico guarnizione"], fermo[TUBO + " davanti"]
    assert tocca(guarnizione, cat, *(-0.15 * v)) > 50 and tocca(davanti, guarnizione, *(-0.15 * v)) > 50
    nastro = fermo["fascetta_catalizzatore sella"]
    assert tocca(nastro, cat, *(0.4 * v)) > 20 and tocca(nastro, davanti, *(-0.4 * v)) > 20, "la gola a V tiene tutti e due i labbri"
    for nome, id_ in (("catalizzatore", "fascetta_catalizzatore"), ("silenziatore", "fascetta_scarico")):
        dado, lungo = fermo[f"dado_scarico {nome} zinco"], np.array(SEDI[id_]["base"][0])
        assert tocca(dado, fermo[id_ + " sella"], *(-0.2 * lungo)) > 1, "dado contro l'orecchia"
        assert tocca(dado, fermo[id_ + " staffa"], *(0.4 * lungo)) > 1, "dado in presa sul bullone"
        assert tocca(fermo[id_ + " staffa"], fermo[id_ + " sella"], *(0.2 * lungo)) > 1, "testa contro l'altra orecchia"
    for k in range(2):
        assert tocca(fermo[f"vite_paracalore {k} zinco"], cat, 0, 0, -0.4) > 0.5, "vite in presa nella borchia"
    tubo, guscio = fermo[TUBO + " tubo"], fermo[SIL + " guscio"]
    sella = fermo["fascetta_scarico sella"]
    assert all(tocca(sella, tubo, *d) > 5 for d in ((0, 0.6, 0), (0, -0.6, 0), (0.6, 0, 0), (-0.6, 0, 0))), "il nastro abbraccia il capo"
    assert tocca(guscio, tubo, 0.4, 0, 0) > 20, "il silenziatore sta nel capo"
    z = tubo.bounding_box()[5] - guscio.bounding_box()[2]
    assert z == pytest.approx(Q[TUBO]["innesto"], abs=0.5)


@pytest.mark.parametrize("nome", list(MOTI["appesi"]))
def test_gommini(nome, fermo):
    """Il peso tira il gommino: il tubo appoggia nel foro basso, il gommino pende da quello alto. Gli spallamenti lo trattengono."""
    g, gancio = fermo[f"gommino_scarico {nome} gomma"], fermo[f"gancio_scarico {nome} scocca"]
    pezzo = fermo[TUBO + " tubo"] if nome.startswith("tubo") else fermo[SIL + " guscio"]
    assert tocca(pezzo, g, 0.3, 0, 0) > 5 and tocca(g, gancio, 0.3, 0, 0) > 5
    for y in (0.4, -0.4):
        assert tocca(g, pezzo, 0, y, 0) > 5 and tocca(g, gancio, 0, y, 0) > 5


def test_gas_senza_ostacoli(fermo):
    """Una pallina da 20 mm fa tutta la strada, dalla flangia all'uscita, senza incontrare lamiera."""
    import manifold3d
    p = np.array(MOTI["gas"])
    assert np.linalg.norm(np.diff(p, axis=0), axis=1).max() < 26
    palla = manifold3d.Manifold.sphere(10, 24)
    pieni = {k: m for k, m in fermo.items() if k.startswith((TUBO, SIL)) and "lana" not in k}
    # Nelle camere la pallina cambia tubo girando attorno alle estremita': li' conta solo la linea.
    strada = {str(i): palla.translate(list(q)) for i, q in enumerate(p) if not _in_camera(q)}
    assert len(strada) > 80 and urti(strada, pieni) == {}


def _in_camera(q):
    z = pezzi(SIL)["guscio"].bounds[0][2] + 457
    return z - 5 < q[2] < z + 85 or z + 230 < q[2] < z + 325


def test_silenziatore_bucato():
    nuovo, bucato = (solidi(S[SIL], v)["guscio"].volume for v in ("nuovo", "bucato"))
    assert 500 < nuovo - bucato < 4000
    assert X.pezzi(SIL)["interno"].volume > 5e4


def test_staffa_del_catalizzatore(fermo, motore):
    """Appoggia sul basamento e sul tubo; le tre viti sono in presa; non tocca il tubo d'uscita, che scotta."""
    staffa = fermo["staffa_catalizzatore acciaio"]
    blocco = motore["blocco_motore"]
    cat = [m for k, m in motore.items() if k.startswith("collettore_scarico")][0]
    assert tocca(staffa, blocco, 0, 0, 0.15) > 20 and tocca(staffa, cat, 0, -0.15, 0) > 10
    for k in range(2):
        vite = fermo[f"vite_staffa_scarico basamento {k} zinco"]
        assert tocca(vite, blocco, 0, 0, -0.4) > 1 and tocca(vite, staffa, 0, 0, 0.2) > 5
    vite = fermo["vite_staffa_scarico tubo zinco"]
    assert tocca(vite, cat, 0, 0.4, 0) > 1 and tocca(vite, staffa, 0, -0.2, 0) > 5


def test_paracalore_sotto_il_pavimento(fermo):
    """Avvitato ai quattro distanziali del pianale, sopra il tubo, con aria da tutte e due le parti."""
    import scocca as K
    scudo, piano = fermo["paracalore_pianale alluminio"], K.montati()["pianale"]
    tubo = fermo[TUBO + " tubo"]
    assert tocca(scudo, piano, 0, 0, 0) < 0.5 and tocca(scudo, piano, -0.15, 0, 0) > 20
    for k in range(4):
        vite = fermo[f"scudo vite {k} zinco"]
        assert tocca(vite, piano, 0.4, 0, 0) > 0.5 and tocca(vite, scudo, -0.2, 0, 0) > 2
    assert tocca(scudo, tubo, 25, 0, 0) == 0, "almeno 25 mm d'aria sul tubo"
    a, b = np.array(scudo.bounding_box()), np.array(tubo.bounding_box())
    assert a[1] < b[1] and a[4] > b[1] + 2 * 21, "copre tutto il tubo"
