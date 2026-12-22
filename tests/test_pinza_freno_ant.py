"""Misura pinza, pistoncino e perno, e li prova montati con disco e pastiglie."""
import numpy as np
import pytest
import trimesh
from misure import compenetrazione, insieme, scheda, solidi

PINZA, PIST, PERNO = (scheda(i) for i in ("pinza_freno_ant", "pistoncino_freno_ant", "perno_guida_pinza_ant"))
PAST, DISCO = scheda("pastiglia_freno_ant"), scheda("disco_freno_ant")


def quote(d):
    return {k: v["valore"] for k, v in d["quote"].items()}


Q, QP, QG, QPA, QD = (quote(d) for d in (PINZA, PIST, PERNO, PAST, DISCO))
GOLA = Q["apertura_gola"]


@pytest.fixture(scope="module")
def pinza():
    s = solidi(PINZA, "nuova")
    return insieme(s, "fusione", "lavorato"), s


@pytest.fixture(scope="module")
def pistoncino():
    return solidi(PIST, "nuovo")["cromo"]


@pytest.fixture(scope="module")
def perno():
    return solidi(PERNO, "nuovo")["zinco"]


def test_solidi_chiusi(pinza, pistoncino, perno):
    corpo, s = pinza
    for m in (corpo, s["gomma"], s["zinco"], pistoncino, perno):
        assert m.is_watertight and m.volume > 0
    assert len(corpo.split()) == 1


def colpi(m, origine, verso):
    """Distanze delle superfici incontrate da un raggio, in ordine."""
    p = m.ray.intersects_location([origine], [verso])[0]
    return np.sort((p - origine) @ np.array(verso, float))


def test_apertura_gola(pinza):
    # Y di Godot = asse del pistoncino; -Z = verso l'esterno del disco.
    for x in (-28, 28):
        assert colpi(pinza[0], [x, 5, 5], [0, 1, 0])[0] + 5 == pytest.approx(GOLA, abs=0.05)
    assert pinza[0].contains([[0, -Q["profondita_cilindro"] - 3, 0]])[0], "il fondo del cilindro e' pieno"
    assert colpi(pinza[0], [5, 0, 3], [0, -1, 0])[0] == pytest.approx(Q["profondita_cilindro"], abs=0.05)


def test_alesaggi(pinza):
    corpo = pinza[0]
    d = colpi(corpo, [0, -30, 0], [1, 0, 0])[0] + colpi(corpo, [0, -30, 0], [-1, 0, 0])[0]
    assert d == pytest.approx(Q["diametro_cilindro"], abs=0.05)
    o = [-Q["distanza_guida"], -30, 0]
    assert colpi(corpo, o, [0, 0, 1])[0] + colpi(corpo, o, [0, 0, -1])[0] == pytest.approx(Q["diametro_sede_guida"], abs=0.05)


def test_ingombro(pinza):
    assert pinza[0].extents[0] == pytest.approx(Q["larghezza_totale"], abs=1.0)  # la fusione arrotonda gli spigoli


def test_massa_plausibile(pinza, pistoncino, perno):
    corpo, s = pinza
    kg = 1e-9 * (corpo.volume * 7200 + (pistoncino.volume + perno.volume + s["zinco"].volume) * 7850 + s["gomma"].volume * 1200)
    print(f"massa pinza completa: {kg:.3f} kg")
    lo, hi = PINZA["massa_catalogo_kg"]
    assert lo <= kg <= hi * 1.05


def test_pistoncino_e_perno(pistoncino, perno):
    assert pistoncino.extents == pytest.approx([QP["diametro"], QP["lunghezza"], QP["diametro"]], abs=0.05)
    assert perno.extents == pytest.approx([QG["diametro_testa"], QG["lunghezza"], QG["diametro_testa"]], abs=0.05)
    assert QP["lunghezza"] <= Q["profondita_cilindro"], "arretrato deve sparire nel cilindro"


# --- Montaggio. Stesse formule di game/script/freno_anteriore.gd; Y=0 e' la faccia interna del disco nuovo.
def montaggio(sd, sp):
    s, consumo = DISCO["varianti"][sd]["spessore"], (QD["spessore_nuovo"] - DISCO["varianti"][sd]["spessore"]) / 2
    pacco = QPA["spessore_totale"] - QPA["spessore_guarnizione"] + PAST["varianti"][sp]["spessore"]
    y_int, y_est = consumo - pacco, consumo + s + pacco
    return y_int, y_est, y_est - GOLA


def sposta(m, x=0, y=0, z=0):
    return m.copy().apply_translation([x, y, z])


STATI = [("nuovo", "nuova"), ("usurato", "usurata"), ("nuovo", "usurata"), ("usurato", "nuova")]


@pytest.mark.parametrize("sd,sp", STATI)
def test_corsa_del_pistoncino(sd, sp):
    y_int, _, y_pinza = montaggio(sd, sp)
    sporgenza = y_int - y_pinza
    assert sporgenza >= 1.3, "non deve toccare la cuffia ne' rientrare oltre il bordo"
    assert QP["lunghezza"] - sporgenza > 13 + 5, "deve restare guidato oltre la guarnizione di tenuta"


@pytest.mark.parametrize("sd,sp", STATI)
def test_nessuna_compenetrazione(pinza, pistoncino, perno, sd, sp):
    y_int, y_est, y_pinza = montaggio(sd, sp)
    rp, rm = Q["raggio_asse_pistoncino"], QPA["raggio_montaggio"]
    corpo = sposta(pinza[0], y=y_pinza, z=-rp)
    pist = sposta(pistoncino, y=y_int, z=-rp)
    disco = insieme(solidi(DISCO, sd), *solidi(DISCO, sd))
    pastiglie = []
    for m in solidi(PAST, sp).values():
        pastiglie.append(sposta(m, y=y_int, z=-rm))
        g = m.copy()
        g.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
        pastiglie.append(sposta(g, y=y_est, z=-rm))
    guida = sposta(perno, x=-Q["distanza_guida"], y=-3, z=-rp)
    assert compenetrazione(corpo, disco) < 0.5
    assert compenetrazione(guida, disco) < 0.5
    assert compenetrazione(corpo, pist) < 0.5
    assert compenetrazione(corpo, guida) < 0.5
    for p in pastiglie:
        assert compenetrazione(corpo, p) < 0.5
        assert compenetrazione(pist, p) < 0.5


@pytest.mark.parametrize("gradi", [15, 30, 45, 60, 75])
def test_la_pinza_ruota_senza_urtare(pinza, gradi):
    """Aperta sul perno di guida deve liberare disco e pastiglie: e' cosi' che si cambiano."""
    y_int, y_est, y_pinza = montaggio("nuovo", "nuova")
    rp, rm = Q["raggio_asse_pistoncino"], QPA["raggio_montaggio"]
    corpo = sposta(pinza[0], y=y_pinza, z=-rp)
    corpo.apply_transform(trimesh.transformations.rotation_matrix(np.radians(gradi), [0, 1, 0], [-Q["distanza_guida"], 0, -rp]))
    assert corpo.centroid[2] < -rp, "deve aprirsi verso l'esterno"
    assert compenetrazione(corpo, insieme(solidi(DISCO, "nuovo"), *solidi(DISCO, "nuovo"))) < 0.5
    for m in solidi(PAST, "nuova").values():
        g = m.copy()
        g.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
        for p in (sposta(m, y=y_int, z=-rm), sposta(g, y=y_est, z=-rm)):
            assert compenetrazione(corpo, p) < 0.5
