"""Carrozzeria anteriore: solidi chiusi, pesi di catalogo, viti in presa, nessun contatto con tutta l'auto, serratura che tiene, cofano che si apre, smontaggio nell'ordine del manuale."""
import numpy as np
import pytest
import elettrico as E
import scocca as K
from cambio import solido
from carrozzeria import IDS, MOTI, Q, S, SEDI, col_cofano, corpi, giro_scrocco, mesh, montati, moto
from misure import GAME, scheda
from motore import urti
from sterzo import specchia


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def auto():
    return {k: m for k, m in E.vicini().items() if not k.startswith("carrozzeria ")}


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


def massa(id_, variante=0):
    return sum(m.volume for m in mesh(id_, variante).values()) * 1e-9 * S[id_]["materiale"]["densita_kg_m3"]


def via(m, *nomi):
    return {k: x for k, x in m.items() if not k.startswith(nomi)}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for k in range(len(S[id_]["varianti"])):
        for nome, m in mesh(id_, k).items():
            assert m.is_watertight and m.volume > 0, nome
            assert len([p for p in m.split(only_watertight=False) if p.volume > 0]) == 1, nome
            assert solido(m).volume() == pytest.approx(m.volume, rel=1e-3), nome


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "carrozzeria"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_pesi_di_catalogo():
    assert massa("cofano_ant") == pytest.approx(Q["cofano_ant"]["peso"], rel=0.05)
    assert massa("parafango_ant") == pytest.approx(Q["parafango_ant"]["peso"], rel=0.05)
    assert 3.0 <= massa("paraurti_ant") <= 4.2, "le schede dicono 3,14, 4,0 e 4,2"


def test_misure():
    p = mesh("parafango_ant")["carrozzeria"].bounds
    assert p[1][2] - p[0][2] == pytest.approx(Q["parafango_ant"]["lunghezza"], abs=1)
    assert 2 * (p[1][1] + 678.0) == pytest.approx(Q["parafango_ant"]["larghezza_auto"], abs=1), "larghezza dell'auto"
    c = mesh("cofano_ant")["carrozzeria"].bounds
    assert c[1][1] - c[0][1] == pytest.approx(Q["cofano_ant"]["larghezza"], abs=1)
    assert -mesh("paraurti_ant")["carrozzeria"].bounds[0][2] == pytest.approx(Q["paraurti_ant"]["sbalzo"], abs=2)


def test_lunghezza_del_cavo():
    q = Q["cavo_cofano"]
    r = q["diametro_guaina"] / 2
    # Volume / area della sezione: il tubo ha 16 lati.
    area = 8 * r * r * np.sin(np.pi / 8)
    assert mesh("cavo_cofano")["guaina"].volume / area == pytest.approx(q["lunghezza_guaina"], rel=0.01)


@pytest.mark.parametrize("variante", (0, 1))
def test_nessun_contatto(variante, auto):
    m = montati(variante)
    assert urti(m) == {} and urti(m, auto) == {} and urti(m, E.montati()) == {}


def test_in_moto(fermo):
    """Pedali, marce e freno a mano."""
    assert urti(E.in_moto(), fermo) == {}


@pytest.mark.parametrize("alza", (0, 39, 75))
@pytest.mark.parametrize("gradi", (-38, -20, 0, 20, 38))
def test_ruota_sterzata(fermo, gradi, alza):
    """La gomma girata non tocca, sollevata, a terra e su una buca."""
    r = K.ruota_sterzata(gradi)
    r.apply_translation([-alza, 0, 0])
    assert urti({"ruota": solido(r), "ruota sx": solido(specchia(r))}, fermo) == {}


PORTA = [("vite_carrozzeria_m6 parafango", "ossatura_parafango"), ("vite_cerniera_m8 scocca", "ossatura_parafango"), ("vite_cerniera_m8 cofano", "cofano_ant"), ("vite_carrozzeria_m6 unione", "paraurti_ant"),
         ("vite_carrozzeria_m6 serratura", "scocca traversa_superiore_ant"), ("vite_autofilettante griglia", "scocca traversa_superiore_ant"), ("vite_paraurti sopra", "scocca traversa_superiore_ant"), ("vite_paraurti sotto", "scocca traversa_rinforzo_ant")]


