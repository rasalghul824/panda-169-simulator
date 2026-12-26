"""Porte, portellone, vetri, paraurti posteriore. Coordinate dell'auto; superfici e contorni in blender/superfici.py.

Dal manuale Fiat: cerniere avvitate con M8 a 32 Nm, due viti sulla scocca e una sulla porta; paraurti posteriore con tre viti per lato (sotto, di lato, sopra). Serrature, scontrini, alzacristalli: dal manuale Fiat vengono numero delle viti e dei dadi, una sola guida con cavo e due guaine, e le M8 a 24 Nm dello scontrino. Sagome e posizioni sono ipotesi.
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
import portellone_comune as T  # noqa: E402

QC, QP = quote("cerniera_porta"), quote("paraurti_post")
APERTURA_PORTA, APERTURA_PORTELLONE, CORSA_VETRO = 60.0, 78.0, 9.0
PERNO_PORTELLONE = A(tetto(2674.0, 0) + 8.0, M, 2676.0)
S_ALA = QC["spessore"]                              # ali delle cerniere
_f = pelle(470.0, SU_CERNIERE[0] - 23.0) - 50.0 - GIOCO
ALA_MOBILE = (_f - S_ALA, _f)     # y dell'ala avvitata sulla porta, dietro la sua faccia interna
VITE_PORTA = [A(su, ALA_MOBILE[0] - GIOCO, 470.0) for su in SU_CERNIERE]
# Paraurti: sopra e sotto nella coda, di lato in un'aletta della coda.
SU_P, SOTTO_P = 585.0, 150.0
MUSO_P = 2825.0                                     # passo 2299 piu' 526 di sbalzo dietro (Fiat 2751165)
S_P = QP["spessore"]
MENSOLA_ALTA = SU_P - S_P - 2 * GIOCO               # faccia alta della mensola della coda
MENSOLA_BASSA = SOTTO_P + S_P + 2 * GIOCO
D_SOPRA, D_LATO, D_SOTTO = 560.0, 690.0, 420.0
VITI_P_POST = [(A(SU_P + GIOCO, M + D_SOPRA, 2772.0), SU), (A(322.0, M + D_LATO, CODA[1] - 7.0 - GIOCO), AV), (A(SOTTO_P - GIOCO, M + D_SOTTO, 2722.0), GIU)]


# --- Serrature, scontrini, alzacristalli --------------------------------------------------------------------------------
DZ_SERRATURA = 728.0                                # da porta davanti a porta dietro: distanza tra i bordi posteriori
DZ_ALZA = 740.0                                     # tra le due guide degli alzacristalli
QSP, QAZ = quote("serratura_porta"), quote("alzacristallo_ant")
SU_BARRA, Y_BARRA = 370.0, 88.0                     # la barra dello scontrino, a porta chiusa
PERNO_FORCHETTA = (SU_BARRA + 15.0, Y_BARRA)
R_FORCHETTA = 20.0
FACCIA_SERRATURA = 1319.0                           # bordo posteriore della porta, all'interno della battuta
FACCIA_SCONTRINO = 1333.0                           # dove si appoggia lo scontrino: mensola sul montante centrale, parete della fiancata dietro
VITI_SERRATURA = [A(su, y, FACCIA_SERRATURA + GIOCO) for su, y in ((340.0, 72.0), (340.0, 92.0), (416.0, 82.0))]
S_SCONTRINO = 3.0
VITI_SCONTRINO = [A(su, 78.0, FACCIA_SCONTRINO - S_SCONTRINO - 2 * GIOCO) for su in (352.0, 388.0)]
MENSOLA_SCONTRINO = (338.0, 402.0, 40.0, 87.0, FACCIA_SCONTRINO, FACCIA_SCONTRINO + 13.5)
FASCIA_ALZA = (436.0, 500.0)                        # striscia di lamiera della porta tra i due fori di lavoro: ci si avvita l'alzacristallo
Z_GUIDA, Z_TAMBURO, SU_TAMBURO = 900.0, 770.0, 468.0
FERMI_GUIDA = [(730.0, Z_GUIDA), (480.0, Z_GUIDA)]  # su, z dei prigionieri
FERMI_MOTORE = [(SU_TAMBURO, Z_TAMBURO - 35.0), (SU_TAMBURO, Z_TAMBURO + 35.0)]
GIRI_MANOVELLA = 4.0                                # per tutta la corsa del vetro
# Fili: dal montante alla porta passano in un soffietto vicino alla cerniera. Punto sulla scocca, punto sulla porta.
PASSACAVO = {"ant": (A(300.0, 70.0, FACCIA_PORTA), A(300.0, 70.0, 420.0)), "post": (A(265.0, 55.0, 1335.0), A(265.0, 72.0, 1349.0))}
# Pannello interno: un bordo lo tiene staccato dalla lamiera, li' stanno i dadi.
STACCO = 6.0
PANNELLO = PORTA + 0.4 + STACCO                     # profondita' della sua faccia verso la lamiera
MANIGLIA_INT = box(980.0, 608.0, 1064.0, 652.0)     # sulla porta davanti; dietro, DZ_SERRATURA piu' in la'


# Tirante della porta: braccio che gira su un perno del montante e scorre in una scatolina avvitata al bordo della porta. (z, y) sulla porta davanti.
SU_TIR, PERNO_TIR, BOCCA_TIR = 222.0, (406.5, 74.0), (421.0, 74.0)
VITE_TIR_SCOCCA = A(SU_TIR, 47.0, FACCIA_PORTA + 3.0 + 2 * GIOCO)
VITI_TIR_PORTA = [A(SU_TIR + v * 12.0, 88.0, 420.0 - GIOCO) for v in (-1, 1)]
MENSOLA_TIR = (SU_TIR - 16.0, SU_TIR + 16.0, 36.0, 60.0, FACCIA_PORTA + DZ - 11.5, FACCIA_PORTA + DZ)       # sul montante centrale: davanti c'e' gia' il montante
# Cilindretto, nella testa fissa dietro la maniglia: z, su, z dell'asta che scende alla serratura.
CILINDRETTO = (1308.0, 728.0, 1309.5)


# Altoparlante: centro (z, su) sulla porta davanti; tre viti fuori dal foro di lavoro. Dietro e' lo stesso, DZ piu' in la'.
ALTOPARLANTE, ORECCHIE_ALT = (680.0, 205.0), (90.0, 248.0, 292.0)
FLANGIA_ALT = 1.9


def viti_altoparlante():
    r = quote("altoparlante")["interasse_viti"] / 2
    p = [(ALTOPARLANTE[0] + r * math.cos(math.radians(a)), ALTOPARLANTE[1] + r * math.sin(math.radians(a))) for a in ORECCHIE_ALT]
    return [A(su, nella_porta(su, z) - FLANGIA_ALT - GIOCO, z) for z, su in p]


def griglia(dz):
    """Fessure del pannello davanti all'altoparlante."""
    from shapely.geometry import Point
    z, su = ALTOPARLANTE[0] + dz, ALTOPARLANTE[1]
    tondo_ = Point(z, su).buffer(70.0, 32)
    return [ritaglio(Fianco, tondo_.intersection(box(z - 90.0, su + k * 9.0 - 2.4, z + 90.0, su + k * 9.0 + 2.4)), PORTA - 9, PORTA + 30.0) for k in range(-7, 8)]


