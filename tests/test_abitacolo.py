"""Cellula, porte e interni: solidi chiusi, ingombri del libretto, viti in presa, nessun contatto con tutta l'auto ferma e in moto, porte, vetri, portellone e sedili che si muovono, smontaggio nell'ordine del gioco."""
import numpy as np
import pytest
import abitacolo as B
import elettrico as E
from cambio import solido
from carrozzeria import montati as carrozzeria
from misure import GAME, scheda, solidi
from motore import urti


@pytest.fixture(scope="module")
def fermo():
    return B.montati()


@pytest.fixture(scope="module")
def auto():
    return E.vicini() | E.montati()


def tocca(a, b, *v):
    return (a.translate([float(c) for c in v]) ^ b).volume()


def libero(auto, via=(), **stato):
    """Contatti tra loro e di cio' che si muove con tutta l'auto."""
    m = {k: x for k, x in B.montati(**stato).items() if not k.startswith(tuple(via) or "#")}
    mossi = {k: x for k, x in m.items() if not np.allclose(B.moto(k, **stato), np.eye(4))}
    assert mossi
    return urti(m) | urti(mossi, auto)


@pytest.mark.parametrize("id_", B.TUTTI)
def test_solidi_chiusi(id_):
    for k, v in enumerate(B.S[id_]["varianti"].values()):
        for sinistra in ((False, True) if "modello_sx" in v else (False,)):
            for nome, m in B.mesh(id_, k, sinistra).items():
                assert m.is_watertight and m.volume > 0, nome
                assert len([p for p in m.split(only_watertight=False) if p.volume > 0]) == 1, nome
                assert solido(m).volume() == pytest.approx(m.volume, rel=1e-3), nome


@pytest.mark.parametrize("gruppo", B.GRUPPI)
def test_quantita(gruppo):
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == gruppo}
    assert tutte == {i for i in B.IDS[gruppo] if B.S[i]["gruppo"] == gruppo}
    for i in tutte:             # le lampade stanno in piu' gruppi
        assert sum(v["id"] == i for g in B.GRUPPI for v in B.SEDI[g].values()) == B.S[i]["quantita_per_auto"], i


def test_pesi_plausibili():
    """Nessun catalogo da' i pesi: qui si controlla solo che le lamiere siano vuote dentro."""
    peso = lambda i: sum(m.volume for m in B.mesh(i).values()) * 1e-9 * B.S[i]["materiale"]["densita_kg_m3"]  # noqa: E731
    for i, a, c in (("tetto", 8, 18), ("porta_ant", 7, 14), ("porta_post", 6, 12), ("portellone", 5, 11), ("fiancata", 12, 24), ("parabrezza", 9, 15), ("paraurti_post", 2.4, 4.5)):
        assert a < peso(i) < c, (i, peso(i))


def test_ingombri_del_libretto(fermo):
    """Larghezza 1578, altezza 1540 (terra a -236: gomma da 275 e scocca abbassata di 39), lunghezza 3538 con 713 mm di sbalzo davanti."""
    s = [np.array(m.bounding_box()) for k, m in fermo.items() if k.startswith(("fiancata", "tetto", "porta_", "paraurti", "portellone"))]
    a, c = np.min([b[:3] for b in s], 0), np.max([b[3:] for b in s], 0)
    assert 1570 < c[1] - a[1] <= 1578 and (c[1] + a[1]) / 2 == pytest.approx(-678, abs=0.1)
    assert -a[0] + 236 == pytest.approx(B.Q["tetto"]["altezza_auto"], abs=2)
    assert c[2] + 713 == pytest.approx(B.Q["paraurti_post"]["lunghezza_auto"], abs=2)


@pytest.mark.parametrize("variante", (0, 1))
def test_nessun_contatto(variante, auto):
    m = B.montati(variante=variante)
    assert urti(m) == {} and urti(m, auto) == {}


def test_pedali_e_leve(fermo):
    assert urti(E.in_moto(), fermo) == {}


@pytest.mark.parametrize("a", (0.1, 0.4, 0.7, 1.0, 1.12))
def test_il_cofano_si_apre(fermo, a):
    """Col parabrezza e i montanti al loro posto."""
    assert urti({k: x for k, x in carrozzeria(alzato=a, sicura=1).items() if k.startswith("cofano")}, fermo) == {}


@pytest.mark.parametrize("alza", (0, 39, 60))
def test_ruote_dietro(fermo, alza):
    """Sollevata, a terra e su una buca. Il cerchio e la gomma stanno come in game/script/gruppo_auto.gd."""
    for m in solidi(scheda("pneumatico_ant"), "nuovo").values():
        g = m.convex_hull
        g.apply_translation([-10.7 - alza, 42.5, 2299])
        assert urti({"gomma": solido(g)}, fermo) == {}


@pytest.mark.parametrize("a", (0.002, 0.004, 0.006, 0.008, 0.01, 0.012, 0.014, 0.016, 0.02, 0.03, 0.06, 0.1, 0.2, 0.4, 0.7, 1.0))
def test_porte(auto, a):
    assert libero(auto, porte=a) == {}


@pytest.mark.parametrize("a", (0.002, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.1, 0.3, 0.6, 1.0))
def test_portellone(auto, a):
    assert libero(auto, portellone=a) == {}


@pytest.mark.parametrize("a", (0.05, 0.3, 0.6, 1.0))
def test_vetri(auto, a):
    assert libero(auto, vetri=a) == {}
    assert libero(auto, vetri=a, porte=1.0) == {}


def test_vetri_nelle_guide():
    """Alzato il vetro sta nella fessura del telaio; abbassato lascia libera quasi tutta la finestra."""
    su, giu = B.montati(("porte",)), B.montati(("porte",), vetri=1.0)
    for p in ("ant", "post"):
        for l in ("destra", "sinistra"):
            v, t = f"vetro_porta_{p} {l} vetro", su[f"porta_{p} {l} carrozzeria"]
            assert tocca(su[v], t, 0, 2.5, 0) > 20 and tocca(su[v], t, 0, -2.5, 0) > 20, (p, l)
            assert -giu[v].bounding_box()[0] < -su[v].bounding_box()[0] - 290