@pytest.mark.parametrize("vite,pezzo", PORTA)
def test_viti_in_presa(fermo, auto, vite, pezzo):
    tutti = fermo | auto
    viti = [k for k in fermo if k.startswith(vite)]
    assert viti
    for k in viti:
        asse = np.array(SEDI[k.rsplit(" ", 1)[0]]["base"][1])
        lato = " sinistro" if " sinistro" in k else " destro"
        chi = [m for n, m in tutti.items() if n.startswith(pezzo) and (pezzo != "ossatura_parafango" or lato in n)]
        assert sum(tocca(fermo[k], m, *(asse * 0.4)) for m in chi) > 1.0, k


@pytest.mark.parametrize("lato", ("destro", "sinistro"))
def test_viti_del_passaruota(fermo, lato):
    """Tre nel paraurti, due nel montante; tutte passano dal passaruota."""
    for k in range(5):
        n = f"vite_autofilettante passaruota {lato} {k}"
        asse = np.array(SEDI[n]["base"][1])
        chi = fermo["paraurti_ant carrozzeria"] if k < 3 else fermo[f"ossatura_parafango {lato} vernice_scocca"]
        assert tocca(fermo[n + " zinco"], chi, *(asse * 0.4)) > 1.0, n
        assert tocca(fermo[n + " zinco"], fermo[f"passaruota_ant {lato} plastica"], *(-asse * 0.6)) > 1.0, "la testa stringe la plastica"


def test_serratura_tiene(fermo):
    """Chiuso: il cofano non si alza. Tirato il cavo si alza fino alla sicura. Spostata la sicura si apre."""
    c = fermo["cofano_ant carrozzeria"]
    assert tocca(c, fermo["serratura_cofano forchetta"], -2, 0, 0) > 5
    for a in (0.002, 0.004, 0.006, 0.01, 0.015):
        assert urti(montati(alzato=a)) == {}, a
    assert giro_scrocco(0.0) == pytest.approx(0) and giro_scrocco(0.1) == MOTI["giro_scrocco"]
    preso = urti(montati(alzato=0.02))
    assert list(preso) == [("cofano_ant carrozzeria", "serratura_cofano sicura")]
    assert urti(montati(alzato=0.02, sicura=1)) == {}


@pytest.mark.parametrize("a", (0.03, 0.06, 0.1, 0.2, 0.4, 0.7, 1.0, 1.08))
def test_cofano_si_apre(auto, a):
    m = montati(alzato=a, sicura=1)
    assert urti(m) == {}
    assert urti({k: x for k, x in m.items() if col_cofano(k)}, auto) == {}


@pytest.mark.parametrize("a", (0.1, 0.3, 0.6, 0.9))
def test_asta_si_alza(auto, a):
    """Per infilarla il cofano va alzato un po' oltre, poi si lascia scendere."""
    m = montati(alzato=MOTI["oltre"], sicura=1, asta=a)
    assert urti(m) == {} and urti({"asta": m["asta_cofano acciaio"]}, auto) == {}


def test_asta_regge(fermo):
    """La punta passa nell'asola e il collare ferma il cofano se scende."""
    m = montati(alzato=1, asta=1)
    assert urti(m) == {}
    giu = montati(alzato=0.975, asta=1)
    assert tocca(giu["asta_cofano acciaio"], giu["cofano_ant carrozzeria"], 0, 0, 0) > 5
    p = np.linalg.inv(moto("cofano_ant", alzato=1)) @ moto("asta_cofano", asta=1) @ np.array([*(np.array(MOTI["perno_asta"]) + np.array([-0.21, 0, 1]) / np.hypot(1, 0.21) * MOTI["lunghezza_asta"]), 1])
    assert np.allclose(p[:3], MOTI["asola"], atol=0.05)


