"""Supporto della batteria: piano sotto la vaschetta e gamba sul longherone sinistro. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import BATTERIA, BORDO_B, GIOCO, NERO_LAMIERA, PIEDE_B, QB, QC, RUGGINE, SOPRA, SU, SU_PIANO_B, VITE_CINGHIA, Y_CINGHIA, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola, somma  # noqa: E402

ID = "supporto_batteria"


def crea(variante="nuovo"):
    s = quote(ID)["spessore"]
    a, c = SU_PIANO_B - s, SU_PIANO_B
    y0, y1 = BATTERIA.o.y - QB["lunghezza"] / 2 - 6.5, BATTERIA.o.y + QB["lunghezza"] / 2 + 6.5
    z0 = BATTERIA.o.z - 96.0
    gz0, gz1 = PIEDE_B[0].z - 20, PIEDE_B[1].z + 20
    ym = -1062.0                                    # faccia esterna della gamba
    pezzi = [scatola(a, c, y0, y1, z0, BORDO_B, 0.4), scatola(a, c, Y_CINGHIA - 22, Y_CINGHIA + 22, VITE_CINGHIA.z - 16, z0 + 2, 0.4), scatola(a, c, ym, y0 + 2, gz0, gz1, 0.4)]
    pezzi += [scatola(SOPRA + GIOCO, c - 0.5, ym, ym + s, gz0, gz1, 0.4), scatola(SOPRA + GIOCO, SOPRA + GIOCO + s, PIEDE_B[0].y - 18, ym + s - 0.5, gz0, gz1, 0.4)]
    pezzi += [scatola(c - 9, a + 0.5, ym + 1, y1 - 12, z, z + 3, 0.4) for z in (-31.0, 0.0)]       # nervature sotto, dalla gamba in fuori
    o = somma(pezzi)
    v = (VITE_CINGHIA, SU, "vite_scocca_m8", QC["spessore"] + s + 2 * GIOCO)
    fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3])] + [foro(p, SU, 4.6, 6) for p in PIEDE_B])
    return finito(ID, [(o, "vernice", NERO_LAMIERA if variante == "nuovo" else RUGGINE)])


if __name__ == "__main__":
    genera(ID, crea)