@pytest.mark.parametrize("a", (-1.0, -0.5, 0.5, 1.0))
def test_sedili(auto, a):
    assert libero(auto, sedili=a) == {}


@pytest.mark.parametrize("a", (0.1, 0.4, 0.7, 1.0))
def test_schienale(auto, a):
    assert libero(auto, ("sedile_post", "poggiatesta dietro", "fibbia_post", "vite_cintura_post fibbia"), ribaltato=a, sedili=-1.0) == {}
    assert libero(auto, ("sedile_ant", "guida", "poggiatesta", "sedile_post", "vite_sedile d", "mobiletto", "fibbia_post", "vite_cintura_post fibbia"), ribaltato=a) == {}, "coi sedili gia' tolti, come nel gioco"


# Vite, dove si avvita, che cosa stringe.
VITI = [("vite_cerniera_porta scocca ant", "carrozzeria ossatura_parafango", "cerniera_porta ant"), ("vite_cerniera_porta scocca post", "fiancata", "cerniera_porta post"),
        ("vite_cerniera_porta porta ant", "porta_ant", "cerniera_porta ant"), ("vite_cerniera_porta porta post", "porta_post", "cerniera_porta post"),
        ("vite_serratura_portellone", "portellone carrozzeria", "serratura_portellone scatola"), ("vite_tergilunotto", "portellone carrozzeria", "motorino_tergilunotto cassa"),
        ("vite_maniglia_portellone", "maniglia_portellone carrozzeria", "portellone carrozzeria"), ("vite_terzo_stop", "portellone carrozzeria", "terzo_stop scatola"), ("vite_pannello_portellone", "portellone carrozzeria", "pannello_portellone"),
        ("vite_cerniera_portellone", "tetto", "cerniera_portellone"), ("dado_portellone", "portellone carrozzeria", "cerniera_portellone"), ("vite_scontrino_portellone", "pannello_coda", "scontrino_portellone"),
        ("perno_molla_gas portellone", "portellone carrozzeria", "portellone carrozzeria"), ("perno_molla_gas scocca", "fiancata", "fiancata"),
        ("vite_scontrino ant", "fiancata", "scontrino_porta ant"), ("vite_scontrino post", "fiancata", "scontrino_porta post"),
        ("vite_scontrino tirante ant", "carrozzeria ossatura_parafango", "tirante_porta ant"), ("vite_scontrino tirante post", "fiancata", "tirante_porta post"), ("vite_portellone tirante ant", "tirante_porta ant", "porta_ant"), ("vite_portellone tirante post", "tirante_porta post", "porta_post"),
        ("vite_serratura_porta ant", "serratura_porta ant", "porta_ant"), ("vite_serratura_porta post", "serratura_porta post", "porta_post"),
        ("vite_paraurti_post sopra", "pannello_coda", "paraurti_post"), ("vite_paraurti_post sotto", "pannello_coda", "paraurti_post"), ("vite_paraurti_post lato", "paraurti_post", "pannello_coda"),
        ("vite_sedile davanti", "scocca pianale", "guida_sedile"), ("vite_sedile dietro", "scocca pianale", "guida_sedile"), ("vite_sedile cintura destro", "fiancata", "cintura_ant"), ("vite_sedile cintura sinistro", "fiancata", "cintura_ant"), ("vite_cintura destro", "fiancata", "cintura_ant"), ("vite_cintura sinistro", "fiancata", "cintura_ant"),
        ("vite_cintura_post arrotolatore", "fiancata", "cintura_post"), ("vite_cintura_post fibbia", "scocca pianale", "fibbia_post"), ("vite_sedile cintura_post", "fiancata", "cintura_post"), ("vite_rivestimento maniglia", "fiancata", "maniglia_tetto"),
        ("vite_rivestimento aletta", "tetto", "aletta_parasole"), ("vite_rivestimento pannello", "fiancata", "pannello_laterale_post"), ("vite_rivestimento montante", "fiancata", "rivestimento_montante_inf"), ("vite_rivestimento soglia", "sottoporta", "soglia"), ("vite_rivestimento raccordo", "sottoporta", "raccordo_soglia")]


@pytest.mark.parametrize("vite,femmina,stretto", VITI)
def test_viti(fermo, auto, vite, femmina, stretto):
    tutti = fermo | auto
    viti = [k for k in fermo if k.startswith(vite)]
    assert viti
    for k in viti:
        n = k.rsplit(" ", 1)[0]
        v = next(s[n] for s in B.SEDI.values() if n in s)
        asse = np.array(v["base"][1]) * (-1 if n.startswith("dado") else 1)      # un dado si stringe verso +Y
        assert sum(tocca(fermo[k], m, *(asse * 0.4)) for q, m in tutti.items() if q.startswith(femmina)) > 1.0, k
        assert sum(tocca(fermo[k], m, *(-asse * 0.5)) for q, m in tutti.items() if q.startswith(stretto)) > 1.0, k


def lati():
    return [(p, l) for p in ("ant", "post") for l in ("destra", "sinistra")]


def test_la_serratura_tiene(fermo):
    """Porta chiusa: tirandola in fuori la forchetta trattiene la barra. Girata, la lascia andare (vedi test_porte)."""
    for p, l in lati():
        s = 1 if l == "destra" else -1
        f, b = fermo[f"serratura_porta {p} {l} forchetta"], fermo[f"scontrino_porta {p} {l} acciaio"]
        assert tocca(f, b, 0, 3 * s, 0) > 5 and tocca(f, b, 0, -3 * s, 0) > 5, (p, l)
    assert B.giro_forchetta("ant", 0) == 0 and B.giro_forchetta("ant", 0.1) == B.giro_forchetta("post", 0.1) == B.MP["giro_forchetta"]


def test_comandi_della_serratura(fermo):
    """L'asta arriva sotto il dente della maniglia esterna, il cavo dietro quella interna, la spina e' nella serratura."""
    for p, l in lati():
        asta = fermo[f"serratura_porta {p} {l} asta"]
        assert asta.min_gap(fermo[f"maniglia_porta {p} {l} plastica"], 5) < 0.6
        assert fermo[f"serratura_porta {p} {l} cavo"].min_gap(fermo[f"maniglia_interna {p} {l} vaschetta"], 5) < 1.0
        assert asta.min_gap(fermo[f"vetro_porta_{p} {l} vetro"], 50) > 4, "il vetro scende tra asta e cavo"
        assert tocca(fermo[f"cablaggio_porta_{p} {l} spina_serratura"], fermo[f"serratura_porta {p} {l} scatola"], 0, 0, 3) > 50


