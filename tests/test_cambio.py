"""Frizione e cambio C514: quote, denti in presa, ogni marcia senza contatti, frizione che stacca, differenziale, ingombro contro motore e avantreno."""
import manifold3d
import numpy as np
import pytest
from cambio import (ASTA, rientro, alzata_sfera, DIFF, FOLLI, IDS, MOTI, Q, R, RINVIO, S, SEC, SEDI, VERSO, Stato, T, _manifold, corpi, corsa_frizione, finale, giro_folle, montati, orario,
                    secondario, solido, urti)
from misure import insieme, scheda, solidi

MARCE = ("1", "2", "3", "4", "5", "R")


@pytest.fixture(scope="module")
def fermo():
    return montati(Stato())


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        s = solidi(S[id_], v)
        m = insieme(s, *s)
        assert m.is_watertight, v
        assert all(k.volume > 0 for k in m.split(only_watertight=False)), v


@pytest.mark.parametrize("id_", [i for i in IDS if len(S[i]["varianti"]) > 1])
def test_varianti_intere(id_):
    """Un difetto cambia poco la forma: se una variante perde un pezzo, una booleana e' andata male."""
    a, *altre = [insieme(s, *s) for s in (solidi(S[id_], v) for v in S[id_]["varianti"] if v not in ("sensore", "rotta", "storto"))]    # questi sono proprio un altro pezzo, o rotti
    for m in altre:
        assert m.volume == pytest.approx(a.volume, rel=0.35) and m.extents == pytest.approx(a.extents, rel=0.07, abs=0.8)


def test_scheda_cambio_aggiornata():
    """cambio.json viene da blender/cambio.py: stessi pezzi e stesse quantita' delle schede."""
    from misure import GAME
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] in ("cambio", "frizione")}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_quote():
    lato = lambda i, asse, *mat: insieme(solidi(S[i], next(iter(S[i]["varianti"]))), *(mat or solidi(S[i], next(iter(S[i]["varianti"]))))).extents[asse]  # noqa: E731
    for i, asse, quota, mat in (("disco_frizione", 2, "diametro", []), ("disco_frizione", 1, "spessore_nuovo", ["attrito"]), ("spingidisco", 2, "diametro_esterno", []), ("spingidisco", 2, "diametro_piatto", ["piatto"]),
                                ("reggispinta", 0, "larghezza", []), ("paraolio_semiasse", 0, "diametro_esterno", []), ("paraolio_semiasse", 1, "larghezza", []), ("cuscinetto_primario", 1, "larghezza", []),
                                ("cuscinetto_secondario", 0, "diametro_esterno", []), ("coperchio_quinta", 1, "profondita", []), ("manicotto_sincronizzatore", 0, "diametro", []), ("corona_differenziale", 1, "larghezza", [])):
        assert lato(i, asse, *mat) == pytest.approx(Q[i][quota], abs=0.15), (i, quota)


def test_consumo_del_disco():
    for v, d in S["disco_frizione"]["varianti"].items():
        assert solidi(S["disco_frizione"], v)["attrito"].extents[1] == pytest.approx(d["spessore"], abs=0.08)


def test_lunghezza_e_interasse(fermo):
    """362 mm dal piano del motore al coperchio della quinta; 182 mm (catalogo) tra albero motore e differenziale."""
    ferro = [m.bounding_box() for n, m in fermo.items() if n in ("campana_cambio", "scatola_cambio", "coperchio_quinta")]
    assert max(m[4] for m in ferro) - min(m[1] for m in ferro) == pytest.approx(Q["scatola_cambio"]["lunghezza_cambio"], abs=0.1)
    assert np.hypot(*DIFF) == pytest.approx(Q["campana_cambio"]["interasse_motore_differenziale"], abs=0.5)
    assert np.hypot(*SEC) == pytest.approx(Q["scatola_cambio"]["interasse_alberi"], abs=0.01)
    assert np.hypot(DIFF[0] - SEC[0], DIFF[1] - SEC[1]) == pytest.approx(Q["scatola_cambio"]["interasse_finale"], abs=0.01)