def test_tamponi(fermo):
    """Reggono il cofano sulla traversa; quello consumato no."""
    t = K.montati()["traversa_superiore_ant"]
    for l in ("destro", "sinistro"):
        n = f"tampone_cofano {l} gomma"
        assert tocca(fermo[n], t, 0.3, 0, 0) > 20
        assert tocca(montati(1)[n], t, 0.3, 0, 0) == 0


def test_luci_uguali(fermo):
    """Cofano centrato: stessa luce coi due parafanghi, tra 3 e 7 mm."""
    c = fermo["cofano_ant carrozzeria"].bounding_box()
    d, s = (fermo[f"parafango_ant {l} carrozzeria"] for l in ("destro", "sinistro"))
    for m, v in ((d, 1), (s, -1)):
        assert tocca(fermo["cofano_ant carrozzeria"], m, 0, 3 * v, 0) == pytest.approx(0, abs=0.5)
        assert tocca(fermo["cofano_ant carrozzeria"], m, 0, 7 * v, 0) > 50
    assert (c[1] + c[4]) / 2 == pytest.approx(-678, abs=0.1)


def test_faro_chiude_il_muso(fermo):
    """Il vetro sta a filo: pochi millimetri d'aria con cofano, parafango, paraurti e striscia, senza toccare; e non resta il vuoto di prima."""
    import elettrico as El
    faro = {k: m for k, m in El.montati().items() if k.startswith("faro_ant destro")}
    vetro = faro["faro_ant destro vetro"]
    assert urti(faro, fermo) == {}
    for nome, v in (("cofano_ant carrozzeria", (0, 0, 1)), ("parafango_ant destro carrozzeria", (0, 0.1, 1)), ("paraurti_ant carrozzeria", (1, 0, 0)), ("paraurti_ant carrozzeria", (0, -1, 0))):
        aria = next(d for d in np.arange(0.5, 20, 0.5) if tocca(vetro, fermo[nome], *(np.array(v) * d)) > 1)
        assert 0.5 <= aria <= 8, (nome, aria)
    # Tagliato a meta' altezza, dal centro dell'auto al fianco si incontra sempre qualcosa: griglia, striscia, vetro.
    import manifold3d
    for su in (400.0, 460.0, 520.0):
        for d in np.arange(442, 735, 6.0):
            raggio = manifold3d.Manifold.cube([1.5, 1.5, 260]).translate([-su, -678 + float(d), -760])
            assert (raggio ^ vetro).volume() + (raggio ^ fermo["paraurti_ant carrozzeria"]).volume() + (raggio ^ fermo["griglia_ant plastica"]).volume() > 0.5 or 474 < d < 482, (su, d)


def test_viti_del_faro(fermo, auto):
    """Tre per lato, dal disegno Fiat: due nelle linguette della traversa, una nella longherina. La testa stringe l'orecchia."""
    faro = {k: x for k, x in E.montati().items() if k.startswith("faro_ant")}
    for lato in ("destro", "sinistro"):
        for k in range(3):
            n = f"vite_carrozzeria_m6 faro {lato} {k}"
            v, asse = fermo[n + " zinco"], np.array(SEDI[n]["base"][1])
            chi = auto["scocca traversa_superiore_ant"] if k < 2 else fermo[f"ossatura_parafango {lato} vernice_scocca"]
            assert tocca(v, chi, *(asse * 0.4)) > 1, (n, "in presa")
            assert tocca(v, faro[f"faro_ant {lato} scatola"], *(-asse * 0.5)) > 1, (n, "stringe")