def test_maniglia_dietro_sulla_porta(fermo):
    """La maniglia sta tutta sulla sua porta, anche dietro: davanti e di fianco non sporge sulla fiancata."""
    for p, l in lati():
        m, q = fermo[f"maniglia_porta {p} {l} plastica"].bounding_box(), fermo[f"porta_{p} {l} carrozzeria"].bounding_box()
        assert q[2] < m[2] and m[5] < q[5], (p, l)


@pytest.mark.parametrize("vetri", (0.0, 0.5, 1.0))
def test_il_corsoio_regge_il_vetro(vetri):
    """Corsoio sotto il bordo del vetro e dentro la guida, a ogni altezza."""
    m = B.montati(("porte",), vetri=vetri)
    for p, l in lati():
        c, v, g = (m[k] for k in (f"alzacristallo_{p} {l} corsoio", f"vetro_porta_{p} {l} vetro", f"alzacristallo_{p} {l} guida"))
        assert tocca(v, c, 1.0, 0, 0) > 20, "il vetro si appoggia"
        assert tocca(v, c, 0, 0.5, 0) > 20 and tocca(v, c, 0, -0.5, 0) > 20, "e' stretto tra due labbri"
        assert tocca(c, g, 0, 0, 3) > 5 and tocca(c, g, 0, 0, -8) > 5, "la guida lo tiene di lato"


def test_dadi_degli_alzacristalli(fermo):
    """Quattro per porta: in presa sul prigioniero e contro la lamiera."""
    for p, l in lati():
        s = 1 if l == "destra" else -1
        for k in range(4):
            d = fermo[f"dado_alzacristallo {p} {l} {k} zinco"]
            chi = fermo[f"alzacristallo_{p} {l} " + ("guida" if k < 2 else "riduttore" if p == "ant" else "tamburo")]
            assert tocca(d, chi, 0, -0.4 * s, 0) > 1, (p, l, k, "filetto")
            assert tocca(d, fermo[f"porta_{p} {l} carrozzeria"], 0, 0.5 * s, 0) > 1, (p, l, k, "lamiera")


def test_manovella(fermo):
    """Il perno esce dal pannello ed entra nel mozzo; per tutta la corsa del vetro la manovella non tocca il bracciolo."""
    for l in ("destra", "sinistra"):
        assert tocca(fermo[f"manovella_vetro {l} plastica"], fermo[f"alzacristallo_post {l} perno"], 0, 1.0 if l == "destra" else -1.0, 0) > 5
    for v in np.arange(0, 0.26, 0.02):
        assert {k: x for k, x in urti(B.montati(("porte", "interni"), vetri=float(v))).items() if "manovella" in " ".join(k)} == {}


def test_soffietto():
    """Il passaggio dei fili sta vicino alla cerniera: aprendo la porta si allunga di pochi centimetri."""
    for p, (a, b) in B.MP["passacavo"].items():
        q = (B.moto(f"porta_{p} destra", porte=1.0) @ [*b, 1])[:3]
        assert np.linalg.norm(np.array(a) - b) < 25 and np.linalg.norm(np.array(a) - q) < 60, p


def test_smontaggio_dentro_le_porte():
    """Tolti pannelli e vetri, alzacristallo e serratura si staccano dalla lamiera verso l'interno della porta."""
    m = B.montati(("porte",))
    for p, l in lati():
        s = 1 if l == "destra" else -1
        resta = {k: x for k, x in m.items() if f"{p} {l}" in k and k.startswith((f"porta_{p}", "scontrino", "maniglia_porta"))}
        fuori = {k: x.translate([0, 6.5 * s, 0]) for k, x in m.items() if k.startswith(f"alzacristallo_{p} {l}")}
        assert fuori and urti(fuori, resta) == {}, "i prigionieri escono dai fori"


def test_poggiatesta(fermo):
    """Le aste arrivano alla cima dello schienale."""
    for dove, chi in (("davanti", "sedile_ant {}"), ("dietro", "schienale_post")):
        for l in ("destro", "sinistro"):
            assert fermo[f"poggiatesta {dove} {l} aste"].min_gap(fermo[chi.format(l) + " tessuto"], 30.0) < 12


def test_pompa_raggiungibile(auto):
    """Tolta la seduta, sopra la ghiera della pompa non c'e' altro."""
    m = B.montati(("cellula", "interni"))
    g = auto["benzina ghiera_pompa plastica"]
    for d in (20, 100, 250):
        assert urti({"ghiera": g.translate([-d, 0, 0])}, {k: x for k, x in m.items() if not k.startswith("sedile_post")}) == {}
    assert tocca(g, m["sedile_post tessuto"], -150, 0, 0) > 100


