"""Traversa superiore: chiude in alto il vano radiatore, avvitata alle due colonne. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import MONTANTE, NERO_LAMIERA, IND, SU, TRAVE, VITI_STAFFE, VITI_TRAVERSA, GIOCO, QSR, altro_lato, blocco, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola, somma  # noqa: E402

ID = "traversa_superiore_ant"


def crea(variante="nuova"):
    q = quote(ID)
    s, t = q["spessore"], q["spessore_attacco"]
    su0, su1, z0, z1 = TRAVE
    a, c = altro_lato(MONTANTE[0]) + 6, MONTANTE[0] - 6
    corpo = scatola(su0, su1, a - 0.0, c, z0, z1, 2.5)
    meno(corpo, [scatola(su0 + s, su1 - s, a + s, c - s, z0 + s, z1 - s, 1.5)])
    for y0, y1 in ((c - 3, MONTANTE[1]), (altro_lato(MONTANTE[1]), a + 3)):
        fondi(corpo, scatola(su0, su0 + t, y0, y1, z0, z1, 0.4))
    viti = [(p, IND, "vite_scocca_m6", QSR["spessore"] + s + 2 * GIOCO) for p in VITI_STAFFE]
    for v in viti:
        fondi(corpo, dado_saldato(*v))
    vuoti = [filettato(*v[:3]) for v in viti] + [foro(p, SU, quote("vite_scocca_m8")["diametro_filetto"] / 2 + 0.6, 8) for p in VITI_TRAVERSA]
    meno(corpo, vuoti)
    if variante != "nuova":                         # colpo da parcheggio: la faccia davanti rientra
        ym = (a + c) / 2 + 90
        for k in range(5):
            meno(corpo, [blocco((-(su0 + su1) / 2, ym + 22 * (k - 2), z0), (9, 7, 0.9 - 0.15 * abs(k - 2)), 0)])
    return finito(ID, [(corpo, "vernice", NERO_LAMIERA)])


if __name__ == "__main__":
    genera(ID, crea)