def denti(m, centro, y, raggio):
    """Conta i denti: pezzi pieni lungo una circonferenza, nella sezione a quota y."""
    from shapely.geometry import Point, Polygon
    sezione = solido(m).translate([centro[0], -y, -centro[1]]).rotate([90, 0, 0]).slice(0)
    pieno = Polygon()
    for p in sezione.to_polygons():
        pieno = pieno.symmetric_difference(Polygon(p).buffer(0))
    n = Point(0, 0).buffer(raggio, 256).exterior.intersection(pieno)
    pezzi = list(n.geoms)
    capi = np.linalg.norm(np.array(pezzi[0].coords[0]) - pezzi[-1].coords[-1]) if len(pezzi) > 1 else 1
    return len(pezzi) - (capi < 1e-6)   # la circonferenza comincia dentro un dente: va contato una volta


def test_denti_e_rapporti():
    """I denti contati sui modelli danno i rapporti di catalogo."""
    a1 = np.hypot(*SEC)
    stazioni = {"prima": -304.5, "seconda": -363.5, "terza": -384.5, "quarta": -435.5, "quinta": -475.5}
    primario = corpi("albero_primario")[None]
    for n, y in stazioni.items():
        z1, z2 = MOTI["marce"][FOLLI[n]]
        motrice = corpi("conduttore_quinta")[None] if n == "quinta" else primario
        assert denti(motrice, (0, 0), y, a1 * z1 / (z1 + z2)) == z1, n
        assert denti(corpi("ingranaggio_" + n)[None], SEC, y, a1 * z2 / (z1 + z2)) == z2 == Q["ingranaggio_" + n]["denti"], n
        assert z2 / z1 == pytest.approx(Q["ingranaggio_" + n]["rapporto"], abs=0.002), n
    p, c = MOTI["finale"]
    a2 = np.hypot(DIFF[0] - SEC[0], DIFF[1] - SEC[1])
    assert denti(corpi("albero_secondario")[None], SEC, -276.5, a2 * p / (p + c)) == p and denti(corpi("corona_differenziale")[None], DIFF, -276.5, a2 * c / (p + c)) == c
    assert c / p == pytest.approx(Q["corona_differenziale"]["rapporto"], abs=0.001)
    # Alle ruote, come la tabella Fiat per la 1.2 8V.
    for k, voluto in zip("12345", (13.439, 7.419, 5.088, 3.854, 3.084)):
        z1, z2 = MOTI["marce"][k]
        assert z2 / z1 * c / p == pytest.approx(voluto, abs=0.005)
    assert MOTI["retro"][2] / MOTI["retro"][0] * c / p == pytest.approx(13.126, abs=0.005)


@pytest.mark.parametrize("marcia", MARCE)
@pytest.mark.parametrize("gradi", (0.0, 7.0, 101.0, 333.0))
def test_ogni_marcia_gira_senza_toccare(marcia, gradi):
    assert urti(montati(Stato(marcia, 1, gradi, sec=5.0))) == {}


@pytest.mark.parametrize("marcia", MARCE)
@pytest.mark.parametrize("innesto", (0.25, 0.5, 0.75))
def test_innesto_a_meta(marcia, innesto):
    """Mentre il manicotto scorre non tocca niente: anello, dentini, forcelle, rinvio della retro."""
    assert urti(montati(Stato(marcia, innesto, 40.0, sec=5.0))) == {}


@pytest.mark.parametrize("pedale", (0.0, 0.5, 1.0))
def test_frizione(pedale):
    """In folle col motore che gira; a pedale premuto il volano gira e il primario no."""
    assert urti(montati(Stato("", 0, 40.0, 13.0, pedale, volano=95.0))) == {}


def test_la_frizione_stacca():
    """Pedale su: disco stretto tra volano e piatto. Pedale giu': circa un millimetro e mezzo d'aria."""
    from motore import montati as motore
    volano = motore(0.0, ("volano",))["volano"]
    sposta = lambda m, y: m.translate([0, y, 0])  # noqa: E731
    su, giu = (montati(Stato(pedale=p), ("disco", "spingidisco", "reggispinta", "forcella_frizione")) for p in (0, 1))
    disco, piatto = su["disco_frizione"], su["spingidisco piatto"]
    assert (disco ^ volano).volume() < 0.5 and (disco ^ piatto).volume() < 0.5
    assert (sposta(disco, 0.1) ^ volano).volume() > 100 and (sposta(disco, -0.1) ^ piatto).volume() > 100
    assert (sposta(disco, -1.2) ^ giu["spingidisco piatto"]).volume() < 0.5 < (sposta(disco, -1.7) ^ giu["spingidisco piatto"]).volume()
    # Leva, reggispinta e diaframma si toccano in fila, a pedale su e giu'.
    for m in (su, giu):
        assert (sposta(m["reggispinta anello"], 0.35) ^ m["spingidisco diaframma"]).volume() > 0.5
        assert (sposta(m["reggispinta"], -0.35) ^ m["forcella_frizione"]).volume() > 0.5
    assert corsa_frizione(1) == pytest.approx(8.1, abs=0.1)


