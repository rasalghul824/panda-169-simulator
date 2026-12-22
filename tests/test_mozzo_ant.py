"""Misura mozzo, cuscinetto e viti del disco, e li prova montati con disco e supporto."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, insieme, scheda, solidi
from test_pinza_freno_ant import DISCO, sposta
from test_supporto_pinza_ant import SUPP, pastiglie, pinza_montata, tutto, uscita, montaggio

MOZZO, CUSC, SPINA, CORTA = (scheda(i) for i in ("mozzo_ant", "cuscinetto_ruota_ant", "vite_spina_disco_ant", "vite_disco_ant"))
QM, QC, QS, QD = ({k: v["valore"] for k, v in d["quote"].items()} for d in (MOZZO, CUSC, SPINA, DISCO))
FACCIA = QD["altezza_totale"] - QD["spessore_flangia"]
CENTRO = -31.5  # come FrenoAnteriore.CENTRO_CUSCINETTO
R = QM["interasse_fori"] / 2
FORI = [(R * np.cos(a), -R * np.sin(a)) for a in np.radians([45, 225])]


@pytest.fixture(scope="module")
def mozzo():
    return insieme(solidi(MOZZO, "nuovo"), "tornito", "lavorato")


@pytest.mark.parametrize("d", [MOZZO, SPINA, CORTA], ids=lambda d: d["id"])
def test_solidi_chiusi_e_in_un_pezzo(d):
    for v in d["varianti"]:
        m = tutto(d, v)
        assert m.is_watertight and m.volume > 0 and len(m.split()) == 1


def test_cuscinetto_chiuso_e_completo():
    for v in CUSC["varianti"]:
        for nome, m in solidi(CUSC, v).items():
            assert m.is_watertight and m.volume > 0, (v, nome)
    s = solidi(CUSC, "nuovo")
    assert len(s["sfere"].split()) == 2 * QC["sfere_per_corona"]
    assert len(s["acciaio"].split()) == 3
    nomi = list(s)
    for i, a in enumerate(nomi):
        for b in nomi[i + 1:]:
            assert compenetrazione(s[a], s[b]) < 0.5, (a, b)


def test_le_sfere_non_si_toccano():
    c = np.array([m.centroid for m in solidi(CUSC, "nuovo")["sfere"].split()])
    d = np.linalg.norm(c[:, None] - c[None], axis=2) + np.eye(len(c)) * 99
    assert d.min() > QC["diametro_sfere"] + 0.2


def test_misure_mozzo(mozzo):
    assert mozzo.extents == pytest.approx([QM["diametro_flangia"], QM["altezza_totale"], QM["diametro_flangia"]], abs=0.05)
    p = mozzo.section([0, 1, 0], [0, -30, 0]).vertices
    r = np.hypot(p[:, 0], p[:, 2])
    assert 2 * r.max() == pytest.approx(QM["diametro_sede_cuscinetto"], abs=0.05)
    a = np.linspace(0, 2 * np.pi, 3600, endpoint=False) + 1e-4
    rm = (QM["diametro_scanalato_max"] + QM["diametro_scanalato_min"]) / 4
    pieno = mozzo.contains(np.c_[rm * np.cos(a), np.full(3600, -30.3), rm * np.sin(a)])
    assert np.count_nonzero(pieno & ~np.roll(pieno, 1)) == QM["denti"]


def test_masse(mozzo):
    kg = mozzo.volume * 7850e-9
    kc = sum(m.volume for n, m in solidi(CUSC, "nuovo").items() if n in ("acciaio", "sfere")) * 7810e-9
    print(f"massa mozzo: {kg:.3f} kg, cuscinetto: {kc:.3f} kg")
    assert MOZZO["massa_catalogo_kg"][0] * 0.93 <= kg <= MOZZO["massa_catalogo_kg"][1]
    assert CUSC["massa_catalogo_kg"][0] * 0.95 <= kc <= CUSC["massa_catalogo_kg"][1]


@pytest.mark.parametrize("sd", ["nuovo", "usurato"])
def test_montato(mozzo, sd):
    m = sposta(mozzo, y=FACCIA)
    disco, supp = tutto(DISCO, sd), tutto(SUPP, "nuovo")
    cusc = [sposta(x, y=FACCIA + CENTRO) for x in solidi(CUSC, "nuovo").values()]
    viti = [sposta(tutto(d, "nuova"), x=x, y=QD["altezza_totale"], z=z) for d, (x, z) in zip((SPINA, CORTA), FORI)]
    for a, altri in ((m, [disco, supp, *cusc, *viti]), (disco, [*viti, *cusc]), (supp, cusc)):
        for b in altri:
            assert compenetrazione(a, b) < 0.5
    # Filetti davvero in presa: le viti, spostate di lato, urtano il mozzo.
    for v in viti:
        assert compenetrazione(m, sposta(v, x=0.4)) > 0.5
        assert -10 < v.bounds[0][1] - FACCIA < -6, "la vite entra ma non sporge dietro la flangia"


def test_il_disco_e_centrato(mozzo):
    m = sposta(mozzo, y=FACCIA)
    for d in ((0.3, 0), (0, 0.3), (-0.3, 0)):
        assert compenetrazione(m, sposta(tutto(DISCO, "nuovo"), x=d[0], z=d[1])) > 0.5


def test_spallamento_spinge_solo_l_anello_interno(mozzo):
    """La faccia che preme deve toccare l'anello interno e non quello esterno."""
    c = solidi(CUSC, "nuovo")["acciaio"]
    giu = sposta(mozzo, y=-CENTRO - 0.2)
    r = trimesh.boolean.intersection([giu, sposta(c, y=0.05)], engine="manifold")
    assert r.volume > 5
    assert np.hypot(r.vertices[:, 0], r.vertices[:, 2]).max() < 25


@pytest.mark.parametrize("sd,sp", [("nuovo", "nuova"), ("usurato", "usurata")])
def test_il_disco_si_sfila(mozzo, sd, sp):
    disco = tutto(DISCO, sd)
    lega = dict(x=-32, z=-74)
    ostacoli = [sposta(mozzo, y=FACCIA), sposta(tutto(SUPP, "nuovo"), **lega), sposta(pinza_montata(sd, sp, 75), **lega)]
    for i, p in enumerate(pastiglie(sd, sp)):
        ostacoli.append(sposta(p, *uscita(3, montaggio(sd, sp)[0])) if i % 2 == 0 else sposta(p, y=50, z=-90))
    for y in np.linspace(1, 120, 24):
        for i, o in enumerate(ostacoli):
            assert compenetrazione(sposta(disco, y=y), o) < 0.5, f"disco a {y:.0f} mm, ostacolo {i}"
