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
    for comando, valore, elemento in (("luci", 2, "LDa"), ("luci", 3, "LDb"), ("luci", 1, "PD"), ("freno", 1, "SD"), ("retro", 1, "RD"), ("freno", 1, "S3"), ("luci", 1, "LTs"), ("luci", 1, "LTd"), ("clacson", 1, "N30"), ("tergi", 1, "N15a"), ("tergi", 2, "N15b"), ("lava", 1, "N22"), ("lava", 2, "N22"), ("tergilunotto", 1, "N16"), ("frecce", 1, "LSf"), ("frecce", 2, "F21"), ("emergenza", 1, "F20"), ("portellone", 1, "N57"), ("bagagliaio", 1, "LBA"), ("accendisigari", 1, "ACC"),
                                      ("lunotto", 1, "LUN"), ("motore_caldo", 1, "N12a"), ("motore_caldo", 2, "N12b"), ("sterzo", 1, "M86s"), ("ventola", 1, "N85"), ("ventola", 4, "N85")):
        c = motore_acceso()
        prima = c.corrente(elemento)
        assert abs(prima) < 0.05 and abs(c.comanda(**{comando: valore}).corrente(elemento)) > 0.3, elemento
        assert c.bruciati == set()


def test_tutto_acceso_non_brucia_niente():
    c = motore_acceso().comanda(luci=3, freno=1, retro=1, clacson=1, tergi=2, lava=1, lunotto=1, motore_caldo=2, sterzo=1, ventola=4, accendisigari=1, fendinebbia=1, retronebbia=1, vetro_guida=1, vetro_pass=2, serrature=1, frecce=1, emergenza=1, portellone=1, bagagliaio=1, tergilunotto=1)
    assert c.bruciati == set() and c.v("30", "31") > 12
    for i, d in c.e.items():
        if d["tipo"] == "fusibile":
            assert abs(c.corrente(i)) < d["ampere"], i


NON_PARTE = {"batteria_scarica", "morsetto_ossidato", "massa_motore", "fusibile_pompa", "inerziale", "rele_iniezione", "centralina_muta", "sensore_giri", "rete_can"}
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
    assert c.v("rd", "31") > 5 and c.luce("SD") < 0.3 and 0.1 < c.luce("PD") < 0.7 and 0.05 < c.luce("LPd") < 0.3 and c.luce("SS") > 0.9 and c.luce("PS") > 0.005
    sano = Circuito().comanda(chiave=1, freno=1)
    assert sano.luce("PD") < 1e-3 and sano.v("rd", "31") < 0.1


@pytest.mark.parametrize("g,comando,f", [("corto_clacson", {"clacson": 1}, "F10"), ("tergi_bloccato", {"tergi": 1}, "F43"), ("presa_in_corto", {"chiave": 1}, "F44"), ("ventola_bloccata", {"ventola": 4}, "F08")])
def test_il_fusibile_ribrucia(g, comando, f):
    c = Circuito(g).comanda(chiave=0 if "chiave" in comando else 1)
    assert c.bruciati == set()
    c.comanda(**comando)
    assert c.bruciati == {f}
    c.cambia_fusibili()
    assert c.bruciati == {f}, "la causa c'e' ancora"


def test_ventola_abitacolo():
    """Quattro velocita' crescenti, ferma in AVV e a chiave tolta; ogni guasto si riconosce col tester."""
    c = motore_acceso()
    a = [c.comanda(ventola=k).corrente("N85") for k in range(5)]
    assert abs(a[0]) < 0.01 and all(q > p + 2 for p, q in zip(a, a[1:])) and 12 < a[4] < 20
    assert abs(c.corrente("O30t")) < 0.01, "alla 4 la resistenza non lavora"
    assert abs(c.comanda(chiave=0).corrente("N85")) < 0.01
    assert abs(Circuito("fusibile_pompa").comanda(ventola=4, chiave=2).corrente("N85")) < 0.01, "in AVV T08 si apre"
    c = Circuito("termofusibile").comanda(chiave=1, ventola=1)
    assert abs(c.corrente("N85")) < 0.01 and c.v("q3", "31") > 12 and c.v("q4", "31") < 0.1 and c.comanda(ventola=4).corrente("N85") > 12
    c = Circuito("massa_ventola").comanda(chiave=1, ventola=4)
    assert c.v("31C", "31") > 5 and 5 < c.corrente("N85") < 9 and c.v("q2", "31") > 11.5
    c = Circuito("rele_ventola").comanda(chiave=1, ventola=4)
    assert c.v("30", "31") > 12 and c.v("q1", "31") < 0.1 and c.v("q8", "31") > 12 and c.v("pb", "31D") < 0.1, "T08 serve anche la presa"


