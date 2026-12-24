"""Paracalore tra tubo di scarico e pavimento: lamiera di alluminio coi bordi piegati in basso, quattro viti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import DIETRO, SCUDO_Z, SU, SU_SCUDO, VITI_SCUDO, Y, Vector, asta, blocco, finito, fondi, genera, meno, piastra, quote  # noqa: E402
from comune import lamiera  # noqa: E402

ID = "paracalore_pianale"


def crea(variante="nuovo"):
    q = quote(ID)
    s, m = q["spessore"], q["larghezza"] / 2
    m -= s * 0.93981                                # la quota e' esterna: si toglie la lamiera inclinata del bordo
    z0, z1 = SCUDO_Z
    # Sezione (y, su) della faccia bassa: piana al centro, bordi verso il tubo.
    f = SU_SCUDO - s
    linea = [(-m, f - 24), (-m + 4, f - 13), (-m + 13, f - 3.5), (-m + 22, f), (m - 22, f), (m - 13, f - 3.5), (m - 4, f - 13), (m, f - 24)]
    o = piastra([(y, u) for y, u in lamiera(linea, s)], Vector((0, Y, z0)), (0, 1, 0), SU, z1 - z0, 0.1)     # y x alto = indietro
    for k in range(5):                              # nervature di traverso: irrigidiscono e non toccano il pavimento
        z = z0 + 110 + k * (z1 - z0 - 220) / 4
        fondi(o, blocco((-(SU_SCUDO + 0.9), Y, z), (1.4, 40, 5), 0.8))
    fori = [asta(p - SU * 8, p + SU * 8, q["diametro_fori"] / 2, 32, 0.1) for p in VITI_SCUDO]
    if variante != "nuovo":
        p = VITI_SCUDO[3]
        fori.append(blocco((p.x, p.y + 6, p.z + 32), (8, 5.5, 33), 0))
    meno(o, fori)
    return finito(ID, [(o, "alluminio", ((0.74, 0.74, 0.75), 1.0, 0.33) if variante == "nuovo" else ((0.45, 0.41, 0.37), 0.8, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
