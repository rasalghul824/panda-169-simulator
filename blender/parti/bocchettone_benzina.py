"""Tubo di rifornimento: dal manicotto alla bocca col filetto del tappo e il foro stretto per la pistola. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import ASSE_B, AV, BOCCA, BORDINO, D_B, FERRO, LUNGA_BOCCA, PLASTICA_SCURA, RUGGINE, SFIATO_B, VERSO_BOCCA, asta, bocchettone, condotto, femmina, finito, fondi, genera, giro, lunghezza, meno, posa, b, quote  # noqa: E402

ID = "bocchettone_benzina"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, rb = D_B / 2, q["spessore"], q["diametro_bocca"] / 2
    n = lunghezza(ASSE_B)
    # Tubo d'un pezzo solo: bordino per la fascetta in basso, bocca larga in alto.
    st = [(0, r - s - 0.6, r - 0.8), (3.5, r - s, r), (4.5, r - s + 0.4, r + BORDINO), (7.0, r - s + 0.4, r + BORDINO), (8.0, r - s, r)]
    st += [(8.0 + (n - LUNGA_BOCCA - 8.0) * k / 70, r - s, r) for k in range(1, 71)]
    st += [(n - LUNGA_BOCCA + 14, rb - s, rb), (n - 3, rb - s, rb), (n - 2.9, rb - s, rb + 2.5), (n, rb - s, rb + 2.5)]
    o = condotto(ASSE_B, st, 48)
    # Attacco dello sfiato, verso avanti.
    sf = giro(bocchettone(14.0, 36.0), SFIATO_B + AV * (r - 3.0), AV, 40)
    fondi(sf, giro([(0, -4), (10, -4), (9, 3.0), (0, 3.0)], SFIATO_B + AV * (r - 2.0), AV, 40))
    fondi(o, sf)
    meno(o, [asta(SFIATO_B + AV * (r - 8.0), SFIATO_B + AV * (r + 37.0), 5.5, 32, 0.1)])
    # Dentro la bocca: anello col filetto del tappo e foro stretto. Asse lungo VERSO_BOCCA, zero sul bordo.
    rf, passo, foro = q["diametro_filetto_tappo"] / 2, q["passo_filetto_tappo"], q["foro_verde"] / 2
    ri = rb - s - 0.15
    anello = giro([(foro, -44), (ri - 1.5, -44), (ri, -42), (ri, 0), (foro, 0)], BOCCA, VERSO_BOCCA, 96)
    f = femmina(rf, passo, -30.0, 4.0, -5.0, 96)
    from comune import cilindro
    fondi(f, cilindro((0, 0, -39), (0, 0, -25), rf + 0.4, 96, 0.3))
    meno(anello, [posa(f, b(BOCCA), b(VERSO_BOCCA).to_track_quat("Z", "Y"))])
    vecchio = variante != "nuovo"
    return finito(ID, [(o, "acciaio", RUGGINE if vecchio else FERRO), (anello, "bocca", PLASTICA_SCURA)])


if __name__ == "__main__":
    genera(ID, crea)