def test_fendinebbia_e_targa(fermo):
    """Cornice negli appoggi del paraurti, faretto nella cornice, targa nel portatarga; misure della targa dal Codice della strada."""
    p = fermo["paraurti_ant carrozzeria"]
    for l in ("destro", "sinistro"):
        c, f = fermo[f"cornice_fendinebbia {l} plastica"], fermo[f"fendinebbia {l} plastica"]
        for k in range(3):
            v = fermo[f"vite_autofilettante cornice {l} {k} zinco"]
            assert tocca(v, p, 0, 0, -0.5) > 1, "in presa nel paraurti"
            assert tocca(v, c, 0, 0, 0.3) > 1, "stringe la cornice"
        for k in range(2):
            v = fermo[f"vite_autofilettante faretto {l} {k} zinco"]
            assert tocca(v, c, 0, 0, 0.5) > 1 and tocca(v, f, 0, 0, -0.3) > 1
    t = fermo["targa_ant targa"].bounding_box()
    assert (t[4] - t[1], t[3] - t[0]) == (pytest.approx(360, abs=0.1), pytest.approx(110, abs=0.1))
    assert (t[1] + t[4]) / 2 == pytest.approx(-678, abs=0.1), "al centro"
    for k in range(2):
        v = fermo[f"vite_autofilettante targa {k} zinco"]
        assert tocca(v, p, 0, 0, -0.5) > 1 and tocca(v, fermo["targa_ant targa"], 0, 0, 0.3) > 1


def test_smontaggio(auto):
    """Ordine del manuale: ogni pezzo esce senza toccare cio' che resta."""
    m = montati(alzato=1, sicura=1, asta=1)
    resto = via(auto, "cerchio", "gomma", "scocca") | {k: x for k, x in auto.items() if k.startswith("scocca")}

    def esce(nomi, passi):
        nonlocal m
        fuori = {k: x for k, x in m.items() if k.startswith(nomi)}
        m = via(m, *nomi)
        assert fuori
        for p in passi:
            mossi = {k: x.translate([float(c) for c in p]) for k, x in fuori.items()}
            assert urti(mossi, m) == {}, (nomi, p)
            assert urti(mossi, resto) == {}, (nomi, p)

    m = via(m, "vite_autofilettante griglia")
    esce(("griglia_ant",), [(0, 0, -z) for z in (5, 20, 60, 200)])
    m = via(m, "vite_autofilettante passaruota")
    for l, v in (("destro", 1), ("sinistro", -1)):
        esce((f"passaruota_ant {l}",), [(0, 0, 0)])       # di plastica: si flette e viene fuori
    m = via(m, "vite_autofilettante targa")
    esce(("targa_ant",), [(0, 0, -z) for z in (1, 10, 100)])
    esce(("portatarga_ant",), [(0, 0, -z) for z in (1, 10, 100)])
    m = via(m, "vite_autofilettante cornice")       # cornice e faretto escono insieme, da davanti: manuale Fiat 5540D10
    for l in ("destro", "sinistro"):
        esce((f"cornice_fendinebbia {l}", f"fendinebbia {l}", f"vite_autofilettante faretto {l}"), [(0, 0, -z) for z in (1, 10, 40, 80, 200)])
    m = via(m, "vite_paraurti", "vite_carrozzeria_m6 unione")
    esce(("paraurti_ant",), [(0, 0, -2), (0, 0, -20), (0, 0, -40), (25, 0, -40), (50, 0, -40), (50, 0, -100), (50, 0, -250), (50, 0, -450)])
    m = via(m, "vite_carrozzeria_m6 faro")           # via il paraurti, il faro esce in avanti
    for l in ("destro", "sinistro"):
        faro = {k: x for k, x in E.montati().items() if k.startswith(f"faro_ant {l}")}
        for d in (1, 5, 20, 60, 150, 320):
            mossi = {k: x.translate([0, 0, -float(d)]) for k, x in faro.items()}
            assert urti(mossi, m) == {} and urti(mossi, resto) == {}, (l, d)
    m = via(m, "vite_carrozzeria_m6 parafango")
    for l, v in (("destro", 1), ("sinistro", -1)):
        esce((f"parafango_ant {l}",), [(0, y * v, 0) for y in (0.5, 3, 10, 40, 150)])
