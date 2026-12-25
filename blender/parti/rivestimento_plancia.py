"""Rivestimento della plancia: guscio di plastica con le aperture per quadro, piantone, comandi, cassetto, bocchette e fessure dell'aria. In sede. Superficie ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, BOCCHETTE, DX, FESSURA, FESSURA_LATO, FINESTRA_CASSETTO, FINESTRA_QUADRO, GIOCO, IND, M, NERO_PLANCIA, PELLE, R_FORO, SU, SU_BOCCHETTE, S_PL, VARCO_COMANDI, VARCO_PIANTONE, VITE_FIANCO, VITI_CIELO, Y_FIANCO, Z_FACCIA, asta, finito, fondi, foro, genera, lamiera, meno, profilo, scatola, specchio  # noqa: E402
from elettrico import H42, H43, H90  # noqa: E402

ID = "rivestimento_plancia"
FIANCO = [(403.5, 866.0), (440.0, 874.5), (585.0, 874.5), (611.0, 865.0), (625.5, 847.0), (625.5, 641.0), (610.5, 601.0), (606.5, 484.0), (570.0, 484.0), (540.0, 610.0), (470.0, 715.0), (470.0, 790.0), (404.5, 846.0)]


def crea(variante="buona"):
    y0, y1 = 2 * M - Y_FIANCO, Y_FIANCO
    o = profilo(lamiera(PELLE, -S_PL), y0, y1)
    fondi(o, profilo(FIANCO, y1 - S_PL, y1 - 0.02))
    fondi(o, profilo(FIANCO, y0 + 0.02, y0 + S_PL))
    q0, q1, a, c = FINESTRA_QUADRO
    k0, k1, d, e = FINESTRA_CASSETTO
    vuoti = [scatola(q0, q1, a, c, 595, 700, 0), scatola(400, VARCO_PIANTONE[0], VARCO_PIANTONE[1], VARCO_PIANTONE[2], 560, 700, 0), scatola(400, VARCO_COMANDI[0], VARCO_COMANDI[1], VARCO_COMANDI[2], 560, 700, 0),
             scatola(k0, k1, d, e, 570, 700, 0), scatola(850, 900, FESSURA[2], FESSURA[3], FESSURA[0], FESSURA[1], 0)]
    vuoti += [asta(A(SU_BOCCHETTE, y, 600), A(SU_BOCCHETTE, y, 660), R_FORO + 1.0, 72, 0.1) for y in BOCCHETTE.values()]
    s0, s1, z0, z1 = FESSURA_LATO
    vuoti += [scatola(s0, s1, *sorted((y - 10, y + 10)), z0, z1, 0) for y in (y0, y1)]
    vuoti += [t.box(-a, a, -c, c, -20, 20, 0) for t, a, c in ((H42, 17.5, 22.5), (H43, 17.5, 22.5), (H90, 72.5, 14.5))]     # alzacristalli e pulsanti
    vuoti += [foro(p, SU, 3.0, 8) for p in VITI_CIELO] + [foro(p, DX, 3.0, 8) for p in (VITE_FIANCO, specchio(VITE_FIANCO))]
    if variante != "buona":
        y = BOCCHETTE["centro destra"]
        vuoti.append(profilo([(600, 700), (640, 700), (640, 641), (600, 639)], y + 20, y + 22.5))
    meno(o, vuoti)
    return finito(ID, [(o, "plastica", NERO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
