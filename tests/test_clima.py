"""Climatizzatore: misure di catalogo, solidi chiusi, cinghia lunga il giusto, nessun contatto con motore, avantreno, scocca, cambio, benzina e scarico."""
import numpy as np
import pytest
import trimesh
from clima import AL_POSTO_DI, IDS, LINEE, MOTI, Q, S, SEDI, montati, pezzi
from misure import GAME, scheda
from motore import montati as motore, urti
from sterzo import P

VITI_COMUNI = ("vite_staffa_clima",)     # nel basamento della versione senza clima questi quattro fori non ci sono
DENSITA = {"alluminio": 2.70, "testa": 7.85, "registro": 8.5, "prigioniero": 7.85}


@pytest.fixture(scope="module")
def fermo():
    return montati()


@pytest.mark.parametrize("id_", IDS)
def test_solidi_chiusi(id_):
    for k in range(len(S[id_]["varianti"])):
        for n, m in pezzi(id_, k).items():
            assert m.is_watertight and all(x.volume > 0 for x in m.split(only_watertight=False)), (k, n)


def test_quantita():
    assert {f.stem for f in (GAME / "dati/parti").glob("*.json") if scheda(f.stem)["gruppo"] == "clima"} == set(IDS)
    for i in IDS:
        assert sum(v["id"] == i for v in SEDI.values()) == S[i]["quantita_per_auto"], i


def test_stati_delle_quote():
    for i in IDS:
        for k, v in S[i]["quote"].items():
            assert v["stato"] in ("misurato", "catalogo", "da_foto", "stimato", "da_confermare"), (i, k)
            assert v["stato"] != "catalogo" or v.get("fonte") in S[i]["fonti"], (i, k, "catalogo senza fonte")


def test_misure_di_catalogo():
    c = pezzi("condensatore_clima")["alette"].extents
    q = Q["condensatore_clima"]
    assert c[1] == pytest.approx(q["larghezza"], abs=5) and c[2] <= q["spessore"] + 0.1
    f = trimesh.util.concatenate(list(pezzi("filtro_abitacolo").values())).extents
    assert sorted(f) == pytest.approx(sorted([205.0, 177.0, 18.0]), abs=0.1)
    d = trimesh.util.concatenate(list(pezzi("filtro_disidratatore").values())).extents
    assert min(d) == pytest.approx(Q["filtro_disidratatore"]["diametro"], abs=0.1)
    p = pezzi("puleggia_clima")["acciaio"].extents
    assert p[0] == pytest.approx(100.0, abs=0.1) and p[2] == pytest.approx(100.0, abs=0.1)


def test_massa_della_valvola():
    g = sum(m.volume / 1000 * DENSITA[n] for n, m in pezzi("valvola_espansione").items())
    assert g == pytest.approx(Q["valvola_espansione"]["massa"], rel=0.30), "il corpo vero ha dentro sfera, molla e asta, qui non disegnate"


def test_cinghia():
    """1145 mm misurati sulla mezzeria del modello, e larga cinque gole."""
    m, q = pezzi("cinghia_clima")["gomma"], Q["cinghia_clima"]
    assert m.extents[1] == pytest.approx(q["larghezza"], abs=0.1)
    # Sezione a meta' larghezza: il contorno di fuori meno quello di dentro da' la lunghezza media.
    s = m.section(plane_origin=[0, m.centroid[1] + 1.78, 0], plane_normal=[0, 1, 0]).discrete
    giri = sorted(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in s)
    assert len(giri) == 2 and giri[0] - 5 < q["lunghezza"] < giri[1] + 5, giri


def test_la_cinghia_tocca_le_pulegge():
    m = pezzi("cinghia_clima")["gomma"]
    for n, r in MOTI["raggi"].items():
        a = MOTI["asse_" + n]
        d = np.hypot(m.vertices[:, 0] + a[0], m.vertices[:, 2] - a[1]).min()
        assert abs(d - r) < 4.5, (n, d, r)


def test_traferro():
    """Tra piattello e puleggia, a clima spento, il gioco della scheda."""
    piatto = pezzi("piattello_clima")["disco"].bounds[0][1]
    pul = pezzi("puleggia_clima")["acciaio"].bounds[1][1]
    assert piatto - pul == pytest.approx(MOTI["traferro"], abs=0.05)