def test_testi():
    for g in DATI["guasti"]:
        assert g["colpevole"] in DATI["elementi"] and len(g["sintomo"]) > 20 and len(g["spiegazione"]) > 40
        assert g["effetto"].get("r", 0) <= APERTO


def test_fendinebbia():
    """Servono chiave, posizioni e pulsante; un fusibile, un rele' e una massa per tutti e due i faretti."""
    acceso = lambda c: c.luce("F15") > 0.9 and c.luce("F16d") > 0.9  # noqa: E731
    c = motore_acceso().comanda(luci=1, fendinebbia=1)
    assert acceso(c) and c.luce("E50n") > 0.8 and 8 < c.corrente("F30") < 15
    assert not acceso(c.comanda(luci=0)) and not acceso(c.comanda(luci=1, fendinebbia=0)) and not acceso(c.comanda(fendinebbia=1, chiave=0))
    c = Circuito("rele_fendinebbia").comanda(chiave=1, luci=1, fendinebbia=1)
    assert c.v("nb1", "31") > 11.5 and c.v("nb3", "31") < 0.1 and c.v("r1", "nb2") > 11 and c.luce("E50n") > 0.8, "la bobina lavora e la spia lo dice"
    c = Circuito("massa_fendinebbia").comanda(chiave=1, luci=1, fendinebbia=1)
    assert c.v("31A", "31") > 4 and 0.05 < c.luce("F15") < 0.5 and c.luce("F15") == pytest.approx(c.luce("F16d"))
    c = Circuito("lampada_fendinebbia").comanda(chiave=1, luci=1, fendinebbia=1)
    assert c.luce("F15") == 0 and c.luce("F16d") > 0.8


@pytest.mark.parametrize("vetro,motorino,fusibile,altro", [("vetro_guida", "N60", "F47", "N61"), ("vetro_pass", "N61", "F48", "N60")])
def test_alzacristalli(vetro, motorino, fusibile, altro):
    """Lo stesso motorino gira nei due versi perche' la corrente si inverte; fermo ha i due capi a massa; senza chiave non va."""
    c = motore_acceso()
    assert abs(c.corrente(motorino)) < 0.01
    su, assorbe = c.comanda(**{vetro: 1}).corrente(motorino), c.corrente(fusibile)
    giu = c.comanda(**{vetro: 2}).corrente(motorino)
    assert 5 < su < 10 and giu == pytest.approx(-su, rel=0.05) and 5 < assorbe < 20 and abs(c.corrente(altro)) < 0.01
    assert abs(c.comanda(chiave=0).corrente(motorino)) < 0.01


def test_guasti_dei_vetri():
    c = Circuito("filo_soffietto").comanda(chiave=1, vetro_guida=1)
    assert c.v("vg2", "31") > 11.5 and abs(c.v("vg3", "31")) < 0.1 and abs(c.corrente("N60")) < 0.01, "prima del soffietto c'e' tensione, dopo no"
    c = Circuito("interruttore_vetro").comanda(chiave=1, vetro_pass=1)
    assert abs(c.corrente("N61")) < 0.01 and c.v("vps", "31") > 11, "il segnale non va a zero"
    assert c.comanda(vetro_pass=2).corrente("N61") < -5
    c = Circuito("vetro_bloccato").comanda(chiave=1, vetro_pass=1)
    assert c.bruciati == {"F48"}


