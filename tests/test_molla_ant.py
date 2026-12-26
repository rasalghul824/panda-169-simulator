"""Misura molla e supporto superiore, e prova la gamba completa: montata, al banco e mentre esce dall'auto."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, con_forma, scheda, solidi
from test_montante_ant import AMM, GAMBA, QA, fissaggi, gamba, montante  # noqa: F401  (fixture)
from test_pinza_freno_ant import DISCO, sposta
from test_ruota_ant import CER, GOM, Y
from test_mozzo_ant import FACCIA, MOZZO
from test_supporto_pinza_ant import APPESA, SUPP, SUPP_VIA, pinza_montata, tutto

MOL, SUP, CUS, PIA, TAM, CUF, D27, D19, SCO, DUO = (scheda(i) for i in (
    "molla_ant", "supporto_ammortizzatore_ant", "cuscinetto_ammortizzatore_ant", "piattello_superiore_ant", "tampone_ant", "cuffia_ammortizzatore_ant",
    "dado_stelo_ant", "dado_duomo_ant", "scodellino_duomo_ant", "duomo_ant"))
QM, QS, QC, QP, QT, QF, Q19, QO = ({k: v["valore"] for k, v in d["quote"].items()} for d in (MOL, SUP, CUS, PIA, TAM, CUF, D19, DUO))
# Come GambaMolleggiata.monta.
FONDO = tutto(AMM, "nuovo").bounds[0][1]
SPALLA = FONDO + QA["lunghezza_estesa"] - QA["lunghezza_filetto"]
APPOGGIO = FONDO + QA["lunghezza_corpo"] - QA["distanza_piattello"] - 2.5
SU27, SU19 = 19.32, 34.36
NUOVI = {MOL["id"]: "nuova", CUF["id"]: "nuova"}


def peso(lunga):
    return (QM["lunghezza_libera"] - lunga) / (QM["lunghezza_libera"] - QM["lunghezza_banco"])


def molla(lunga=QM["lunghezza_montata"], variante="nuova"):
    return sposta(con_forma(MOL, variante, peso(lunga)), y=APPOGGIO)


def alto(d, variante=None, su=0.0):
    return sposta(tutto(d, variante or NUOVI.get(d["id"], "nuovo")), y=SPALLA + su)


def testa():
    return {"supporto": alto(SUP), "cuscinetto": alto(CUS), "piattello": alto(PIA)}


def completa(variante="nuovo"):
    """Tutti i pezzi della gamba, nel suo sistema."""
    return {"ammortizzatore": tutto(AMM, variante), "molla": molla(), **testa(), "tampone": alto(TAM), "cuffia": alto(CUF), "dado": alto(D27, su=SU27)}


def duomo():
    return {"duomo": alto(DUO), "scodellino": alto(SCO), "dado19": alto(D19, su=SU19)}


@pytest.mark.parametrize("d", [SUP, CUS, PIA, TAM, CUF, D27, D19, SCO, DUO], ids=lambda d: d["id"])
def test_solidi_chiusi(d):
    for v in d["varianti"]:
        s = solidi(d, v)
        for nome, m in s.items():
            assert m.is_watertight and m.volume > 0, (v, nome)
            assert nome == "sfere" or d is CUS or len(m.split()) == 1, (v, nome)
        nomi = list(s)
        for i, a in enumerate(nomi):
            for b in nomi[i + 1:]:
                assert compenetrazione(s[a], s[b]) < 0.5, (v, a, b)


@pytest.mark.parametrize("lunga", [QM["lunghezza_libera"], QM["lunghezza_montata"], QM["lunghezza_banco"]])
def test_molla(lunga):
    m = con_forma(MOL, "nuova", peso(lunga))
    assert m.is_watertight and len(m.split()) == 1
    assert m.extents[1] == pytest.approx(lunga, abs=0.1)
    assert m.extents[2] == pytest.approx(QM["diametro_esterno"], abs=1.0)
    # Le spire non si toccano: in ogni piano che passa per l'asse, i centri delle sezioni distano piu' di un filo.
    minimo = np.inf
    for a in np.radians(np.arange(3, 180, 12)):
        for c0 in (QM["inclinazione_asse"], 0):
            pezzi = m.section([np.sin(a), 0, np.cos(a)], [c0, 0, 0]).discrete
            c = np.array([q.mean(axis=0) for q in pezzi])
            minimo = min(minimo, (np.linalg.norm(c[:, None] - c[None], axis=2) + np.eye(len(c)) * 999).min())
    assert minimo > QM["diametro_filo"] + 0.5, f"spire a contatto a {lunga} mm"


def test_filo_resta_tondo():
    """La forma intermedia e' interpolata: il filo non deve schiacciarsi."""
    for lunga in (QM["lunghezza_montata"], 310):
        v = con_forma(MOL, "nuova", peso(lunga)).volume
        assert v == pytest.approx(con_forma(MOL, "nuova", 0).volume, rel=0.02)


