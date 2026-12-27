"""Impianto elettrico: solidi, quote, nessun contatto con tutta l'auto (anche in movimento), cablaggi continui, schema coerente coi pezzi."""
import json

import manifold3d
import numpy as np
import pytest
import trimesh
import elettrico as E
from circuito import DATI as SCHEMA
from elettrico import CABLAGGI, IDS, MASSE, PORTE, SEDI, corpi, montati, vicini
from misure import GAME, scheda, solidi
from motore import urti
from sterzo import P, specchia

S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
CAVI = json.loads((GAME / "dati/percorsi_elettrici.json").read_text(encoding="utf-8"))["cablaggi"]
# Materiali che raccolgono piu' pezzetti uguali.
A_PARTI = {"viti", "lame", "spine", "prese", "segni", "lancette", "spie", "leve", "ossido", "occhielli", "tasti"}
# Pezzo filettato -> getto che lo porta, verso in cui si sfila (coordinate dell'auto).
AVVITATI = {"sensore_temperatura ottone": ("motore termostato", (-0.94, 0, 0.34)), "sensore_pressione vite": ("motore collettore_aspirazione", (-1, 0, 0)), "pressostato_olio acciaio": ("motore blocco_motore", (0, 0, 1)),
            "sensore_detonazione vite": ("motore blocco_motore", (0, 0, 1)), "interruttore_retromarcia ottone": ("cambio scatola_cambio", (0, 0, -1))}


def e_cavo(nome):
    return nome.split()[0] in CABLAGGI


@pytest.fixture(scope="module")
def tutto():
    return montati()


@pytest.fixture(scope="module")
def cavi(tutto):
    return {k: m for k, m in tutto.items() if e_cavo(k)}


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0, (v, n)
            assert n in A_PARTI or len(m.split()) == 1, (v, n)


def test_quantita():
    tutte = {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "elettrico"}
    assert tutte == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def ingombro(id_, *materiali):
    s = solidi(S[id_], list(S[id_]["varianti"])[0])
    b = np.array([s[m].bounds for m in (materiali or s)])
    return b[:, 1].max(0) - b[:, 0].min(0)


def test_quote():
    q = Q["batteria"]
    assert ingombro("batteria") == pytest.approx([q["altezza"], q["lunghezza"], q["larghezza"]], abs=0.2)
    for i in ("fusibile", "maxifusibile"):
        assert ingombro(i) == pytest.approx([Q[i]["larghezza"], Q[i]["altezza"], Q[i]["spessore"]], abs=0.05), i
    assert ingombro("rele", "base", "cappa") == pytest.approx([Q["rele"]["spessore"], Q["rele"]["altezza"] - 0.1, Q["rele"]["larghezza"]], abs=0.05)
    assert ingombro("centralina_motore", "cassa")[0] == pytest.approx(Q["centralina_motore"]["altezza"], abs=0.1)
    assert ingombro("centralina_vano_motore", "scatola")[2] == pytest.approx(Q["centralina_vano_motore"]["profondita"], abs=0.1)
    f = Q["faro_ant"]
    assert ingombro("faro_ant", "vetro")[:2] == pytest.approx([f["altezza"], f["larghezza"]], abs=4)
    f = Q["freccia_laterale"]
    assert ingombro("freccia_laterale", "lente")[[0, 2]] == pytest.approx([f["altezza"], f["larghezza"]], abs=0.2)
    for i in ("lampada_wy5w", "lampada_py21w", "lampada_p21w"):
        assert ingombro(i)[1] == pytest.approx(Q[i]["altezza"], abs=0.1), i
    p = Q["fanale_post"]
    assert ingombro("fanale_post", "scatola")[:2] == pytest.approx([p["altezza"], p["larghezza"]], abs=0.1)
    assert Q["morsetto_positivo"]["diametro_foro"] == q["polo_positivo"] > q["polo_negativo"] == Q["morsetto_negativo"]["diametro_foro"], "i due morsetti non si scambiano"


def test_nessun_contatto(tutto):
    diversi = lambda u: {k: v for k, v in u.items() if k[0].split()[0] != k[1].split()[0] or not e_cavo(k[0])}  # noqa: E731
    assert diversi(urti(tutto)) == {}, "tra loro"
    assert urti(tutto, vicini()) == {}


