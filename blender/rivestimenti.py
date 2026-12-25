"""Rivestimenti dell'abitacolo, cinture dietro, soglie, alette, maniglie e specchietto: posizioni e contorni comuni. Coordinate dell'auto; superfici in blender/superfici.py.

Dal manuale Fiat (7040H, 7040L, 7065) vengono i pezzi, l'ordine e le viti; dal 7065B le coppie delle cinture dietro. Misure e posti sono ipotesi, tenute lontane da cio' che c'e' gia'.
Contorni in (z, su), profondita' p dalla pelle della fiancata verso l'abitacolo: la lamiera interna e' a 76.
"""
import math

from superfici import A, DX, FISSO, Fianco, GIOCO, GIU, IND, LineString, M, PORTE, Polygon, SU, SX, Vector, asta, box, cima_fianco, contorno_fiancata, davanti_tetto, fondi, foro, interseca, lin, meno, pelle, quote, ritaglio, scatola, tetto, tondo, tra, verso_y, z_parabrezza  # noqa: F401
from superfici import somma  # noqa: F401

LAMIERA = 76.0                                      # faccia interna della fiancata
S_FIANCATA, S_TETTO = quote("fiancata")["spessore"], quote("tetto")["spessore"]


def dentro(z, su, p):
    """Punto a profondita' p sotto la pelle destra."""
    return A(su, pelle(z, su) - p, z)


# --- Viti dei rivestimenti: M5 -----------------------------------------------------------------------------------------
QV = quote("vite_rivestimento")
SOTTO_RIV = 80.0                                    # sotto-testa nella fiancata
VITI_PANNELLO = [(2215.0, 760.0), (2215.0, 470.0)]  # pannello laterale dietro
VITE_MONTANTE = (1334.0, 43.0)                      # sotto l'arrotolatore
# Maniglie sul longherone del tetto: centri delle tre, dove l'auto le ha. Due viti ciascuna.
Z_MANIGLIE = {"ant": 1090.0, "post": 1665.0}
PASSO_MAN, SU_MAN, SOTTO_MAN = quote("maniglia_tetto")["interasse"], 1210.0, 88.0
VITI_MANIGLIA = {k: [dentro(z, SU_MAN, SOTTO_MAN) + IND * (v * PASSO_MAN / 2) for v in (-1, 1)] for k, z in Z_MANIGLIE.items()}
for _k, _z in Z_MANIGLIE.items():                   # stesso y: la maniglia e' dritta
    for _p in VITI_MANIGLIA[_k]:
        _p.y = dentro(_z, SU_MAN, SOTTO_MAN).y
STRETTO_MAN = SOTTO_MAN - LAMIERA + S_FIANCATA


def sotto_cielo(z, d):
    """Faccia di sotto del cielo (blender/parti/cielo_tetto.py)."""
    return tetto(z, d) - 21.0 - quote("cielo_tetto")["spessore"] - 10.0 * (d / 540.0) ** 4


# Alette parasole: perno fuori, gancio dentro, avvitati nella prima centina del tetto.
Z_ALETTA, D_PERNO, D_GANCIO, S_BASE = 960.0, 436.0, 132.0, 4.0
VITI_ALETTA = [A(sotto_cielo(Z_ALETTA, d) - S_BASE - g, M + d, Z_ALETTA) for d, g in ((D_PERNO, 3.0), (D_GANCIO, 1.6))]       # il cielo e' curvo, la base piana
STRETTO_ALETTA = [(tetto(Z_ALETTA, d) - S_TETTO - 16.0 + 0.6) + p.x for d, p in zip((D_PERNO, D_GANCIO), VITI_ALETTA)]


