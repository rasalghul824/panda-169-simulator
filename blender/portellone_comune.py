"""Dentro e attorno al portellone: serratura (N57 con I33), scontrino, molle a gas, tergilunotto (N16), fili. Coordinate dell'auto; superfici in blender/superfici.py, montaggio in blender/porte.py.

Dalle fonti: scontrino con viti M6 a 8 Nm in asole (manuale Fiat 7015A10); molla a gas 502 mm da estesa, corsa 193-199, cilindro 18, stelo 8, 280 N; spazzola da 330; serratura con due spine, 3 e 2 vie.
Tutte le posizioni sono ipotesi, scelte perche' lo smontaggio torna e niente si tocca.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from superfici import A, AV, DX, GIOCO, IND, M, SU, SX, Vector, lin, quote, z_portellone  # noqa: E402

PROF = 40.0                                         # spessore del portellone
SPORGE_BORCHIA = 1.8                                # le borchie piane sporgono dalla lamiera interna: li' si appoggiano le orecchie
S_ORECCHIA = 3.0


def dentro(su, d):
    """z della lamiera interna."""
    return z_portellone(su, d) - PROF


def borchia(su, d):
    return dentro(su, d) - SPORGE_BORCHIA


def sotto_testa(su, d):
    """Punto della vite che stringe un'orecchia sulla borchia. La testa guarda avanti, verso il bagagliaio."""
    return A(su, M + d, borchia(su, d) - S_ORECCHIA - 2 * GIOCO)


STRETTO = S_ORECCHIA + 2 * GIOCO + SPORGE_BORCHIA + 0.75        # orecchia, borchia e lamiera

# --- Serratura e scontrino ---------------------------------------------------------------------------------------------
SU_BRACCIO = (606.0, 648.0)                         # braccio dello scontrino, quando entra nel portellone
SU_FORCHETTA = 630.0
Z_BARRA = 2782.0                                    # barra verticale dello scontrino, a portellone chiuso
PERNO_FORCHETTA_P = (10.0, Z_BARRA)                 # d, z
R_FORCHETTA_P = 15.0
CORPO = (610.0, 664.0, -34.0, 50.0, 2752.0, 2798.5)     # su0, su1, d0, d1, z0, z1
INTAGLIO = (588.0, 668.0, -38.0, 54.0, 2764.0, 2799.0)  # apertura nella lamiera interna
VITI_SERR_P = [(642.0, -54.0), (642.0, 70.0), (686.0, 8.0)]
SPINA_N57 = A(628.0, M + 33.0, 2727.0)              # guardano avanti
SPINA_I33 = A(637.0, M - 23.0, 2744.0)
MENSOLA_P = (582.3, 34.0, 2704.0, 2744.4)           # faccia alta, mezza larghezza, z: mensolina dello scontrino sulla coda
BASE_SCONTRINO = MENSOLA_P[0] + GIOCO
S_BASE = 3.0
VITI_SCONTR_P = [A(BASE_SCONTRINO + S_BASE + GIOCO, M + d, 2716.0) for d in (-20.0, 20.0)]

# --- Tergilunotto -----------------------------------------------------------------------------------------------------
PERNO_T = A(814.0, M, z_portellone(814.0, 0.0))     # dove l'albero esce dalla lamiera
PENDE_T = 0.296                                     # pendenza media del vetro: l'albero gli e' perpendicolare
_n = math.hypot(1.0, PENDE_T)
ASSE_T = Vector((-PENDE_T / _n, 0, 1 / _n))
SU_T = Vector((-1 / _n, 0, -PENDE_T / _n))          # verso l'alto, lungo il vetro
MOTORE_T = (776.0, 846.0, -42.0, 58.0, 2738.0, 2790.0)
FORO_T = (771.0, 851.0, -47.0, 63.0)
VITI_TERGI = [(838.0, -68.0), (838.0, 84.0), (756.0, 8.0)]
SPINA_N16 = A(800.0, M + 26.0, 2730.0)
GIRO_T = 75.0                                       # gradi di spazzolata: con il perno sotto il vetro di piu' non ci sta
SPAZZOLA = (45.0, 375.0, 62.0)                      # u0, u1 e distanza dal perno, a riposo: 330 mm di catalogo
CERNIERA_T = 34.0                                   # u della cerniera a molla del braccio
MOZZO_T = 9.0                                       # inizio del mozzo lungo l'albero
FILETTO_T = 22.0                                    # faccia d'appoggio del dado


