"""Pedale, servofreno, pompa, ABS, tubi, flessibili posteriori e freno a mano: quote, accoppiamenti e nessun contatto in tutta l'auto."""
import numpy as np
import pytest
import avantreno as A
from freni import servo_premuto, CENTRALI, IDS, POMPA, POST, QI, S, SERVO, bezier, davanti, dietro, freno_a_mano, pezzi, raggio_minimo
from misure import compenetrazione, scheda, solidi
from sterzo import P, centrali, lato, specchia
from test_avantreno import urti

A_TERRA = 4.1


def sp(m, *d):
    return m.copy().apply_translation(d)


@pytest.fixture(scope="module")
def imp():
    return davanti()


@pytest.fixture(scope="module")
def mano():
    return freno_a_mano()


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    doppi = {"tubo_freno_post": {"zinco": 2}, "tubi_freno": {"raccordi_pompa": 2, "raccordi": 8}}.get(id_, {})
    for v in S[id_]["varianti"]:
        for n, m in solidi(S[id_], v).items():
            assert m.is_watertight and m.volume > 0 and len(m.split()) == doppi.get(n, 1), (v, n)


def test_quote():
    p = pezzi("pompa_freni")["pistone_a"]
    assert p.extents[1] == pytest.approx(QI["pompa_freni"]["diametro_pistone"], abs=0.05)
    s = pezzi("servofreno")["guscio"]
    assert s.extents[1] == pytest.approx(QI["servofreno"]["diametro_esterno"] + 6, abs=0.3)
    assert QI["servofreno"]["diametro_nominale"] == pytest.approx(9 * 25.4) and s.extents[1] > QI["servofreno"]["diametro_nominale"]
    f = solidi(S["tubo_freno_post"], "nuovo")
    assert f["zinco"].extents[1] == pytest.approx(QI["tubo_freno_post"]["lunghezza_totale"], abs=0.05)
    r = scheda("raccordo_tubo_freno_ant")["quote"]
    assert QI["tubi_freno"]["diametro"] == r["diametro_tubo_rigido"]["valore"]


@pytest.mark.parametrize("variante,totale,guaina", [("destro", "lunghezza", "lunghezza_guaina"), ("sinistro", "lunghezza_sinistra", "lunghezza_guaina_sinistra")])
def test_lunghezza_dei_cavi(variante, totale, guaina):
    """Volume diviso sezione = lunghezza. Si somma il pezzo gia' modellato dentro il freno."""
    q = QI["cavo_freno_mano"]
    c, d = solidi(S["cavo_freno_mano"], variante), solidi(scheda("cavo_freno_mano_post"), "nuovo")
    sezione = lambda r, lati: lati / 2 * np.sin(2 * np.pi / lati) * r ** 2  # noqa: E731
    fuori = c["guaina"].volume / sezione(q["diametro_guaina"] / 2, 16)
    dentro = d["gomma"].volume / (sezione(4.5, 24) - sezione(1.55, 16))
    assert fuori + dentro == pytest.approx(q[guaina], rel=0.015)
    fune = c["fune"].volume / sezione(q["diametro_fune"] / 2, 12)
    nuda = d["fune"].volume / sezione(1.5, 12) - dentro
    assert fuori + dentro + fune + nuda == pytest.approx(q[totale], rel=0.02)


def test_davanti(imp):
    assert urti(imp, imp) == {}


@pytest.mark.parametrize("n", [1])
def test_varianti(n):
    t = davanti(n)
    assert urti(t, t) == {}


def test_col_resto_davanti(imp):
    from avantreno import ruota_e_freno
    m = {**A.monta(0), **A.minuteria(0), **A.gamba_a(0), **ruota_e_freno()}
    m |= {k + " sx": specchia(x) for k, x in m.items()}
    m |= centrali(0) | lato(0) | {k + " sx": specchia(x) for k, x in lato(0).items()}
    assert urti(imp, m) == {}


def test_freno_a_mano(mano, imp):
    assert urti(mano, mano) == {} and urti(mano, imp) == {}


@pytest.mark.parametrize("gradi", [0.0, A_TERRA])
def test_dietro(gradi, imp, mano):
    d = dietro(gradi)
    assert urti(mano, d) == {} and urti(imp, d) == {}
    assert urti({k: m for k, m in d.items() if k.startswith("tubo assale")}, d) == {}