def test_smontaggio():
    """Come nel gioco: ogni pezzo esce senza toccare cio' che resta. Porte aperte."""
    m = B.montati(porte=1.0, portellone=1.0)

    def esce(nomi, passi, via=()):
        nonlocal m
        fuori = {k: x for k, x in m.items() if k.startswith(tuple(nomi))}
        m = {k: x for k, x in m.items() if k not in fuori and not k.startswith(tuple(via) or "#")}
        assert fuori
        for p in passi:
            assert urti({k: x.translate([float(c) for c in p]) for k, x in fuori.items()}, m) == {}, (nomi, p)

    esce(["mensola"], [(0, 0, d) for d in (5, 60, 420)])
    esce(["plafoniera_ant", "lampada_c5w plafoniera"], [(d, 0, 0) for d in (2, 20, 190)])
    esce(["plafoniera_bagagliaio", "lampada_w5w bagagliaio"], [(0, d, 0) for d in (2, 20, 190)])
    esce(["specchietto_int attacco", "specchietto_int corpo", "specchietto_int specchio"], [(-6, 0, 8), (-24, 0, 33), (-10, 0, 70)])       # in su lungo il vetro, poi indietro
    esce(["vite_rivestimento aletta"], [(d, 0, 0) for d in (27, 60)])
    esce(["aletta_parasole"], [(d, 0, 0) for d in (2, 20, 160)])
    m = {k: x for k, x in m.items() if not k.startswith("vite_rivestimento")}
    for n, s in (("ant destra", -1), ("post destra", -1), ("post sinistra", 1)):
        esce([f"maniglia_tetto {n}"], [(0, s * d, 0) for d in (2, 20, 120)])
    for l, s in (("destro", -1), ("sinistro", 1)):
        esce([f"rivestimento_montante_ant {l}"], [(0, s * d, d * 90 / 240) for d in (2, 20, 120)])
    esce(["cielo"], [(3, 0, 0), (40, 0, 0), (40, 0, 60), (70, 0, 300), (110, 0, 700)])
    m = {k: x for k, x in m.items() if not k.startswith(("tetto", "vite_sedile davanti", "vite_sedile dietro"))}     # il sedile sull'auto esce dalla porta: nel gioco il tetto non c'e'
    for l, s in (("destro", -1), ("sinistro", 1)):
        esce([f"sedile_ant {l}", f"guida_sedile {l}", f"poggiatesta davanti {l}"], [(-d, s * d / 40, 0) for d in (3, 40, 200, 620)])
    esce(["poggiatesta dietro"], [(-d, 0, 0) for d in (3, 40, 320)])
    esce(["sedile_post"], [(-3, 0, 0), (-30, 0, -30), (-120, 0, -120), (-420, 0, -200)])
    m = {k: x for k, x in m.items() if not k.startswith(("vite_cintura_post", "vite_sedile cintura_post"))}
    esce(["fibbia_post"], [(-d, 0, 0) for d in (2, 20, 360)])
    esce(["tappeto_bagagliaio"], [(-d, 0, 0) for d in (2, 20, 60)])
    esce(["fermo_ruota_scorta"], [(-d, 0, 0) for d in (130, 190)])
    esce(["cric"], [(-d, 0, 0) for d in (2, 20, 300)])
    esce(["contenitore_attrezzi"], [(-d, 0, 0) for d in (2, 20, 300)])
    esce(["ruota_scorta"], [(-d, 0, 0) for d in (2, 20, 260)])
    esce(["accendisigari", "presa_accendisigari", "mostrina_tunnel"], [(-d, 0, 0) for d in (2, 20, 480)])
    esce(["mobiletto"], [(-d, 0, 0) for d in (3, 40, 320)])
    m = {k: x for k, x in m.items() if not k.startswith(("vite_cintura", "vite_sedile cintura", "vite_paraurti", "vite_cerniera_porta porta"))}
    m = {k: x for k, x in m.items() if not (k.startswith("cintura") and k.endswith("nastro")) and not k.startswith("schienale_post")}      # il nastro e' morbido: si scosta con la mano
    for l, s in (("destro", -1), ("sinistro", 1)):
        esce([f"raccordo_soglia {l}"], [(-8, 0, 0), (-18, 0, 0), (-18, s * 20, 0), (-18, s * 200, 0)])       # prima su: il piede sta sotto il bordo del tappeto
        esce([f"soglia {l}"], [(-d, 0, 0) for d in (2, 20, 200)])
        for i in ("rivestimento_montante_inf", "pannello_laterale_post", "rivestimento_quarto", "rivestimento_bagagliaio", "cintura_post", "rivestimento_montante_sup"):
            esce([f"{i} {l}"], [(0, s * d, 0) for d in (2, 20, 200)])
    esce(["cintura_ant destro"], [(-d / 8, -d, 0) for d in (2, 20, 200)])
    esce(["cintura_ant sinistro"], [(-d / 8, d, 0) for d in (2, 20, 200)])
    esce(["tappeto"], [(-d, 0, 0) for d in (2, 20, 460)])
    esce(["paraurti_post"], [(0, 0, d) for d in (2, 20, 100, 400)])
    esce(["griglia_parabrezza"], [(-d, 0, -d / 4) for d in (1, 10, 100)])
    for l, s in (("destra", 1), ("sinistra", -1)):
        esce([f"specchio_est {l}"], [(0, s * d, 0) for d in (1, 30, 200)])
    m = {k: x for k, x in m.items() if not k.startswith(("vite_scontrino tirante", "vite_portellone tirante", "tirante_porta", "porta_", "pannello_porta", "vetro_porta"))}
    for l, s in (("destra", 1), ("sinistra", -1)):
        for p in ("ant", "post"):
            esce([f"guarnizione_porta_{p} {l}"], [(0, s * d, 0) for d in (1, 10, 30, 320)], ("cerniera_porta", "vite_cerniera", "cablaggio_porta", "serratura_porta", "vite_serratura", "maniglia_", "alzacristallo", "dado_alzac", "cilindretto", "manovella", "scontrino", "vite_scontrino"))


def test_guarnizioni_delle_porte(fermo):
    """A porta chiusa la gomma sta tra porta e scocca quasi per tutto il giro. Tagliata ne manca un pezzo."""
    for p, l in lati():
        s, lato = (1, "destro") if l == "destra" else (-1, "sinistro")
        g = fermo[f"guarnizione_porta_{p} {l} gomma"]
        assert tocca(g, fermo[f"porta_{p} {l} carrozzeria"], 0, 1.0 * s, 0) > 8000 and tocca(g, fermo[f"fiancata {lato} carrozzeria"], 0, -2.0 * s, 0) > 8000, (p, l)
    for p in ("ant", "post"):
        n, t = (B.mesh(f"guarnizione_porta_{p}", k)["gomma"] for k in (0, 1))
        assert t.volume < n.volume - 300


@pytest.mark.parametrize("a", (0.0, 0.25, 0.5, 0.75, 1.0))
def test_tirante_della_porta(a):
    """A ogni apertura il braccio passa nella bocca della scatolina; il fermo ci arriva contro solo a porta tutta aperta."""
    m = B.montati(("porte",), porte=a)
    for p, l in lati():
        b, g = m[f"tirante_porta {p} {l} braccio"], m[f"tirante_porta {p} {l} guida"]
        assert (g.hull() ^ b).volume() > 60 and (g ^ b).volume() < 1e-3, (p, l)
        spinto = b.translate([float(c) for c in (B.moto(f"tirante_porta {p} {l} braccio", porte=a)[:3, 2] * -2.5)])
        assert ((spinto ^ g).volume() > 5) == (a == 1.0), (p, l, "fermo")