def nel_piano(u, v, w):
    """Punto nel sistema del tergilunotto: u di lato, v in alto lungo il vetro, w in fuori."""
    return PERNO_T + DX * u + SU_T * v + ASSE_T * w


def quota_vetro(u, v, sotto=2.0):
    """w della faccia esterna del vetro (sotto la pelle di 2 mm) davanti al punto u, v."""
    w = 0.0
    for _ in range(12):
        p = nel_piano(u, v, w)
        w += (z_portellone(-p.x, p.y - M) - sotto - p.z) / (ASSE_T.z + ASSE_T.x * -0.25)
    return w


def alzate(n=15):
    """Quanto deve alzarsi il braccio sulla cerniera (gradi) perche' la gomma sfiori il vetro, per n + 1 posizioni."""
    u0, u1, v = SPAZZOLA
    filo = [(u, v, quota_vetro(u, v) + 0.35) for u in lin(u0, u1, 23)]
    out = []
    for k in range(n + 1):
        t = math.radians(GIRO_T * k / n)
        c, s = math.cos(t), math.sin(t)

        def luce(a):
            peggio = 1e9
            for u, vv, w in filo:
                x, h = u - CERNIERA_T, w - MOZZO_T - 8.0
                uu, ww = CERNIERA_T + x * math.cos(a) - h * math.sin(a), MOZZO_T + 8.0 + x * math.sin(a) + h * math.cos(a)
                peggio = min(peggio, ww - quota_vetro(uu * c - vv * s, uu * s + vv * c))
            return peggio
        a0, a1 = -0.3, 0.3
        for _ in range(40):
            m = (a0 + a1) / 2
            a0, a1 = (m, a1) if luce(m) < 0.3 else (a0, m)
        out.append(round(math.degrees(a1), 4))
    out[0] = 0.0                                    # a riposo la gomma e' gia' sagomata sul vetro
    return out


# --- Molle a gas ------------------------------------------------------------------------------------------------------
ATTACCO_P = Vector((-1075.0, M + 580.0, 2648.0))    # centro della sfera sul portellone chiuso, lato destro
ATTACCO_S = Vector((-780.0, M + 650.0, 2570.0))     # centro della sfera sulla fiancata
SFERA = 18.0                                        # dal piano d'appoggio del perno al centro della sfera
MENSOLA_MP = (1058.0, 1092.0, 542.5, 580.0 - SFERA)     # su0, su1, d0, d1 della mensolina sul portellone
MENSOLA_MS = (760.0, 800.0, 650.0 + SFERA, 712.0)       # e di quella sulla fiancata
QMG = quote("molla_gas_portellone")
TESTINA = 12.0                                      # dal centro della sfera al cilindro o allo stelo


def base_molla(p, s):
    """Assi della molla tesa tra le due sfere: x di lato, z dalla fiancata al portellone. Stessi conti di tests/abitacolo.py e game/script/porte.gd."""
    z = (p - s).normalized()
    x = (DX - z * z.y).normalized()
    return x, z.cross(x), z


# --- Fili --------------------------------------------------------------------------------------------------------------
PASSA_P = (A(1190.0, M - 525.0, 2616.0), A(1176.0, M - 525.0, dentro(1176.0, 525.0)))        # scocca, portellone
INNESTO_P = A(1150.0, M - 566.0, 2556.0)            # faccia della presa, guarda in basso


def nel_montante(su):
    """Punto a mezzo spessore accanto al lunotto, a sinistra: li' passano i fili."""
    from superfici import mezzo_portellone
    d = mezzo_portellone(su) - 37.0
    return A(su, M - d, z_portellone(su, d) - PROF * 0.55)