def test_chiusura():
    """Quattro motorini in parallelo, due versi; con la porta aperta non chiude ma apre; funziona anche a chiave tolta."""
    serrature = ("N50", "N51", "N55", "N56")
    c = Circuito().comanda(serrature=1)
    assert all(2 < c.corrente(i) < 3.5 for i in serrature) and 8 < c.corrente("F38") < 20
    assert all(-3.5 < c.comanda(serrature=2).corrente(i) < -2 for i in serrature)
    assert all(abs(c.comanda(serrature=1, porta=1).corrente(i)) < 0.01 for i in serrature) and c.comanda(serrature=2).corrente("N50") < -2
    c = Circuito("serratura_dietro").comanda(serrature=1)
    assert c.corrente("N56") == 0 and c.corrente("N55") > 2 and c.v("c6", "c7") > 11
    c = Circuito("porta_aperta").comanda(serrature=1)
    assert abs(c.corrente("N51")) < 0.01 and c.v("h23", "31") < 0.1 and c.comanda(serrature=2).corrente("N51") < -2


def test_massa_della_plancia():
    """Una massa sola staccata spegne fendinebbia, vetri e serrature: tre guasti con un colpevole."""
    c = Circuito("massa_plancia").comanda(chiave=1, luci=1, fendinebbia=1, vetro_guida=1, vetro_pass=1, serrature=1)
    assert all(abs(c.corrente(i)) < 0.01 for i in ("F15", "F16d", "N60", "N61", "N50", "N56")) and c.bruciati == set()
    assert c.v("31D", "31") > 11, "il punto di massa e' in tensione"


def test_richiami():
    """I rami ridisegnati in un'altra tavola esistono davvero, uguali o come pezzo di un ramo piu' lungo."""
    tutti = [r for t in DATI["tavole"] for r in t["rami"]]
    for t in DATI["tavole"]:
        for r in t.get("richiami", []):
            assert any(f" {r} " in f" {x} " for x in tutti) and r not in t["rami"], r


SINISTRE, DESTRE = ("LSf", "LPs", "F20"), ("LDf", "LPd", "F21")


def test_frecce():
    """Tre lampade per lato sotto chiave; l'emergenza le accende tutte anche a chiave tolta."""
    accese = lambda c, quali: all(c.luce(i) > 0.85 for i in quali)  # noqa: E731
    spente = lambda c, quali: all(c.luce(i) < 0.01 for i in quali)  # noqa: E731
    c = motore_acceso()
    assert accese(c.comanda(frecce=1), SINISTRE) and spente(c, DESTRE)
    assert accese(c.comanda(frecce=2), DESTRE) and spente(c, SINISTRE)
    c = Circuito().comanda(frecce=1)
    assert spente(c, SINISTRE) and accese(c.comanda(frecce=0, emergenza=1), SINISTRE + DESTRE) and c.luce("E90") > 0.8
    c = Circuito("leva_frecce").comanda(chiave=1, frecce=2)
    assert spente(c, DESTRE) and c.v("p9", "31") > 11 and accese(c.comanda(frecce=0, emergenza=1), DESTRE) and accese(c.comanda(frecce=1, emergenza=0), SINISTRE)
    c = Circuito("pulsante_emergenza").comanda(chiave=1, emergenza=1)
    assert spente(c, SINISTRE + DESTRE) and c.v("pe", "31") > 11
    c = Circuito("freccia_laterale").comanda(chiave=1, frecce=2)
    assert c.luce("F21") == 0 and accese(c, ("LDf", "LPd")) and c.v("dr", "31") > 11


def test_portellone():
    """La maniglia comanda, il body computer apre; il guasto di N57 e quello di I33 si distinguono col tester."""
    c = Circuito().comanda(portellone=1)
    assert 2 < c.corrente("N57") < 3.5 and c.luce("LBA") < 0.01 and c.comanda(portellone=0, bagagliaio=1).luce("LBA") > 0.9
    c = Circuito("serratura_portellone").comanda(portellone=1)
    assert c.corrente("N57") == 0 and c.v("tp2", "31T") > 11.5 and c.v("g5", "31") < 0.1
    c = Circuito("comando_portellone").comanda(portellone=1)
    assert c.v("tp2", "31T") < 0.1 and c.v("g5", "31") > 11
    assert Circuito("portellone_aperto").luce("LBA") > 0.9
    c = Circuito("massa_portellone").comanda(chiave=1, portellone=1, tergilunotto=1)
    assert abs(c.corrente("N57")) < 0.6 and abs(c.corrente("N16")) < 0.6 and c.v("31T", "31") > 10 and c.bruciati == set(), "i motorini non girano"
    assert 0.2 < c.luce("LTs") < 0.6 and 0.05 < c.luce("PD") < 0.2, "la corrente torna dalle luci targa e dalle posizioni"


