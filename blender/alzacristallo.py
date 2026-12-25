"""Alzacristallo a guida unica con cavo: la stessa forma per la porta davanti (motorino) e per quella dietro (manovella). Dal disegno Fiat 7005M26: una guida, due guaine, due dadi alla guida e due al motorino.

La guida segue l'arco del vetro (blender/superfici.py): il corsoio gira attorno allo stesso centro del vetro e resta nella guida.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from porte import A, AV, DX, DZ_ALZA, FERMI_GUIDA, FERMI_MOTORE, PLASTICA_NERA, RAGGIO_VETRO, SU_TAMBURO, SU_VETRO, S_VETRO, Y_VETRO, ZINCATO, Z_GUIDA, Z_TAMBURO, asta, faccia_dado, finito, fondi, lin, meno, nella_porta, quote, scatola, tra  # noqa: E402
from auto import giro, morbida, tubo  # noqa: E402
from minuteria import gambo  # noqa: E402

SOTTO_VETRO = SU_VETRO + RAGGIO_VETRO * math.asin((814.0 - SU_VETRO) / RAGGIO_VETRO)     # bordo basso del vetro alzato, misurato lungo l'arco
FONDO, TESTA = 468.0, 842.0                         # estremi della guida
SPORGE = 5.8                                        # prigioniero oltre la lamiera


def arco(su, k, z):
    """Punto a distanza k dal centro del vetro: negativo = verso l'abitacolo."""
    a = (su - SU_VETRO) / RAGGIO_VETRO
    return A(SU_VETRO + (RAGGIO_VETRO + k) * math.sin(a), Y_VETRO - RAGGIO_VETRO + (RAGGIO_VETRO + k) * math.cos(a), z)


def lastra(su0, su1, k0, k1, z0, z1, n=16):
    return tra(*[[[arco(su, k, z) for su in lin(su0, su1, n)] for z in (z0, z1)] for k in (k1, k0)])


def prigioniero(p, fino):
    """Perno M6 saldato: passa la lamiera della porta e prende il dado dal lato dell'abitacolo."""
    q = quote("dado_alzacristallo")
    r = q["diametro_filetto"] / 2
    return giro([*gambo(r, q["passo_filetto"], SPORGE), (r - 0.1, 0.4), (r - 0.1, fino), (0, fino), (0, -SPORGE)], p, DX, 32)


def guida(dz):
    z = Z_GUIDA + dz
    o = lastra(FONDO, TESTA - 6.0, -10.0, -4.0, z - 12.0, z + 12.0, 24)
    meno(o, [lastra(FONDO - 9.0, TESTA + 9.0, -8.5, 4.0, z - 10.5, z + 10.5, 24)])
    fondi(o, lastra(TESTA - 11.0, TESTA, -10.0, -3.8, z - 13.0, z + 13.0))
    fondi(o, lastra(FONDO - 6.0, FONDO + 5.0, -10.0, -3.8, z - 13.0, z + 13.0))
    for su, zf in FERMI_GUIDA:
        p = faccia_dado(su, zf + dz)
        y = nella_porta(su, zf + dz, 0.95)          # faccia della lamiera, dentro la porta
        fino = arco(su, -9.6, z).y
        fondi(o, asta(A(su, y, z), A(su, fino, z), 7.0, 32, 0.2))
        fondi(o, prigioniero(p, fino - p.y - 0.5))
    return o


def corsoio(dz, rotto=False):
    z = Z_GUIDA + dz
    o = lastra(SOTTO_VETRO - 14.0, SOTTO_VETRO + 14.0, -3.6, 5.5, z - 15.0, z + 15.0)
    fondi(o, lastra(SOTTO_VETRO - 13.0, SOTTO_VETRO + 13.0, -6.2, -3.3, z - 3.0, z + 9.5))
    s = S_VETRO / 2 + 0.2
    meno(o, [lastra(SOTTO_VETRO - 0.2, SOTTO_VETRO + 30.0, -s, s, z - 30.0, z + 30.0)])
    if rotto:                                       # difetto tipico: si spezza il labbro che tiene il vetro
        meno(o, [lastra(SOTTO_VETRO - 3.0, SOTTO_VETRO + 30.0, 0.0, 20.0, z - 30.0, z + 30.0)])
    return o


def guaine(dz):
    zt, k = Z_TAMBURO + dz, -7.0
    z = Z_GUIDA + dz - 13.2
    a, c = arco(TESTA - 5.5, k, z), arco(FONDO + 1.0, k, z)
    alta = [a, a + AV * 22, A(790.0, arco(790.0, k, 0).y, z - 40.0), A(560.0, 70.0, zt + 14.0), A(SU_TAMBURO + 28.4, 70.0, zt)]
    bassa = [c, A(SU_TAMBURO, 70.0, zt + 28.3)]
    return [tubo(morbida(p, 18.0, 5.0), 2.6, 12) for p in (alta, bassa)]


def filo(dz):
    """Il cavo d'acciaio nella guida."""
    z = Z_GUIDA + dz - 7.0
    return tubo([arco(su, -6.5, z) for su in lin(FONDO + 5.3, TESTA - 11.3, 24)], 0.9, 8)


def base_meccanismo(dz, spesso):
    """Scatola del tamburo con le due orecchie sui prigionieri."""
    z, su = Z_TAMBURO + dz, SU_TAMBURO
    y = nella_porta(su, z, 1.15)                      # la lamiera e' curva: mezzo millimetro d'aria ai bordi
    o = asta(A(su, y, z), A(su, y + spesso, z), 28.0, 56, 1.0)
    for s, zf in FERMI_MOTORE:
        fondi(o, scatola(s - 9.0, s + 9.0, y + 0.05, y + 4.0, min(z, zf + dz) - (9.0 if zf + dz < z else 0), max(z, zf + dz) + (9.0 if zf + dz > z else 0), 0.4))
        p = faccia_dado(s, zf + dz)
        fondi(o, prigioniero(p, y + 3.5 - p.y))
    return o, y
