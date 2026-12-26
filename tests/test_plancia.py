"""Plancia: solidi chiusi, viti in presa, nessun contatto con tutta l'auto ferma e in moto, aria che arriva a ogni bocchetta, smontaggio nell'ordine del manuale."""
import numpy as np
import pytest
import trimesh
import elettrico as E
from cambio import solido
from misure import GAME, scheda
from motore import urti
from sterzo import PIANTONE
from plancia import DATI, IDS, Q, S, SEDI, mesh, montati

CONDOTTI = ("condotto_", "bocchetta_plancia", "rivestimento_plancia", "cornice", "traversa_plancia", "vano_plancia", "aria mezza_scatola", "aria cavi", "comandi leva_cambio")


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.fixture(scope="module")
def auto():
    return {k: m for k, m in E.vicini().items() if not k.startswith("plancia ")}


def tocca(a, b, v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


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
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "plancia"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_quote():
    t = mesh("traversa_plancia")["vernice"]
    assert mesh("rivestimento_plancia")["plastica"].extents[1] == pytest.approx(Q["rivestimento_plancia"]["larghezza"], abs=0.2)
    assert mesh("bocchetta_plancia")["ghiera"].extents[0] == pytest.approx(Q["bocchetta_plancia"]["diametro"], abs=0.2)
    v = mesh("cassetto_plancia")["vano"].extents
    assert (v[1], v[2]) == pytest.approx((Q["cassetto_plancia"]["larghezza"], Q["cassetto_plancia"]["profondita"]), abs=0.2)
    assert mesh("condotto_laterale")["plastica"].bounds[0][1] < -500
    # Una traversa di tubo da 44 per 2: qualche chilo, si toglie in uno.
    assert 3.5 < t.volume * 7850e-9 < 6.0


@pytest.mark.parametrize("variante", (0, 1))
def test_nessun_contatto(variante, auto):
    m = montati(variante)
    assert urti(m) == {} and urti(m, auto) == {} and urti(m, E.montati()) == {}


def test_in_moto(fermo):
    """Pedali, tutte le marce e freno a mano: il condotto dei piedi passa dietro il pomello."""
    assert urti(E.in_moto(), fermo) == {}


@pytest.mark.parametrize("t,d", ((0, 0), (0.5, 1), (1, 2)))
def test_sportelli_del_riscaldatore(t, d, fermo):
    from aria import montati as aria
    assert urti(aria(temperatura=t, direzione=d, ricircolo=d / 2), fermo) == {}


@pytest.mark.parametrize("corsa", (-60.0, 0.0, 60.0))
def test_volante(corsa, fermo):
    from sterzo import centrali
    m = {k: E.manifold(x) for k, x in centrali(corsa).items()}
    assert urti({k: x for k, x in m.items() if x.status().name == "NoError"}, fermo) == {}


@pytest.mark.parametrize("k", (0.1, 0.3, 0.6, 1.0))
def test_cassetto_e_bocchette_si_muovono(k):
    assert urti(montati(cassetto=k, bocchette=k)) == {}


def test_cassetto_si_apre():
    a, c = (montati(cassetto=k)["cassetto_plancia sportello"].bounding_box() for k in (0, 1))
    assert c[5] > a[5] + 70 and -c[0] < -a[0] - 60, "lo sportello scende verso chi siede"


PORTA = [("vite_traversa_plancia destra", "montante_plancia destro"), ("vite_traversa_plancia sinistra", "montante_plancia sinistro"), ("vite_traversa_plancia piantone", "traversa_plancia"), ("dado_piantone", "traversa_plancia"),
         ("vite_plancia cielo", "traversa_plancia"), ("vite_plancia fianco", "traversa_plancia"), ("vite_plancia riscaldatore", "aria mezza_scatola_sx"), ("vite_plancia body", "traversa_plancia")]


@pytest.mark.parametrize("vite,pezzo", PORTA)
def test_viti_in_presa(fermo, auto, vite, pezzo):
    """Tirate di 0,4 mm senza girare, si agganciano al filetto."""
    tutti = fermo | auto
    viti = [k for k in fermo if k.startswith(vite)]
    assert len(viti) == 2
    for k in viti:
        asse = np.array(SEDI[k.rsplit(" ", 1)[0]]["base"][1])
        assert sum(tocca(fermo[k], m, asse * 0.4) for n, m in tutti.items() if n.startswith(pezzo)) > 0.8, k


STRETTI = [("vite_traversa_plancia destra", "traversa_plancia"), ("vite_traversa_plancia sinistra", "traversa_plancia"), ("vite_traversa_plancia piantone", "piantone staffa"), ("dado_piantone", "piantone staffa"),
           ("vite_plancia cielo", "rivestimento_plancia"), ("vite_plancia fianco", "rivestimento_plancia"), ("vite_plancia riscaldatore", "traversa_plancia"), ("vite_plancia body", "body_computer")]


@pytest.mark.parametrize("vite,pezzo", STRETTI)
def test_viti_stringono(fermo, auto, vite, pezzo):
    """Spinta di 0,3 mm, la testa preme sul pezzo che deve tenere."""
    tutti = fermo | auto | E.montati(senza=E.CABLAGGI)
    for k in (k for k in fermo if k.startswith(vite)):
        asse = np.array(SEDI[k.rsplit(" ", 1)[0]]["base"][1])
        assert sum(tocca(fermo[k], m, asse * (0.3 if vite.startswith("dado") else -0.3)) for n, m in tutti.items() if n.startswith(pezzo)) > 5.0, k


def test_piantone_appeso(fermo, auto):
    """La staffa del piantone appoggia sui due piedi della traversa."""
    n = np.array(SEDI["dado_piantone 0"]["base"][1])
    assert tocca(auto["piantone staffa"], fermo["traversa_plancia vernice"], n * 0.3) > 150


def test_viti_nascoste(fermo):
    """Tolto il vano con la radio le due viti in alto si raggiungono; prima no."""
    for k in (0, 1):
        v = fermo[f"vite_plancia cielo {k} zinco"]
        su = [v.translate([0, 0, float(d)]) for d in range(8, 90, 8)]
        assert sum((x ^ fermo["vano_plancia plastica"]).volume() for x in su) > 5
        assert all((x ^ m).volume() < 0.5 for x in su for n, m in via(fermo, "vano_plancia", "vite_plancia", "traversa").items())


def fila(punti, r):
    p = [np.array(q, float) for q in punti]
    out = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(np.linalg.norm(b - a) / 8))
        out += [trimesh.creation.icosphere(1, r).apply_translation(a + (b - a) * k / n) for k in range(n)]
    return [solido(x) for x in out]


