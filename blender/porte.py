"""Porte, portellone, vetri, paraurti posteriore. Coordinate dell'auto; superfici e contorni in blender/superfici.py.

Dal manuale Fiat: cerniere avvitate con M8 a 32 Nm, due viti sulla scocca e una sulla porta; paraurti posteriore con tre viti per lato (sotto, di lato, sopra). Sagome e posizioni sono ipotesi.
`python3 blender/porte.py` scrive game/dati/porte.json: posizioni e moti letti da tests/abitacolo.py e game/script/gruppo_auto.gd.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from superfici import *  # noqa: E402,F401,F403
from superfici import A, AV, DX, DZ, Fianco, PORTA, PORTE, GIOCO, GIU, IND, M, P_BASSO, SU, SU_CERNIERE, box, dado_saldato, filettato, finestra, fondi, lin, meno, ritaglio, scatola, scatolato, tondo, tra, SU_VETRO, SX, Vector, Y_CERNIERE, Y_VETRO, RAGGIO_VETRO, Z_CERNIERE, pelle, quote, tetto, verso_y  # noqa: E402
from superfici import Polygon, dietro_tetto, mezzo_portellone  # noqa: E402
from carrozzeria import FACCIA_PORTA, VITI_CERNIERE  # noqa: E402
from cellula import CODA, scrivi  # noqa: E402

QC, QP = quote("cerniera_porta"), quote("paraurti_post")
APERTURA_PORTA, APERTURA_PORTELLONE, CORSA_VETRO = 60.0, 78.0, 9.0
PERNO_PORTELLONE = A(tetto(2674.0, 0) + 8.0, M, 2676.0)
S_ALA = QC["spessore"]                              # ali delle cerniere
_f = pelle(470.0, SU_CERNIERE[0] - 23.0) - 50.0 - GIOCO
ALA_MOBILE = (_f - S_ALA, _f)     # y dell'ala avvitata sulla porta, dietro la sua faccia interna
VITE_PORTA = [A(su, ALA_MOBILE[0] - GIOCO, 470.0) for su in SU_CERNIERE]
# Paraurti: sopra e sotto nella coda, di lato in un'aletta della coda.
SU_P, SOTTO_P = 585.0, 150.0
MUSO_P = 2838.0                                     # 3538 mm di lunghezza meno 700 di sbalzo davanti
S_P = QP["spessore"]
MENSOLA_ALTA = SU_P - S_P - 2 * GIOCO               # faccia alta della mensola della coda
MENSOLA_BASSA = SOTTO_P + S_P + 2 * GIOCO
D_SOPRA, D_LATO, D_SOTTO = 560.0, 690.0, 420.0
VITI_P_POST = [(A(SU_P + GIOCO, M + D_SOPRA, 2772.0), SU), (A(322.0, M + D_LATO, CODA[1] - 7.0 - GIOCO), AV), (A(SOTTO_P - GIOCO, M + D_SOTTO, 2722.0), GIU)]


def giro_post():
    """Meta' destra della pianta del paraurti: [(d, z)] dalla mezzeria all'arco della ruota."""
    z0, zl = 2566.0, 2650.0
    d1 = pelle(zl, 330.0) - M
    p = []
    for k in range(29):
        a = math.radians(90 * k / 28)
        p.append((d1 * math.sin(a) ** 0.45, zl + (MUSO_P - zl) * math.cos(a) ** 0.45 if k < 28 else zl))
    return p + [(pelle(z, 330.0) - M, z) for z in lin(zl, z0, 5)[1:]]


def specchio(p):
    return Vector((p.x, 2 * M - p.y, p.z))


def porta(quale, ammaccata=False):
    """Porta scatolata: pelle, controlamiera coi fori di lavoro, telaio del vetro, tasche delle cerniere."""
    c = PORTE[quale]
    s = quote(f"porta_{quale}")["spessore"]
    z0, _, z1, _ = c.bounds
    dentro = c.buffer(-60.0).intersection(box(0, 95.0, 3000, 760.0))
    zm = (z0 + z1) / 2
    o = scatolato(Fianco, c, PORTA, s, (), [finestra(quale)], (c.buffer(-11.0), 12.0))
    vani = [dentro.intersection(box(z0 + 95.0, 330.0, z1, 700.0)), dentro.intersection(box(z0 + 60.0, 120.0, zm + 40.0, 290.0))]     # serratura e alzavetro, altoparlante
    for v in vani:
        meno(o, [ritaglio_dentro(tondo(v, 20.0))])
    meno(o, [lastra_vetro(vetro_poly(quale).buffer(1.2), 1.0)])
    dz = z0 - 409.0
    for su in SU_CERNIERE:
        meno(o, [scatola(su - 31.0, su + 31.0, -40.0, 104.0, z0 - 20.0, z0 + 24.0, 0)])
    if quale == "ant":
        meno(o, [scatola(540.0, 870.0, -60.0, 64.0, 380.0, 524.0, 0), *[scatola(su - 38.0, su + 38.0, -40.0, 76.0, 1290.0, 1350.0, 0) for su in SU_CERNIERE]])
    viti = [(p + Vector((0, 0, dz)), SX, "vite_cerniera_porta", S_ALA + 2 * GIOCO + 0.4 + s) for p in VITE_PORTA]
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti])
    return o


def ritaglio_dentro(poly):
    """Utensile che apre solo la controlamiera."""
    return ritaglio(Fianco, poly, PORTA - 4.0, PORTA + 12.0)


# Vetri delle porte: seguono l'arco `y_vetro`, 16 mm sotto la pelle dei finestrini.
S_VETRO = quote("vetro_porta_ant")["spessore"]


def vetro_poly(quale):
    f = finestra(quale)
    z0, s0, z1, _ = f.bounds
    return f.buffer(13.0).union(box(z0 - 13.0, s0 - 32.0, z1 + (13.0 if quale == "ant" else -4.0), s0 + 14.0).intersection(box(z0 - 13.0, 0, z1 + 13.0, 2000)))


def lastra_vetro(poly, piu=0.0):
    """Vetro sull'arco esatto: girando attorno al suo centro resta nella stessa guida."""
    z0, s0, z1, s1 = poly.bounds
    zz, ss = lin(z0 - 5, z1 + 5, 6), lin(s0 - 5, s1 + 5, 24)
    h = S_VETRO / 2 + piu
    o = tra(*[[[A(SU_VETRO + (RAGGIO_VETRO + k) * math.sin((su - SU_VETRO) / RAGGIO_VETRO), Y_VETRO - RAGGIO_VETRO + (RAGGIO_VETRO + k) * math.cos((su - SU_VETRO) / RAGGIO_VETRO), z) for su in ss] for z in zz] for k in (h, -h)])
    from comune import interseca
    interseca(o, Fianco.prisma(poly))
    return o


