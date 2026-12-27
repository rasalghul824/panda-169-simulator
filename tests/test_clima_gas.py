"""Il circuito del gas: i valori sani, che cosa fa ogni difetto, e la stazione di ricarica. Gli stessi conti li rifa' il gioco (solo_clima.gd)."""
import clima_gas as G
import pytest


def x(**k):
    return dict(G.SANO) | k


def test_saturazione():
    assert G.p_sat(-26) == pytest.approx(1.017, abs=0.02) and G.p_sat(25) - 1.013 == pytest.approx(5.6, abs=0.1)
    for t in (-30, 0, 25, 47, 80):
        assert G.t_sat(G.p_sat(t)) == pytest.approx(t, abs=0.01)


def test_sano():
    r = G.regime(x())
    assert G.stato(x()) == "va" and 1.8 < r["bassa"] < 2.6 and 11 < r["alta"] < 13 and 4 < r["bocchette"] < 8


def test_a_spento_la_pressione_non_dice_quanto_gas_c_e():
    assert G.fermo(x(gas=250)) == G.fermo(x()) == G.fermo(x(gas=700)) and G.fermo(x(gas=15)) < 1.0


def test_i_difetti():
    s = G.regime(x())
    poco, chiusa, stanco, troppo, aria, coda = (G.regime(x(**k)) for k in ({"gas": 280}, {"valvola": 0.12}, {"spirali": 0.4}, {"gas": 720}, {"aria": 0.9}, {"ventola": False}))
    assert poco["bassa"] < s["bassa"] and poco["alta"] < s["alta"] and poco["bocchette"] > 10
    assert chiusa["bassa"] < 0.6
    assert stanco["bassa"] > s["bassa"] + 1 and stanco["alta"] < s["alta"] - 1
    assert troppo["bassa"] > s["bassa"] and troppo["alta"] > s["alta"] + 5
    assert aria["alta"] > s["alta"] + 1.5 and G.fermo(x(aria=0.9)) > G.fermo(x()) + 0.7
    assert coda["alta"] > s["alta"] + 10
    assert G.stato(x(gas=15)) == "poco gas" and G.stato(x(sensore=0.4)) == "poco gas" and G.stato(x(acqua=4)) == "ghiaccio" and G.stato(x(flusso=0.35)) == "gela" and G.stato(x(ventola=False)) == "troppa pressione"


def test_vuoto_e_tenuta():
    a = x(gas=0.0, aria=1.0)
    m = G.vuoto(a, 1013.0, 30.0)
    assert m < 10 and G.tenuta(a, m, 10.0) < 12 and a["aria"] < 0.02
    bagnato = x(gas=0.0, aria=1.0, acqua=4.0)
    m = G.vuoto(bagnato, 1013.0, 15.0)
    assert 20 < G.tenuta(bagnato, m, 10.0) <= 30 and bagnato["acqua"] > 0.5, "un quarto d'ora non basta"
    m = G.vuoto(bagnato, m, 30.0)
    assert bagnato["acqua"] == 0.0 and G.tenuta(bagnato, m, 10.0) < 12
    buco = x(gas=0.0, aria=1.0)
    m = G.vuoto(buco, 1013.0, 30.0, 0.2)
    assert G.tenuta(buco, m, 10.0, 0.2) > 80


def test_recupero():
    a = x()
    g = 0
    while a["gas"] > 0:
        g += G.recupera(a, 5.0)
    assert g == pytest.approx(500, abs=0.1)
