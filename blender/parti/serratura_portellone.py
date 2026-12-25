"""Serratura del portellone (N57), chiusa: scatola col motorino, forchetta che gira attorno a un asse verticale, contatti I33. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import CORPO, PERNO_FORCHETTA_P, R_FORCHETTA_P, SPINA_I33, SPINA_N57, SU_FORCHETTA, S_ORECCHIA, VITI_SERR_P, borchia  # noqa: E402
from porte import A, AV, GIOCO, M, PLASTICA_NERA, ZINCATO, asta, finito, fondi, foro, genera, meno, scatola  # noqa: E402
from elettrico import SU as VERSO_SU, terna_porta, tondo  # noqa: E402

ID = "serratura_portellone"


def crea(variante="buona"):
    s0, s1, d0, d1, z0, z1 = CORPO
    o = scatola(s0, s1, M + d0, M + d1, z0, z1, 1.0)
    fondi(o, scatola(612.0, 662.0, M + 14.0, M + 49.0, 2735.0, z0 + 2.0, 2.0))                    # motorino
    for su, d in VITI_SERR_P:                       # tre orecchie contro le borchie del portellone
        z = borchia(su, d) - GIOCO
        dentro = max(d0 + 6.0, min(d1 - 6.0, d))
        a, b = sorted((d, dentro))
        fondi(o, scatola(min(su, s1 - 6.0) - 9.0, su + 9.0, M + a - 9.0, M + b + 9.0, z - S_ORECCHIA, z, 0.4))
        meno(o, [foro(A(su, M + d, z), AV, 3.4, 8)])
    fondi(o, terna_porta(SPINA_N57, AV).lastra(tondo(7.1, 5.1, 1.2, 3), -9.0, 0, 0.3))
    fondi(o, terna_porta(SPINA_I33, AV, VERSO_SU).lastra(tondo(10.6, 5.1, 1.2, 3), -9.0, 0, 0.3))
    # Intaglio del braccio dello scontrino, aperto davanti e sotto; posto della forchetta col suo perno.
    d, z = PERNO_FORCHETTA_P
    su = SU_FORCHETTA
    meno(o, [scatola(596.0, 652.0, M - 6.0, M + 6.0, 2700.0, 2789.5, 0), asta(A(su - 4.5, M + d, z), A(su + 4.5, M + d, z), R_FORCHETTA_P + 0.6, 64, 0)])
    fondi(o, asta(A(su - 6.0, M + d, z), A(su + 6.0, M + d, z), 4.5, 32, 0.1))
    f = asta(A(su - 3.0, M + d, z), A(su + 3.0, M + d, z), R_FORCHETTA_P, 72, 0.4)
    meno(f, [asta(A(su - 20, M + d, z), A(su + 20, M + d, z), 4.7, 32, 0), scatola(su - 20, su + 20, M - 30.0, M + 3.4, z - 3.8, z + 3.8, 0)])
    buona = variante == "buona"
    return finito(ID, [(o, "scatola", PLASTICA_NERA if buona else ((0.13, 0.08, 0.05), 0.0, 0.9)), (f, "forchetta", ZINCATO if buona else ((0.30, 0.16, 0.08), 0.4, 0.9))])

if __name__ == "__main__":
    genera(ID, crea)
