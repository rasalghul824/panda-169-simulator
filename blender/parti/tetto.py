"""Tetto con tre centine. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import scatola, A, M, MEZZO_TETTO, SU, TINTA, davanti_tetto, dietro_tetto, finito, fondi, genera, lin, meno, quote, tetto, tra  # noqa: E402

ID = "tetto"


def crea(variante="nuovo"):
    s = quote(ID)["spessore"]
    dd = lin(-MEZZO_TETTO, MEZZO_TETTO, 41)

    def colpo(z, d):
        return 0.0 if variante == "nuovo" else 9.0 * 2.718 ** (-((z - 1620.0) ** 2 + (d - 180.0) ** 2) / 5000.0)

    def foglio(z0, z1, n, giu):
        return [[A(tetto(z, d) - giu - (colpo(z, d) if giu < 2 else 0), M + d, z) for z in [z0(d) + (z1(d) - z0(d)) * k / (n - 1) for k in range(n)]] for d in dd]

    o = tra(foglio(davanti_tetto, dietro_tetto, 48, 0.0), foglio(davanti_tetto, dietro_tetto, 48, s))
    for z in (960.0, 1420.0, 2560.0):
        a, c = (lambda d, z=z: z - 24.0), (lambda d, z=z: z + 24.0)
        centina = tra(foglio(a, c, 4, s - 0.3), foglio(a, c, 4, s + 16.0))
        dd = lin(-MEZZO_TETTO + 1.2, MEZZO_TETTO - 1.2, 41)          # scatolata, di lamiera
        a, c = (lambda d, z=z: z - 22.8), (lambda d, z=z: z + 22.8)
        meno(centina, [tra(foglio(a, c, 4, s + 0.9), foglio(a, c, 4, s + 14.8))])
        dd = lin(-MEZZO_TETTO, MEZZO_TETTO, 41)
        if z < 1000.0:                              # passaggio del filo della plafoniera, a sinistra
            meno(centina, [scatola(1100.0, tetto(z, 480.0) - s - 1.2, M - 500.0, M - 460.0, 900.0, 1000.0, 0)])
        fondi(o, centina)
    from elettrico import ANTENNA_Z, asse_antenna      # foro dell'antenna
    from auto import asta
    c, n = A(tetto(ANTENNA_Z, 0.0), M, ANTENNA_Z), asse_antenna()
    meno(o, [asta(c - n * 9.0, c + n * 9.0, 5.4, 40, 0)])
    # Rinforzi delle cerniere del portellone: scatolati, coi dadi saldati dentro.
    import portellone_comune as T
    from cellula import GIU, Vector, dado_saldato, filettato
    d0, d1, z0, z1 = T.RINFORZO
    b = T.SOTTO_TETTO
    viti = []
    for v in (1, -1):
        def blocco(a, su, giu):
            dd = lin(v * (d0 + a), v * (d1 - a), 5)
            zz = lin(z0 + a, z1 - a, 6)
            return tra([[A(su, M + d, z) for z in zz] for d in dd], [[A(tetto(z, d) - giu, M + d, z) for z in zz] for d in dd])  # noqa: B023
        r = blocco(0.0, b, s - 0.3)
        meno(r, [blocco(1.2, b + 1.2, s + 0.2)])
        fondi(o, r)
        viti += [(p if v > 0 else Vector((p.x, 2 * M - p.y, p.z)), GIU, "vite_cerniera_portellone", T.STRETTO_CERN) for p in T.VITI_CERN_P]
    import rivestimenti as R                        # alette parasole, nella prima centina
    viti += [(Vector((p.x, 2 * M - p.y if s else p.y, p.z)), GIU, "vite_rivestimento", k) for p, k in zip(R.VITI_ALETTA, R.STRETTO_ALETTA) for s in (False, True)]
    for q in viti:
        fondi(o, dado_saldato(*q))
    meno(o, [filettato(*q[:3]) for q in viti])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