def test_tergilunotto():
    """Dalla leva o in retromarcia coi tergi davanti accesi; il fine corsa; la pompa inverte il verso per il lunotto."""
    va = lambda c: c.corrente("N16") > 2  # noqa: E731
    c = motore_acceso()
    assert not va(c.comanda(retro=1)) and va(c.comanda(tergi=1)) and not va(c.comanda(retro=0)) and va(c.comanda(tergi=0, tergilunotto=1))
    assert c.v("f6", "31") > 11 and c.comanda(tergilunotto=0).v("f6", "31") < 0.1
    c = Circuito("leva_tergilunotto").comanda(chiave=1, tergilunotto=1)
    assert not va(c) and c.v("b2", "31") > 11 and va(c.comanda(tergi=1, retro=1))
    assert Circuito("tergilunotto_finecorsa").comanda(chiave=1).v("f6", "31") > 11
    c = Circuito("tergilunotto_bloccato").comanda(chiave=1)
    assert c.bruciati == set() and c.comanda(tergilunotto=1).bruciati == {"F52"}
    c = motore_acceso()
    davanti = c.comanda(lava=1).corrente("N22")
    assert davanti > 1 and c.comanda(lava=2).corrente("N22") == pytest.approx(-davanti, rel=0.05)


def test_luci_interne():
    """Basta una porta per accendere; la lente comanda di suo; ogni guasto si riconosce col tester."""
    c = Circuito()
    assert c.luce("LPI") < 0.01 and all(c.comanda(porta=k).luce("LPI") > 0.9 for k in (1, 2, 3, 4)) and c.comanda(porta=0).luce("LPI") < 0.01, "anche a chiave tolta"
    assert c.comanda(plafoniera=2).luce("LPI") > 0.9 and c.comanda(plafoniera=1, porta=1).luce("LPI") < 0.01
    c = Circuito().comanda(bagagliaio=1)
    assert c.luce("LBA") > 0.9 and c.luce("LPI") < 0.01 and c.luce("E50p") < 0.01 and c.comanda(chiave=1).luce("E50p") > 0.8
    c = Circuito("lampada_plafoniera").comanda(plafoniera=2)
    assert c.luce("LPI") == 0 and c.v("pl", "31D") > 11.5
    c = Circuito("plafoniera_incollata").comanda(chiave=1, plafoniera=1)
    assert c.luce("LPI") > 0.9 and c.luce("E50p") < 0.01
    c = Circuito("contatto_dietro_chiuso").comanda(chiave=1)
    assert c.luce("LPI") > 0.9 and c.luce("E50p") > 0.8 and [c.v(n, "31") < 0.1 for n in ("h23", "h21", "g15", "g4")] == [False, False, True, False] and c.comanda(plafoniera=1).luce("LPI") < 0.01
    c = Circuito("contatto_dietro_aperto").comanda(porta=4)
    assert c.luce("LPI") < 0.01 and c.v("g4", "31") > 11 and c.comanda(porta=2).luce("LPI") > 0.9 and abs(c.comanda(porta=0, serrature=1).corrente("N56")) > 2
    c = Circuito("fusibile_presa").comanda(plafoniera=2)
    assert c.luce("LPI") < 0.01 and c.comanda(plafoniera=0, porta=1).luce("LPI") > 0.9
    c = Circuito("massa_portellone").comanda(bagagliaio=1)
    assert c.luce("LBA") > 0.9 and c.v("31T", "31") < 1, "il contatto trova massa attraverso le lampade della targa"


