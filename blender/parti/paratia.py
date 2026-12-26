"""Paratia tra motore e abitacolo, coi passaggi di pedali, sterzo, tubi e cavi. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import A, DX, FORI_PARATIA, IND, M, PARATIA_Z, PRESA_ARIA, RIPIANO, SU, VERNICE, finito, fondi, foro, genera, meno, piastra, quote, scatola  # noqa: E402

ID = "paratia"


def crea(variante="nuova"):
    s = quote(ID)["spessore"]
    z0 = PARATIA_Z[0]
    m = [(650.0, 16.3), (650.0, 660.0), (594.0, 660.0), (594.0, RIPIANO + 0.8)]
    o = piastra([(M + d, su) for d, su in m] + [(M - d, su) for d, su in m[::-1]], (0, 0, z0), DX, SU, s, 0)
    # Ripiano sotto il parabrezza, col bordo che regge il vetro; in basso il labbro verso il pianale.
    fondi(o, scatola(RIPIANO, RIPIANO + 1.6, M - 594.0, M + 594.0, 225.0, z0 + s - 0.2, 0))
    fondi(o, scatola(RIPIANO + 0.4, RIPIANO + 3.0, M - 594.0, M + 594.0, 224.0, 225.6, 0))
    fondi(o, scatola(16.3, 17.9, M - 650.0, M + 650.0, z0 + 0.4, 319.4, 0))
    fori = FORI_PARATIA
    if variante != "nuova":                          # marcia dove ristagna l'acqua, dietro il ripiano
        fori = fori + [(745.0 - 9 * (k % 2), M + 210.0 + 13.3 * k, 10.5 - 1.3 * abs(k - 2)) for k in range(5)]
    meno(o, [foro(A(su, y, z0), IND, r, 9) for su, y, r in fori] + [scatola(PRESA_ARIA[0], PRESA_ARIA[1], PRESA_ARIA[2], PRESA_ARIA[3], z0 - 9, z0 + 9, 0)])
    from tergi import viti_tiranteria                 # dadi della tiranteria del tergicristallo
    from cellula import dado_saldato, filettato
    dadi = [(p, v, "vite_tergicristallo", 3.0 + 1.6 + 0.1) for p, v in viti_tiranteria()[:2]]
    for d in dadi:
        fondi(o, dado_saldato(*d))
    meno(o, [filettato(*d[:3]) for d in dadi])
    return finito(ID, [(o, "vernice_scocca", VERNICE if variante == "nuova" else ((0.33, 0.14, 0.05), 0.1, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
