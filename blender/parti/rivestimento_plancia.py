"""Rivestimento della plancia: guscio di plastica con la consolle centrale che sporge, e le aperture per radio, quadro, piantone, comandi, cassetto, bocchette e fessure dell'aria. In sede. Consolle e profondita' da foto, il resto ipotizzato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, BOCCHETTE, CONSOLLE, DX, FESSURA, FESSURA_LATO, FINESTRA_AIRBAG, FINESTRA_CASSETTO, FINESTRA_QUADRO, FINESTRA_RADIO, GUANCIA, IND, M, MEZZA_CONSOLLE, NERO_PLANCIA, PELLE, R_FORO, S_PL, VANO_CONSOLLE, VARCO_COMANDI, VARCO_PIANTONE, VITE_FIANCO, VITI_CIELO, Y_FIANCO, Z_ORECCHIE, asta, bocca, finito, fondi, foro, genera, lamiera, meno, profilo, scatola, specchio  # noqa: E402
from elettrico import H42, H43, H90  # noqa: E402

ID = "rivestimento_plancia"
FIANCO = [(398.5, 866.0), (404.7, 874.5), (643.0, 874.5), (669.0, 865.0), (683.5, 847.0), (683.5, 615.0), (669.5, 599.0), (664.5, 484.0), (620.0, 484.0), (560.0, 610.0), (470.0, 715.0), (470.0, 790.0), (400.5, 846.0)]


def crea(variante="buona"):
    y0, y1 = 2 * M - Y_FIANCO, Y_FIANCO
    o = profilo(lamiera(PELLE, -S_PL), y0, y1)
    fondi(o, profilo(FIANCO, y1 - S_PL, y1 - 0.02))
    fondi(o, profilo(FIANCO, y0 + 0.02, y0 + S_PL))
    meno(o, [scatola(*VANO_CONSOLLE, 0)])
    c0, c1 = M - MEZZA_CONSOLLE, M + MEZZA_CONSOLLE
    fondi(o, profilo(lamiera(CONSOLLE, -S_PL), c0, c1))
    fondi(o, profilo(GUANCIA, c1 - S_PL, c1 - 0.02))
    fondi(o, profilo(GUANCIA, c0 + 0.02, c0 + S_PL))
    for p in VITI_CIELO:                            # orecchie appese al cielo della consolle
        fondi(o, scatola(777.0, 865.0, p.y - 10, p.y + 10, Z_ORECCHIE - S_PL, Z_ORECCHIE, 0.3))
    q0, q1, a, c = FINESTRA_QUADRO
    k0, k1, d, e = FINESTRA_CASSETTO
    vuoti = [scatola(q0, q1, a, c, 655, 700, 0), scatola(400, VARCO_PIANTONE[0], VARCO_PIANTONE[1], VARCO_PIANTONE[2], 620, 700, 0), scatola(*VARCO_COMANDI, 700, 760, 0), scatola(*FINESTRA_RADIO, 712, 760, 0),
             scatola(k0, k1, d, e, 630, 700, 0), scatola(*FINESTRA_AIRBAG, 630, 720, 0), scatola(871, 900, FESSURA[2], FESSURA[3], FESSURA[0], FESSURA[1], 0)]
    vuoti += [asta(A(h, y, f - 14), A(h, y, f + 25), R_FORO + 1.0, 72, 0.1) for h, y, f in map(bocca, BOCCHETTE)]
    s0, s1, z0, z1 = FESSURA_LATO
    vuoti += [scatola(s0, s1, *sorted((y - 10, y + 10)), z0, z1, 0) for y in (y0, y1)]
    vuoti += [t.box(-a, a, -c, c, -20, 20, 0) for t, a, c in ((H42, 17.5, 22.5), (H43, 17.5, 22.5), (H90, 46.5, 21.5))]     # alzacristalli e pulsanti
    vuoti += [foro(p, IND, 3.0, 8) for p in VITI_CIELO] + [foro(p, DX, 3.0, 8) for p in (VITE_FIANCO, specchio(VITE_FIANCO))]
    if variante != "buona":
        y = M + 466.0                               # crepa sopra il cassetto, verso la bocchetta
        vuoti.append(profilo([(660, 700), (700, 700), (700, 641), (660, 639)], y, y + 2.5))
    meno(o, vuoti)
    return finito(ID, [(o, "plastica", NERO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