@pytest.mark.parametrize("dove", ("parabrezza", "bocchette", "piedi"))
def test_aria_passa(fermo, auto, dove):
    """Dalla scatola a ogni uscita una pallina passa senza toccare le pareti. Le alette delle bocchette non contano: l'aria le aggira."""
    pareti = {k: x for k, x in (fermo | auto).items() if k.startswith(CONDOTTI) and "alette" not in k}
    for i, l in enumerate(DATI["linee"][dove]):
        for p in fila(l, 3.5):
            urtati = [k for k, x in pareti.items() if (p ^ x).volume() > 0.5]
            assert urtati == [], (i, p.bounding_box())


@pytest.mark.parametrize("a,b", (("condotto_centrale plastica", "condotto_laterale destro plastica"), ("condotto_centrale plastica", "condotto_laterale sinistro plastica"),
                                 ("condotto_centrale plastica", "bocchetta_plancia centro destra ghiera"), ("condotto_laterale destro plastica", "bocchetta_plancia destra ghiera")))
def test_innesti(fermo, a, b):
    """I condotti si infilano: nel punto d'innesto gli ingombri si sovrappongono di almeno 4 mm in ogni direzione e il gioco e' sotto il millimetro e mezzo."""
    p, q = np.array(fermo[a].bounding_box()), np.array(fermo[b].bounding_box())
    assert (np.minimum(p[3:], q[3:]) - np.maximum(p[:3], q[:3]) > 4).all()
    assert fermo[a].min_gap(fermo[b], 10.0) < 1.5


def test_condotti_sulla_scatola(fermo, auto):
    """Parabrezza, bocchette e piedi partono a contatto della scatola, senza fessure oltre i 2 mm."""
    s = [x for k, x in auto.items() if k.startswith("aria mezza_scatola")]
    for c in ("condotto_parabrezza", "condotto_centrale", "condotto_piedi"):
        assert min(fermo[c + " plastica"].min_gap(x, 20.0) for x in s) < 2.0, c


