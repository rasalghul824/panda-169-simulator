"""I suoni calcolati: file presenti, giri chiusi, ritmi giusti, e udibili anche dall'altoparlante di un telefono."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "strumenti"))
import suoni as S  # noqa: E402

DATI = json.loads((RADICE / "game/dati/suoni.json").read_text())
UNA_VOLTA = {"avvia", "avvia_lungo", "non_parte", "gira_a_vuoto", "non_ce_la_fa", "pompa", "innesto", "grattata", "parti", "parti_supporto"}


def inviluppo(x, ms=4):
    k = int(ms / 1000 * S.HZ)
    n = len(x) // k * k
    return np.sqrt(np.mean(x[:n].reshape(-1, k) ** 2, axis=1)), 1000 / ms


def forza(x, hz):
    """Quanto l'inviluppo batte a `hz`, rispetto alla sua media."""
    e, f = inviluppo(x)
    t = np.arange(len(e)) / f
    return abs(np.mean((e - e.mean()) * np.exp(-2j * np.pi * hz * t))) / e.mean()


@pytest.mark.parametrize("nome", S.SUONI)
def test_pulito(nome):
    x = S.crea(nome)
    assert np.isfinite(x).all() and np.abs(x).max() <= 0.96, "non deve gracchiare"
    assert np.mean(S.parte_alta(x) ** 2) / np.mean(x**2) > 0.1, "sul telefono non si sentirebbe"
    if nome not in UNA_VOLTA:
        salto = abs(x[0] - x[-1])
        assert salto <= 1.5 * np.abs(np.diff(x)).max(), "la giunta fa un clic"
        assert len(x) / S.HZ >= 2.9


@pytest.mark.parametrize("nome", S.SUONI)
def test_file_aggiornato(nome):
    f = RADICE / f"game/suoni/{nome}.ogg"
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-ar", str(S.HZ), "-"], capture_output=True, check=True).stdout, "<i2") / 32767
    x = S.crea(nome)
    assert abs(len(y) - len(x)) < 200, "rilanciare strumenti/suoni.py"
    n = min(len(x), len(y))
    assert np.corrcoef(x[:n], y[:n])[0, 1] > 0.9


def test_nessun_file_di_troppo():
    assert {f.stem for f in (RADICE / "game/suoni").glob("*.ogg")} == set(S.SUONI)
    assert {r["suono"] for r in DATI["regole"]} <= set(S.SUONI)


@pytest.mark.parametrize("giri", [820, 3000])
def test_ritmo_del_motore(giri):
    scoppi, ciclo = giri / 30, giri / 120
    sano, tre, due = (S.crea(k) for k in (["minimo", "minimo_tre", "minimo_due"] if giri == 820 else ["alto", "alto_tre", "alto_due"]))
    if giri == 820:
        assert forza(sano, scoppi) > 3 * forza(sano, ciclo), "sano: quattro colpi uguali"
    assert forza(tre, ciclo) > 2.0 * forza(sano, ciclo), "a tre: manca un colpo ogni ciclo"
    assert forza(due, 2 * ciclo) > 2.0 * forza(sano, 2 * ciclo), "a due: un colpo si' e uno no"


def test_ritmo_delle_ruote():
    giro = 12 / 3.6 / S.CIRC
    assert forza(S.crea("semiasse"), 6 * giro) > 0.2, "sei sfere per giro"
    assert forza(S.crea("strofina"), 60 / 3.6 / S.CIRC) > 0.3, "una volta per giro"
    assert forza(S.crea("disco_storto"), 2 * 100 / 3.6 / S.CIRC) > 0.2


def test_secco_e_sordo():
    """La bielletta e il supporto alto si distinguono dal tono."""
    def tono(k):
        x = S.crea(k)
        s, f = np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / S.HZ)
        return (s * f).sum() / s.sum()
    assert tono("toc_secco") > 3 * tono("colpo_sordo") and tono("tintinnio") > 2 * tono("toc_secco")
