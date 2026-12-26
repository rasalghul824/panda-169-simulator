"""Vano centrale in cima alla consolle: portadocumenti aperto sopra, sede della radio DIN sotto, chiusa dal suo cassettino quando la radio non c'e'. Copre due viti della plancia. In sede. Misure della cornice da foto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import GIOCO, GRIGIO_PLANCIA, M, RADIO, Z_RADIO, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "vano_plancia"
TASCA = (768.0, 805.0, M - 80.0, M + 80.0)          # portadocumenti


def crea(variante="buono"):
    q = quote(ID)
    f, h = Z_RADIO + GIOCO, q["larghezza"] / 2
    s0, s1, y0, y1 = TASCA
    r0, r1, a, c = RADIO
    o = scatola(751.0 - q["altezza"] / 2, 751.0 + q["altezza"] / 2, M - h, M + h, f, f + 4.0, 1.0)
    fondi(o, scatola(r0 - 13.0, r1 + 45.0, M - 100.0, M + 100.0, f - 9.0, f + 1.0, 0.3))        # bordo che entra nella finestra
    fondi(o, scatola(s0 - 2.5, s1 + 2.5, y0 - 2.5, y1 + 2.5, f - q["profondita_tasca"], f + 1.0, 1.0))
    meno(o, [scatola(s0, s1, y0, y1, f - q["profondita_tasca"] + 2.5, f + 20, 0), scatola(r0, r1, a, c, f - 20, f + 20, 0)])
    return finito(ID, [(o, "plastica", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