def test_quadro_leggibile(fermo):
    """Niente tra il quadro strumenti e chi guida, tranne volante e leve."""
    q = E.montati()["quadro_strumenti segni"]
    avanti = [q.translate([0, 0, float(d)]) for d in (15, 40, 60, 75)]
    assert all((x ^ m).volume() < 0.5 for x in avanti for m in fermo.values())


def test_smontaggio(auto):
    """Ordine del manuale 7040A10 e 7040A98: ogni pezzo esce senza toccare cio' che resta. Volante, leve, quadro e pulsanti sono gia' tolti."""
    m = montati()
    resto = {k: x for k, x in (auto | E.montati(senza=E.CABLAGGI)).items() if not k.startswith(("volante", "vite volante", "devioguida", "quadro", "interruttore_alzacristallo", "pulsantiera", "aria comandi", "aria cavi", "blocchetto", "interruttore_airbag", "autoradio"))}

    def esce(nomi, passi):
        nonlocal m
        fuori = {k: x for k, x in m.items() if k.startswith(nomi)}
        m = via(m, *nomi)
        assert fuori
        for p in passi:
            mossi = {k: x.translate([float(c) for c in p]) for k, x in fuori.items()}
            assert urti(mossi, m) == {}, (nomi, p)
            assert urti(mossi, resto) == {}, (nomi, p)

    indietro = [(0, 0, d) for d in (3, 20, 60, 150, 300)]
    m = via(m, "airbag_guida")
    esce(("cornice_quadro",), indietro)
    esce(("cassetto_plancia",), indietro)
    m = via(m, "vite_airbag")
    esce(("airbag_passeggero",), [(0, 0, d) for d in (1, 5, 15, 30, 60, 150, 300)])      # passa dalla finestra del suo sportello
    esce(("bocchetta_plancia",), indietro)
    esce(("vano_plancia",), indietro)
    m = via(m, "vite_plancia cielo", "vite_plancia fianco")
    esce(("rivestimento_plancia",), [(-3, 0, 0), (-3, 0, 20), (-20, 0, 32), (-55, 0, 45), (-60, 0, 80), (-60, 0, 150), (-60, 0, 400)])
    esce(("condotto_laterale destro",), [(0, 6, 0), (0, 14, 0), (0, 14, 60), (0, 14, 200)])
    esce(("condotto_laterale sinistro",), [(0, -6, 0), (0, -14, 0), (-45, -14, 0), (-45, -14, 60), (-45, -14, 200)])      # scavalca la staffa del piantone
    esce(("condotto_centrale",), indietro)
    esce(("condotto_piedi",), [(0, 0, 3), (0, 0, 10)])           # poi si gira attorno alla leva
    esce(("condotto_parabrezza",), [(-d, 0, 0) for d in (3, 15, 60, 200)])
    m = via(m, "vite", "dado")
    resto = {k: x for k, x in resto.items() if not k.startswith(("piantone", "albero", "crociera", "body_computer", "fusibile", "carrozzeria cavo_cofano"))}     # il cavo del cofano e' una guaina: si scosta
    esce(("traversa_plancia", "staffa_airbag"), [(-4, 0, 0), (-30, 0, 0), (-90, 0, 0), (-90, 0, 60), (-90, 0, 300)])


def test_airbag_si_toglie(fermo, auto):
    """Coperchio e modulo di guida escono insieme lungo il piantone; l'interruttore entra nel cassetto; la centralina si alza dai prigionieri ed esce verso il passeggero."""
    tutti = fermo | auto | E.montati(senza=E.CABLAGGI)

    def esce(nomi, via_, passi):
        fuori = {k: x for k, x in tutti.items() if k.startswith(nomi)}
        resto = {k: x for k, x in tutti.items() if not k.startswith(nomi + via_)}
        assert fuori
        for p in passi:
            assert urti({k: x.translate([float(c) for c in p]) for k, x in fuori.items()}, resto) == {}, (nomi, p)

    esce(("volante coperchio", "airbag_guida"), (), [PIANTONE * d for d in (1, 5, 10, 20, 40, 120)])
    esce(("interruttore_airbag",), (), [(0, -d, 0) for d in (8, 30, 60)])      # i denti si schiacciano nei primi millimetri
    esce(("centralina_airbag",), ("dado_airbag", "condotto_piedi"), [(-d, 0, 0) for d in (1, 6, 14)] + [(-14, d, 0) for d in (20, 80, 200, 330)])