def test_varianti_senza_contatti():
    m = montati(1, senza=CABLAGGI)
    assert urti(m) == {} and urti(m, vicini()) == {}


def test_col_tergicristallo():
    """Fili, motorino e pompa non toccano la tiranteria e il serbatoio, neanche mentre gira."""
    from tergi import montati as tergi, motorino
    m = montati(senza=("motorino_tergicristallo",))
    for g in (0.0, 0.25, 0.5, 0.75):
        assert urti(m, tergi(giro=g) | motorino(g)) == {}, g


def test_spine_infilate(cavi):
    """Ogni spina tocca il suo pezzo se la si spinge di 3 mm."""
    from abitacolo import montati as abitacolo
    fermi = montati(senza=CABLAGGI) | vicini() | abitacolo(("porte", "interni"))
    aspettano = {"K70 dx", "K70 sx"}            # i cavi ABS davanti li stende il gioco
    for n, p in PORTE.items():
        if n in aspettano:
            continue
        spinta = E.manifold(trimesh.convex.convex_hull(np.array(p["spina"]) - 3.0 * np.array(p["verso"])))
        assert any((spinta ^ m).volume() > 0.05 for m in fermi.values()), n


# --- Sensori nei getti ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("pezzo", AVVITATI)
def test_filetti_in_presa(tutto, pezzo):
    """Tirato di 0,4 mm senza girare, il filetto si aggancia alle creste del foro."""
    getto, v = AVVITATI[pezzo]
    assert (tutto[pezzo].translate([0.4 * c for c in v]) ^ vicini()[getto]).volume() > 2


def cilindro(p, v, da, a, r):
    t = trimesh.geometry.align_vectors([0, 0, 1], v)
    t[:3, 3] = np.array(p) + np.array(v) * da
    return manifold3d.Manifold.cylinder(a - da, r, r, 48).transform(t[:3])


def auto(u, y, z):
    """Dal sistema del motore (altezza, y, indietro) a quello dell'auto."""
    return np.array([-u, y, z]) + P["motore"]


def test_fori_aperti_dove_serve():
    """Acqua, aria e pallina passano; il pressostato si affaccia sul condotto dell'olio; quello della detonazione e' un foro cieco, e dietro resta ghisa prima della camicia d'acqua."""
    v = np.array([-0.94, 0, 0.34]) / np.hypot(0.94, 0.34)
    k36 = np.array([-251.6, -191.0, 38.0]) + P["motore"] + v * 7
    assert (cilindro(k36, v, -20, 1, 4.1) ^ vicini()["motore termostato"]).volume() < 0.5, "il bulbo arriva nell'acqua"
    k43 = np.array(auto(338.59, -50, 138))
    assert (cilindro(k43, [-1, 0, 0], -30, 1, 5.5) ^ vicini()["motore collettore_aspirazione"]).volume() < 0.5, "il becco arriva nel polmone"
    i20 = np.array([4.0, -438.0, -54.0]) + P["motore"]
    assert (cilindro(i20, [0, 0, -1], -15, 1, 4) ^ vicini()["cambio scatola_cambio"]).volume() < 0.5, "la pallina sporge nel cambio"
    blocco = vicini()["motore blocco_motore"]
    muro = cilindro(auto(142, -122, 71), [0, 0, 1], -18.8, -15.3, 6)
    assert (muro ^ blocco).volume() == pytest.approx(muro.volume(), rel=0.01), "restano almeno 3,5 mm di ghisa"
    assert (cilindro(auto(142, 39, 71), [0, 0, 1], -14.5, -9, 1.5) ^ blocco).volume() < 0.5, "il pressostato sente l'olio del canale"


def test_aria_del_minimo(tutto):
    """A farfalla chiusa l'aria ha un'altra strada: dal condotto alla camera dell'attuatore e di nuovo nel condotto."""
    corpo = vicini()["motore corpo_farfallato"]
    # Il corpo sta in piedi: canali verso l'alto del pezzo coricato = all'indietro, camera verso il cambio. Stessa rotazione di blender/motore.py.
    f = np.array(auto(338.6 + 1.09, -116, 138))                     # centro della faccia sul polmone
    polmone = np.array([-301.09, -112, 138])

    def dritto(u, y, z):
        d = np.array([-u, y, z]) - polmone
        return f + np.array([d[1], -d[2], -d[0]])
    canali = [cilindro(dritto(304, -137 + d, 152), [0, 0, 1], 0, 33, 2.2) for d in (-5.5, 5.5)]
    camera = cilindro(dritto(337, -137, 166), [0, -1, 0], -16.8, -14.2, 6.0)
    for m in [*canali, camera]:
        assert (m ^ corpo).volume() < 0.5
    for m in canali:
        assert (m ^ camera).volume() > 5, "il canale sbocca nella camera"
    assert (tutto["attuatore_minimo punta"] ^ camera.translate([0, -3, 0])).volume() > 20, "la punta sta nella camera"