def nella_porta(su, z, s=0.0):
    """y della faccia della lamiera interna, dal lato dell'abitacolo; s = piu' in fuori."""
    return pelle(z, su) - PORTA + s


def faccia_dado(su, z):
    return A(su, nella_porta(su, z) - GIOCO, z)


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
    # Il foro di lavoro grande e' diviso da una striscia: ci si avvita l'alzacristallo.
    f0, f1 = FASCIA_ALZA
    grande = vani[0]
    vani = [grande.intersection(box(0, 0, 3000, f0)), grande.intersection(box(0, f1, 3000, 2000)), vani[1]]
    for v in vani:
        meno(o, [ritaglio_dentro(tondo(v, 20.0))])
    meno(o, [lastra_vetro(vetro_poly(quale).buffer(1.2), 1.0)])
    dz = z0 - 409.0
    for su in SU_CERNIERE:
        meno(o, [scatola(su - 31.0, su + 31.0, -40.0, 104.0, z0 - 20.0, z0 + 24.0, 0)])
    if quale == "ant":
        meno(o, [scatola(540.0, 870.0, -60.0, 64.0, 380.0, 524.0, 0), *[scatola(su - 38.0, su + 38.0, -40.0, 76.0, 1290.0, 1350.0, 0) for su in SU_CERNIERE]])
    # Bocca della serratura, le sue tre viti, i prigionieri dell'alzacristallo, il soffietto dei fili, la maniglia.
    dietro, alza = (0.0, 0.0) if quale == "ant" else (DZ_SERRATURA, DZ_ALZA)
    meno(o, [scatola(SU_BARRA - 7.0, SU_BARRA + 7.0, 40.0, 96.0, FACCIA_SERRATURA - 29.0 + dietro, FACCIA_SERRATURA + 5.0 + dietro, 0)])
    meno(o, [foro(p + Vector((0, 0, dietro)), IND, 3.4, 5) for p in VITI_SERRATURA])
    meno(o, [foro(faccia_dado(su, z + alza), DX, 3.4, 4) for su, z in FERMI_GUIDA + FERMI_MOTORE])
    if quale == "post":
        meno(o, [foro(faccia_dado(SU_TAMBURO, Z_TAMBURO + alza), DX, 7.0, 4)])       # passa il perno della manovella
    meno(o, [foro(PASSACAVO[quale][1], IND, 9.0, 4)])
    meno(o, [foro(A(727.0, pelle(1275.0, 727.0), 1275.0 + dietro), DX, 6.0, 5)])
    # Bocca del tirante e le sue due viti; foro del cilindretto, solo davanti.
    (zb, yb), v = BOCCA_TIR, Vector((0, 0, dz))
    meno(o, [scatola(SU_TIR - 15.0, SU_TIR + 15.0, yb - 8.0, yb + 8.0, zb - 6.0 + dz, zb + 3.4 + dz, 0)] + [foro(p + v, IND, 3.4, 4) for p in VITI_TIR_PORTA])
    if quale == "ant":
        z, su, _ = CILINDRETTO
        meno(o, [foro(A(su, pelle(z, su), z), DX, 8.6, 5)])
    viti = [(p + Vector((0, 0, dz)), SX, "vite_cerniera_porta", S_ALA + 2 * GIOCO + 0.4 + s) for p in VITE_PORTA]
    viti += [(p + Vector((0, 0, dz)), SX, "vite_altoparlante", FLANGIA_ALT + GIOCO + s) for p in viti_altoparlante()]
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


