"""Fiancata destra: montanti, giro delle porte, parafango posteriore. A destra c'e' il vano della bocca della benzina. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import battuta_porte, A, DX, FISSO, Fianco, GIOCO, IND, M, PORTE, Point, SPORTELLO, SU, AV, SX, TINTA, Vector, asta, box, cima_fianco, contorno_fiancata, dado_saldato, dietro_tetto, filettato, finito, fondi, genera, guscio, lin, math, meno, mezzo_portellone, pelle, quote, scatola, scatolato, tetto, unary_union, z_portellone  # noqa: E402
from carrozzeria import FACCIA_PORTA, VITI_CERNIERE  # noqa: E402
from superfici import DZ, MEZZO_TETTO  # noqa: E402
from interni import SOTTO_VITE, VITE_BASSA, VITI_CINTURA, sulla_cintura  # noqa: E402

ID = "fiancata"
PROF = 76.0


def coda(s):
    """Dietro il finestrino: la pelle gira l'angolo e arriva al portellone."""
    righe = []
    for su in lin(592.0, 1214.0, 46):
        yi, z1 = M + mezzo_portellone(su) + 6.0, 2645.0
        zf = min(z_portellone(su, mezzo_portellone(su)), 3000)
        y0 = pelle(z1, su)
        r = [A(su, pelle(z, su), z) for z in (2597.0, 2615.0, 2630.0)]
        for k in range(17):
            a = math.radians(90 * k / 16)
            r.append(A(su, yi + (y0 - yi) * max(0, math.cos(a)) ** 0.6, z1 + (zf - z1) * math.sin(a) ** 0.6))
        righe.append(r)
    return guscio(righe, s, (20, 3, DX))


def bordo_tetto(s):
    """Dalla fiancata al tetto, raccordato."""
    righe = []
    for z in lin(925.0, 2640.0, 50):
        c, y0 = cima_fianco(z), pelle(z, cima_fianco(z))
        y1, c1 = M + MEZZO_TETTO + 2.0, tetto(z, MEZZO_TETTO) - 0.3
        righe.append([A(c + (c1 - c) * math.sin(math.radians(a)), y1 + (y0 - y1) * math.cos(math.radians(a)), z) for a in lin(-3.0, 90.0, 9)])
    return guscio(righe, s, (25, 2, DX))


