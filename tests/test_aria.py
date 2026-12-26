"""Filtro aria e riscaldamento: solidi chiusi, misure e peso di catalogo, viti in presa, nessun contatto con tutta l'auto, sportelli che chiudono, aria e acqua che passano, smontaggio nell'ordine del manuale."""
import numpy as np
import pytest
import trimesh
import elettrico as E
from aria import DATI, IDS, MOTI, Q, S, SEDI, corpi, mesh, montati
from cambio import solido
from misure import GAME, scheda
from motore import urti


@pytest.fixture(scope="module")
def fermo():
    return montati(ricircolo=1)          # tutti i pezzi come sono disegnati


@pytest.fixture(scope="module")
def auto():
    return {k: m for k, m in E.vicini().items() if not k.startswith("aria ")}


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


def via(m, *nomi):
    return {k: x for k, x in m.items() if not k.startswith(nomi)}


def scatola(su0, su1, y0, y1, z0, z1):
    import manifold3d
    return manifold3d.Manifold.cube([float(su1 - su0), float(y1 - y0), float(z1 - z0)]).translate([float(-su1), float(y0), float(z0)])


def fila(punti, r):
    """Palline lungo una strada: se nessuna tocca, l'aria passa."""
    p = [np.array(q, float) for q in punti]
    out = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(np.linalg.norm(b - a) / 8))
        out += [trimesh.creation.icosphere(1, r).apply_translation(a + (b - a) * k / n) for k in range(n)]
    return [solido(x) for x in out]


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for k in range(len(S[id_]["varianti"])):
        for nome, m in mesh(id_, k).items():
            assert m.is_watertight and m.volume > 0, nome
            assert len([p for p in m.split(only_watertight=False) if p.volume > 0]) == 1, nome
            assert solido(m).volume() == pytest.approx(m.volume, rel=1e-3), nome


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "aria"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_filtro_di_catalogo():
    q, m = Q["filtro_aria"], mesh("filtro_aria")
    b = np.array([x.bounds for x in m.values()])
    su, y, z = b[:, 1].max(0) - b[:, 0].min(0)
    assert (y, z, su) == pytest.approx((q["lunghezza"], q["larghezza"], q["altezza"]), abs=0.2)
    # Bordo di poliuretano 1150 kg/m3, carta 700.
    assert m["bordo"].volume * 1150e-9 + m["carta"].volume * 700e-9 == pytest.approx(q["peso"], rel=0.1)


def test_radiatore_e_ventola_di_catalogo():
    q = Q["radiatore_riscaldamento"]
    e = mesh("radiatore_riscaldamento")["alette"].extents
    assert (e[1], e[0], e[2]) == pytest.approx((q["lunghezza_massa"], q["larghezza_massa"], q["spessore_massa"]), abs=0.2)
    v = mesh("ventola_abitacolo")["girante"].extents
    assert v[0] == pytest.approx(Q["ventola_abitacolo"]["diametro"], abs=0.3) and v[2] == pytest.approx(v[0], abs=0.3)


@pytest.mark.parametrize("variante", (0, 1))
def test_nessun_contatto(variante, auto):
    m = montati(variante)
    if variante:                                    # la morchia riempie il tubo: sta dentro la gomma
        m = via(m, "tubo_vapori_olio morchia")
    assert urti(m) == {} and urti(m, auto) == {} and urti(m, E.montati()) == {}


@pytest.mark.parametrize("t", (0, 0.25, 0.5, 0.75, 1))
@pytest.mark.parametrize("d", (0, 0.5, 1, 1.5, 2))
def test_sportelli_liberi(t, d):
    """In ogni posizione delle manopole gli sportelli non grattano."""
    assert urti(montati(temperatura=t, direzione=d, ricircolo=d / 2)) == {}


@pytest.mark.parametrize("giro", (0, 3, 6, 120))
def test_ventola_libera(giro):
    m = montati(giro=giro)
    g = {"girante": m.pop("ventola_abitacolo girante")}
    assert urti(g, m) == {}


def test_in_moto(fermo):
    """Pedali, marce (in terza il pomello arriva fin contro la scatola) e freno a mano."""
    assert urti(E.in_moto(), fermo) == {}


