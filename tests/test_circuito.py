"""Lo schema elettrico si comporta come un'auto: tensioni, avviamento, ricarica, fusibili e ogni guasto col suo sintomo."""
import pytest
from circuito import APERTO, DATI, Circuito


def motore_acceso(guasto=None):
    return Circuito(guasto).comanda(chiave=1).comanda(chiave=2)


def test_a_riposo():
    c = Circuito()
    assert c.v("30", "31") == pytest.approx(12.6, abs=0.1) and abs(c.v("15", "31")) < 0.01 and c.bruciati == set()


def test_correnti_si_sommano():
    """Kirchhoff: in ogni nodo entra quanto esce."""
    c = Circuito().comanda(chiave=1, luci=2, freno=1)
    for n in c.nodi:
        assert abs(sum(c.ampere[i] * ((b == n) - (a == n)) for i, a, b in c.rami)) < 1e-4, n


def test_avviamento_e_ricarica():
    c = Circuito("fusibile_pompa").comanda(chiave=2)      # gira senza partire: si puo' misurare
    assert c.gira and 150 < c.corrente("A20m") < 280 and 9.5 < c.v("30", "31") < 11
    assert c.corrente("F23") < 20
    c = motore_acceso()
    assert c.acceso and c.comandi["chiave"] == 1 and 13.7 < c.v("30", "31") < 14.5 and c.corrente("A1") < -5, "la batteria si carica"
    assert c.luce("E50s") < 0.01 and Circuito().comanda(chiave=1).luce("E50s") > 0.8, "spia accesa in MAR, spenta a motore acceso"
    assert not c.comanda(chiave=0).acceso


def test_ogni_comando_accende_il_suo():
    for comando, valore, elemento in (("luci", 2, "LDa"), ("luci", 3, "LDb"), ("luci", 1, "PD"), ("freno", 1, "SD"), ("retro", 1, "RD"), ("clacson", 1, "N30"), ("tergi", 1, "N50a"), ("tergi", 2, "N50b"), ("lava", 1, "N52"),
                                      ("lunotto", 1, "O30"), ("motore_caldo", 1, "N12a"), ("motore_caldo", 2, "N12b"), ("sterzo", 1, "M86s")):
        c = motore_acceso()
        prima = c.corrente(elemento)
        assert abs(prima) < 0.05 and c.comanda(**{comando: valore}).corrente(elemento) > 0.3, elemento
        assert c.bruciati == set()


def test_tutto_acceso_non_brucia_niente():
    c = motore_acceso().comanda(luci=3, freno=1, retro=1, clacson=1, tergi=2, lava=1, lunotto=1, motore_caldo=2, sterzo=1)
    assert c.bruciati == set() and c.v("30", "31") > 12
    for i, d in c.e.items():
        if d["tipo"] == "fusibile":
            assert abs(c.corrente(i)) < d["ampere"], i


NON_PARTE = {"batteria_scarica", "morsetto_ossidato", "massa_motore", "fusibile_pompa", "inerziale", "rele_iniezione", "centralina_muta", "sensore_giri"}
NON_GIRA = {"batteria_scarica", "morsetto_ossidato", "massa_motore"}


@pytest.mark.parametrize("g", [g["id"] for g in DATI["guasti"]])
def test_guasto(g):
    c = motore_acceso(g)
    assert c.acceso == (g not in NON_PARTE) and (g in NON_GIRA) == (not c.gira and not c.acceso)


def test_cosa_dice_il_tester():
    m = lambda g, **k: Circuito(g).comanda(chiave=1, **k)  # noqa: E731
    c = m("morsetto_ossidato").comanda(chiave=2)
    assert c.v("n1", "0") > 5, "la caduta e' tutta sul morsetto"
    c = m("massa_motore").comanda(chiave=2)
    assert c.v("31M", "n1") > 5 and c.corrente("CC") > 15, "la corrente torna dai cavi dei comandi"
    c = m("fusibile_pompa")
    assert c.v("87", "31") > 12 and c.v("p1", "31") < 0.1
    c = m("inerziale")
    assert c.v("p1", "31") > 12 and c.v("p2", "31") > 12, "12 volt sui due fili della pompa: manca la massa"
    c = m("rele_iniezione")
    assert c.v("30", "t9") > 12 and c.v("87", "31") < 0.1, "la bobina lavora, il contatto no"
    c = m("centralina_muta")
    assert c.v("m18", "31") < 0.1 and c.v("30", "t9") < 1, "senza centralina il rele' non scatta"
    c = motore_acceso("alternatore")
    assert c.v("30", "31") < 13 and c.luce("E50s") > 0.8
    c = m("lampada_dx", luci=2)
    assert c.v("ld", "fd") > 12 and c.luce("LDa") == 0 and c.luce("LSa") > 0.9
    c = m("interruttore_stop", freno=1)
    assert c.v("s1", "31") > 12 and c.v("s2", "31") < 0.1
    c = m("rele_clacson", clacson=1)
    assert c.v("30", "c3") > 12 and c.v("c1", "31") > 12 and c.v("c2", "31") < 0.1


def test_massa_del_fanale():
    """Senza massa lo stop destro si spegne e la corrente torna dalle posizioni, che si accendono fioche."""
    c = Circuito("massa_fanale").comanda(chiave=1, freno=1)
    assert c.v("rd", "31") > 5 and c.luce("SD") < 0.1 < c.luce("PD") < 0.7 and c.luce("SS") > 0.9 and c.luce("PS") > 0.01
    sano = Circuito().comanda(chiave=1, freno=1)
    assert sano.luce("PD") < 1e-3 and sano.v("rd", "31") < 0.1


@pytest.mark.parametrize("g,comando,f", [("corto_clacson", {"clacson": 1}, "F10"), ("tergi_bloccato", {"tergi": 1}, "F43")])
def test_il_fusibile_ribrucia(g, comando, f):
    c = Circuito(g).comanda(chiave=1)
    assert c.bruciati == set()
    c.comanda(**comando)
    assert c.bruciati == {f}
    c.cambia_fusibili()
    assert c.bruciati == {f}, "la causa c'e' ancora"


def test_testi():
    for g in DATI["guasti"]:
        assert g["colpevole"] in DATI["elementi"] and len(g["sintomo"]) > 20 and len(g["spiegazione"]) > 40
        assert g["effetto"].get("r", 0) <= APERTO