def test_presa_accendisigari():
    """T08 la accende solo in MAR; F44 e' suo, F08 e' della ventola; ogni guasto si riconosce col tester."""
    c = Circuito()
    assert abs(c.v("pb", "31D")) < 0.01 and c.comanda(chiave=1).v("pb", "31D") > 12, "a chiave tolta e' spenta"
    assert abs(Circuito("fusibile_pompa").comanda(chiave=2).v("pb", "31D")) < 0.2, "in AVV T08 si apre"
    assert 8 < c.comanda(accendisigari=1).corrente("ACC") < 12 and c.corrente("F44") == pytest.approx(c.corrente("ACC"), abs=0.01) and abs(c.corrente("F08")) < 0.01
    assert c.luce("LP50") < 0.01 and c.comanda(luci=1).luce("LP50") > 0.85
    c = Circuito("ventola_bloccata").comanda(chiave=1, ventola=4)
    assert c.bruciati == {"F08"} and c.v("pb", "31D") > 12
    c = Circuito("presa_in_corto").comanda(chiave=1, ventola=4)
    assert c.bruciati == {"F44"} and c.corrente("N85") > 12 and c.v("q1", "31") > 11.5 and c.v("pa", "31") < 0.1
    c = Circuito("accendisigari_rotto").comanda(chiave=1, accendisigari=1)
    assert c.v("pc", "31D") > 12 and c.corrente("ACC") == 0
    c = Circuito("luce_presa").comanda(chiave=1, luci=1)
    assert c.v("pe7", "31D") > 11 and c.luce("LP50") == 0


def test_airbag():
    """La corrente di prova passa in ogni innesco ed e' minuscola; un ramo aperto accende la spia; l'interruttore ha due resistenze."""
    c = Circuito()
    assert c.luce("E50a") < 0.01 and c.v("ab", "31") < 0.1, "a chiave tolta dorme"
    c = motore_acceso()
    assert all(0.005 < c.corrente(i) < 0.03 for i in ("D110", "Q10", "Q11", "Q20", "Q21")) and c.corrente("F50") < 1
    assert c.luce("E50a") < 0.01 and c.luce("E50d") < 0.01
    on = c.v("ag7", "31F")
    assert c.comanda(airbag_pass=1).luce("E50d") > 0.8 and c.luce("E50a") < 0.01 and c.v("ag7", "31F") > on + 1
    for g, n in (("spirale_airbag", "ag1"), ("pretensionatore", "ag6"), ("interruttore_airbag", "ag7")):
        c = Circuito(g).comanda(chiave=1)
        assert c.luce("E50a") > 0.8 and c.v(n, "31F") > 11, g
    assert Circuito("interruttore_airbag").comanda(chiave=1, airbag_pass=1).luce("E50d") < 0.01
    assert Circuito("fusibile_airbag").comanda(chiave=1).luce("E50a") > 0.8 and abs(Circuito("fusibile_airbag").comanda(chiave=1).v("ab", "31")) < 0.1
    c = Circuito("massa_airbag").comanda(chiave=1)
    assert c.luce("E50a") > 0.8 and c.v("31F", "31") > 6 and c.v("ab", "31") > 11, "12 volt arrivano, la massa no"


def test_radio():
    """Due alimentazioni: F39 tiene la memoria, F35 con la chiave da' il consenso. Quattro rami uguali, un guasto ne spegne uno."""
    tutti = ("P35", "P36", "P40", "P41")
    c = Circuito().comanda(radio=1)
    assert all(abs(c.corrente(i)) < 0.01 for i in tutti) and c.v("o1", "31") > 12 and c.v("ra1", "31") < 0.1, "a chiave tolta resta la memoria"
    c.comanda(chiave=1)
    assert all(0.5 < c.corrente(i) < 1.5 for i in tutti) and c.corrente("F39") < 10
    c = Circuito("altoparlante").comanda(chiave=1, radio=1)
    assert c.corrente("P36") == 0 and c.v("ra6", "31D") > 11 and c.corrente("P35") > 0.5
    c = Circuito("filo_altoparlante").comanda(chiave=1, radio=1)
    assert c.v("ra3", "31D") > 11 and c.v("ra4", "31D") < 0.1
    c = Circuito("fusibile_radio").comanda(chiave=1, radio=1)
    assert all(abs(c.corrente(i)) < 0.01 for i in tutti) and c.v("o1", "31") > 12
    c = Circuito("massa_plancia").comanda(chiave=1, radio=1)
    assert all(abs(c.corrente(i)) < 0.01 for i in tutti), "C20 e' anche la massa della radio"