# --- Lavalunotto e tamponi ---------------------------------------------------------------------------------------------
UGELLO_P = 1208.5                                   # su, in mezzo sopra il lunotto
PASSA_T = tuple(Vector((p.x, 2 * M - p.y, p.z)) for p in PASSA_P)       # soffietto del tubo, a destra: lo specchio di quello dei fili
ACCESSO_U = (1187.0, 1195.5, 18.0)                  # apertura dietro il terzo stop: su0, su1, mezza larghezza
TAMPONE_P = (640.0, 601.0)                          # su, d
Z_TAMPONE = 2718.0                                  # faccia della mensolina sulla coda
STAFFA_T = 1.6

# --- Cerniere ----------------------------------------------------------------------------------------------------------
# Dal manuale Fiat (7015A14): dadi M6 a 8 Nm sul portellone, viti M8 a 30 Nm sulla scocca, da sotto, tolto il cielo.
D_CERNIERA = 380.0
S_CERNIERA = 2.5
SOTTO_TETTO = 1225.9                                # faccia bassa del rinforzo sotto il tetto
ALA_CERNIERA = 3.0
RINFORZO = (340.0, 420.0, 2596.0, 2650.0)           # d0, d1, z0, z1
VITI_CERN_P = [A(SOTTO_TETTO - ALA_CERNIERA - 2 * GIOCO, M + D_CERNIERA, z) for z in (2608.0, 2628.0)]
STRETTO_CERN = ALA_CERNIERA + 2 * GIOCO + 1.2
SPORGE_PRIG = 7.0                                   # prigionieri M6 oltre la cerniera


def gradino(d):
    """su della faccia alta del gradino in cima al portellone, dove si appoggia la cerniera."""
    from superfici import LineString, contorno_portellone
    return contorno_portellone().buffer(-12.0).intersection(LineString([(d, 900.0), (d, 1400.0)])).bounds[3]


SU_GRADINO = max(gradino(D_CERNIERA - 22.0), gradino(D_CERNIERA + 22.0)) + GIOCO
PRIGIONIERI = [A(SU_GRADINO + S_CERNIERA + GIOCO, M + D_CERNIERA + d, 2655.6) for d in (-13.0, 13.0)]      # faccia d'appoggio del dado

# --- Maniglia, luci targa, targa, terzo stop ---------------------------------------------------------------------------
MANIGLIA_P = (744.0, 788.0, 205.0, 2836.0)          # su0, su1, mezza larghezza, z della faccia esterna
VITI_MAN = [(770.0, -185.0), (770.0, 185.0)]


def vite_maniglia(su, d):
    """Sotto-testa, dentro il portellone, su un appoggio piano di 1 mm."""
    return A(su, M + d, z_portellone(su, d) - 1.75 - GIOCO)


LUCE_T = (744.2, 760.7, 130.0, 2801.2, 2834.0)      # su0, su1, d del centro, z0, z1
SU_LAMPADA_T, Z_LAMPADA_T = 752.6, 2818.0
SPINA_TARGA = A(753.0, M + 130.0, 2795.0)           # quella destra; guardano avanti, dentro il portellone
PULSANTE = (28.0, 62.0)                             # d0, d1
SPINA_MAN = A(757.0, M + 45.0, 2795.0)
TARGA_P = (625.0, 735.0)
F40 = (1159.0, 1183.0, 80.0)                        # su0, su1, mezza larghezza: dietro il lunotto, in alto
VITI_F40 = [(1190.0, -60.0), (1190.0, 60.0)]          # dal libretto: due viti tengono il ricoprimento
SPINA_F40 = A(1171.0, M - 50.0, dentro(1171.0, 50.0) - 9.0)
FORO_F40 = A(1193.2, M - 104.0, dentro(1193.2, 104.0))

# --- Pannello interno --------------------------------------------------------------------------------------------------
PANNELLO_P = (42.5, 45.0)                           # profondita' delle due facce
GOBBA = (606.0, 861.0, -228.0, 122.0, 2694.0)       # copre serratura, motorino e fili
VITI_PAN = [(634.0, -330.0), (634.0, 330.0)]
BOTTONI = [(su, s * d) for su, d in ((634.0, 520.0), (740.0, 520.0), (850.0, 480.0), (850.0, 260.0)) for s in (-1, 1)]


def sotto_bottone(su, d):
    return A(su, M + d, z_portellone(su, d) - PANNELLO_P[1] - 1.0 - GIOCO)
