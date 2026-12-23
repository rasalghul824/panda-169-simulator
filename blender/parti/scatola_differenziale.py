"""Scatola del differenziale: perni dei cuscinetti, flangia della corona, due finestre per i satelliti. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import C, CENTRO_DIFF, DIFF, DX, G, GHISA, LAVORATO, P, SX, VITI_CORONA, dipingi, filettato, genera, math, meno, pezzo, piano, box, quote, scatola  # noqa: E402

ID = "scatola_differenziale"


def crea(variante="nuova"):
    q = quote(ID)
    rp, rf, c = q["diametro_perni"] / 2 - 0.03, q["diametro_flangia"] / 2, CENTRO_DIFF
    o = G(DIFF, [(0, 194.6), (rp - 0.5, 194.6), (rp, 195.1), (rp, 210.3), (21, 210.35), (24, 213), (44, 214.5), (50, 220), (50, 263), (rf, 263.5), (rf, 273.4), (52, 273.45), (52, 283), (49, 286), (24, 296), (21, 297.6), (rp, 297.65), (rp, 313), (rp - 0.5, 313.4), (0, 313.4)], 128)
    n = 40
    sfera = G(DIFF, [(0, c - 38)] + [(38 * math.sin(math.pi * k / n), c - 38 * math.cos(math.pi * k / n)) for k in range(1, n)] + [(0, c + 38)], 96)
    p = P(DIFF[0], -c, DIFF[1])
    from cambio import SU, cil
    utensili = [sfera, C(DIFF, 180, 330, 14.6, 64, 0.1), cil(p, SU, -60, 60, quote("perno_satelliti")["diametro"] / 2 + 0.03, 64, 0.1)]
    # Finestre davanti e dietro: da li' entrano planetari e satelliti.
    utensili += [scatola(DIFF[0] - 27, DIFF[0] + 27, -c - 19, -c + 9, DIFF[1] - 70, DIFF[1] - 20, 0.5), scatola(DIFF[0] - 27, DIFF[0] + 27, -c - 19, -c + 9, DIFF[1] + 20, DIFF[1] + 70, 0.5)]
    utensili += [filettato("vite_corona", P(u, -283.0, z), SX, 8.0, 22, 3) for u, z in VITI_CORONA]
    meno(o, utensili)
    lucido = lambda k, m: abs(math.hypot(k[0] - DIFF[0], k[2] - DIFF[1]) - rp) < 0.2 or abs(m[1]) > 0.99  # noqa: E731
    dipingi(o, "ghisa", GHISA, ("lavorato", LAVORATO, lucido))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