def test_sonda_a_valle():
    """Avvitata nel tubo dopo il catalizzatore, con la punta nei gas e il cavo lungo quanto dice il catalogo."""
    from motore import SEDI as DEL_MOTORE
    assert "sonda_valle" in DEL_MOTORE
    s, q = solidi(scheda("sonda_valle"), "nuova"), scheda("sonda_valle")["quote"]
    scarico = vicini()["motore collettore_scarico"]
    corpo = E.manifold(s["acciaio"]).translate(list(P["motore"]))
    v = np.array([-0.2, -1, 0]) / np.hypot(0.2, 1)
    assert (corpo ^ scarico).volume() < 0.5 and (corpo.translate(list(v * 0.4)) ^ scarico).volume() > 2, "filetto in presa"
    punta = s["punta"].vertices
    assert np.ptp(punta @ v) > 8 and punta[:, 0].max() < 0, "punta sopra la flangia, nel tubo d'uscita"
    lungo = s["cavo"].volume / (16 / 2 * np.sin(2 * np.pi / 16) * 2.8 ** 2) + 14
    assert lungo == pytest.approx(q["lunghezza_cavo"]["valore"], abs=2)


def test_batteria_a_sinistra(tutto):
    """Lato guidatore, sopra il cambio, coi fusibili accanto (visto sull'auto dell'utente)."""
    b, f = tutto["batteria cassa"].bounding_box(), tutto["centralina_vano_motore scatola"].bounding_box()
    assert b[4] < -678 and f[4] < -678
    assert 0 < b[2] - f[5] < 80


def test_frecce_nelle_loro_sedi(tutto):
    """Le laterali sono incastrate nel parafango; le lampade stanno dietro la loro lente e dentro il portalampada."""
    for l, s in (("destro", 1), ("sinistro", -1)):
        a = l[:-1] + "a"
        lente = tutto[f"freccia_laterale {l} lente"]
        pelle = vicini()[f"carrozzeria parafango_ant {l} carrozzeria"]
        assert (lente.translate([0, -1.5 * s, 0]) ^ pelle).volume() > 50, "si appoggia alla lamiera"
        assert (tutto[f"lampada_wy5w {a} vetro"] ^ tutto[f"freccia_laterale {l} corpo"].hull()).volume() > 500
        for dove, chi, verso in (("dietro", f"fanale_post {l} freccia", 1), ("davanti", f"faro_ant {l} freccia", -1)):
            b = tutto[f"lampada_py21w {dove} {a} vetro"].bounding_box()
            f = tutto[chi].bounding_box()
            assert f[0] < (b[0] + b[3]) / 2 < f[3] and f[1] < (b[1] + b[4]) / 2 < f[4], (dove, l)
            assert (f[2] + f[5] - b[2] - b[5]) * verso > 0, (dove, l, "la lente e' davanti alla lampada")


def test_in_moto(tutto):
    """Pedali a fondo, tutte le marce, freno a mano tirato."""
    assert urti(E.in_moto(), tutto) == {}


@pytest.mark.parametrize("corsa", (-60.0, 60.0))
def test_sterzata(tutto, corsa):
    from sterzo import centrali, lato
    m = {**lato(corsa), **{k + " sx": specchia(x) for k, x in lato(-corsa).items()}, **{k: x for k, x in centrali(corsa).items() if "centralina" not in k}}
    m = {k: E.manifold(x) for k, x in m.items()}
    urtati = {k: v for k, v in urti({k: x for k, x in m.items() if x.status().name == "NoError"}, tutto).items()}
    assert urtati == {}


# --- Cablaggi ---------------------------------------------------------------------------------------------------------
def test_ogni_connettore_ha_un_cavo():
    usate = [p for c in CAVI.values() for p in c["porte"]]
    assert sorted(usate) == sorted(PORTE), "una spina per porta, nessuna dimenticata"
    assert sorted(m for c in CAVI.values() for m in c["masse"]) == sorted(MASSE)


