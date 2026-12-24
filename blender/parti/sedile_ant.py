"""Sedile anteriore: seduta e schienale imbottiti, slitte che scorrono nelle guide. In sede a meta' corsa, lato destro; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, DX, D_SEDILE, GUIDA, IND, M, PIEDE_SCH, PIEDI_SEDILE, RECLINA, SU, TESSUTO, asta, finito, fondi, genera, math, meno, piastra, quote, scatola, su_schienale  # noqa: E402
from comune import come_fusione, uv_cubica  # noqa: E402
from guida_sedile import SU_SLITTA  # noqa: E402

ID = "sedile_ant"


def imbottito(pezzi, voxel=9.0, triangoli=14000):
    from interni import somma
    o = somma(pezzi)
    come_fusione(o, voxel, 6, triangoli)
    return o


def cuscino(z0, z1, su0, su1, y0, y1, alza=22.0):
    """Seduta: piu' alta davanti, coi fianchi rialzati."""
    p = [(z0 + 25, su0), (z1, su0), (z1, su1 - alza), (z0 + 60, su1), (z0 + 12, su1 - 14), (z0, su1 - 50)]
    return piastra(p, (0, y1, 0), IND, SU, y1 - y0, 12)


def schienale(piede, gradi, alto, y0, y1, grosso):
    q = lambda h, a: su_schienale(piede, gradi, h, a)[::-1]  # noqa: E731
    g = grosso / 2
    return piastra([q(0, -g), q(alto - 40, -g * 0.8), q(alto, -g * 0.3), q(alto, g * 0.5), q(alto * 0.45, g * 1.15), q(0, g)][::-1], (0, y1, 0), IND, SU, y1 - y0, 14)


def crea(variante="buono"):
    q = quote(ID)
    y, k = M + D_SEDILE, q["larghezza"] / 2
    pezzi = [cuscino(870.0, 1370.0, 150.0, 335.0, y - k, y + k), schienale(PIEDE_SCH, RECLINA, q["altezza_schienale"], y - k + 12, y + k - 12, 105.0)]
    for v in (-1, 1):                               # fianchi
        a, c = sorted((y + v * k, y + v * (k - 62)))
        pezzi.append(cuscino(900.0, 1360.0, 160.0, 356.0, a, c, 18.0))
        a, c = sorted((y + v * (k - 12), y + v * (k - 70)))
        pezzi.append(schienale((PIEDE_SCH[0] + 60, PIEDE_SCH[1] + 10), RECLINA, q["altezza_schienale"] - 190, a, c, 150.0))
    if variante != "buono":                         # fianco schiacciato e consumato, dal lato di chi sale
        for x in pezzi:
            meno(x, [asta(A(430.0, y + k + 6.0, 1010.0), A(430.0, y + k + 6.0, 1240.0), 118.0, 48, 20.0)])
    stoffa = imbottito(pezzi)
    # Telaio: due slitte unite da due traverse, con quattro gambe che entrano nella seduta.
    b0, b1 = SU_SLITTA
    ferro = None
    for p in PIEDI_SEDILE:
        s = scatola(b0, b1, p - 9, p + 9, 890.0, 1320.0, 1)
        for z in (930.0, 1280.0):
            fondi(s, scatola(b1 - 1, 149.0, p - 7, p + 7, z - 14, z + 14, 1))
        ferro = s if ferro is None else (fondi(ferro, s) or ferro)
    for z in (930.0, 1280.0):
        fondi(ferro, asta(A(128.0, PIEDI_SEDILE[0], z), A(128.0, PIEDI_SEDILE[1], z), 9.0, 32))
    uv_cubica(stoffa, 60)
    return finito(ID, [(stoffa, "tessuto", TESSUTO), (ferro, "telaio", GUIDA)], 60)


if __name__ == "__main__":
    genera(ID, crea)
