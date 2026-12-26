"""Guarnizione del vano porta: un anello di gomma, bulbo tra porta e scocca e labbro che abbraccia il bordo della lamiera. Coordinate dell'auto, lato destro."""
from porte import A, FACCIA_PORTA, Fianco, PORTE, SU_CERNIERE, Z_CERNIERE, box, fondi, meno, quote, scatola, DZ  # noqa: F401

from comune import interseca

GOMMA_G = ((0.03, 0.03, 0.032), 0.0, 0.95)


def fascia(c, poly, p0, p1):
    """Come `ritaglio`, ma sulla stessa griglia della porta: dove la pelle piega, le due superfici restano parallele."""
    o = Fianco.lastra(p0, p1, c)
    interseca(o, Fianco.prisma(poly))
    return o


def anello(quale, tagliata):
    """Bulbo tra la porta chiusa (profondita' 50) e la battuta della scocca (56)."""
    q, c = quote(f"guarnizione_porta_{quale}"), PORTE[quale]
    fuori, dentro = c.buffer(-14.0), c.buffer(-14.0 - q["larghezza"])
    o = fascia(c, fuori, 50.4, 50.4 + q["altezza"])
    fondi(o, fascia(c, c.buffer(-28.4), 53.0, 75.0))      # labbro dentro il bordo
    fondi(o, fascia(c, dentro.buffer(0.5), 52.0, 50.4 + q["altezza"]))
    meno(o, [Fianco.prisma(c.buffer(-30.6))])
    from cellula import battuta_porte
    scocca = Fianco.lastra(55.8, 130.0, battuta_porte())
    meno(scocca, [Fianco.prisma(c.buffer(-28.2))])
    meno(o, [scocca])
    # Alle cerniere il bulbo si interrompe: li' davanti gira l'ala mobile.
    z = Z_CERNIERE[0] + (DZ if quale == "post" else 0.0)
    for su in SU_CERNIERE:
        meno(o, [scatola(su - 33.0, su + 33.0, pelle_(z, su) - 56.6, 140.0, z - 40.0, z + 80.0, 0)])
    if quale == "ant":      # la plancia arriva al bordo: li' resta il solo bulbo, sopra la staffa della traversa
        davanti = Fianco.prisma(c.buffer(-25.5))
        interseca(davanti, scatola(535.0, 885.0, -60.0, 140.0, 395.0, 575.0, 0))
        meno(o, [davanti, scatola(540.0, 806.0, 0.0, 49.5, 395.0, 475.0, 0), scatola(685.0, 806.0, 0.0, 70.0, 433.3, 475.0, 0)])
    else:                   # spina dei fili della porta e raccordo dello sfiato
        meno(o, [scatola(208.0, 252.0, 0.0, 54.0, 1365.8, 1400.0, 0), scatola(585.0, 610.0, 0.0, 38.0, 2015.0, 2040.0, 0)])
    if tagliata:
        z0, s0, z1, _ = c.bounds
        zz = z0 + (z1 - z0) * 0.55
        meno(o, [scatola(s0 - 5.0, s0 + 26.0 + 0.2, -60.0, 140.0, zz, zz + 9.0, 0)])
    return o


def pelle_(z, su):
    from superfici import pelle
    return pelle(z, su)