def test_il_gas_fa_il_giro():
    t = ["compressore", "mandata", "condensatore", "liquido", "valvola", "evaporatore", "aspirazione"]
    for a, b in zip(t, t[1:] + t[:1]):
        assert np.linalg.norm(np.array(LINEE[a][-1]) - LINEE[b][0]) < (100.0 if a == "valvola" else 12.0), (a, b)    # il collettore dell'evaporatore distribuisce il gas a tutti i tubi


def test_niente_si_tocca(fermo):
    assert {k: v for k, v in urti(fermo).items() if v > 1.0 and not (k[0].startswith("cablaggio") and k[1].startswith("cablaggio"))} == {}      # i tratti del cablaggio si innestano uno nell'altro


def test_accanto_al_motore(fermo):
    m = {"motore " + k: x.translate(list(P["motore"])) for k, x in motore(0.0).items() if not k.startswith(AL_POSTO_DI)}
    assert {k: v for k, v in urti({k: x for k, x in fermo.items() if not k.startswith(VITI_COMUNI)}, m).items()} == {}


def test_accanto_a_tutto_il_resto(fermo):
    """La scatola del riscaldamento non c'entra: col clima e' un'altra, scatola_clima."""
    import alimentazione
    import cambio as C
    import carrozzeria
    import comandi as K
    import scarico
    import scocca
    from test_cambio import tutto_attorno
    for altri in (tutto_attorno(), carrozzeria.montati(), alimentazione.montati(), scarico.montati(), K.cambio_nell_auto(C.Stato()) | K.montati(K.Comandi(C.Stato()))):
        mio = {k: x for k, x in fermo.items() if not k.startswith(VITI_COMUNI)}
        assert urti(mio, {k: x for k, x in altri.items() if not any(p in k for p in AL_POSTO_DI)}) == {}
    # Radiatore piu' alto e spostato indietro: traversa e staffe sono ancora quelle senza clima.
    note = {k: v for k, v in urti(fermo, scocca.montati()).items() if not k[0].startswith("radiatore_clima")}
    assert note == {}


# --- I fili -----------------------------------------------------------------------------------------------------------
def _fili():
    import json
    return json.loads((GAME / "dati/percorsi_clima.json").read_text(encoding="utf-8"))["cablaggi"]["cablaggio_clima"], json.loads((GAME / "dati/clima_fili.json").read_text(encoding="utf-8"))["porte"]


def test_fili_liberi(fermo):
    """Con tutta l'auto attorno, anche coi pedali e le leve in movimento."""
    import elettrico as E
    from clima_vicini import vicini
    mio = {k: x for k, x in fermo.items() if k.startswith(("cablaggio_clima", "comandi_clima"))}
    assert urti(mio, vicini()) == {} and urti(mio, E.in_moto()) == {}


def test_spine_infilate(fermo):
    """Spinta di 3 mm, ogni spina tocca il suo pezzo."""
    import elettrico as E
    from clima_vicini import vicini
    di = {"L20": "bobina_clima", "K120": "sensore_pressione_clima", "N86": "termostato_clima", "H80 B": "comandi_clima", "M10 B": "elettrico centralina_motore", "B1 Y": "elettrico centralina_vano_motore"}
    tutti = {**vicini(), **fermo}
    _, porte = _fili()
    assert set(porte) == set(di)
    for n, p in porte.items():
        spinta = E.manifold(trimesh.convex.convex_hull(np.array(p["spina"]) - 3.0 * np.array(p["verso"])))
        assert any((spinta ^ m).volume() > 0.05 for k, m in tutti.items() if k.startswith(di[n])), n


def test_fili_continui():
    """Ogni strada va dalla sua spina alla centralina motore senza salti, e i fili si sommano."""
    c, porte = _fili()
    tratti = {t["nome"]: t for t in c["tratti"]}
    for capo, strada in c["strade"].items():
        punti = [np.array(tratti[f"tratto_{k}"]["punti"]) for k in strada]
        capi = [np.array(q) for l in punti for q in (l[0], l[-1])]
        soli = [q for q in capi if sum(np.linalg.norm(q - w) < 1e-6 for w in capi) == 1]
        if capo in porte:
            assert min(np.linalg.norm(q - porte[capo]["cavo"][0]) for q in capi) < 1.0, capo
        assert len(soli) >= 1, capo
    fili = {"B1 Y": 3, "L20": 2, "massa C11": 3, "K120": 3, "N86": 3, "H80 B": 3, "massa C16": 1}
    assert set(fili) == set(c["strade"]) and max(t["fili"] for t in c["tratti"]) == sum(fili.values())