PORTA = [("vite_filtro_aria scatola", "motore collettore_aspirazione"), ("vite_filtro_aria presa", "scocca traversa_superiore_ant"), ("vite_riscaldatore tubi", "radiatore_riscaldamento vaschetta"),
         ("vite_riscaldatore scatola", "mezza_scatola_dx"), ("vite_riscaldatore riparo", "mezza_scatola_sx"), ("vite_riscaldatore resistenza", "mezza_scatola_dx"), ("vite_riscaldatore ventola", "mezza_scatola_dx"), ("vite_spurgo_riscaldamento", "tubi_riscaldamento")]


@pytest.mark.parametrize("vite,pezzo", PORTA)
def test_viti_in_presa(fermo, auto, vite, pezzo):
    tutti = fermo | auto
    viti = [k for k in fermo if k.startswith(vite)]
    assert viti
    for k in viti:
        asse = np.array(SEDI[k.rsplit(" ", 1)[0]]["base"][1])
        assert sum(tocca(fermo[k], m, *(asse * 0.4)) for n, m in tutti.items() if n.startswith(pezzo)) > 1.0, k


def test_filtro_stretto(fermo):
    """Il bordo appoggia sulla sede e il coperchio lo preme tutto attorno; i ganci tengono giu' il coperchio."""
    b = fermo["filtro_aria bordo"]
    assert tocca(b, fermo["scatola_filtro plastica"], 0.3, 0, 0) > 300 and tocca(b, fermo["coperchio_filtro plastica"], -0.3, 0, 0) > 300
    for k in (0, 1):
        g = fermo[f"gancio_filtro {k} acciaio"]
        assert tocca(g, fermo["coperchio_filtro plastica"], 0.4, 0, 0) > 1 and tocca(g, fermo["scatola_filtro plastica"], -0.4, 0, 0) > 1
    c = fermo["coperchio_filtro plastica"]
    assert tocca(c, fermo["scatola_filtro plastica"], -3, 0, 0) > 20, "tirato dritto in su, le linguette tengono"
    assert tocca(via(montati(1), "x")["coperchio_filtro plastica"], fermo["scatola_filtro plastica"], -3, 0, 0) < tocca(c, fermo["scatola_filtro plastica"], -3, 0, 0), "con una linguetta rotta tiene meno"


def test_aria_solo_dal_filtro(fermo):
    """Camera sporca e camera pulita sono separate: tra le due c'e' solo la carta."""
    s = fermo["scatola_filtro plastica"]
    muro = scatola(540, 570, -690, -425, -66, -64)
    assert (muro ^ s).volume() == pytest.approx(muro.volume(), rel=0.01), "parete intera"
    c = np.array(DATI["linee"]["aria motore"])
    # Dalla farfalla in su e' libero; dalla presa alla scatola pure.
    tutti = {k: x for k, x in (fermo | E.vicini()).items() if k.startswith(("scatola_filtro", "guarnizione_farfalla", "coperchio_filtro", "manicotto_aria", "presa_aria"))}
    for strada, r in ((c[1:-8], 14.0), (c[-4:-1], 12.0)):
        for p in fila(strada, r):
            assert all((p ^ x).volume() < 0.5 for x in tutti.values()), p.bounding_box()


def test_bocca_sulla_farfalla(fermo, auto):
    """L'anello di gomma appoggia sul corpo farfallato e la bocca della scatola ci entra."""
    g = fermo["guarnizione_farfalla gomma"]
    assert tocca(g, auto["motore corpo_farfallato"], 0.3, 0, 0) > 100
    assert tocca(fermo["scatola_filtro plastica"], g, 0.3, 0, 0) > 50


FESSURE = {"freddo": (scatola(572, 628, -725, -552, 449.4, 450.4)), "radiatore": (scatola(394, 536, -722, -565, 442, 443))}


def test_miscela(fermo):
    """Sul freddo l'ala bassa copre il radiatore; sul caldo quella alta copre il passaggio freddo."""
    def coperta(nome, t):
        m = montati(temperatura=t)["sportello_miscela plastica"]
        su0, su1, z0, z1 = {"radiatore": (394, 536, 440, 452), "freddo": (572, 628, 443, 455)}[nome]
        n = m ^ scatola(su0, su1, -722, -565, z0, z1)
        return n.volume() / ((su1 - su0) * 157 * Q["sportello_miscela"]["spessore"])
    assert coperta("radiatore", 0) > 0.95 and coperta("freddo", 0) < 0.35
    assert coperta("radiatore", 1) < 0.35 and coperta("freddo", 1) > 0.95


