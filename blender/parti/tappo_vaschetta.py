"""Tappo a vite con la valvola di pressione. z=0 = bordo del collo, asse lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import GOMMA, QW, asta, femmina, finito, fondi, genera, giro, math, quote, sottrai, tornito  # noqa: E402

ID = "tappo_vaschetta"


def crea(variante="nuovo"):
    from comune import cilindro
    q, rc, passo = quote(ID), QW["diametro_collo"] / 2, QW["passo_filetto"]
    r, h = q["diametro"] / 2, q["altezza"]
    alto = 7.0                  # cielo del tappo sopra il bordo del collo
    o = tornito("tappo", [(0, alto - h), (r - 1.2, alto - h), (r - 1.2, alto - 2.5), (r - 3.5, alto), (0, alto)], 96)
    for k in range(20):         # zigrinatura
        a = 2 * math.pi * k / 20
        c, s = math.cos(a) * (r - 1.75), math.sin(a) * (r - 1.75)
        fondi(o, cilindro((c, s, alto - h + 1), (c, s, alto - 4), 1.75, 16, 0.4))
    # Filetto in fase col collo, sotto; sede piana per la guarnizione, sopra.
    f = femmina(rc, passo, -h - 4, -2.0, -5.0)
    fondi(f, cilindro((0, 0, -4), (0, 0, 2.5), rc - 0.2, 48, 0.1))
    fondi(f, cilindro((0, 0, -h - 6), (0, 0, -21), rc + 0.8, 48, 0.6))
    sottrai(o, f)
    guarnizione = tornito("guarnizione", [(rc - 5.0, 0.03), (rc - 0.6, 0.03), (rc - 0.6, 2.45), (rc - 5.0, 2.45)], 64)
    valvola = tornito("valvola", [(0, -14), (9, -14), (10, -13), (10, -4), (13.5, -2), (13.5, 2.45), (0, 2.45)], 48)
    secco = variante != "nuovo"
    return finito(ID, [(o, "tappo", ((0.03, 0.10, 0.35), 0.0, 0.5)), (guarnizione, "guarnizione", GOMMA if not secco else ((0.24, 0.20, 0.15), 0.0, 0.95)), (valvola, "valvola", ((0.10, 0.10, 0.11), 0.0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