def test_disco_sul_primario(fermo):
    """Il millerighe trascina: girato di mezzo dente non entra. E il primario non arriva all'albero motore: qui non c'e' cuscinetto pilota."""
    m = fermo["disco_frizione"].transform(orario(9.0)[:3])
    assert (m ^ fermo["albero_primario"]).volume() > 100
    assert max(corpi("albero_primario")[None].bounds[:, 1]) < -202


def test_denti_in_presa(fermo):
    """Spostando un ingranaggio di mezzo passo, i denti si scontrano: quindi erano nei vani."""
    for n in FOLLI:
        z = Q["ingranaggio_" + n]["denti"]
        m = fermo["ingranaggio_" + n].transform(orario(180 / z, *SEC)[:3])
        assert (m ^ fermo["conduttore_quinta" if n == "quinta" else "albero_primario"]).volume() > 50, n
    corona = fermo["corona_differenziale"].transform(orario(180 / 55, *DIFF)[:3])
    assert (corona ^ fermo["albero_secondario"]).volume() > 50
    r = montati(Stato("R", 1, 0.0))
    storto = r["ingranaggio_retro"].transform(orario(180 / 22, *RINVIO)[:3])
    assert (storto ^ r["albero_primario"]).volume() > 20 and (storto ^ r["manicotto_12"]).volume() > 20
    assert (r["albero_primario"] ^ r["manicotto_12"].transform(orario(4, *SEC)[:3])).volume() == 0, "primario e manicotto si parlano solo tramite il rinvio"


def test_il_manicotto_blocca_la_marcia():
    """Innestato, l'ingranaggio non puo' piu' girare folle; in folle si'. Vale per tutte e cinque."""
    for n, k in FOLLI.items():
        dove = "manicotto_12" if k in "12" else "manicotto_sincronizzatore " + ("34" if k in "34" else "5")
        g = orario(6.0, *SEC)[:3]
        dentro, fuori = montati(Stato(k)), montati(Stato())
        assert (dentro["ingranaggio_" + n].transform(g) ^ dentro[dove]).volume() > 20, n
        assert (fuori["ingranaggio_" + n].transform(g) ^ fuori[dove]).volume() < 0.5, n


def test_sincronizzazione():
    """Per innestare, il secondario si sposta al massimo di mezzo dentino; poi gira col rapporto giusto e nel verso giusto."""
    for sec in np.linspace(0, 360, 37):
        for k in MARCE:
            passo = 360 / (MOTI["retro"][2] if k == "R" else MOTI["denti_innesto"])
            assert abs(secondario(k, 50.0, sec) - sec) <= passo / 2 + 1e-9
    for k in "12345":
        assert finale(giro_folle(k, 360.0)) > 0, "avanti: le ruote girano come il motore"
    assert finale(secondario("R", 360.0, 94.0)) < -20, "retro: al contrario"


def test_presincronizzatori():
    """In folle rulli e palline stanno nella tacca del manicotto: spostandolo di poco li tocca. Innestando rientrano, le molle si accorciano e non arrivano a pacco."""
    f = montati(Stato())
    for k, dove in (("12", "manicotto_12"), ("34", "manicotto_sincronizzatore 34"), ("5", "manicotto_sincronizzatore 5")):
        for j in range(3):
            x = f[f"cursore_sincronizzatore 12 {j} sfera" if k == "12" else f"rullo_sincronizzatore {k} {j}"]
            for y in (-0.8, 0.8):
                assert (f[dove].translate([0, y, 0]) ^ x).volume() > 0.05, (k, j, "la tacca lo tiene")
            if k != "12":
                m = f[f"molla_sincronizzatore {k} {j}"]
                assert m.min_gap(x, 3) < 0.2 and m.min_gap(f["mozzo_34" if k == "34" else "mozzo_5"], 3) < 0.2
    s = MOTI["sincro"]
    assert rientro(0.0, "34") == pytest.approx(0, abs=1e-6) and rientro(4.0, "34") == s["scende"]
    q = Q["molla_sincronizzatore"]
    assert q["lunghezza"] - s["scende"] > q["spire"] * q["diametro_filo"], "non va a pacco"