def test_direzione(fermo):
    """Una finestra aperta alla volta, tranne i piedi che lasciano aperte le bocchette."""
    alta, centro, piedi = scatola(683, 687, -704, -576, 508, 548), scatola(639, 678, -711, -564, 549, 553), scatola(389, 440, -704, -576, 552.5, 557)
    def copre(nome, zona, area, d):  # noqa: E306
        return (montati(direzione=d)["sportelli_aria " + nome] ^ zona).volume() / (area * Q["sportelli_aria"]["spessore"])
    assert copre("alto", alta, 128 * 40, 0) > 0.95 and copre("alto", centro, 147 * 39, 0) == 0
    assert copre("alto", centro, 147 * 39, 2) > 0.85 and copre("alto", alta, 128 * 40, 2) < 0.1
    assert copre("piedi", piedi, 128 * 51, 0) > 0.95 and copre("piedi", piedi, 128 * 51, 1) < 0.3


def test_ricircolo():
    fuori, dentro = scatola(601, 675, -532, -494, 334, 338), scatola(675, 680, -532, -494, 343, 417)
    a, c = (montati(ricircolo=r)["sportelli_aria ricircolo"] for r in (0, 1))
    pieno = 74 * 38 * Q["sportelli_aria"]["spessore"]
    assert (c ^ fuori).volume() > 0.95 * pieno and (c ^ dentro).volume() < 0.05 * pieno
    assert (a ^ dentro).volume() > 0.95 * pieno and (a ^ fuori).volume() < 0.05 * pieno


def test_radiatore_nelle_guide(fermo):
    """Sta tra le guide con meno di 3 mm: l'aria non lo scavalca."""
    r = fermo["radiatore_riscaldamento alette"]
    lati = [fermo["mezza_scatola_dx plastica"], fermo["mezza_scatola_sx plastica"]]
    for v in ((3, 0, 0), (-3, 0, 0)):
        assert sum(tocca(r, x, *v) for x in lati) > 500


def test_acqua_passa(fermo, auto):
    """Dal termostato al radiatore e ritorno: i bocchettoni entrano nei manicotti e i tubi sono aperti."""
    t = fermo["tubi_riscaldamento plastica"]
    for n, altro in (("manicotto_riscaldamento", "motore termostato"), ("manicotto_ritorno", "acqua tubo_acqua ferro")):
        m = fermo[n + " gomma"]
        chi = [x for k, x in auto.items() if k.startswith(altro)] + [t]
        for x in chi:
            b, c = np.array(m.bounding_box()), np.array(x.bounding_box())
            assert (np.minimum(b[3:], c[3:]) - np.maximum(b[:3], c[:3]) > 8).all(), "calzato"
    l = DATI["linee"]["acqua"]
    solidi_ = [t, *[fermo[f"manicotto_{n} gomma"] for n in ("riscaldamento", "ritorno")], *[x for k, x in auto.items() if k.startswith(("motore termostato", "acqua tubo_acqua ferro"))]]
    n = next(i for i, p in enumerate(l) if p[2] >= 445) - 1
    for p in fila(l[:n], 4.0):
        assert all((p ^ x).volume() < 0.5 for x in solidi_)
    for p in fila(l[n + 6:], 4.0):
        assert all((p ^ x).volume() < 0.5 for x in solidi_)


def test_spurgo_in_alto():
    """La vite di spurgo sta piu' in alto dei tubi del riscaldamento a cui e' attaccata, e si raggiunge dal vano motore."""
    p = SEDI["vite_spurgo_riscaldamento"]["p"]
    assert -p[0] > -min(q[0] for q in mesh("tubi_riscaldamento")["plastica"].vertices) - 1 and p[2] < 310


def test_ritorno_corto(fermo):
    """Dietro lo scarico passa il ferro: la gomma sta tutta dal lato del cambio e dietro la campana, meno di 750 mm."""
    m = fermo["manicotto_ritorno gomma"]
    s, d = Q["manicotto_ritorno"]["spessore"], Q["tubi_riscaldamento"]["diametro"]
    assert 700 < m.volume() / (np.pi * s * (d + 0.2 + s)) < 750
    assert m.bounding_box()[4] < -540 - 140


