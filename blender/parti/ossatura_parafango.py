"""Longherina e montante: la parte saldata che porta parafango, cerniera e asta. In sede, lato destro. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ALTO, A_PERNO, DX, F_Z1, GIOCO, IND, LONGHERINA, MONTANTE_Y, MONTANTE_Z, QA, QE, QO, SOTTO, SPESSO, VERNICE, VITI_C, VITI_CERNIERE, VITI_F, VITI_L, S_ORECCHIA, VITI_P, b, blocco, bordo, bugna, dado_saldato, filettato, finito, fondi, foro, genera, lastra, meno, quote, rett, scatola, somma  # noqa: E402

ID = "ossatura_parafango"


def crea(variante="nuova"):
    s = QO["spessore"]
    z0, y0, y1, h = LONGHERINA
    m0, m1 = MONTANTE_Z
    n0, n1 = MONTANTE_Y
    alto = bordo(m0) - 86.0
    pieni = [lastra(rett(z0, m0 + 8, y0, y1), -h, 0, 1.0), scatola(SOTTO + GIOCO, alto, n0, n1, m0, m1, 1.0), scatola(alto - 90, alto - 0.7, y0 + 1.5, n0 + 3, m0 + 0.7, m1 - 0.7, 1.0)]
    vuoti = [lastra(rett(z0 + s, m0 + 8 - s, y0 + s, y1 - s), -h + s, -s, 0.6), scatola(SOTTO + GIOCO + s, alto - s, n0 + s, n1 - s, m0 + s, m1 - s, 0.6)]
    corpo = somma(pieni)
    for v in vuoti:
        meno(corpo, [v])
    for vite in VITI_L[3:]:
        fondi(corpo, bugna(vite, 20.0, 66.0, 92.0))
    m6 = SPESSO + 2 * GIOCO + s
    viti = [(p, v, "vite_carrozzeria_m6", m6) for p, v in VITI_P[:6]] + [(p, v, "vite_cerniera_m8", QE["spessore"] + 2 * GIOCO + s) for p, v in VITI_C]
    viti += [(p, IND, "vite_cerniera_porta", quote("cerniera_porta")["spessore"] + 2 * GIOCO + s) for p in VITI_CERNIERE]
    viti.append((*VITI_F[2], "vite_carrozzeria_m6", S_ORECCHIA + 2 * GIOCO + s))       # faro, di lato
    from porte import S_SCONTRINO, VITE_TIR_SCOCCA
    viti.append((VITE_TIR_SCOCCA, IND, "vite_scontrino", S_SCONTRINO + 2 * GIOCO + s))      # tirante della porta
    for v in viti:
        fondi(corpo, dado_saldato(*v))
    meno(corpo, [filettato(*v[:3]) for v in viti] + [filettato(p, v, "vite_autofilettante") for p, v in VITI_L[3:]])
    from porte import PASSACAVO
    meno(corpo, [foro(PASSACAVO["ant"][0], IND, 9.0, 6)])       # gommino dei fili della porta
    meno(corpo, [foro(A_PERNO + DX * 12, DX, QA["diametro"] / 2 + 0.4, 6)])
    return finito(ID, [(corpo, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