def crea(variante="sana", sinistra=False):
    s = quote(ID)["spessore"]
    porte = battuta_porte()
    gradini = [(porte, 56.0), (FISSO.buffer(2.0), 9.0)]
    fori = [p.buffer(-28.0) for p in PORTE.values()] + [FISSO.buffer(-14.0)]
    if not sinistra:
        gradini.append((SPORTELLO.buffer(64.0), 4.0))
        fori.append(SPORTELLO.buffer(54.0))
    o = scatolato(Fianco, contorno_fiancata(), PROF, s, gradini, fori)
    meno(o, [scatola(30.0, 880.0, -120.0, 63.0, 395.0, 592.0, 0)])     # in basso davanti il montante e' quello del parafango, e c'e' la plancia
    meno(o, [scatola(30.0, 806.0, -120.0, 150.0, 395.0, 437.0, 0)])
    if not sinistra:                                # passano bocchettone e sfiato
        meno(o, [asta(A(556.0, 0.0, 2044.0), A(648.0, 52.0, 2112.0), 54.0, 40, 0.1)])
    fondi(o, bordo_tetto(s))
    fondi(o, coda(s))
    meno(o, [scatola(616.0, 964.0, -45.0, 130.0, 2694.0, 2900.0, 0)])                                # sede del fanale
    # Mensola sul montante centrale: ci si avvitano le cerniere della porta dietro.
    f = FACCIA_PORTA + DZ
    ala = quote("cerniera_porta")["spessore"]
    for su in (160.0, 470.0):
        m = scatola(su - 34, su + 34, 36.0, 73.0, f - 25.3, f - 0.05, 1.0)
        meno(m, [scatola(su - 32, su + 32, 38.0, 71.0, f - 23.3, f - 2.05, 0.3)])
        gradino = scatola(su - 40, su + 40, 54.0, 90.0, f - 40.0, f - 11.8, 0)       # lascia il posto alla guarnizione della porta davanti
        meno(gradino, [Fianco.lastra(55.0, 120.0, box(1200, 0, 1450, 900))])
        meno(m, [gradino])
        meno(o, [scatola(su - 35, su + 35, 20.0, 90.0, f - 0.05, f + 18.0, 0)])       # tasca per ala e viti
        fondi(o, m)
    # Mensola dello scontrino della porta davanti; dietro lo scontrino si appoggia alla parete della fiancata.
    from porte import DZ_SERRATURA, MENSOLA_SCONTRINO, MENSOLA_TIR, PASSACAVO, S_SCONTRINO, VITE_TIR_SCOCCA, VITI_SCONTRINO
    s0, s1, y0, y1, z0, z1 = MENSOLA_TIR            # tirante della porta dietro
    m = scatola(s0, s1, y0, y1, z0, z1, 0.8)
    meno(m, [scatola(s0 + 1.8, s1 - 1.8, y0 + 1.8, y1 - 1.8, z0 + 1.8, z1 - 2.0, 0.2)])
    meno(o, [scatola(s0, s1, 34.0, 90.0, z1 - 0.05, z1 + 18.0, 0)])
    fondi(o, m)
    s0, s1, y0, y1, z0, z1 = MENSOLA_SCONTRINO
    m = scatola(s0, s1, y0, y1, z0 + 0.05, z1, 1.0)
    meno(m, [scatola(s0 + 2, s1 - 2, y0 + 2, y1 - 2, z0 + 2.05, z1 - 1.2, 0.3)])
    fondi(o, m)
    meno(o, [asta(PASSACAVO["post"][0] - DX * 6, PASSACAVO["post"][0] + DX * 6, 9.0, 32, 0.1)])
    viti = [(p, AV, "vite_scontrino", S_SCONTRINO + 2 * GIOCO + 2.0) for p in VITI_SCONTRINO]
    viti += [(p + Vector((0, 0, DZ_SERRATURA)), AV, "vite_scontrino", S_SCONTRINO + 2 * GIOCO + s) for p in VITI_SCONTRINO]
    viti += [(p + Vector((0, 0, DZ)), IND, "vite_cerniera_porta", ala + 2 * GIOCO + 2.0) for p in VITI_CERNIERE]
    viti += [(sulla_cintura(su, z, SOTTO_VITE), SX, "vite_cintura", SOTTO_VITE - PROF + s) for su, z in VITI_CINTURA]
    viti += [(sulla_cintura(*VITE_BASSA, SOTTO_VITE), SX, "vite_sedile", SOTTO_VITE - PROF + s)]
    viti += [(VITE_TIR_SCOCCA + Vector((0, 0, DZ)), IND, "vite_scontrino", S_SCONTRINO + 2 * GIOCO + 2.0)]
    from rivestimenti import viti_fiancata
    viti += viti_fiancata()
    # Mensolina del perno della molla a gas.
    import portellone_comune as T
    s0, s1, d0, d1 = T.MENSOLA_MS
    c = T.ATTACCO_S.z
    fondi(o, scatola(s0, s1, M + d0, M + d1 - 18.0, c - 18.0, c + 18.0, 1.0))
    meno(o, [scatola(s0 + 2.0, s1 - 2.0, M + d0 + 2.0, M + d1 - 24.0, c - 16.0, c + 16.0, 0.3)])
    viti.append((T.ATTACCO_S + DX * T.SFERA, SX, "perno_molla_gas", 2.0))
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti])
    if variante != "sana":                          # ruggine sull'arco
        z, su, r = 2299.0, 45.0, 331.0
        for k in range(7):
            a = math.radians(118 + 5.5 * k)
            meno(o, [asta(A(su + r * math.sin(a), 60.0, z + r * math.cos(a)), A(su + r * math.sin(a), 140.0, z + r * math.cos(a)), 13.0 - 1.4 * abs(k - 3), 14 + k, 0.1)])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