def viti_fiancata():
    """Viti dei rivestimenti e della cintura dietro che si avvitano nella fiancata: (sotto-testa, verso della testa, vite, lamiere strette)."""
    s = SOTTO_RIV - LAMIERA + S_FIANCATA
    out = [(dentro(z, su, SOTTO_RIV), SX, "vite_rivestimento", s) for z, su in (*VITI_PANNELLO, VITE_MONTANTE)]
    out += [(p, SX, "vite_rivestimento", STRETTO_MAN) for v in VITI_MANIGLIA.values() for p in v]
    out += [(dentro(*VITE_ARROTOLATORE, SOTTO_ARR), SX, "vite_cintura_post", SOTTO_ARR - LAMIERA + S_FIANCATA)]
    return out + [(dentro(*VITE_BASSA_P, SOTTO_RIV), SX, "vite_sedile", s)]


# --- Cintura dietro -----------------------------------------------------------------------------------------------------
Z_ARR = 2500.0
VITE_ARROTOLATORE, SOTTO_ARR = (Z_ARR, 896.0), 84.0            # M10x1,25 a 40 Nm
ARROTOLATORE = (922.0, 990.0)                       # su della cassa
VITE_BASSA_P = (2112.0, 370.0)                      # M8 a 20 Nm
FACCIA_NASTRO = 150.0                               # il nastro corre davanti ai rivestimenti
FESSURA = box(Z_ARR - 31.0, 868.0, Z_ARR + 31.0, 884.0)
# Fibbia: ancorata al piano sopra il serbatoio, tra seduta e schienale.
FIBBIA = (130.0, 1981.0)                            # d, z
SU_SERBATOIO = 255.0 + quote("pianale")["spessore"]
VITE_FIBBIA = A(SU_SERBATOIO + 4.0 + 2 * GIOCO, M + FIBBIA[0], FIBBIA[1])
STRETTO_FIBBIA = -VITE_FIBBIA.x - 255.0

# --- Contorni dei rivestimenti ---------------------------------------------------------------------------------------------
P_QUARTO, P_PANNELLO, P_BAGAGLIAIO, P_MONTANTE, P_SOTTO, P_SOPRA = 137.0, 140.0, 101.0, 112.0, 128.0, 90.0       # profondita' della faccia a vista
QUARTO = tondo(Polygon([(2036, 802), (2550, 802), (2588, 960), (2582, 1100), (2036, 1100)]), 10.0).difference(tondo(FISSO.buffer(-6.0), 10.0))
PANNELLO = tondo(Polygon([(2036, 556), (2110, 444), (2238, 444), (2238, 795), (2036, 795)]), 9.0)
BAGAGLIAIO = tondo(box(2244, 402, 2546, 795), 14.0)
LUCE_BAGAGLIAIO = box(2432.0, 628.0, 2508.0, 692.0)            # apertura per G40, solo a sinistra
SOTTO_M = box(1296.0, 29.0, 1371.0, 290.0)          # montante centrale: copre l'arrotolatore davanti
SOPRA_M = box(1292.0, 293.0, 1376.0, 922.0)


def contorno_montante_ant():
    c = contorno_fiancata().difference(PORTE["ant"].buffer(-27.0)).intersection(box(560.0, 905.0, 890.0, 1186.0))
    c = max(getattr(c, "geoms", [c]), key=lambda g: g.area)
    return tondo(c.buffer(-2.0), 6.0)


def conchiglia(poly, p, s, aperto=None, fori=(), da=LAMIERA + 0.6):
    """Guscio di plastica appoggiato alla lamiera: faccia a vista a profondita' p, bordi tutto intorno salvo dove `aperto` li taglia."""
    o = ritaglio(Fianco, poly, da, p)
    vano = poly.buffer(-s, join_style=2)
    if aperto is not None:
        vano = vano.union(aperto.intersection(poly.buffer(30.0)))
    u = Fianco.lastra(da - 20.0, p - s, poly.buffer(32.0))
    interseca(u, Fianco.prisma(max(getattr(vano, "geoms", [vano]), key=lambda g: g.area) if vano.geom_type != "Polygon" else vano))
    meno(o, [u])
    for f in fori:
        t = Fianco.lastra(da - 20.0, p + 20.0, f.buffer(5.0))
        interseca(t, Fianco.prisma(f))
        meno(o, [t])
    return o