def test_cilindretto(fermo):
    """Sta accanto alla maniglia, attraversa la lamiera e la sua asta arriva sopra la serratura."""
    for l in ("destra", "sinistra"):
        s = 1 if l == "destra" else -1
        c = {k: fermo[f"cilindretto_porta {l} {k}"] for k in ("testa", "corpo", "molletta", "asta")}
        assert c["asta"].min_gap(fermo[f"serratura_porta ant {l} scatola"], 5) < 0.6 and c["asta"].min_gap(c["corpo"], 5) < 0.6
        assert tocca(c["corpo"], c["molletta"], 0, 2.5 * s, 0) > 5, "la molletta lo tiene"
        assert tocca(c["testa"], fermo[f"porta_ant {l} carrozzeria"], 0, -0.6 * s, 0) > 5
        assert c["testa"].min_gap(fermo[f"maniglia_porta ant {l} plastica"], 20) < 8


def test_ruotino_di_scorta(fermo):
    """Misure del libretto (135/80 R13), appoggiato sul pianale, bloccato dal perno avvitato; contenitore nel cerchio, coperchio sopra."""
    q = B.Q["ruota_scorta"]
    assert q["diametro_esterno"] == pytest.approx(13 * 25.4 + 2 * 0.8 * 135, abs=0.1) and q["larghezza_canale"] == pytest.approx(4.5 * 25.4)
    b = np.array(B.mesh("ruota_scorta")["gomma"].bounds)
    assert b[1][1] - b[0][1] == pytest.approx(q["diametro_esterno"], abs=0.5) and b[1][0] - b[0][0] == pytest.approx(q["larghezza"], abs=0.5)
    gomma, cerchio, perno = fermo["ruota_scorta gomma"], fermo["ruota_scorta cerchio"], fermo["fermo_ruota_scorta perno"]
    sotto = [fermo["pannello_coda vernice_scocca"], next(m for k, m in E.vicini().items() if k.startswith("scocca pianale"))]
    assert max(tocca(gomma, s, 5.0, 0, 0) for s in sotto) > 50, "posa sul pianale"
    assert tocca(perno, sotto[1], -0.5, 0, 0) > 3, "perno in presa nel dado"
    assert tocca(fermo["fermo_ruota_scorta pomello"], fermo["contenitore_attrezzi polistirolo"], 0.4, 0, 0) > 20 and tocca(fermo["contenitore_attrezzi polistirolo"], cerchio, 1.0, 0, 0) > 20
    assert tocca(fermo["cric vernice"], fermo["contenitore_attrezzi polistirolo"], 3.0, 0, 0) > 100, "il cric sta nella sua impronta"
    assert fermo["tappeto_bagagliaio feltro"].min_gap(gomma, 5) < 1.0


def test_peso_del_cric():
    assert sum(m.volume for m in B.mesh("cric").values()) * 1e-9 * B.S["cric"]["materiale"]["densita_kg_m3"] == pytest.approx(B.Q["cric"]["peso"], rel=0.08)


# --- Portellone -------------------------------------------------------------------------------------------------------
def test_la_serratura_del_portellone_tiene(fermo):
    """Chiuso, tirandolo in fuori la forchetta trattiene la barra; aperto di poco si e' girata e la lascia (vedi test_portellone)."""
    f, b = fermo["serratura_portellone forchetta"], fermo["scontrino_portellone acciaio"]
    assert tocca(f, b, 0, 0, 3) > 5 and tocca(f, b, 0, 0, -3) > 5
    assert B.giro_forchetta_portellone(0) == 0 and B.giro_forchetta_portellone(0.1) == B.MP["forchetta_portellone"]["giro"]


def test_spine_del_portellone(fermo):
    for spina, chi in (("spina_serratura", "serratura_portellone scatola"), ("spina_contatti", "serratura_portellone scatola"), ("spina_tergilunotto", "motorino_tergilunotto cassa"), ("spina_targa_sx", "luce_targa sinistra corpo"),
                        ("spina_targa_dx", "luce_targa destra corpo"), ("spina_maniglia", "maniglia_portellone interruttore"), ("spina_stop", "terzo_stop scatola")):
        assert max(tocca(fermo[f"cablaggio_portellone {spina}"], fermo[chi], *v) for v in ((0, 0, 3), (3, 0, 0), (-3, 0, 0))) > 20, spina
        assert fermo["cablaggio_portellone fili"].min_gap(fermo[f"cablaggio_portellone {spina}"], 5) < 1.0, spina


def test_molle_a_gas():
    """Aperto, le molle sono estese come dice il catalogo; chiuso, non sono a fondo corsa. A ogni apertura restano agganciate alle sfere e lo stelo nel cilindro."""
    q = B.Q["molla_gas_portellone"]
    lunga = lambda a, s=False: np.linalg.norm(np.subtract(*B.capi_molla(a, s)))  # noqa: E731
    assert q["lunghezza"] - 2 < lunga(1.0) <= q["lunghezza"] and lunga(0.0) > q["lunghezza"] - q["corsa"]
    assert lunga(0.4) == pytest.approx(lunga(0.4, True))
    for a in (0.0, 0.25, 0.5, 0.75, 1.0):
        m = B.montati(("porte",), portellone=a)
        for l in ("destra", "sinistra"):
            c, s = (m[f"molla_gas_portellone {l} {k}"] for k in ("cilindro", "stelo"))
            assert c.min_gap(m[f"perno_molla_gas portellone {l} zinco"], 5) < 0.5 and s.min_gap(m[f"perno_molla_gas scocca {l} zinco"], 5) < 0.5, (a, l)
            assert (c.hull() ^ s).volume() > 400, (a, l, "lo stelo e' ancora dentro")