@pytest.mark.parametrize("gradi", [-14.0, 0.0, A_TERRA])
def test_flessibile_posteriore(gradi):
    """Segue l'assale senza tirare e senza strozzarsi, anche con l'assale tutto abbassato."""
    linea, tensione = bezier(gradi)
    r = raggio_minimo(linea)
    print(f"{gradi}: tensione {tensione:.2f}, raggio minimo {r:.0f} mm")
    assert tensione < 0.95 and r > 24
    mezzo = QI["tubo_freno_post"]["diametro_esterno"] / 2
    import trimesh
    for k, m in dietro(gradi).items():
        if k.endswith(" sx") or k.startswith(("tubo assale", "raccordo")) or (m.bounds[0] > (linea + POST).max(0) + 20).any() or (m.bounds[1] < (linea + POST).min(0) - 20).any():
            continue
        assert trimesh.proximity.signed_distance(m, (linea + POST)[::6]).max() < -mezzo, k


def test_accoppiamenti(imp, mano):
    d = lambda n, *v: sp(imp[n], *v)  # noqa: E731
    for k in range(2):
        assert compenetrazione(d(f"dado pompa {k}", 0, 0, 0.4), imp["pompa alluminio"]) > 2, "dado contro la flangia"
        assert compenetrazione(d(f"dado pompa {k}", 0.4, 0, 0), imp["servofreno guscio"]) > 0.5, "in presa sul prigioniero"
    for k in range(4):
        assert compenetrazione(d(f"dado servo {k}", 0, 0, -0.4), imp["pedale supporto"]) > 2, "stringe la pedaliera"
        assert compenetrazione(d(f"dado servo {k}", 0.4, 0, 0), imp["servofreno guscio"]) > 0.5
    assert compenetrazione(d("pedale spinotto", 0, 0, -0.4), imp["servofreno asta"]) > 1 and compenetrazione(d("pedale spinotto", 0, 0, -0.4), imp["pedale braccio"]) > 0.5
    assert compenetrazione(d("servofreno puntale", 0, 0, -4.5), imp["pompa pistone_a"]) > 5, "il puntale arriva al pistone"
    assert compenetrazione(d("tubi raccordi_pompa", 0, 0, 0.4), imp["pompa alluminio"]) > 0.5 and compenetrazione(d("tubi raccordi", 0, 0, 0.4), imp["centralina alluminio"]) > 0.5
    assert compenetrazione(sp(mano["cavo destro fermacavo"], 0, 0, 0.6), mano["leva bilanciere"]) > 5, "il cavo tira il bilanciere"
    assert compenetrazione(sp(mano["leva registro"], 0, 0, -0.4), mano["leva bilanciere"]) > 5


def test_corsa_della_pompa():
    """Pistoni: 12 mm in frenata; con un circuito rotto il primo raggiunge il secondo e nessuno arriva al fondo."""
    a, b, c = (pezzi("pompa_freni")[k] for k in ("pistone_a", "pistone_b", "alluminio"))
    luce = a.bounds[0][2] - b.bounds[1][2]
    assert luce == pytest.approx(14.0, abs=0.05)
    corsa = QI["pompa_freni"]["corsa"]
    assert compenetrazione(sp(b, 0, 0, -corsa), c) < 0.5 and compenetrazione(sp(a, 0, 0, -corsa - luce), c) < 0.5
    q = QI["pedale_freno"]
    assert corsa * q["braccio_lungo"] / q["braccio_corto"] == pytest.approx(q["corsa"])


def test_circuiti_incrociati():
    """Ogni tubo arriva dove deve: dati del manuale Fiat, circuito incrociato a quattro canali."""
    t = pezzi("tubi_freno")
    fine = {"ant_dx": P["scocca_tubo_ant"], "post_dx": P["tubo_post_scocca"] + POST}
    for k, p in fine.items():
        for lato_, q in (("dx", p), ("sx", np.array([p[0], 2 * P["mezzeria"] - p[1], p[2]]))):
            n = k.replace("dx", lato_)
            assert np.linalg.norm(t[n].vertices - q, axis=1).min() < 60, n
    for k in ("mandata_a", "mandata_b"):
        v = t[k].vertices
        assert np.linalg.norm(v - (POMPA + [0, 27, -78]), axis=1).min() < 45 and np.linalg.norm(v - P["abs"], axis=1).min() < 70, k