def pozzetto(o, z, su, p):
    """Incavo per una vite che dalla faccia a vista arriva alla lamiera."""
    q = dentro(z, su, SOTTO_RIV)
    fondi(o, asta(q + DX * (SOTTO_RIV - LAMIERA - 0.6), q + SX * (p - SOTTO_RIV - 0.6), 10.5, 40, 0.2))
    meno(o, [asta(q + DX * 0.03, q + SX * 80.0, 8.5, 40, 0), foro(q, DX, 2.75, 9)])


# --- Soglie --------------------------------------------------------------------------------------------------------------
SOGLIA_Z, RACCORDO_Z = (540.0, 1290.0), (412.0, 537.0)
VITI_SOGLIA = {"soglia": A(17.6, 8.0, 1272.0), "raccordo": A(17.6, 8.0, 430.0)}
SU_SOTTOPORTA, S_SOTTOPORTA = 12.0, quote("sottoporta")["spessore"]
STRETTO_SOGLIA = 17.6 - SU_SOTTOPORTA + S_SOTTOPORTA

# --- Specchietto -----------------------------------------------------------------------------------------------------------
N_VETRO = Vector((0.807, 0.0, 0.59))                # verso l'abitacolo
PIASTRINA = A(1168.0, M, z_parabrezza(1168.0, 0.0)) + N_VETRO * (quote("parabrezza")["spessore"] + 0.35)


def sedi():
    zero = Vector((0, 0, 0))
    lati = (("destro", False), ("sinistro", True))
    out = [("specchietto_int", "specchietto_int", zero, None, False), ("tappeto_bagagliaio", "tappeto_bagagliaio", zero, None, False)]
    for i in ("cintura_post", "fibbia_post", "soglia", "raccordo_soglia", "aletta_parasole", "rivestimento_montante_ant", "rivestimento_montante_sup", "rivestimento_montante_inf", "rivestimento_quarto", "pannello_laterale_post", "rivestimento_bagagliaio"):
        out += [(f"{i} {n}", i, zero, None, s) for n, s in lati]
    sp = lambda p, s: Vector((p.x, 2 * M - p.y, p.z)) if s else p  # noqa: E731
    man = [("ant destra", "ant", False), ("post destra", "post", False), ("post sinistra", "post", True)]
    for n, k, s in man:
        o = dentro(Z_MANIGLIE[k], SU_MAN, SOTTO_MAN)
        out += [(f"maniglia_tetto {n}", "maniglia_tetto", o, None, s)]
        out += [(f"vite_rivestimento maniglia {n} {j}", "vite_rivestimento", sp(p, s), verso_y(DX if s else SX), False) for j, p in enumerate(VITI_MANIGLIA[k])]
    for n, s in lati:
        v = verso_y(DX if s else SX)
        out += [(f"vite_rivestimento pannello {n} {j}", "vite_rivestimento", sp(dentro(*p, SOTTO_RIV), s), v, False) for j, p in enumerate(VITI_PANNELLO)]
        out += [(f"vite_rivestimento montante {n}", "vite_rivestimento", sp(dentro(*VITE_MONTANTE, SOTTO_RIV), s), v, False)]
        out += [(f"vite_rivestimento aletta {n} {j}", "vite_rivestimento", sp(p, s), verso_y(GIU), False) for j, p in enumerate(VITI_ALETTA)]
        out += [(f"vite_rivestimento {k} {n}", "vite_rivestimento", sp(p, s), verso_y(SU), False) for k, p in VITI_SOGLIA.items()]
        out += [(f"vite_cintura_post arrotolatore {n}", "vite_cintura_post", sp(dentro(*VITE_ARROTOLATORE, SOTTO_ARR), s), v, False)]
        out += [(f"vite_cintura_post fibbia {n}", "vite_cintura_post", sp(VITE_FIBBIA, s), verso_y(SU), False)]
        out += [(f"vite_sedile cintura_post {n}", "vite_sedile", sp(dentro(*VITE_BASSA_P, SOTTO_RIV), s), v, False)]
    return out
