"""Serratura del cofano: piastra con due asole, forchetta, leva di sicurezza. Tre solidi: due girano. In sede, chiusa."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, AV, BARRA_SU, GIOCO, GIU, IND, M, PLASTICA_NERA, QS, RUGGINE, SCROCCO, SICURA, VITI_S, ZINCATO, Z_ORECCHIE, asta, blocco, finito, fondi, genera, meno, piastra, scatola  # noqa: E402

ID = "serratura_cofano"


def lastra_z(contorno, z0, z1):
    """Lastra trasversale: contorno [(y - mezzeria, su)]."""
    return piastra([(M + d, -su) for d, su in contorno], (0, 0, z1), (0, 1, 0), (1, 0, 0), z1 - z0, 0.2)


def crea(variante="nuova"):
    s, mezzo = QS["spessore"], QS["interasse_viti"] / 2
    z1 = Z_ORECCHIE
    corpo = scatola(456, 522, M - 34, M + 48, -612, -612 + s, 0.2)
    for a, c in ((-34.0, -34.0 + s), (48.0 - s, 48.0)):
        fondi(corpo, scatola(470, 510, M + a, M + c, -612 + 0.3, z1 - 0.3, 0.2))
    for a, c in ((-mezzo - 12, -34.0 + s - 0.3), (48.0 - s + 0.3, mezzo + 12)):
        fondi(corpo, scatola(474, 506, M + a, M + c, z1 - s, z1, 0.2))
    perni = [asta(A(SCROCCO[1], SCROCCO[0], -611), A(SCROCCO[1], SCROCCO[0], -601), 5, 32, 0.3), asta(A(SICURA[1], SICURA[0], -611), A(SICURA[1], SICURA[0], -625), 4, 32, 0.3)]
    for p in perni:
        fondi(corpo, p)
    fondi(corpo, asta(A(SCROCCO[1], SCROCCO[0], -602.5), A(SCROCCO[1], SCROCCO[0], -600.5), 7.5, 32, 0.3))
    fondi(corpo, asta(A(SICURA[1], SICURA[0], -626), A(SICURA[1], SICURA[0], -624), 6.5, 32, 0.3))
    meno(corpo, [scatola(BARRA_SU - 6, 540, M - 5.5, M + 5.5, -640, -604, 0)])      # gola per lo scontrino
    k = QS["corsa_asola"] / 2
    for p in VITI_S:
        meno(corpo, [scatola(-p.x - k - 3.3, -p.x + k + 3.3, p.y - 3.4, p.y + 3.4, -610, z1 + 5, 0)])
    forchetta = asta(A(SCROCCO[1], SCROCCO[0], -608.8), A(SCROCCO[1], SCROCCO[0], -604.6), 25, 64, 0.4)
    meno(forchetta, [asta(A(SCROCCO[1], SCROCCO[0], -620), A(SCROCCO[1], SCROCCO[0], -590), 5.15, 32, 0), scatola(BARRA_SU - 3.6, BARRA_SU + 3.6, M - 30, M + 4.5, -620, -590, 0)])
    leva = lastra_z([(-31, 466), (-17, 466), (-15, 480), (-15, 511), (7, 511), (7, 518), (-1, 524), (-17, 524), (-38, 556), (-48, 556), (-31, 505)], -622, -619.5)
    meno(leva, [asta(A(SICURA[1], SICURA[0], -640), A(SICURA[1], SICURA[0], -600), 4.15, 32, 0)])
    c = ZINCATO if variante == "nuova" else RUGGINE
    return finito(ID, [(corpo, "piastra", c), (forchetta, "forchetta", c), (leva, "sicura", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
