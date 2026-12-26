"""Tirante della porta davanti destra, a porta chiusa: attacco sul montante, braccio col fermo in fondo, scatolina sulla porta. In sede; dietro e' lo stesso, spostato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, BOCCA_TIR, DX, FACCIA_PORTA, GIOCO, IND, NERO_TELAIO, PERNO_TIR, SU, SU_TIR, VITE_TIR_SCOCCA, VITI_TIR_PORTA, AV, ZINCATO, asta, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402

ID = "tirante_porta"


def crea(variante="buono"):
    q = quote(ID)
    b, g, corsa = q["larghezza"] / 2, q["spessore"] / 2, q["corsa"]
    (zp, yp), (zb, yb), su = PERNO_TIR, BOCCA_TIR, SU_TIR
    f = FACCIA_PORTA + GIOCO
    attacco = scatola(su - 14.0, su + 14.0, 37.0, 73.4, f, f + 3.0, 0.4)
    for v in (-1, 1):
        fondi(attacco, scatola(*sorted((su + v * (b + 0.5), su + v * (b + 3.5))), yp - 5.5, yp + 5.5, f + 2.0, zp + 5.0, 0.4))
    fondi(attacco, asta(A(su - b - 2.0, yp, zp), A(su + b + 2.0, yp, zp), 2.4, 28, 0))
    meno(attacco, [foro(VITE_TIR_SCOCCA, IND, 4.6, 9)])
    braccio = scatola(su - b, su + b, yp - g, yp + g, zp, zp + corsa + 1.0, 0.3)
    fondi(braccio, asta(A(su - b, yp, zp), A(su + b, yp, zp), 4.0, 32, 0.2))
    if variante == "buono":
        fondi(braccio, scatola(su - 9.0, su + 9.0, yp - g - 0.4, yp + g + 0.4, zp + corsa, zp + corsa + 4.6, 0.6))
    meno(braccio, [asta(A(su - 30.0, yp, zp), A(su + 30.0, yp, zp), 2.55, 32, 0)])
    # Scatolina dietro il bordo della porta, coi due dadi.
    z0 = zb - 0.05
    piastra_ = scatola(su - 18.0, su + 18.0, yb - 10.6, yb + 20.0, z0, z0 + 4.4, 0.4)
    meno(piastra_, [scatola(su - b - 1.6, su + b + 1.6, yb - 9.0, yb + 8.0, z0 - 5.0, z0 + 9.0, 0)])
    for p in VITI_TIR_PORTA:
        fondi(piastra_, dado_saldato(p, AV, "vite_portellone", z0 + 4.4 - p.z))
    meno(piastra_, [filettato(p, AV, "vite_portellone") for p in VITI_TIR_PORTA])
    return finito(ID, [(attacco, "attacco", NERO_TELAIO), (braccio, "braccio", ZINCATO), (piastra_, "guida", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