def test_griglia_delle_marce():
    """1, 3 e 5 dalla stessa parte, 2, 4 e R dall'altra; 5 e R sulla stessa asta."""
    assert {VERSO[k] for k in "135"} == {1} and {VERSO[k] for k in "24R"} == {-1}
    assert ASTA["5"] == ASTA["R"] and MOTI["piani"]["1"] < MOTI["piani"]["3"] < MOTI["piani"]["5"]


def test_differenziale():
    """In curva: una ruota ferma, l'altra gira il doppio della corona, i satelliti ruotano e niente si tocca."""
    solo = ("planetario", "satellite", "perno_satelliti", "scatola_differenziale", "corona", "vite_corona")
    for g in (0.0, 13.0, 47.0, 90.0):
        assert urti(montati(Stato(sec=g * 55 / 16, ruote=(-2 * g, 0.0)), solo)) == {}
    st = Stato(sec=0.0)
    m = montati(st, solo)
    for i in (0, 1):
        g = orario(180 / 16, *DIFF)[:3]
        assert (m[f"planetario {i}"].transform(g) ^ m["satellite 0"]).volume() > 20, "denti conici in presa"


def tutto_attorno():
    """Avantreno completo, con i giunti interni e l'albero sinistro giusto (le prove dello sterzo usano solo il lato destro)."""
    import avantreno as A
    from freni import davanti
    from sterzo import centrali, lato, specchia
    m = {**A.monta(0), **A.minuteria(0), **A.gamba_a(0), **A.ruota_e_freno()} | lato(0)
    m |= {k + " sx": specchia(x) for k, x in m.items()}
    for sx in (False, True):
        s, lunga = A.tutto_di("semiasse_ant", None, sx), A.QS["lunghezza_sinistra" if sx else "lunghezza"]
        c = A.GIUNTO + [-32.0, -(lunga - 61 - A.QS["centro_giunto_ruota"] - 111.0), 0]
        base = [0, -A.SPALLAMENTO, 0]
        gira = A.ruota_attorno([0, 0, 1], A.verso(A.GIUNTO, c), [0, -A.QS["centro_giunto_ruota"], 0])
        fine = {"albero": A.sposta(s["albero"].copy().apply_transform(gira), base)}
        for k in ("interno", "gomma_cambio"):
            fine[k] = A.sposta(s[k], c - [0, 61 - lunga + 111.0, 0])
        if not sx:   # le semiassi si infilano al primo dente libero: a destra il planetario e' girato di mezzo dente conico
            fine["interno"].apply_transform(R(np.pi / 16, [0, 1, 0], c))
        for k, x in fine.items():
            m[f"semiasse {k}" + (" sx" if sx else "")] = specchia(x) if sx else x
    return {k: solido(x) for k, x in (m | centrali(0) | davanti()).items()}


def test_nell_auto(fermo):
    """Il cambio sta tra motore, semiassi, sterzo, traversa, freni e sospensioni senza toccare niente."""
    from motore import montati as motore
    from sterzo import P
    dentro = {k: x.translate(list(P["motore"])) for k, x in fermo.items()}
    vicini = tutto_attorno()
    assert sum(x.status() != manifold3d.Error.NoError for x in vicini.values()) == 0
    assert urti(dentro, vicini) == {}
    assert urti(fermo, motore(0.0)) == {}
    # Le semiassi trascinano: girate di mezzo dente non entrano nei planetari.
    c = [-DIFF[0], 0, DIFF[1]]
    for i, n in enumerate(("semiasse interno", "semiasse interno sx")):
        m = vicini[n].translate(list(-P["motore"])).transform(R(np.pi / 22, [0, 1, 0], c)[:3])
        assert (m ^ fermo[f"planetario {i}"]).volume() > 100
        assert (vicini[n].translate(list(-P["motore"])) ^ fermo[f"paraolio_semiasse {i}"]).volume() < 0.5


