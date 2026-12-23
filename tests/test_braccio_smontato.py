"""Ultimi passi della sospensione anteriore: bulloni della culla e braccio, col montante gia' tolto."""
import numpy as np
import pytest
from avantreno import minuteria, monta, sposta
from test_avantreno import urti


@pytest.fixture(scope="module")
def resta():
    via = ("testina", "bullone sfera", "dado", "sensore", "vite sensore")
    return {k: m for k, m in {**monta(0), **minuteria(0)}.items() if not k.startswith(via)}


def test_bulloni(resta):
    for n, v in (("bullone_braccio_ant", -1), ("bullone_braccio_ant_post", 1)):
        b = resta[n]
        altri = {k: m for k, m in resta.items() if k != n and k != "culla"}
        for d in np.linspace(5, 95, 10):
            assert urti({n: sposta(b, [0, 0, v * d])}, altri) == {}, (n, d)


def test_braccio(resta):
    """La semiasse pende legata, 14 mm piu' in basso; il braccio esce verso la ruota e poi scende."""
    braccio = {k: m for k, m in resta.items() if k.startswith("braccio")}
    fermi = {k: m for k, m in resta.items() if not k.startswith(("braccio", "bullone", "semiasse"))}
    for d in ([0, 5, 0], [0, 30, 0], [0, 60, 0], [0, 90, 0], [40, 170, 0], [80, 250, 0], [120, 330, 0]):
        assert urti({k: sposta(m, d) for k, m in braccio.items()}, fermi) == {}, d