def test_spinta_delle_molle():
    """280 N per molla bastano a tenere su il portellone aperto: la coppia attorno alle cerniere supera quella del peso."""
    peso, braccio = 0.0, 0.0
    for k, m in B.montati(("porte",), portellone=1.0).items():
        if k.startswith(B.COL_PORTELLONE) and not k.endswith("innesto"):
            i = next(v["id"] for n, v in B.SEDI["porte"].items() if k.startswith(n + " "))
            kg = m.volume() * 1e-9 * (2500 if k == "lunotto vetro" else B.S[i]["materiale"]["densita_kg_m3"])
            b = m.bounding_box()
            peso += kg
            braccio += kg * ((b[2] + b[5]) / 2 - B.MP["perno_portellone"][2])
    p, s = B.capi_molla(1.0)
    v, r = (p - s) / np.linalg.norm(p - s), p - B.MP["perno_portellone"]
    coppia = 2 * B.Q["molla_gas_portellone"]["forza"] * abs(r[2] * v[0] - r[0] * v[2]) / 1000
    assert 8 < peso < 22 and coppia > 9.81 * braccio / 1000


@pytest.mark.parametrize("a", (0.0, 0.03, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0))
def test_tergilunotto(auto, a):
    """La gomma sfiora il vetro senza toccare niente, a ogni angolo; al massimo resta staccata di pochi millimetri, perche' qui e' rigida."""
    m = B.montati(("porte",), tergilunotto=a)
    nuovi = {k: x for k, x in m.items() if k.startswith("braccio_tergilunotto")}
    assert urti(m) == {} and urti(nuovi, auto) == {}
    assert m["braccio_tergilunotto gomma"].min_gap(m["lunotto vetro"], 10) < 0.8
    b = m["braccio_tergilunotto gomma"].bounding_box()
    f = m["lunotto vetro"].bounding_box()
    assert f[0] < b[0] and b[3] < f[3] and f[1] < b[1] and b[4] < f[4], "resta sul vetro"


def test_cerniere_del_portellone(fermo):
    """Il perno passa nell'occhio dell'ala mobile e i colli la tengono di lato: aprendo gira solo attorno a lui."""
    for l in ("destra", "sinistra"):
        f, m = (fermo[f"cerniera_portellone {l} {k}"] for k in ("fissa", "mobile"))
        assert tocca(m, f, 0.4, 0, 0) > 5 and tocca(m, f, 0, 0, 0.4) > 5 and tocca(m, f, 0, 1.5, 0) > 5 and tocca(m, f, 0, -1.5, 0) > 5
        assert tocca(m, fermo["portellone carrozzeria"], 0.5, 0, 0) > 5, "appoggia sul gradino"


def test_tamponi_del_portellone(fermo):
    """Avvitati nella coda; chiuso, il portellone ci si appoggia: qui la gomma e' rigida, quindi la sfiora."""
    for l in ("destra", "sinistra"):
        t = fermo[f"tampone_portellone {l} gomma"]
        assert tocca(t, fermo["pannello_coda vernice_scocca"], 0, 0, 0.5) > 5, "filetto"
        assert t.min_gap(fermo["portellone carrozzeria"], 5) < 1.0 and tocca(t, fermo["portellone carrozzeria"], 0, 0, 1.5) > 20
    assert B.mesh("tampone_portellone", 1)["gomma"].bounds[1][2] < B.mesh("tampone_portellone")["gomma"].bounds[1][2] - 3


def test_lavalunotto(fermo, auto):
    """Il tubo parte dalla pompa, arriva al soffietto, e dentro il portellone finisce infilato sull'ugello."""
    scocca, porta, ugello = fermo["tubo_lavalunotto scocca"], fermo["tubo_lavalunotto portellone"], fermo["ugello_lavalunotto plastica"]
    assert scocca.min_gap(next(m for k, m in auto.items() if k.startswith("pompa_lavavetri") and k.endswith("corpo")), 5) < 0.6
    assert porta.min_gap(ugello, 5) < 0.3 and tocca(ugello, porta, 0, 0.5, 0) > 1, "il tubo abbraccia l'attacco"
    a, b = B.MP["passatubo_portellone"]
    q = (B.giro_portellone(1.0) @ [*b, 1])[:3]
    assert np.linalg.norm(np.array(a) - b) < 45 and np.linalg.norm(np.array(a) - q) < 150, "come i fili, a sinistra"
    assert tocca(ugello, fermo["portellone carrozzeria"], 0, 0, 1.6) > 1, "le alette lo tengono"


def test_guarnizione_del_portellone(fermo):
    """Chiuso, il portellone la schiaccia quasi tutto intorno: qui e' rigida, quindi la sfiora."""
    g, p = fermo["guarnizione_portellone gomma"], fermo["portellone carrozzeria"]
    assert g.min_gap(p, 10) < 2.0
    a = tocca(g, p, 0, 0, 3)
    assert a > 1000, a
    s = B.mesh("guarnizione_portellone", 1)["gomma"]
    assert s.volume < B.mesh("guarnizione_portellone")["gomma"].volume - 500, "strappata: ne manca un pezzo"


def test_pannello_del_portellone(fermo):
    """Otto bottoni in presa nella lamiera; copre serratura e motorino; per toglierlo basta tirarlo verso l'abitacolo."""
    p, q = fermo["pannello_portellone plastica"], fermo["portellone carrozzeria"]
    for k in range(8):
        b = fermo[f"bottone_portellone {k} plastica"]
        assert tocca(b, q, 0, 0, -2.2) > 1 and tocca(b, p, 0, 0, 0.5) > 1, (k, "tirando, l'aletta si ferma dietro la lamiera")
    assert urti({"p": p.translate([0, 0, -3])}, {k: x for k, x in fermo.items() if k.startswith(("portellone", "serratura_portellone", "motorino_tergi", "cablaggio_portellone", "maniglia_portellone"))}) == {}