VITI = {"vite_spingidisco 0": "volano", "vite_campana 0": "blocco_motore", "vite_campana 1": "blocco_motore", "vite_campana 2": "blocco_motore", "vite_cambio 0": "campana_cambio", "vite_coperchio_quinta 0": "scatola_cambio",
        "vite_corona 0": "scatola_differenziale", "vite_telaio_forcelle 0": "scatola_cambio", "vite_supporto_cambio 0": "scatola_cambio", "tappo_cambio scarico": "scatola_cambio", "tappo_cambio carico": "scatola_cambio",
        "dado_quinta primario": "albero_primario", "dado_quinta secondario": "albero_secondario"}


@pytest.mark.parametrize("vite", VITI)
def test_filetti_in_presa(fermo, vite):
    from motore import montati as motore
    altro = fermo.get(VITI[vite]) or motore(0.0, (VITI[vite],))[VITI[vite]]
    asse = np.array(SEDI[vite]["base"][1])
    assert (fermo[vite].translate(asse * 0.4) ^ altro).volume() > 2


def test_si_apre(fermo):
    """Il cambio si allontana dal motore dritto; campana, differenziale e pacco degli alberi escono verso il motore senza impuntarsi."""
    from motore import montati as motore
    m = motore(0.0, ("blocco_motore", "volano", "albero_motore", "flangia_paraolio", "vite_volano", "motorino_avviamento", "coppa_olio"))
    fuori = lambda ids, y: {k: x.translate([0, y, 0]) for k, x in fermo.items() if k.startswith(ids)}  # noqa: E731
    cambio = [k for k in fermo if not k.startswith(("spingidisco", "vite_spingidisco", "disco_frizione", "vite_campana"))]
    fermi = m | {k: x for k, x in fermo.items() if k.startswith(("spingidisco", "vite_spingidisco", "disco_frizione"))}
    for y in (-5, -20, -60):
        assert urti({k: fermo[k].translate([0, y, 0]) for k in cambio}, fermi) == {}, y
    scatola = {"scatola_cambio": fermo["scatola_cambio"]}
    pacco = ("albero_primario", "albero_secondario", "ingranaggio_prima", "ingranaggio_seconda", "ingranaggio_terza", "ingranaggio_quarta", "ingranaggio_retro", "mozzo_12", "mozzo_34", "manicotto_12", "manicotto_sincronizzatore 34", "cursore_sincronizzatore", "rullo_sincronizzatore 34", "molla_sincronizzatore 34",
             "forcella_12", "forcella_34", "asta_5r", "telaio_forcelle", "leva_retro")
    for y in (3, 15, 40, 90, 160):
        assert urti(fuori(pacco, y), scatola) == {}, y
    resto = {k: x for k, x in fermo.items() if k.startswith(pacco) or k == "scatola_cambio"}
    for y in (3, 12, 40, 80):
        assert urti(fuori(("campana_cambio", "perno_retro"), y), {k: x for k, x in resto.items() if k != "ingranaggio_retro"}) == {}, y
        # Denti elicoidali: il differenziale esce girando un poco, come una vite.
        gira = orario(MOTI["avvitamento_corona"] * y, *DIFF)[:3]
        assert urti({k: x.transform(gira) for k, x in fuori(("corona_differenziale", "scatola_differenziale", "vite_corona"), y).items()}, resto) == {}, y