def test_fascette(imp):
    """Quattro, sotto il pianale: ogni fascetta abbraccia i due tubi senza schiacciarli e il bottone sta nel suo foro."""
    from freni import FASCETTE
    assert len(FASCETTE) == S["fascetta_tubi_freno"]["quantita_per_auto"]
    pianale = solidi(scheda("pianale"), "nuovo")["vernice_scocca"]
    for k, p in enumerate(FASCETTE):
        f = imp[f"fascetta {k}"]
        for t in ("tubi post_sx", "tubi post_dx"):
            assert compenetrazione(f, imp[t]) < 0.5 and compenetrazione(sp(f, 0, 0.6, 0), imp[t]) + compenetrazione(sp(f, 0, -0.6, 0), imp[t]) > 2, (k, t)
        assert compenetrazione(f, pianale) < 0.5 and compenetrazione(sp(f, 1.5, 0, 0), pianale) > 2, k


def test_quote_condivise():
    assert SERVO[2] == P["servofreno"][2] and set(CENTRALI) <= set(IDS)
    q = scheda("cilindretto_post")["quote"]
    assert QI["tubo_freno_post"]["diametro_filetto"] == q["diametro_filetto_tubo"]["valore"] == QI["tubi_freno"]["diametro_filetto"] == QI["pompa_freni"]["diametro_filetto"]


@pytest.mark.parametrize("corsa", [0.0, 6.0, 12.0, 26.0])
def test_interno_del_servofreno(corsa):
    """Le due camere restano divise e niente si tocca, dal pedale su fino a un circuito rotto (26 mm)."""
    from cambio import solido
    from motore import urti as contatti
    m = {k: solido(x) for k, x in servo_premuto(corsa).items()}
    assert contatti(m) == {}
    assert corsa <= QI["servofreno"]["corsa_massima"]
    tocca = lambda a, b, dz: (m[a].translate([0, 0, dz]) ^ m[b]).volume()  # noqa: E731
    assert tocca("asta", "disco", -4.0) > 5 and tocca("disco", "puntale", -0.3) > 5, "l'asta spinge il disco, il disco il puntalino"
    assert tocca("molla", "piatto", 0.4) > 1 and tocca("molla", "guscio", -0.4) > 1, "la molla riporta indietro il piatto"
    assert tocca("membrana", "guscio", -2.5) > 5, "il bordo della membrana e' trattenuto"


def test_membrana_strappata():
    a, b = (pezzi("servofreno", n)["membrana"].volume for n in (0, 1))
    assert 100 < a - b < 4000


def test_tubo_di_depressione(imp):
    """Dal polmone alla valvola: gommino a cavallo della lamiera, tubo vuoto da un capo all'altro, curve larghe."""
    from cambio import solido
    from motore import montati as motore, urti as contatti
    mot = {k: m.translate(list(P["motore"])) for k, m in motore(0.0, ("collettore_aspirazione", "corpo_farfallato", "rampa_iniettori", "testata", "coperchio_punterie", "sensore_pressione")).items()}
    t = {k: solido(m) for k, m in imp.items() if k.startswith("tubo ")}
    assert len(t) == 4 and contatti(t, mot) == {}
    polmone = mot["collettore_aspirazione"]
    v = np.array([1, 0, -1]) / np.sqrt(2)
    assert (t["tubo attacco"].translate(list(v * 3.0)) ^ polmone).volume() > 5, "l'attacco abbraccia il bocchettone"
    guscio = solido(imp["servofreno guscio"])
    n = np.array([0, 0, 1.0])
    assert (t["tubo gommino"].translate(list(-n * 1.5)) ^ guscio).volume() > 5 and (t["tubo gommino"].translate(list(n * 3.0)) ^ guscio).volume() > 5
    q, g = QI["tubo_depressione"], imp["tubo gomma"]
    area = np.pi / 4 * (q["diametro_esterno"] ** 2 - q["diametro_interno"] ** 2)
    assert g.volume / area == pytest.approx(q["lunghezza"], rel=0.06)