def test_luci_sul_portellone(fermo):
    """Le lampade stanno dentro la loro luce; la targa sta sotto le due luci e in mezzo a loro."""
    t = fermo["targa_post targa"].bounding_box()
    assert (t[1] + t[4]) / 2 == pytest.approx(-678, abs=0.1)
    for l in ("destra", "sinistra"):
        c, luce = fermo[f"lampada_c5w {l} vetro"].bounding_box(), fermo[f"luce_targa {l} lente"].bounding_box()
        assert (fermo[f"lampada_c5w {l} vetro"] ^ (fermo[f"luce_targa {l} corpo"] + fermo[f"luce_targa {l} lente"]).hull()).volume() > 0.9 * fermo[f"lampada_c5w {l} vetro"].volume()
        assert c[0] < t[0] and luce[0] < t[0] and t[1] < (c[1] + c[4]) / 2 < t[4]
    w = fermo["lampada_w5w vetro"]
    assert (w ^ (fermo["terzo_stop scatola"] + fermo["terzo_stop lente"]).hull()).volume() > 0.6 * w.volume()
    f, v = fermo["terzo_stop lente"].bounding_box(), fermo["lunotto vetro"].bounding_box()
    assert v[0] < f[0] and f[3] < v[3], "la luce esce dal vetro"


def test_smontaggio_del_portellone():
    """Aperto, tolti i dadi si sfila all'indietro dai fori delle cerniere, che restano sotto il tetto."""
    m = B.montati(("cellula", "porte"), portellone=1.0)
    via = ("molla_gas_portellone", "dado_portellone")
    g = {k: x for k, x in m.items() if k.startswith(tuple(B.COL_PORTELLONE)) and not k.startswith(via) and not k.endswith("innesto")}
    resta = {k: x for k, x in m.items() if k not in g and not k.startswith(via) and "cablaggio_portellone" not in k}
    verso = B.giro_portellone(1.0)[:3, 0]
    for d in (2, 8, 40, 200):
        assert urti({k: x.translate((verso * d).tolist()) for k, x in g.items()}, resta) == {}, d


def test_spazzola_di_catalogo():
    g = B.mesh("braccio_tergilunotto")["gomma"]
    p = g.vertices
    assert np.ptp(p @ np.array([0, 1, 0])) == pytest.approx(B.Q["braccio_tergilunotto"]["lunghezza_spazzola"], abs=1)


# --- Luci interne e tappeto --------------------------------------------------------------------------------------------
def test_luci_interne(fermo, auto):
    """Le lampade sono dietro la lente, le spine infilate; la plafoniera sta nell'apertura del cielo e il bordo la copre."""
    for luce, lampada, spina in (("plafoniera_ant", "lampada_c5w plafoniera", "cablaggio_porte spine"), ("plafoniera_bagagliaio", "lampada_w5w bagagliaio", "cablaggio_posteriore spine")):
        v = fermo[f"{lampada} vetro"]
        assert (v ^ (fermo[f"{luce} corpo"] + fermo[f"{luce} lente"]).hull()).volume() > 0.95 * v.volume(), luce
        assert fermo[f"{luce} corpo"].min_gap(auto[spina], 5) < 0.3, luce
    p, c = fermo["plafoniera_ant corpo"], fermo["cielo_tetto tessuto"]
    assert tocca(p, c, -3, 0, 0) > 300, "la cornice si ferma contro il cielo"
    assert fermo["plafoniera_bagagliaio corpo"].min_gap(fermo["fiancata sinistro carrozzeria"], 10) < 2.0


def test_tappeto(fermo, auto):
    """Appoggia vicino al pianale e copre i fasci che vanno dietro; ai piedi dei sedili ha le sue aperture."""
    t = fermo["tappeto_pavimento moquette"]
    assert 0 < t.min_gap(auto["scocca pianale"], 5) < 2
    b = t.bounding_box()
    assert b[2] < 340 and b[5] > 1490 and b[1] < -1315 and b[4] > -40
    sotto = sum(tocca(t, m, d, 0, 0) for k, m in auto.items() if k.startswith("cablaggio_posteriore tratto") for d in (4,))
    assert sotto > 1000, "il dosso segue il fascio"


def test_presa_accendisigari(fermo, auto):
    """Norma SAE J563: la spina standard entra, tocca il fondo e non il bordo opposto; mostrina sul mobiletto, presa nella mostrina, spina infilata."""
    q, a = B.Q["presa_accendisigari"], B.Q["accendisigari"]
    s = {k: B.mesh("presa_accendisigari")[k] for k in ("bicchiere", "contatto", "anello")}
    c = s["bicchiere"].bounds.mean(0)
    r = np.linalg.norm((s["bicchiere"].vertices - c)[:, 1:], axis=1)
    assert 2 * r[r > 8].min() == pytest.approx(q["diametro_interno"], abs=0.02) and 20.93 <= q["diametro_interno"] <= 21.01
    assert 20.73 <= a["diametro_corpo"] <= 20.88 and B.mesh("accendisigari")["corpo"].extents[1] == pytest.approx(a["diametro_corpo"], abs=0.05)
    assert s["anello"].extents[1] == pytest.approx(q["diametro_anello"], abs=0.05)
    p, acc = (lambda m: fermo[f"presa_accendisigari {m}"]), fermo["accendisigari corpo"]
    assert p("bicchiere").min_gap(p("contatto"), 5) > 1.5, "positivo e massa separati"
    assert tocca(acc, p("bicchiere"), 0, 0.3, 0) > 1 and tocca(acc, p("contatto"), 8, 0, 0) < 0.01 < tocca(fermo["accendisigari spirale"], p("contatto"), 12, 0, 0), "premuto, la spirale arriva al contatto"
    assert tocca(fermo["mostrina_tunnel plastica"], fermo["mobiletto plastica"], 1.5, 0, 0) > 50, "appoggia sul bordo"
    assert tocca(p("anello"), fermo["mostrina_tunnel plastica"], 0.5, 0, 0) > 50
    assert p("corpo").min_gap(auto["cablaggio_porte spine"], 5) < 0.3
    corto = B.mesh("presa_accendisigari", 1)
    m = B.corpi("presa_accendisigari", 1)
    assert set(corto) - set(B.mesh("presa_accendisigari")) == {"moneta"} and m["moneta"].min_gap(m["bicchiere"], 5) < 0.3 and m["moneta"].min_gap(m["contatto"], 5) < 0.3


