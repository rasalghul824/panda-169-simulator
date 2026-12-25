"""Fili dentro una porta: innesto sul montante, tratto che entra col soffietto, fascio e spine. Il pezzo di soffietto che si piega lo disegna il gioco. Forme comuni a cablaggio_porta_ant e cablaggio_porta_post."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from porte import A, AV, IND, PASSACAVO, asta, finito, fondi, scatola  # noqa: E402,F401
from auto import morbida, tubo  # noqa: E402
from elettrico import GRIGIO, NASTRO, SU, terna_porta, tondo  # noqa: E402

RAGGIO = 4.0


def spina(p, vie):
    """Spina volante infilata in una presa che guarda avanti: faccia in p."""
    a, c, n, largo = {2: (8.5, 6.5, 12, None), 4: (12, 6.5, 18, SU)}[vie]
    t = terna_porta(p + AV * 0.15, AV, largo)
    o = t.lastra(tondo(a, c, 1.8, 3), 0, n, 0.4)
    fondi(o, t.box(-a * 0.35, a * 0.35, c - 0.6, c + 1.6, 1.5, n - 3, 0.3))
    return o


def fascio(strada, rami):
    """Un fascio col suo gommino, piu' i rami verso le spine: un solido solo."""
    p = strada[0]
    o = tubo(morbida(strada, 25.0, 6.0), RAGGIO, 14)
    fondi(o, asta(p - IND * 1.0, p + IND * 3.0, 8.6, 32, 0.5))
    for r in rami:
        fondi(o, tubo(morbida(r, 14.0, 5.0), 2.6, 12))
    return o


def pezzo(id_, innesto, cavo, spine, rovinato):
    rame = ((0.72, 0.42, 0.25), 1.0, 0.35)
    return finito(id_, [(innesto, "innesto", GRIGIO), (cavo, "fili", rame if rovinato else NASTRO)] + [(o, n, ((0.10, 0.10, 0.11), 0.0, 0.5)) for n, o in spine])