def sedi():
    zero = Vector((0, 0, 0))
    lati = (("destra", False), ("sinistra", True))
    out = [(i, i, zero, None, False) for i in ("parabrezza", "griglia_parabrezza", "portellone", "lunotto", "paraurti_post", "sportello_benzina")]
    for i in ("porta_ant", "porta_post", "vetro_porta_ant", "vetro_porta_post", "vetro_laterale", "specchio_est", "alzacristallo_ant", "alzacristallo_post", "manovella_vetro", "cablaggio_porta_ant", "cablaggio_porta_post"):
        out += [(f"{i} {n}", i, zero, None, s) for n, s in lati]
    out += [(i, i, zero, None, False) for i in ("ugello_lavalunotto", "tubo_lavalunotto")] + [(f"tampone_portellone {n}", "tampone_portellone", zero, None, s) for n, s in lati]
    out += [(f"{i} {n}", i, zero, None, s) for i in ("guarnizione_porta_ant", "guarnizione_porta_post", "cilindretto_porta") for n, s in lati]
    viti = []
    for quale, dz in (("ant", 0.0), ("post", DZ)):
        v = Vector((0, 0, dz))
        for n, s in lati:
            q = specchio if s else (lambda p: p)
            w = Vector((0, 0, DZ_SERRATURA if dz else 0.0))
            out += [(f"{i} {quale} {n}", i, w, None, s) for i in ("maniglia_porta", "maniglia_interna", "serratura_porta", "scontrino_porta")]
            out += [(f"cerniera_porta {quale} {n} {k}", "cerniera_porta", A(su, 0, dz), None, s) for k, su in enumerate(SU_CERNIERE)]
            out += [(f"tirante_porta {quale} {n}", "tirante_porta", v, None, s)]
            viti += [(f"vite_scontrino tirante {quale} {n}", "vite_scontrino", q(VITE_TIR_SCOCCA + v), IND)]
            viti += [(f"vite_portellone tirante {quale} {n} {k}", "vite_portellone", q(p + v), AV) for k, p in enumerate(VITI_TIR_PORTA)]
            viti += [(f"vite_serratura_porta {quale} {n} {k}", "vite_serratura_porta", q(p + w), IND) for k, p in enumerate(VITI_SERRATURA)]
            viti += [(f"vite_scontrino {quale} {n} {k}", "vite_scontrino", q(p + w), AV) for k, p in enumerate(VITI_SCONTRINO)]
            out += [(f"altoparlante {quale} {n}", "altoparlante", v, None, s)]
            viti += [(f"vite_altoparlante {quale} {n} {k}", "vite_altoparlante", q(p + v), DX if s else SX) for k, p in enumerate(viti_altoparlante())]
            viti += [(f"dado_alzacristallo {quale} {n} {k}", "dado_alzacristallo", q(faccia_dado(su, z + (DZ_ALZA if dz else 0.0))), SX if s else DX) for k, (su, z) in enumerate(FERMI_GUIDA + FERMI_MOTORE)]
            viti += [(f"vite_cerniera_porta scocca {quale} {n} {k}", "vite_cerniera_porta", q(p + v), IND) for k, p in enumerate(VITI_CERNIERE)]
            viti += [(f"vite_cerniera_porta porta {quale} {n} {k}", "vite_cerniera_porta", q(p + v), DX if s else SX) for k, p in enumerate(VITE_PORTA)]
    for n, s in lati:
        q = specchio if s else (lambda p: p)
        viti += [(f"vite_paraurti_post {dove} {n}", "vite_paraurti_post", q(p), v) for dove, (p, v) in zip(("sopra", "lato", "sotto"), VITI_P_POST)]
    # Portellone: serratura, tergilunotto, fili, molle a gas.
    out += [(i, i, zero, None, False) for i in ("serratura_portellone", "scontrino_portellone", "motorino_tergilunotto", "braccio_tergilunotto", "cablaggio_portellone", "pannello_portellone", "guarnizione_portellone", "maniglia_portellone", "targa_post", "terzo_stop")]
    out += [(f"{i} {n}", i, zero, None, s) for i in ("molla_gas_portellone", "cerniera_portellone", "luce_targa") for n, s in lati]
    su = (T.F40[0] + T.F40[1]) / 2
    viti += [("lampada_w5w", "lampada_w5w", A(su, M, T.z_portellone(su, 0.0) - 37.9), IND)]       # lo zoccolo sta nel portalampada di blender/parti/terzo_stop.py
    viti += [(f"vite_maniglia_portellone {k}", "vite_portellone", T.vite_maniglia(*p), AV) for k, p in enumerate(T.VITI_MAN)]
    viti += [(f"vite_terzo_stop {k}", "vite_portellone", T.sotto_testa(*p), AV) for k, p in enumerate(T.VITI_F40)]
    viti += [(f"vite_pannello_portellone {k}", "vite_portellone", T.sotto_testa(*p), AV) for k, p in enumerate(T.VITI_PAN)]
    viti += [(f"bottone_portellone {k}", "bottone_portellone", T.sotto_bottone(*p), AV) for k, p in enumerate(T.BOTTONI)]
    viti += [(f"vite_serratura_portellone {k}", "vite_portellone", T.sotto_testa(*p), AV) for k, p in enumerate(T.VITI_SERR_P)]
    viti += [(f"vite_tergilunotto {k}", "vite_portellone", T.sotto_testa(*p), AV) for k, p in enumerate(T.VITI_TERGI)]
    viti += [(f"vite_scontrino_portellone {k}", "vite_scontrino_portellone", p, SU) for k, p in enumerate(T.VITI_SCONTR_P)]
    viti += [("dado_tergilunotto", "dado_tergilunotto", T.nel_piano(0, 0, T.FILETTO_T), -T.ASSE_T)]
    for n, s in lati:
        q = specchio if s else (lambda p: p)
        viti += [(f"perno_molla_gas portellone {n}", "perno_molla_gas", q(T.ATTACCO_P - DX * T.SFERA), SX if s else DX), (f"perno_molla_gas scocca {n}", "perno_molla_gas", q(T.ATTACCO_S + DX * T.SFERA), DX if s else SX)]
        viti += [(f"lampada_c5w {n}", "lampada_c5w", q(A(T.SU_LAMPADA_T, M + T.LUCE_T[2], T.Z_LAMPADA_T)), DX)]
        viti += [(f"vite_cerniera_portellone {n} {k}", "vite_cerniera_portellone", q(p), GIU) for k, p in enumerate(T.VITI_CERN_P)]
        viti += [(f"dado_portellone {n} {k}", "dado_portellone", q(p), GIU) for k, p in enumerate(T.PRIGIONIERI)]
    return out + [(n, i, p, verso_y(v), False) for n, i, p, v in viti]