# --- Rivestimenti, cinture dietro, soglie, alette, maniglie, specchietto ----------------------------------------------
def test_cinture_dietro(fermo):
    """Il nastro esce dalla fessura, passa davanti ai rivestimenti e arriva all'attacco; la fibbia sbuca tra seduta e schienale."""
    for l in ("destro", "sinistro"):
        n, q = fermo[f"cintura_post {l} nastro"], fermo[f"rivestimento_quarto {l} plastica"]
        assert n.min_gap(fermo[f"cintura_post {l} arrotolatore"], 5) < 1.0 and n.min_gap(fermo[f"cintura_post {l} attacco"], 5) < 1.0
        s = 1 if l == "destro" else -1
        assert tocca(n, q, 0, 0, 12) > 1 and tocca(n, q, 0, 0, -12) > 1 and tocca(n, q, 16, 0, 0) > 1, "la fessura gli sta attorno"
        fuori = [k for k in (f"pannello_laterale_post {l} plastica", f"rivestimento_bagagliaio {l} feltro") if tocca(n, fermo[k], 0, 60 * s, 0) > 5]
        assert len(fuori) == 2, "corre dalla parte dell'abitacolo"
        t, c, d = (fermo[k].bounding_box() for k in (f"fibbia_post {l} tasto", "sedile_post tessuto", "schienale_post tessuto"))
        assert -t[0] > -c[0] + 40, "il pulsante sta sopra la seduta"
        assert B.mesh("cintura_post")["nastro"].volume > B.mesh("cintura_post", 1)["nastro"].volume


def test_specchietto(fermo, auto):
    """La piastrina e' contro il vetro; l'attacco la abbraccia ed esce solo verso l'alto."""
    p, a, v = fermo["specchietto_int piastrina"], fermo["specchietto_int attacco"], fermo["parabrezza vetro"]
    assert p.min_gap(v, 5) < 0.5
    assert tocca(a, p, 0, 2, 0) > 5 and tocca(a, p, 0, -2, 0) > 5 and tocca(a, p, 1.5 * 0.807, 0, 1.5 * 0.59) > 5, "di lato e in fuori non esce"
    s = B.mesh("specchietto_int")["specchio"]
    assert s.extents[1] == pytest.approx(B.Q["specchietto_int"]["larghezza"], abs=10)


def test_maniglie_e_alette(fermo):
    for n in ("ant destra", "post destra", "post sinistra"):
        assert fermo[f"maniglia_tetto {n} plastica"].min_gap(fermo[f"fiancata {'destro' if 'destra' in n else 'sinistro'} carrozzeria"], 9) < 2.5, n
    m = B.mesh("aletta_parasole")["tavoletta"]
    assert m.extents[1] == pytest.approx(B.Q["aletta_parasole"]["larghezza"], abs=0.5) and m.extents[2] == pytest.approx(B.Q["aletta_parasole"]["altezza"], abs=0.5)
    for l in ("destro", "sinistro"):
        assert fermo[f"aletta_parasole {l} tavoletta"].min_gap(fermo["cielo_tetto tessuto"], 20) < 14, "ripiegata contro il cielo"


def test_rivestimenti_coprono(fermo, auto):
    """L'arrotolatore davanti e quello dietro non si vedono dall'abitacolo; la mensola ha il suo appoggio; i fili stanno dietro la plastica."""
    for l, s in (("destro", 1), ("sinistro", -1)):
        for arr, riv in ((f"cintura_ant {l} arrotolatore", f"rivestimento_montante_inf {l} plastica"), (f"cintura_post {l} arrotolatore", f"rivestimento_quarto {l} plastica")):
            b, c = fermo[arr].bounding_box(), fermo[riv].bounding_box()
            assert c[0] < b[0] and b[3] < c[3] and c[2] < b[2] and b[5] < c[5] and (c[1] < b[1] if s > 0 else c[4] > b[4]), (arr, riv)
        assert tocca(fermo["mensola_bagagli feltro"], fermo[f"rivestimento_quarto {l} plastica"], 3, 0, 0) > 50, "la mensola appoggia"
    g = fermo["rivestimento_montante_ant sinistro plastica"].hull()
    assert sum((g ^ x).volume() for k, x in auto.items() if k.startswith("cablaggio_porte tratto")) > 1000, "il filo della plafoniera"


@pytest.mark.parametrize("porta", ("ant destra", "ant sinistra", "post destra", "post sinistra"))
def test_altoparlanti(fermo, porta):
    """Tre viti in presa nella porta, che premono sulla flangia; il foro di lavoro resta coperto sopra e sotto; esce verso l'abitacolo senza toccare."""
    s = 1 if "destra" in porta else -1
    lamiera = fermo[f"porta_{porta} carrozzeria"]
    pezzo = {k: m for k, m in fermo.items() if k.startswith(f"altoparlante {porta}")}
    viti = [m for k, m in fermo.items() if k.startswith(f"vite_altoparlante {porta}")]
    assert len(viti) == 3
    for v in viti:
        assert (v.translate([0, -s * 0.4, 0]) ^ lamiera).volume() > 0.8 and (v.translate([0, s * 0.3, 0]) ^ pezzo[f"altoparlante {porta} cestello"]).volume() > 5
    fuori = ("altoparlante", "vite_altoparlante", "pannello_porta", "cablaggio_porta", "maniglia_interna", "manovella", "sedile", "guida_sedile", "poggiatesta", "schienale", "mobiletto", "cintura")
    resto = {k: m for k, m in fermo.items() if not k.startswith(fuori)}
    for d in (1, 10, 40, 80):
        assert urti({k: m.translate([0, -s * float(d), 0]) for k, m in pezzo.items()}, resto) == {}, d


def test_antenna(fermo):
    """Base sul tetto e dado sotto: spinti si toccano; il dado e' in presa sul codolo; l'amplificatore sta tra tetto e cielo."""
    import elettrico as E
    m, tetto = E.montati(senza=E.CABLAGGI), fermo["tetto carrozzeria"]
    n = np.array(E.SEDI["dado_antenna"]["base"][1])
    t = lambda a, b, v: (a.translate([float(c) for c in v]) ^ b).volume()  # noqa: E731
    assert t(m["antenna base"], tetto, -n * 0.4) > 100 and t(m["dado_antenna zinco"], tetto, n * 0.4) > 20
    assert t(m["dado_antenna zinco"], m["antenna codolo"], -n * 0.5) > 1.0
    radio = {k: x for k, x in m.items() if k.startswith(("antenna", "dado_antenna"))}
    assert urti(radio, fermo) == {}
