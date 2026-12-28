"""Dado del tubo rigido con uno spezzone di tubo. z=0 = punta che entra nel flessibile, +Z = verso la scocca."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, fondi, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "raccordo_tubo_ant"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, rt, n, p = q["diametro_filetto"] / 2, q["diametro_tubo_rigido"] / 2, q["lunghezza"], q["passo_filetto"]
    f = M.filetto(r, p, M.FASE - p / 2, 10.0, M.FASE)
    dado = tornito(ID, [(rt + 0.1, 1.2), (3.4, 0), *f[1:], (r - 0.7, 12.4), (5.2, 12.4), (5.2, n - 0.5), (4.8, n), (rt + 0.1, n)], 48)
    es = M.esagono(q["chiave"], 12.5, n - 0.6)
    sottrai(es, cilindro((0, 0, 5), (0, 0, n + 5), rt + 0.6, 48, 0.1))
    fondi(dado, es)
    tubo = tornito("tubo", [(1.6, 0.1), (3.2, 0.1), (rt, 1.1), (rt, q["spezzone"]), (1.6, q["spezzone"])], 32)
    nuovo = variante == "nuovo"
    vesti(dado, materiale("zinco", *(M.ZINCO if nuovo else ((0.35, 0.24, 0.16), 0.3, 0.8))))
    vesti(tubo, materiale("tubo_rigido", (0.10, 0.12, 0.11) if nuovo else (0.3, 0.2, 0.15), 0.4, 0.5))
    for o in (dado, tubo):
        chiudi(o)
    ogg = unisci([dado, tubo], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