def test_masse():
    kg = con_forma(MOL, "nuova", 0).volume * 7850e-9
    gomma, ferro = (solidi(SUP, "nuovo")[k].volume for k in ("gomma", "acciaio"))
    kit = solidi(TAM, "nuovo")["poliuretano"].volume * 500e-9 + solidi(TAM, "nuovo")["plastica"].volume * 950e-9 + tutto(CUF, "nuova").volume * 1200e-9
    print(f"molla {kg:.2f} kg, supporto {gomma * 1200e-9 + ferro * 7850e-9:.2f} kg, tampone e cuffia {kit * 1000:.0f} g")
    assert kg == pytest.approx(MOL["massa_catalogo_kg"][0], rel=0.1), "sezione e spire nominali"
    assert kit == pytest.approx(TAM["massa_catalogo_kg"][0], rel=0.35), "densita' tipiche"


def test_spinta_plausibile():
    """La molla deve portare il quarto anteriore dell'auto prima che lo stelo arrivi in fondo."""
    k = QM["modulo_taglio"] * QM["diametro_filo"] ** 4 / (8 * (QM["diametro_esterno"] - QM["diametro_filo"]) ** 3 * (QM["spire"] - 2 * QM["spire_appoggio"]))
    precarico = k * (QM["lunghezza_libera"] - QM["lunghezza_montata"])
    corsa = (2500 - precarico) / k  # circa 2500 N per ruota: 860 kg, 60% davanti
    print(f"rigidezza {k:.1f} N/mm, spinta a ruota sollevata {precarico:.0f} N, assetto a {corsa:.0f} mm di corsa")
    assert 1000 < precarico < 2300 and 20 < corsa < QA["lunghezza_estesa"] - QA["lunghezza_compressa"] - 40


def test_misure_di_catalogo():
    s = tutto(SUP, "nuovo")
    assert solidi(SUP, "nuovo")["gomma"].extents[1] == pytest.approx(QS["altezza"], abs=0.05)
    r = np.hypot(*tutto(CUS, "nuovo").vertices[:, [0, 2]].T)
    assert 2 * r.max() == pytest.approx(QC["diametro_esterno"], abs=0.05) and 2 * r.min() == pytest.approx(QC["diametro_interno"], abs=0.05)
    assert tutto(CUS, "nuovo").bounds[1][1] == pytest.approx(QC["altezza"], abs=0.05)
    assert tutto(PIA, "nuovo").extents[0] == pytest.approx(QP["diametro"], abs=0.05)
    f = tutto(CUF, "nuova")
    assert f.extents[1] == pytest.approx(QF["lunghezza"], abs=0.05) and f.extents[0] == pytest.approx(QF["diametro_esterno"], abs=0.1)
    assert solidi(TAM, "nuovo")["poliuretano"].extents[1] == pytest.approx(QT["lunghezza"], abs=0.05)
    assert 2 * np.hypot(*s.vertices[:, [0, 2]].T).min() == pytest.approx(QS["diametro_foro"], abs=0.05)


def test_gamba_montata():
    for insieme_ in (completa(), {**completa("trasudante"), "molla": molla(variante="spezzata"), "tampone": alto(TAM, "sbriciolato"), "cuffia": alto(CUF, "strappata")}):
        pezzi = {**insieme_, **duomo()}
        nomi = list(pezzi)
        for i, a in enumerate(nomi):
            for b in nomi[i + 1:]:
                assert compenetrazione(pezzi[a], pezzi[b]) < 0.5, (a, b)


def test_catena_della_spinta():
    """Molla, piattello, cuscinetto, dado: ogni pezzo spinto in su deve premere sul successivo."""
    g = completa()
    assert molla().bounds[1][1] == pytest.approx(SPALLA, abs=0.05), "la molla montata riempie lo spazio tra i piattelli"
    for sotto, sopra in (("molla", "piattello"), ("piattello", "cuscinetto"), ("cuscinetto", "dado"), ("supporto", "dado")):
        assert compenetrazione(sposta(g[sotto], y=0.6), g[sopra]) > 1, (sotto, sopra)
    d = duomo()
    assert compenetrazione(sposta(g["supporto"], y=0.3), d["duomo"]) > 5, "il supporto preme sotto il duomo"
    assert compenetrazione(sposta(d["scodellino"], y=-0.3), g["dado"]) > 1, "lo scodellino poggia sul dado da 27"
    assert d["scodellino"].bounds[1][0] > QO["diametro_foro"] / 2 + 5, "lo scodellino non passa dal foro"