def test_scatti(fermo):
    """In folle e in marcia ogni sfera sta in fondo a una gola; a meta' strada sale e la molla si accorcia. Tolte le sfere, l'asta e' libera."""
    h = MOTI["scatto"]["gola"]
    assert alzata_sfera(0) == alzata_sfera(MOTI["corsa"]) == alzata_sfera(-MOTI["corsa"]) == pytest.approx(0) and alzata_sfera(4) == h
    solo = ("sfera", "molla_scatto", "tappo_scatto", "forcella_12", "forcella_34", "asta_5r", "scatola_cambio")
    for x in np.linspace(0, 1, 17):
        for k in ("1", "4", "R"):
            assert urti(montati(Stato(k, x), solo), soglia=0.05) == {}, (k, x)
    for k, asta in (("12", "forcella_12"), ("34", "forcella_34"), ("5r", "asta_5r")):
        palla, molla, grano = (fermo[f"{n} {k}"] for n in ("sfera_scatto", "molla_scatto", "tappo_scatto"))
        for v in (1, -1):       # spostando l'asta senza alzare la sfera si urta: quindi trattiene
            assert (fermo[asta].translate([0, 0.6 * v, 0]) ^ palla).volume() > 0.1, k
        assert (palla.translate([0, 0, 0.25]) ^ molla).volume() > 0.01 and (molla.translate([0, 0, 0.25]) ^ grano).volume() > 0.05
        assert (grano.translate([0, 0, 0.4]) ^ fermo["scatola_cambio"]).volume() > 2, "grano in presa"


def test_anelli_delle_semiassi(fermo):
    """L'anello sta nella gola della semiasse, dietro il planetario: tirandola esce solo se l'anello si stringe."""
    from sterzo import P
    vicini = tutto_attorno()
    for i, (n, v) in enumerate((("semiasse interno", 1), ("semiasse interno sx", -1))):
        s = vicini[n].translate(list(-P["motore"]))
        a, p = fermo[f"anello_semiasse {i}"], fermo[f"planetario {i}"]
        assert (a ^ s).volume() < 0.5 and (a ^ p).volume() < 0.5
        assert (a.translate([0, 0.4 * v, 0]) ^ p).volume() > 5, "batte sul planetario"
        assert (s.translate([0, 0.4 * v, 0]) ^ a).volume() > 5, "la semiasse tira l'anello"
        assert Q["anello_semiasse"]["diametro_esterno"] > 28.2


def test_sensore_di_velocita(fermo):
    """Tappo in presa nella scatola. Il sensore delle auto senza ABS arriva a un millimetro o due dai denti della corona, senza toccarli."""
    asse = np.array(SEDI["sensore_velocita"]["base"][1])
    assert (fermo["sensore_velocita"].translate(list(asse * 0.4)) ^ fermo["scatola_cambio"]).volume() > 2
    s = solidi(S["sensore_velocita"], "sensore")
    m = solido(insieme(s, *s)).transform(np.array(__import__("motore").sede(SEDI["sensore_velocita"]))[:3])
    for g in (0.0, 3.0):
        corona = montati(Stato(sec=g * 3.4375), ("corona_differenziale",))["corona_differenziale"]
        assert (m ^ corona).volume() == 0 and (m ^ fermo["scatola_cambio"]).volume() < 0.5
    assert (m.translate(list(-asse * 2.5)) ^ corona).volume() > 1


def test_quote_condivise():
    assert Q["disco_frizione"]["denti"] == 20 and Q["planetario"]["denti_semiasse"] == scheda("semiasse_ant")["quote"]["denti_cambio"]["valore"]
    assert Q["paraolio_semiasse"]["diametro_interno"] == scheda("semiasse_ant")["quote"]["diametro_collo_cambio"]["valore"]
    for k, albero in (("primario", "albero_primario"), ("secondario", "albero_secondario")):
        assert Q["cuscinetto_" + k]["diametro_interno"] == Q[albero]["diametro_cuscinetti"]
    assert Q["cuscinetto_differenziale"]["diametro_interno"] == Q["scatola_differenziale"]["diametro_perni"]
    assert Q["disco_frizione"]["diametro"] < Q["spingidisco"]["diametro_piatto"] and T([0, 1, 0])[1, 3] == 1


def test_massa():
    """33 kg di catalogo per il C514 a cinque marce. Il modello non ha nervature e alleggerimenti veri: si accetta un quarto di scarto."""
    kg = {}
    for v in SEDI.values():
        i = v["id"]
        if S[i]["gruppo"] == "cambio" and i not in ("supporto_cambio", "vite_supporto_cambio", "vite_campana"):
            kg[i] = kg.get(i, 0) + sum(_manifold(i, k).volume() for k in corpi(i)) * S[i]["materiale"]["densita_kg_m3"] / 1e9
    print({k: round(x, 2) for k, x in sorted(kg.items(), key=lambda x: -x[1])}, "totale", round(sum(kg.values()), 1))
    assert sum(kg.values()) == pytest.approx(33, rel=0.25)