def moti():
    r = lambda p: [round(c, 3) for c in p]  # noqa: E731
    asse = lambda z: r(A(0, Y_CERNIERE, z))  # noqa: E731
    return {"mezzeria": M, "cerniera_ant": asse(Z_CERNIERE[0]), "cerniera_post": asse(Z_CERNIERE[1]), "apertura_porta": APERTURA_PORTA, "perno_portellone": r(PERNO_PORTELLONE), "apertura_portellone": APERTURA_PORTELLONE,
            "perno_vetro": r(A(SU_VETRO, Y_VETRO - RAGGIO_VETRO, 0)), "corsa_vetro": CORSA_VETRO,
            "perno_forchetta": r(A(*PERNO_FORCHETTA, 0)), "barra": r(A(SU_BARRA, Y_BARRA, 0)), "giro_forchetta": 45.0, "braccio_serratura": {"ant": 1308.0 - Z_CERNIERE[0], "post": 1308.0 + DZ_SERRATURA - Z_CERNIERE[1]},
            "perno_manovella": r(A(SU_TAMBURO, 0, Z_TAMBURO + DZ_ALZA)), "giri_manovella": GIRI_MANOVELLA, "tirante": {"perno": r(A(0, PERNO_TIR[1], PERNO_TIR[0])), "bocca": r(A(0, BOCCA_TIR[1], BOCCA_TIR[0])), "dz": DZ}, "passacavo": {k: [r(p) for p in v] for k, v in PASSACAVO.items()},
            "molla_gas": {"portellone": r(T.ATTACCO_P), "scocca": r(T.ATTACCO_S)}, "passacavo_portellone": [r(p) for p in T.PASSA_P], "passatubo_portellone": [r(p) for p in T.PASSA_T],
            "forchetta_portellone": {"perno": r(A(0, M + T.PERNO_FORCHETTA_P[0], T.PERNO_FORCHETTA_P[1])), "barra": r(A(T.SU_FORCHETTA, M, T.Z_BARRA)), "giro": 45.0},
            "tergilunotto": {"perno": r(T.PERNO_T), "asse": [round(c, 6) for c in T.ASSE_T], "su": [round(c, 6) for c in T.SU_T], "giro": T.GIRO_T, "cerniera": r(T.nel_piano(T.CERNIERA_T, 0, T.MOZZO_T + 8.0)), "alzate": T.alzate()}}


if __name__ == "__main__":
    scrivi("porte", sedi(), moti())