@pytest.mark.parametrize("nome", CABLAGGI)
def test_cavi_continui(nome):
    """Dalla spina alla sorgente i tratti si toccano, e verso la sorgente i fili non diminuiscono mai."""
    c = CAVI[nome]
    linee = [np.array(t["punti"]) for t in c["tratti"]]
    for capo, strada in c["strade"].items():
        fine = capo_di(c["sorgente"])
        qui, resta, fili = capo_di(capo), set(strada), 0
        while resta:
            k = min(resta, key=lambda i: min(np.linalg.norm(linee[i][j] - qui) for j in (0, -1)))
            d = [np.linalg.norm(linee[k][j] - qui) for j in (0, -1)]
            assert min(d) < 0.05, (capo, k)
            qui = linee[k][-1 if d[0] < d[1] else 0]
            assert c["tratti"][k]["fili"] >= fili, (capo, k)
            fili = c["tratti"][k]["fili"]
            resta.remove(k)
        assert np.linalg.norm(qui - fine) < 0.05, capo
    assert sum(np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l in linee) == pytest.approx(c["lunghezza"], abs=1)


def capo_di(n):
    if n in PORTE:
        return np.array(PORTE[n]["cavo"][0])
    return np.array(MASSE[n[6:]]["cavo"][0] if n.startswith("massa ") else E.DATI["capi"][n][0])


@pytest.mark.parametrize("nome", CABLAGGI)
def test_grossezza(nome):
    """Il modello e' grosso quanto dicono i dati: volume del tratto diviso lunghezza."""
    s = solidi(S[nome], "nuovo")
    for t in CAVI[nome]["tratti"]:
        l, r = np.linalg.norm(np.diff(np.array(t["punti"]), axis=0), axis=1).sum(), t["raggio"]
        if l > 60:
            assert np.sqrt(s[t["nome"]].volume / l / np.pi) == pytest.approx(r, rel=0.06), t["nome"]


# --- Schema -----------------------------------------------------------------------------------------------------------
def test_schema_e_pezzi():
    """Ogni simbolo che nomina un pezzo lo nomina giusto, i fusibili hanno gli stessi ampere, le tavole accendono rami veri."""
    altri = {v["nome"] for v in json.loads((GAME / "dati/motore.json").read_text(encoding="utf-8"))["sedi"]} | {"centralina_abs", "piantone_sterzo", "elettroventola", "pompa_benzina", "valvola_vapori", "interruttore_inerziale", "ventola_abitacolo", "resistenza_ventola", "comandi_riscaldatore"}
    altri |= {v["nome"] for g in ("carrozzeria", "porte", "interni", "plancia", "clima") for v in json.loads((GAME / f"dati/{g}.json").read_text(encoding="utf-8"))["sedi"]}
    for i, d in SCHEMA["elementi"].items():
        assert "pezzo" not in d or d["pezzo"] in set(SEDI) | altri, i
        if d["tipo"] == "fusibile":
            assert SEDI[f"fusibile {i}"]["ampere"] == d["ampere"], i
        if d["tipo"] == "rele" and i.startswith("T"):
            assert f"rele {i}" in SEDI
    usati = {x for t in SCHEMA["tavole"] for r in t["rami"] for x in r.split()[1::2]} | {x for t in SCHEMA["tavole"] for x in t.get("segnali", [])}
    assert usati == set(SCHEMA["elementi"])
    for t in SCHEMA["tavole"]:
        for cavo, capi in t["cablaggi"].items():
            assert capi == "tutti" or set(capi) <= set(CAVI[cavo]["strade"]) | {CAVI[cavo]["sorgente"]}, (t["id"], cavo)


def test_corpi_in_memoria():
    assert corpi("fusibile") is corpi("fusibile")


def test_lampade_dei_fanali(tutto):
    """Retronebbia solo a sinistra, retromarcia solo a destra: ogni lampada dentro il suo fanale, dietro la lente."""
    for n, l in (("retronebbia", "sinistro"), ("retromarcia", "destro")):
        v = tutto[f"lampada_p21w {n} vetro"]
        dentro = tutto[f"fanale_post {l} scatola"].hull()
        assert (v ^ dentro).volume() > 0.5 * v.volume(), n