def test_ritorno_lontano_dallo_scarico(fermo, auto):
    """Almeno 20 mm tra la gomma e il collettore di scarico."""
    c = [x for k, x in auto.items() if k.startswith("motore collettore_scarico")]
    assert all(fermo["manicotto_ritorno gomma"].min_gap(x, 60.0) > 20 for x in c)


def test_sotto_il_cofano(fermo, auto):
    """Tra il coperchio del filtro e il cofano restano almeno 15 mm: il motore si muove."""
    assert fermo["coperchio_filtro plastica"].min_gap(auto["carrozzeria cofano_ant carrozzeria"], 80.0) > 15


def test_smontaggio(auto):
    """Ordine del manuale: ogni pezzo esce senza toccare cio' che resta. Cofano aperto, plancia e volante gia' tolti."""
    m = montati(ricircolo=1)
    resto = {k: x for k, x in (auto | E.montati(senza=E.CABLAGGI)).items() if not k.startswith(("plancia ", "interruttore_alzacristallo", "pulsantiera", "carrozzeria cofano", "carrozzeria tampone", "quadro", "devioguida", "autoradio", "motorino_terg", "volante"))}

    def esce(nomi, passi, contro=None):
        nonlocal m
        fuori = {k: x for k, x in m.items() if k.startswith(nomi)}
        m = via(m, *nomi)
        assert fuori
        for p in passi:
            mossi = {k: x.translate([float(c) for c in p]) for k, x in fuori.items()}
            assert urti(mossi, m) == {}, (nomi, p)
            assert urti(mossi, resto if contro is None else contro) == {}, (nomi, p)

    su = lambda *q: [(-x, 0, 0) for x in q]  # noqa: E731
    m = via(m, "gancio_filtro")
    esce(("coperchio_filtro",), [(0, 0, 3), (0, 0, 8), *[(-x, 0, 8) for x in (3, 10, 25, 80)]])
    esce(("filtro_aria",), su(2, 15, 40, 100))
    m = via(m, "tubo_vapori_olio", "manicotto_aria")                    # gomma: si piega e si sfila
    m = via(m, "vite_filtro_aria scatola")
    esce(("scatola_filtro",), su(1, 5, 15, 40, 120))
    esce(("guarnizione_farfalla",), su(1, 10, 60))
    m = via(m, "fascetta", "manicotto_r")
    esce(("comandi_riscaldatore", "cavi_riscaldatore"), [(0, 0, 0)], {})
    # Tutto il blocco: prima indietro finche' i tubi escono dalla paratia, poi su e via.
    blocco = ("mezza_scatola", "radiatore_riscaldamento", "tubi_riscaldamento", "riparo_tubi", "guarnizione_paratia", "sportello_miscela", "sportelli_aria", "ventola_abitacolo", "resistenza_ventola", "vite_riscaldatore", "vite_spurgo_riscaldamento")
    insieme = {k: x for k, x in m.items() if k.startswith(blocco)}
    senza_leva = {k: x for k, x in resto.items() if "leva_cambio" not in k}
    for p in [(0, 0, 5), (0, 0, 40), (0, 0, 90), (-60, 0, 90), (-160, 0, 90), (-160, 0, 420)]:
        assert urti({k: x.translate([float(c) for c in p]) for k, x in insieme.items()}, senza_leva) == {}, p
    # Al banco.
    m = via(insieme, "vite_riscaldatore ventola")
    esce(("ventola_abitacolo",), [(0, y, 0) for y in (2, 15, 45, 120)], {})
    m = via(m, "vite_riscaldatore resistenza")
    esce(("resistenza_ventola",), [(0, y, 0) for y in (2, 15, 60)], {})
    m = via(m, "guarnizione_paratia")                                   # spugna: si allarga e passa sopra i bocchettoni
    m = via(m, "vite_riscaldatore riparo")
    esce(("riparo_tubi",), [(0, -y, 0) for y in (2, 15, 60)], {})
    esce(("radiatore_riscaldamento", "tubi_riscaldamento", "vite_riscaldatore tubi", "vite_spurgo_riscaldamento"), [(0, -y, 0) for y in (2, 30, 100, 200)], {})
    m = via(m, "vite_riscaldatore scatola", "sportell")                 # le levette fuori dalla scatola si sfilano prima (qui sono un pezzo solo con gli sportelli)
    esce(("mezza_scatola_sx",), [(0, -y, 0) for y in (1, 10, 80, 200)], {})
