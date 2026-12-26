"""Fibbia della cintura dietro: piede avvitato al piano, stelo e testa col pulsante rosso, tra seduta e schienale. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, GUIDA, IND, M, RIVESTIMENTO, SU, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import FIBBIA, SU_SERBATOIO, VITE_FIBBIA  # noqa: E402

ID = "fibbia_post"


def crea(variante="buona"):
    q = quote(ID)
    y, z, k = M + FIBBIA[0], FIBBIA[1], q["larghezza"] / 2
    b = SU_SERBATOIO + 0.05
    # Piede piegato a elle: la piastra sul piano, l'ala sale nella fessura.
    ferro = scatola(b, b + 4.0, y - 17.0, y + 34.0, z - 10.0, z + 10.0, 0.5)
    fondi(ferro, scatola(b + 0.5, 440.0, y + 19.0, y + 33.0, z - 1.8, z + 1.8, 0.4))
    meno(ferro, [foro(VITE_FIBBIA, SU, 5.4, 12)])
    testa = scatola(436.0, 470.0, y + 26.0 - 11.0, y + 26.0 + 11.0, z - 6.0, z + 6.0, 2.0)
    s0, s1 = 468.0, 468.0 + q["altezza"]
    fondi(testa, scatola(s0, s1, y + 26.0 - k, y + 26.0 + k, z - 12.0, z + 6.0, 3.0))
    meno(testa, [scatola(300.0, 443.0, y + 18.5, y + 33.5, z - 2.3, z + 2.3, 0), scatola(s1 - 30.0, s1 + 9.0, y + 26.0 - 14.0, y + 26.0 + 14.0, z - 3.0, z - 0.4, 0),
                 scatola(s1 - 12.0, s1 + 9.0, y + 26.0 - k + 7.0, y + 26.0 + k - 7.0, z - 20.0, z - 6.0, 0)])
    giu = 4.0 if variante != "buona" else 0.0       # il pulsante resta giu'
    tasto = scatola(s1 - 11.8, s1 + 1.5 - giu, y + 26.0 - k + 7.3, y + 26.0 + k - 7.3, z - 11.6, z - 6.3, 0.8)
    return finito(ID, [(ferro, "attacco", GUIDA), (testa, "testa", RIVESTIMENTO), (tasto, "tasto", ((0.50, 0.03, 0.03), 0.0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