def test_airbag_avvitati(fermo):
    """Tre viti in presa nei dadi della staffa e la flangia premuta; tre dadi sui prigionieri del tunnel."""
    from abitacolo import montati as abitacolo
    viti = [k for k in fermo if k.startswith("vite_airbag")]
    assert len(viti) == 3
    for k in viti:
        asse = np.array(SEDI[k.rsplit(" ", 1)[0]]["base"][1])
        assert tocca(fermo[k], fermo["staffa_airbag vernice"], asse * 0.4) > 0.8 and tocca(fermo[k], fermo["airbag_passeggero scatola"], asse * -0.3) > 5.0, k
    m, tunnel = E.montati(senza=E.CABLAGGI), abitacolo(("cellula",))["tunnel_pianale vernice_scocca"]
    dadi = [k for k in m if k.startswith("dado_airbag")]
    assert len(dadi) == 3
    for k in dadi:
        assert tocca(m[k], tunnel, (-0.4, 0, 0)) > 0.8 and tocca(m[k], m["centralina_airbag cassa"], (0.3, 0, 0)) > 5.0, k


def test_radio_nella_sede(fermo, auto):
    """La radio esce diritta verso chi guida; sulla faccia restano liberi i fori delle chiavi e il vano la tiene su quattro lati."""
    m = E.montati(senza=E.CABLAGGI)
    radio = {k: x for k, x in m.items() if k.startswith("autoradio")}
    resto = fermo | auto | {k: x for k, x in m.items() if k not in radio}
    for d in (0, 1, 20, 90, 200):
        assert urti({k: x.translate([0, 0, float(d)]) for k, x in radio.items()}, resto) == {}, d
    vano = fermo["vano_plancia plastica"]
    for v in ((0, 3, 0), (0, -3, 0), (3, 0, 0), (-3, 0, 0)):
        assert tocca(radio["autoradio cassa"], vano, v) > 5, v
    c = np.array(radio["autoradio cassa"].bounding_box())
    assert (c[4] - c[1], c[3] - c[0]) == pytest.approx((182.0, 53.0), abs=0.1), "norma ISO 7736"


def test_posto_per_la_radio(fermo, auto):
    """Una radio DIN da 182 x 53 x 160, piu' 30 mm di spine, entra nel suo vano fino in fondo senza toccare niente."""
    from abitacolo import montati as abitacolo
    q, r = Q["vano_plancia"], Q["rivestimento_plancia"]
    f = float(np.array(fermo["vano_plancia plastica"].bounding_box())[5]) - 4.0
    corpo = trimesh.creation.box((53.0, q["apertura_radio"], 160.0))
    spine = trimesh.creation.box((26.0, 120.0, 30.0))      # in alto: sotto passa l'aria per il parabrezza
    tutti = fermo | {k: m for k, m in auto.items()} | E.montati(senza=(*E.CABLAGGI, "autoradio")) | abitacolo(("cellula",))
    for d in (0, 40, 120, 200):
        for m, su, z in ((corpo, 735.0, f - 80.0), (spine, 744.0, f - 175.0)):
            x = solido(m.copy().apply_translation([-su, -678.0, z + d]))
            assert {k: v for k, y in tutti.items() if (v := (x ^ y).volume()) > 0.5} == {}, d
    # Profondita' misurata in foto, dalla fessura del parabrezza alla faccia della radio.
    riv = mesh("rivestimento_plancia")["plastica"]
    assert riv.bounds[1][2] - Q["rivestimento_plancia"]["sporgenza_consolle"] == pytest.approx(705.0, abs=5.0)
    fessura = trimesh.intersections.mesh_plane(riv, [1, 0, 0], [-874.5, 0, 0])
    z = fessura[np.abs(fessura[:, 0, 1] + 678.0) < 330][:, :, 2]
    assert f - np.median(z[z < 460]) == pytest.approx(r["profondita_radio"], abs=40.0)