def test_filetti_in_presa():
    g, d = completa(), duomo()
    for dado in (g["dado"], d["dado19"]):
        assert compenetrazione(g["ammortizzatore"], sposta(dado, x=0.4)) > 0.5
    assert g["ammortizzatore"].bounds[1][1] >= d["dado19"].bounds[1][1] - 0.5, "lo stelo riempie il dado da 19"


def test_la_molla_non_gira_oltre_il_fermo():
    m = molla()
    asse = [QM["inclinazione_asse"], 0, 0]
    urti = [compenetrazione(tutto(AMM, "nuovo"), m.copy().apply_transform(trimesh.transformations.rotation_matrix(np.radians(a), [0, 1, 0], asse))) for a in (-4, 4)]
    assert min(urti) < 0.5 and max(urti) > 5, "il fermo la blocca in un verso solo"


def test_al_banco():
    """Ordine di GambaMolleggiata: molla stretta, dado, testa, tampone con cuffia, molla rilasciata e tolta."""
    corpo, stretta = tutto(AMM, "nuovo"), molla(QM["lunghezza_banco"])
    assert stretta.bounds[1][1] < alto(PIA).bounds[0][1] - 10, "la molla stretta non tocca piu' il piattello"
    fermi = [corpo, stretta, alto(TAM), alto(CUF)]
    for nome, m in testa().items():
        for y in (0, 2, 5, 10, 20, 40, 75):
            for i, f in enumerate(fermi):
                assert compenetrazione(sposta(m, y=y), f) < 0.5, (nome, y, i)
    for m in (alto(TAM), alto(CUF)):
        for y in np.linspace(0, 200, 21):
            for f in (corpo, stretta):
                assert compenetrazione(sposta(m, y=y), f) < 0.5, y
    for y in np.linspace(0, 330, 23):
        assert compenetrazione(corpo, sposta(molla(QM["lunghezza_libera"]), y=y)) < 0.5, y


def uscita(v):
    """Come FrenoAnteriore.ammortizzatore_tolto."""
    t = min(v * 2, 1)
    giu = 2.5 * t + 57.5 * max(v * 2 - 1, 0)
    giro = trimesh.transformations.rotation_matrix(-np.radians(8) * t, [0, 0, 1], [0, SPALLA, 0])
    return GAMBA @ trimesh.transformations.translation_matrix([0, -giu, 0]) @ giro


def test_la_gamba_esce_dal_basso(montante, fissaggi):  # noqa: F811
    fermi = {"montante": montante, "disco": sposta(tutto(DISCO, "nuovo"), y=120), "mozzo": sposta(tutto(MOZZO, "nuovo"), y=FACCIA), "duomo": gamba(alto(DUO)),
             "pinza": sposta(pinza_montata("nuovo", "nuova", 75), *APPESA), "supporto": sposta(tutto(SUPP, "nuovo"), y=0.9, z=SUPP_VIA)}
    fermi |= {f"bullone{i}": sposta(b, z=-75) for i, b in enumerate(fissaggi[0])} | {f"dado{i}": sposta(d, z=50) for i, d in enumerate(fissaggi[1])}
    pezzi = completa()
    for v in np.linspace(0, 1, 21):
        for n, p in pezzi.items():
            q = p.copy().apply_transform(uscita(v))
            for f, m in fermi.items():
                if (n, f) == ("supporto", "duomo") and v <= 0.55:
                    q = q.copy().apply_translation([4, 0, 0])  # la gomma deve cedere di 4 mm al massimo mentre si inclina
                assert compenetrazione(q, m) < 0.5, (round(v, 2), n, f)


def test_ruota_libera():
    ruota = [sposta(m, y=Y) for m in solidi(CER, "nuovo").values()] + [sposta(tutto(GOM, "nuovo"), y=Y)]
    aria = np.inf
    for f in completa().values():
        p = trimesh.sample.sample_surface(gamba(f), 40000, seed=1)[0]
        for r in ruota:
            v = trimesh.sample.sample_surface(r, 40000, seed=2)[0]
            d, _ = trimesh.proximity.cKDTree(np.c_[np.hypot(v[:, 0], v[:, 2]), v[:, 1]]).query(np.c_[np.hypot(p[:, 0], p[:, 2]), p[:, 1]])
            aria = min(aria, d.min())
    print(f"aria minima tra ruota e gamba: {aria:.1f} mm")
    assert aria > 3
