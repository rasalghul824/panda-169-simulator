"""Coda: piano del bagagliaio e parete dietro, sotto il portellone. Ci si avvita il paraurti. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import CODA, GIOCO, M, VERNICE, dado_saldato, filettato, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from porte import MENSOLA_ALTA, MENSOLA_BASSA, S_P, VITI_P_POST, specchio  # noqa: E402
from cellula import A, AV, IND, SU, GIU  # noqa: E402
from auto import piastra  # noqa: E402

ID = "pannello_coda"


def crea(variante="nuovo"):
    s = quote(ID)["spessore"]
    z0, z1, su, alto = CODA
    o = scatola(su, su + s, M - 366.0, M + 366.0, z0, z1 - 0.3, 0)
    fondi(o, scatola(MENSOLA_BASSA, alto, M - 600.0, M + 600.0, z1 - s, z1, 0))
    fondi(o, scatola(MENSOLA_ALTA - s, MENSOLA_ALTA, M - 600.0, M + 600.0, z1 - 0.6, z1 + 44.0, 0))      # mensola alta, sotto il labbro del paraurti
    fondi(o, scatola(alto - 0.4, MENSOLA_ALTA - 0.3, M - 600.0, M + 600.0, z1 - s, z1, 0))
    fondi(o, scatola(MENSOLA_BASSA, MENSOLA_BASSA + s, M - 480.0, M + 480.0, 2694.0, z1 - 0.3, 0))
    for v in (-1, 1):                               # alette per la vite di lato
        y = sorted((M + v * 599.0, M + v * 712.0))
        fondi(o, scatola(298.0, 346.0, *y, z1 - 7.0, z1, 0.5))
    # Mensolina dello scontrino del portellone, davanti alla parete.
    import portellone_comune as T
    m, a, b, c = T.MENSOLA_P
    fondi(o, scatola(m - 1.6, m, M - a, M + a, b, c, 0))
    for d in (-a, a - 1.6):
        fondi(o, piastra([(b + 1.0, m - 1.0), (z1 - 0.6, m - 1.0), (z1 - 0.6, m - 34.0), (z1 - 6.0, m - 34.0)], (0, M + d + 1.6, 0), IND, SU, 1.6, 0))
    # Mensoline dei due tamponi, negli angoli in basso.
    (st, dt), zt, k = T.TAMPONE_P, T.Z_TAMPONE, T.STAFFA_T
    tamponi = [A(st, M + v * dt, zt) for v in (-1, 1)]
    for v in (-1, 1):
        fondi(o, scatola(alto - s - 0.3, st + 14.0, *sorted((M + v * 584.0, M + v * (dt + 14.0))), zt - k, zt, 0))
        fondi(o, scatola(alto - s - 0.3, alto - 0.3, *sorted((M + v * 583.7, M + v * (dt + 13.7))), zt - k * 0.5, z1 - s * 0.5, 0))
    viti = [(p, IND, "tampone_portellone", k) for p in tamponi]
    viti += [(p, SU, "vite_scontrino_portellone", T.S_BASE + 2 * GIOCO + 1.6) for p in T.VITI_SCONTR_P]
    for (p, v), n in zip(VITI_P_POST, (S_P + 2 * GIOCO + s, None, S_P + 2 * GIOCO + s)):
        if n:
            viti += [(q, v, "vite_paraurti_post", n) for q in (p, specchio(p))]
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti])
    from cellula import foro
    p = VITI_P_POST[1][0]
    meno(o, [foro(q, AV, 3.6, 12) for q in (p, specchio(p))])
    if variante != "nuovo":
        meno(o, [foro(A(su, M + 250.0 + 14.3 * k, 2700.0 + 5 * (k % 2)), SU, 11.0 - 1.4 * abs(k - 2), 9) for k in range(5)])
    return finito(ID, [(o, "vernice_scocca", VERNICE if variante == "nuovo" else ((0.33, 0.14, 0.05), 0.1, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
