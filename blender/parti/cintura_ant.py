"""Cintura anteriore destra: arrotolatore, nastro, rinvio alto, attacco basso. In sede, riavvolta; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import interseca  # noqa: E402
from interni import A, DX, FONDO_C, Fianco, GUIDA, NASTRO, RIVESTIMENTO, SOTTO_VITE, SX, VITE_BASSA, VITI_CINTURA, Z_CINTURA, box, finito, fondi, foro, genera, lin, meno, pelle, quote, scatola, sulla_cintura, tra  # noqa: E402

ID = "cintura_ant"


def nastro(punti, largo, s):
    """Fettuccia tra punti (su, z, profondita')."""
    f = lambda e: [[A(su, pelle(1334.0, su) - p - e, z + v * largo / 2) for su, z, p in punti] for v in (-1, 0, 1)]  # noqa: E731
    return tra(f(0.0), f(s))


def crea(variante="buona"):
    q = quote(ID)
    y = lambda su, p: pelle(Z_CINTURA, su) - p  # noqa: E731
    (sb, _), (sa, _) = VITI_CINTURA
    # Arrotolatore con la linguetta forata sotto.
    cassa = scatola(100.0, 172.0, y(130, 122.0), y(130, 77.0), Z_CINTURA - 30, Z_CINTURA + 30, 3)
    from elettrico import presa, PORTE as SPINE    # spina del pretensionatore (Q21, l'altra e' lo specchio)
    fondi(cassa, presa("Q21", 8.4))
    fondi(cassa, scatola(sb - 16, 104.0, y(sb, SOTTO_VITE - 0.05), y(sb, SOTTO_VITE - 3.4), Z_CINTURA - 16, Z_CINTURA + 16, 0.5))
    # Il montante e' inclinato: il rinvio ha la faccia piana sotto la vite e l'altra che segue la lamiera.
    ferri = scatola(sa - 16, sa + 24, y(sa, SOTTO_VITE - 0.05), y(sa, 60.0), Z_CINTURA - 26, Z_CINTURA + 26, 0.5)
    interseca(ferri, Fianco.lastra(78.0, 130.0, box(Z_CINTURA - 40, sa - 40, Z_CINTURA + 40, sa + 40)))
    sv, zv = VITE_BASSA
    piede = scatola(sv - 11, sv + 34, y(sv, SOTTO_VITE - 0.05), y(sv, SOTTO_VITE - 3.4), zv - 16, zv + 16, 0.5)
    fori = [(ferri, sa, Z_CINTURA, 5.9), (cassa, sb, Z_CINTURA, 5.9), (piede, sv, zv, 4.6)]
    for o, su, z, r in fori:
        meno(o, [foro(A(su, y(su, SOTTO_VITE), z), DX, r, 9)])
    w, s = q["larghezza_nastro"], q["spessore_nastro"]
    n = nastro([(173.0 + (sa + 34 - 173.0) * k / 66, Z_CINTURA, FONDO_C + 8.0 * (k > 57)) for k in range(67)], w, s)
    giu = [(sa + 34 - (sa + 34 - (sv + 26)) * k / 72, Z_CINTURA + (zv - Z_CINTURA) * (k / 72) ** 2, FONDO_C + 8.0 + 6.0 * min(1.0, k / 3) - 9.0 * (k > 67)) for k in range(73)]
    fondi(n, nastro(giu, w, s))
    if variante != "buona":                         # sfilacciata sul bordo
        meno(n, [scatola(640.0 + 23 * k, 646.0 + 23 * k, -120.0, 120.0, Z_CINTURA + w / 2 - 7 - 2 * (k % 3), Z_CINTURA + w / 2 + 30, 0) for k in range(6)])
    return finito(ID, [(cassa, "arrotolatore", RIVESTIMENTO), (ferri, "rinvio", GUIDA), (piede, "attacco", GUIDA), (n, "nastro", NASTRO)])


if __name__ == "__main__":
    genera(ID, crea)