def contorno_portellone():
    p = [(mezzo_portellone(su), su) for su in lin(P_BASSO + 4.0, 1212.0, 24)]
    p += [(d, tetto(dietro_tetto(d), d) - 23.0) for d in lin(552.0, 0.0, 12)]
    return tondo(Polygon(p + [(-d, su) for d, su in p[::-1]]).buffer(0), 16.0)


def finestra_portellone():
    p = [(mezzo_portellone(su) - 62.0, su) for su in lin(885.0, 1185.0, 12)]
    return tondo(Polygon(p + [(-d, su) for d, su in p[::-1]]), 34.0)


def sedi():
    zero = Vector((0, 0, 0))
    lati = (("destra", False), ("sinistra", True))
    out = [(i, i, zero, None, False) for i in ("parabrezza", "griglia_parabrezza", "portellone", "lunotto", "paraurti_post", "sportello_benzina")]
    for i in ("porta_ant", "porta_post", "vetro_porta_ant", "vetro_porta_post", "vetro_laterale", "specchio_est"):
        out += [(f"{i} {n}", i, zero, None, s) for n, s in lati]
    viti = []
    for quale, dz in (("ant", 0.0), ("post", DZ)):
        v = Vector((0, 0, dz))
        for n, s in lati:
            q = specchio if s else (lambda p: p)
            out += [(f"maniglia_porta {quale} {n}", "maniglia_porta", v, None, s)]
            out += [(f"cerniera_porta {quale} {n} {k}", "cerniera_porta", A(su, 0, dz), None, s) for k, su in enumerate(SU_CERNIERE)]
            viti += [(f"vite_cerniera_porta scocca {quale} {n} {k}", "vite_cerniera_porta", q(p + v), IND) for k, p in enumerate(VITI_CERNIERE)]
            viti += [(f"vite_cerniera_porta porta {quale} {n} {k}", "vite_cerniera_porta", q(p + v), DX if s else SX) for k, p in enumerate(VITE_PORTA)]
    for n, s in lati:
        q = specchio if s else (lambda p: p)
        viti += [(f"vite_paraurti_post {dove} {n}", "vite_paraurti_post", q(p), v) for dove, (p, v) in zip(("sopra", "lato", "sotto"), VITI_P_POST)]
    return out + [(n, i, p, verso_y(v), False) for n, i, p, v in viti]


def moti():
    r = lambda p: [round(c, 3) for c in p]  # noqa: E731
    asse = lambda z: r(A(0, Y_CERNIERE, z))  # noqa: E731
    return {"mezzeria": M, "cerniera_ant": asse(Z_CERNIERE[0]), "cerniera_post": asse(Z_CERNIERE[1]), "apertura_porta": APERTURA_PORTA, "perno_portellone": r(PERNO_PORTELLONE), "apertura_portellone": APERTURA_PORTELLONE,
            "perno_vetro": r(A(SU_VETRO, Y_VETRO - RAGGIO_VETRO, 0)), "corsa_vetro": CORSA_VETRO}


if __name__ == "__main__":
    scrivi("porte", sedi(), moti())
