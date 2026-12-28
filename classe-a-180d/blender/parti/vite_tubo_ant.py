"""Vite forata del tubo freno: il liquido entra dalla punta ed esce dai fori di traverso, dentro l'occhiello. z=0 = sotto la testa."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, sottrai  # noqa: E402

ID = "vite_tubo_ant"


def crea(variante="nuova"):
    q = M.quote(ID)
    o = M.bullone(ID, q, 12.4, M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))
    r, n = q["diametro_foro"] / 2, q["lunghezza"]
    for u in (cilindro((0, 0, -n - 4), (0, 0, -4.2), r, 32, 0.1), cilindro((-12, 0, -6.5), (12, 0, -6.5), 1.45, 24, 0.1)):
        sottrai(o, u)
    chiudi(o)
    return M.rifinisci(o, 35) or o


if __name__ == "__main__":
    M.genera(ID, crea)
