"""Carrozzeria anteriore: parafanghi, passaruota, cofano con cerniere, asta, serratura e cavo, griglia, paraurti. Coordinate dell'auto, come blender/scocca.py: x = basso, y = verso la ruota destra, z = indietro. Qui `su` = -x.

Dai disegni del manuale Fiat vengono numero e posto delle viti; dai cataloghi pesi, larghezza del parafango e lunghezza del cavo; dal libretto larghezza e lunghezza dell'auto. Le superfici sono ipotesi.
`python3 blender/carrozzeria.py` scrive game/dati/carrozzeria.json: posizioni e moti letti da tests/carrozzeria.py e game/script/carrozzeria.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import bpy  # noqa: E402
import bmesh  # noqa: E402
from scocca import A, AV, DX, GIOCO, GIU, IND, MEZZERIA, NERO_LAMIERA, RUGGINE, SU, SX, TRAVE, VERNICE, altro_lato, asta, b, blocco, dado_saldato, filettato, finito, fondi, foro, genera, meno, piastra, quote, scatola, somma, verso_y  # noqa: E402,F401
from auto import lunghezza, morbida, tubo  # noqa: E402,F401
from comune import DATI, sottrai  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402

M = MEZZERIA
TINTA = ((0.16, 0.24, 0.33), 0.1, 0.35)                 # carrozzeria verniciata: azzurro, si distingue dalla scocca arancione
PLASTICA_NERA = ((0.035, 0.035, 0.038), 0.0, 0.65)
FELTRO = ((0.05, 0.05, 0.052), 0.0, 0.95)
ZINCATO = ((0.55, 0.55, 0.53), 1.0, 0.38)
QF, QL, QH, QE, QS, QA, QG, QB_, QK, QT_, QO = (quote(i) for i in ("parafango_ant", "passaruota_ant", "cofano_ant", "cerniera_cofano", "serratura_cofano", "asta_cofano", "griglia_ant", "paraurti_ant", "cavo_cofano", "tampone_cofano", "ossatura_parafango"))


def liscio(x, a, c):
    """0 prima di a, 1 dopo c, raccordato."""
    t = max(0.0, min(1.0, (x - a) / (c - a)))
    return t * t * (3 - 2 * t)


def lin(a, c, n):
    return [a + (c - a) * i / (n - 1) for i in range(n)]


def tra_griglie(a, c):
    """Solido chiuso tra due griglie di punti con la stessa forma."""
    nu, nv = len(a), len(a[0])
    bm = bmesh.new()
    g = [[[bm.verts.new(b(Vector(q)) * 0.001) for q in r] for r in griglia] for griglia in (a, c)]
    for h in g:
        for i in range(nu - 1):
            for j in range(nv - 1):
                bm.faces.new((h[i][j], h[i + 1][j], h[i + 1][j + 1], h[i][j + 1]))
    giro = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    for (i, j), (k, l) in zip(giro, giro[1:] + giro[:1]):
        bm.faces.new((g[0][i][j], g[0][k][l], g[1][k][l], g[1][i][j]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("solido")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("solido", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def guscio(punti, spessore, verso):
    """Lamiera curva chiusa: griglia di punti dell'auto (faccia esterna) + la stessa spostata di `spessore` verso l'interno. verso = (i, j, direzione): da che parte sta l'esterno in quel punto."""
    nu, nv = len(punti), len(punti[0])
    p = [[Vector(q) for q in r] for r in punti]
    n = [[(p[min(i + 1, nu - 1)][j] - p[max(i - 1, 0)][j]).cross(p[i][min(j + 1, nv - 1)] - p[i][max(j - 1, 0)]).normalized() for j in range(nv)] for i in range(nu)]
    s = 1 if n[verso[0]][verso[1]].dot(Vector(verso[2])) > 0 else -1
    bm = bmesh.new()
    fuori = [[bm.verts.new(b(q) * 0.001) for q in r] for r in p]
    dentro = [[bm.verts.new(b(p[i][j] - n[i][j] * (s * spessore)) * 0.001) for j in range(nv)] for i in range(nu)]
    for g in (fuori, dentro):
        for i in range(nu - 1):
            for j in range(nv - 1):
                bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    giro = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    for (i, j), (k, l) in zip(giro, giro[1:] + giro[:1]):
        bm.faces.new((fuori[i][j], fuori[k][l], dentro[k][l], dentro[i][j]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("guscio")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("guscio", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


# --- Linee dell'auto ---------------------------------------------------------------------------------------------------
PENDENZA = 0.21                                     # il cofano sale verso il parabrezza
FILO = 600.0                                        # altezza della pelle al bordo davanti, z = MUSO_COFANO
MUSO_COFANO, FINE_COFANO = -640.0, -640.0 + QH["lunghezza"]
MEZZO_COFANO = QH["larghezza"] / 2
BOMBATURA = 15.0
CANALE = 70.0                                       # dal bordo del cofano al piano delle viti del parafango
LARGO_AUTO = QF["larghezza_auto"] / 2               # dalla mezzeria al punto piu' largo
_n = math.hypot(1, PENDENZA)
LUNGO = Vector((-PENDENZA / _n, 0, 1 / _n))         # lungo il longherone del parafango
ALTO = Vector((-1 / _n, 0, -PENDENZA / _n))         # perpendicolare al suo piano


def linea(z):
    """Altezza della pelle del cofano in mezzeria."""
    return FILO + (z - MUSO_COFANO) * PENDENZA


def bordo(z):
    return linea(z) - BOMBATURA


def piano(z, y, h=0.0):
    """Punto a distanza h dal piano dove poggia il parafango (faccia alta del longherone)."""
    return A(bordo(z) - CANALE, y, z) + ALTO * h


def lastra(contorno, h0, h1, smusso=0.2):
    """Lastra parallela al piano del parafango: contorno [(z, y)], da h0 a h1."""
    return piastra([(z * _n, y) for z, y in contorno], piano(0, 0, h0), LUNGO, DX, h1 - h0, smusso)


def rett(z0, z1, y0, y1):
    return [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]


# --- Parafango --------------------------------------------------------------------------------------------------------
SPESSO = QF["spessore"]
F_Z0, F_Z1 = QF["fine"] - QF["lunghezza"], QF["fine"]
SOTTO, TAGLIO = -48.0, 312.5                        # orlo dietro la ruota; orlo davanti, sopra il paraurti
SOPRA_P = 350.0                                     # bordo alto del paraurti sotto il faro: poi scende fino a TAGLIO sul fianco
Y_CANALE = -28.0
ARCO_SU, ARCO_R = 45.0, QF["raggio_arco"]


def fianco(z, su):
    """Quanto sporge la fiancata verso la ruota."""
    y = M + LARGO_AUTO - 45.0 * max(0.0, (-z - 50.0) / 450.0) ** 2.2
    return y - 4e-5 * (su - 330.0) ** 2


VITI_P = [(piano(z, -47.0, GIOCO + SPESSO + GIOCO), ALTO) for z in (-430.0, -200.0, 20.0)]           # tre in alto, sotto il cofano
VITI_P += [(A(su, 86.0, F_Z1 + GIOCO), IND) for su in (620.0, 40.0)]                                   # due nel vano della porta
VITI_P += [(A(SOTTO - SPESSO - GIOCO, 82.0, 372.0), GIU)]                                              # una da sotto, sul sottoporta
Z_UNIONE = -222.0
VITI_P += [(A(330.0, 74.0, Z_UNIONE + SPESSO + GIOCO), IND)]                                           # l'ultima prende il paraurti

# --- Ossatura ---------------------------------------------------------------------------------------------------------
LONGHERINA = (-485.0, -80.0, -25.0, 38.0)           # inizio, y0, y1, altezza
MONTANTE_Z = (352.0, F_Z1 - SPESSO - GIOCO)
MONTANTE_Y = (20.0, 97.0)
FACCIA_PORTA = MONTANTE_Z[1] + GIOCO                # ci si appoggiano le cerniere della porta (blender/porte.py)
VITI_CERNIERE = [A(su + d, 47.0, FACCIA_PORTA + quote("cerniera_porta")["spessore"] + GIOCO) for su in (160.0, 470.0) for d in (-16.0, 16.0)]

# --- Passaruota -------------------------------------------------------------------------------------------------------
LINER_R = QL["raggio"]


def vite_arco(su, davanti, y):
    """Vite radiale nel passaruota: sotto-testa e verso (guarda la ruota)."""
    s = (su - ARCO_SU) / LINER_R
    r = Vector((-s, 0, -math.sqrt(1 - s * s) if davanti else math.sqrt(1 - s * s)))
    return A(ARCO_SU, y, 0) + r * (LINER_R - 3 * GIOCO), -r


VITI_L = [vite_arco(su, True, 72.0) for su in (0.0, 100.0, 200.0)] + [vite_arco(su, False, 78.0) for su in (45.0, -30.0)]
SPESSO_L = QL["spessore"]


def bugna(vite, fino, y0, y1, mezza=9.0):
    """Blocchetto dietro il passaruota, tangente: ci si avvita l'autofilettante."""
    p, v = vite
    f = -v
    t = DX.cross(f)
    da = p + f * (SPESSO_L + 5 * GIOCO)
    return piastra([(-mezza, y0 - p.y), (mezza, y0 - p.y), (mezza, y1 - p.y), (-mezza, y1 - p.y)], da, -t if (-t).cross(DX).dot(f) > 0 else t, DX, fino, 0.4)


# --- Frontale: traversa superiore, serratura, griglia -------------------------------------------------------------------
TELAIO = (505.0, 530.0, -590.0, -566.0)             # tubo alto della traversa superiore: su0, su1, z0, z1
TELAIO_Y = 458.0
GAMBE = 245.0
LASTRA_S = (-592.0, -589.0)                         # lamiera centrale: ci si avvita la serratura
Z_ORECCHIE = LASTRA_S[0] - GIOCO
SCROCCO = (M + 20.0, 497.0)                         # perno della forchetta
BARRA_SU = 497.0
SICURA = (M - 24.0, 474.0)
VITI_S = [A(490.0, M + d, Z_ORECCHIE - QS["spessore"] - GIOCO) for d in (-QS["interasse_viti"] / 2, QS["interasse_viti"] / 2)]
VITI_G = [A(TELAIO[1] + GIOCO + QG["spessore"] + GIOCO, M + d, -578.0) for d in (-400.0, -150.0, 150.0, 400.0)]
TAMPONI = [M - 440.0, M + 440.0]
Z_TAMPONI = -578.0

# --- Paraurti ---------------------------------------------------------------------------------------------------------
P_MUSO, P_LATO = QB_["sbalzo"], 500.0
MEZZO_P = fianco(-P_LATO, 330.0) - M
P_SOTTO = -45.05
VITI_PA = [(A(TRAVE[1] + GIOCO + QB_["spessore"] + GIOCO, M + d, -570.0), SU) for d in (-340.0, -100.0, 340.0)]         # tre, quella di mezzo accanto alla serratura: disegno Fiat 2046253
Z_BASSE = -620.0
VITI_PB = [(A(P_SOTTO - GIOCO, M + d, Z_BASSE), GIU) for d in (-430.0, -270.0, -90.0, 90.0, 270.0, 430.0)]
SOSTEGNO = (P_SOTTO + QB_["spessore"] + GIOCO, -18.0, -640.0, -590.0, 455.0)      # barretta sotto la traversa di rinforzo: su0, su1, z0, z1, mezza larghezza

# --- Cerniere, asta e moto del cofano -----------------------------------------------------------------------------------
Y_BRACCIO = (-59.9, -59.9 + QE["spessore"])
H_PERNO = 36.0
PERNO = piano(215.0, 0.0, H_PERNO)
VITI_C = [(piano(z, -45.5, GIOCO + QE["spessore"] + GIOCO), ALTO) for z in (195.0, 250.0)]              # sulla scocca
VITI_D = [(Vector((*piano(z, 0, H_PERNO).xy, piano(z, 0, H_PERNO).z)) + DX * (Y_BRACCIO[1] + GIOCO), DX) for z in (75.0, 117.0)]       # sul cofano
APERTURA = QA["apertura"]


def gira(p, gradi, perno=PERNO):
    """Rotazione attorno a un asse trasversale: positivo = il davanti si alza."""
    a = math.radians(gradi)
    d = p - perno
    su, z = -d.x, d.z
    return Vector((perno.x - (su * math.cos(a) - z * math.sin(a)), p.y, perno.z + su * math.sin(a) + z * math.cos(a)))


Y_ASTA = -92.0
A_PERNO = piano(-440.0, Y_ASTA, -LONGHERINA[3] / 2)
Z_ASOLA = -290.0
ASOLA = A(linea(Z_ASOLA) - BOMBATURA * ((Y_ASTA - M) / MEZZO_COFANO) ** 2 - 19.5, Y_ASTA, Z_ASOLA)      # foro nell'ossatura del cofano
CIMA = gira(ASOLA, APERTURA)
L_ASTA = math.hypot(CIMA.x - A_PERNO.x, CIMA.z - A_PERNO.z)
RIPOSO = LUNGO                                      # incernierata davanti, sdraiata all'indietro lungo la longherina
_v = (CIMA - A_PERNO).normalized()
ALZATA = math.degrees(math.atan2(-_v.x * RIPOSO.z - _v.z * -RIPOSO.x, _v.z * RIPOSO.z + _v.x * RIPOSO.x))
if (gira(A_PERNO + RIPOSO * L_ASTA, ALZATA, A_PERNO) - CIMA).length > 0.01:
    ALZATA = -ALZATA


# --- Cavo di apertura ---------------------------------------------------------------------------------------------------
CAVO_DA = A(470.0, M - 70.0, -603.0)
_strada = [CAVO_DA, A(470, -1090, -603), A(490, -1131, -600), A(498, -1131, -470), A(565, -1205, -400), A(602, -1264, -230), A(616, -1264, 0), A(618, -1264, 180), A(590, -1264, 290)]


def percorso_cavo():
    """La guaina ha la lunghezza di catalogo: cambia solo dove finisce, nell'abitacolo."""
    corta, lunga = 0.0, 700.0
    for _ in range(40):
        x = (corta + lunga) / 2
        p = morbida([*_strada, _strada[-1] + Vector((150.0, 0, 190.0)).normalized() * x], 60.0, 10.0)
        corta, lunga = (x, lunga) if lunghezza(p) < QK["lunghezza_guaina"] else (corta, x)
    return p


# --- Superfici ------------------------------------------------------------------------------------------------------------
def cofano(z, d, sotto=0.0, colpo=None):
    """Punto della pelle: z indietro, d dalla mezzeria."""
    su = linea(z) - BOMBATURA * (d / MEZZO_COFANO) ** 2 - sotto
    if colpo:
        su -= colpo[2] * math.exp(-((z - colpo[0]) ** 2 + (d - colpo[1]) ** 2) / (2 * colpo[3] ** 2))
    return A(su, M + d, z)


def pannello(rientro, sopra, sotto, colpo=None):
    """Lastra curva che segue il cofano, rientrata dal contorno, tra due profondita'."""
    d1 = MEZZO_COFANO - rientro
    g = []
    for d in lin(-d1, d1, 49):
        z0 = MUSO_COFANO + 30.0 * (d / MEZZO_COFANO) ** 2 + rientro
        g.append([cofano(z, d, sopra, colpo) for z in lin(z0, FINE_COFANO - rientro, 33)])
    return guscio(g, sotto - sopra, (24, 16, SU))


def sezione_parafango(z, colpo=None):
    """Dal labbro sotto il cofano, su per il canale, sopra la spalla e giu' per la fiancata."""
    base, cima = -piano(z, 0).x + (GIOCO + SPESSO) * _n, bordo(z)
    largo = fianco(z, cima - 60) - Y_CANALE
    p = [(-65.0, base), (-47.0, base), (Y_CANALE - 1.0, base), (Y_CANALE - 0.6, (base + cima) / 2)]
    p += [(Y_CANALE + largo * math.cos(math.radians(f)), cima - 60 + 60 * math.sin(math.radians(f))) for f in (90, 80, 70, 60, 50, 40, 30, 20, 10, 0)]
    p += [(fianco(z, su), su) for su in lin(cima - 60, SOTTO - SPESSO / 2, 20)[1:]]
    if colpo:
        p = [(y - colpo[2] * math.exp(-((z - colpo[0]) ** 2 + (su - colpo[1]) ** 2) / (2 * colpo[3] ** 2)) * (y > 40), su) for y, su in p]
    return [A(su, y, z) for y, su in p]


def pelle_parafango(colpo=None):
    zz = lin(F_Z0, F_Z1, 46)
    return guscio([sezione_parafango(z, colpo) for z in zz], SPESSO, (20, len(sezione_parafango(0)) - 5, DX))


def giro_paraurti():
    """Meta' destra della pianta, dalla mezzeria all'arco: [(d, z)]."""
    davanti = P_MUSO - P_LATO
    p = [(d, -P_LATO - davanti * (1 - (d / MEZZO_P) ** 3) ** 0.2) for d in [*lin(0, 440, 12), 452, 458, 463, 469, 475, 481, *lin(500, 690, 8)]]
    z = p[-1][1]
    p += [(MEZZO_P * (1 - ((-P_LATO - q) / davanti) ** 5) ** (1 / 3), q) for q in lin(z, -P_LATO, 9)[1:]]
    return p + [(None, q) for q in lin(-P_LATO, -165.0, 14)[1:]]


def punto_paraurti(d, z, dentro, su):
    """dentro = mm rientrati verso il centro dell'auto."""
    dentro += 4e-5 * (su - 330.0) ** 2
    if d is None:
        return A(su, fianco(z, 330.0) - dentro, z)
    return A(su, M + d * (1 - dentro / MEZZO_P), -P_LATO + (z + P_LATO) * (1 - dentro / (P_MUSO - P_LATO)))


STRISCIA = (443.0, 476.0)                           # di carrozzeria, tra griglia e faro: e' del paraurti


def alto_paraurti(d, z=0.0):
    if d is None:                                   # sul fianco scende verso l'arco della ruota
        return 311.0 + (SOPRA_P - 311.0) * liscio(-z, 415.0, 500.0)
    return 424.0 - (424.0 - SOPRA_P) * liscio(d, 460.0, 478.0)


def pende(d, z, su):
    """Quanto il paraurti rientra salendo. Accanto al faro segue il faro."""
    x = 45.0 * max(0.0, (su - 180.0) / 244.0) ** 2 * liscio(-z, 500.0, 640.0)
    k = liscio(d, 405.0, STRISCIA[0])
    return x if k == 0.0 else x * (1 - k) + k * min(x, 45.0 * (174.0 / 244.0) ** 2) if su < SOPRA_P else x * (1 - k) + k * _dentro_faro(su)


def pelle_paraurti():
    righe = []
    for d, z in giro_paraurti():
        cima = alto_paraurti(d, z)
        ledge = 3.2 + 10.8 * liscio(-z, 240.0, 300.0) + 70.0 * liscio(-z, 540.0, 660.0)
        dentro = lambda su: 0.0 if d is None else pende(d, z, su)  # noqa: E731
        r = [(dentro(cima) + ledge * (0.45 if cima > SOPRA_P + 9 else 1), cima), (dentro(cima) + 3.0, cima)]
        r += [(dentro(su), su) for su in lin(cima - 3.0, P_SOTTO + 4.0, 22)]
        r += [(4.0, P_SOTTO), (6.0 + ledge, P_SOTTO)]
        righe.append([punto_paraurti(d, z, a, su) for a, su in r])
    sinistra = [[Vector((p.x, altro_lato(p.y), p.z)) for p in r] for r in righe[:0:-1]]
    return guscio(sinistra + righe, QB_["spessore"], (len(sinistra), 12, AV))


def z_griglia(d, su):
    """Al centro sporge: lo scontrino, salendo, va in avanti di 19 mm."""
    return -646.0 - 15.0 * math.exp(-(d / 60.0) ** 2) + 6.0 * (d / 455.0) ** 2 + 0.06 * (su - 428.0)


# --- Faro -----------------------------------------------------------------------------------------------------------------
# Il vetro chiude il buco tra paraurti, striscia, cofano e parafango: sotto segue il paraurti, sopra il bordo del cofano, di lato la sezione del parafango.
FARO_SOTTO = SOPRA_P + 4.0
FARO_Z = F_Z0 - 3.6                                 # bordo sul fianco, davanti al parafango


def _a_passi(p, n):
    """n punti alla stessa distanza lungo una spezzata."""
    l = [0.0]
    for a, c in zip(p, p[1:]):
        l.append(l[-1] + math.dist(a, c))
    out, k = [], 0
    for i in range(n):
        s = l[-1] * i / (n - 1)
        while k < len(p) - 2 and l[k + 1] < s:
            k += 1
        f = (s - l[k]) / (l[k + 1] - l[k])
        out.append(tuple(x + (y - x) * f for x, y in zip(p[k], p[k + 1])))
    return out


def _base_faro():
    """[(d, z)] del bordo basso: stessa pianta del paraurti alla stessa altezza."""
    p = []
    for d, z in giro_paraurti():
        if d is None or d < 474.0:
            continue
        q = punto_paraurti(d, z, 45.0 * ((FARO_SOTTO - 180.0) / 244.0) ** 2 * liscio(-z, 500.0, 640.0), FARO_SOTTO)
        p.append((q.y - M, q.z))
    p = [(478.5, p[0][1])] + [q for q in p if q[0] > 480.0]
    return p[:-1] + [(fianco(FARO_Z, FARO_SOTTO) - M, FARO_Z)]


def _cima_faro():
    """[(d, su, z)] del bordo alto: sotto il bordo del cofano, poi lungo il suo fianco fino al parafango."""
    z0 = lambda d: MUSO_COFANO + 30.0 * (d / MEZZO_COFANO) ** 2 - 5.5  # noqa: E731
    p = [Vector((d, linea(z0(d) + 5.5) - BOMBATURA * (d / MEZZO_COFANO) ** 2 - 1.5, z0(d))) for d in lin(478.5, MEZZO_COFANO + 5.4, 24)]
    a = p[-1]
    fine = Vector((MEZZO_COFANO + 5.6, bordo(FARO_Z) - 0.5, FARO_Z))
    return [tuple(q) for q in morbida([*p[:-6:3], p[-6], a, (a + fine) / 2, fine], 30.0, 4.0)]


def _forme(n):
    """Due forme di colonna (orizzontale, verticale) da 0 a 1: di fronte quasi dritta, sul fianco come il parafango."""
    fronte = _a_passi([(0.35 * v + 0.65 * v ** 4, v) for v in lin(0, 1, 60)], n)
    s = [(q.y - M, -q.x) for q in sezione_parafango(FARO_Z)][4:]
    s = [q for q in s if q[1] > FARO_SOTTO + 1][::-1]
    d0, d1, u1 = fianco(FARO_Z, FARO_SOTTO) - M, MEZZO_COFANO + 5.6, bordo(FARO_Z) - 0.5
    lato = [(0.0, 0.0)] + [((d0 - d) / (d0 - d1), (u - FARO_SOTTO) / (u1 - FARO_SOTTO)) for d, u in s] + [(1.0, 1.0)]
    return fronte, _a_passi(lato, n)


def griglia_faro(ns=41, nt=33, da=0.0, a=1.0, t0=0.0, t1=1.0):
    """Punti della faccia esterna del vetro: griglia[colonna][riga], colonne dal centro dell'auto al fianco."""
    basso, alto = _a_passi(_base_faro(), 201), _a_passi(_cima_faro(), 201)
    fronte, lato = _forme(201)
    g = []
    for s in lin(da, a, ns):
        i = min(200, max(0, s * 200))
        k, f = min(199, int(i)), i - min(199, int(i))
        (d0, z0), (d1, u1, z1) = (tuple(x + (y - x) * f for x, y in zip(v[k], v[k + 1])) for v in (basso, alto))
        w, col = liscio(s, 0.5, 1.0), []
        for t in lin(t0, t1, nt):
            j = t * 200
            c, e = min(199, int(j)), j - min(199, int(j))
            (h0, v0), (h1, v1) = (tuple(x + (y - x) * e for x, y in zip(v[c], v[c + 1])) for v in (fronte, lato))
            h, v = h0 + (h1 - h0) * w, v0 + (v1 - v0) * w
            col.append(A(FARO_SOTTO + v * (u1 - FARO_SOTTO), M + d0 + (d1 - d0) * h, z0 + (z1 - z0) * h))
        g.append(col)
    return g


def rientrata(g, quanto):
    """Griglia spostata di `quanto` mm verso l'interno, lungo le normali. Vale per il faro: l'esterno guarda avanti o di lato."""
    nu, nv = len(g), len(g[0])
    n = [[(g[min(i + 1, nu - 1)][j] - g[max(i - 1, 0)][j]).cross(g[i][min(j + 1, nv - 1)] - g[i][max(j - 1, 0)]).normalized() for j in range(nv)] for i in range(nu)]
    s = 1 if n[nu // 4][nv // 2].dot(AV) > 0 else -1
    return [[g[i][j] - n[i][j] * (s * quanto) for j in range(nv)] for i in range(nu)]


def posto_cofano(aria=3.0):
    """Utensile: il cofano chiuso con la sua ossatura, un poco piu' grande. Toglie alla scatola del faro quello che gli starebbe dentro."""
    basso, alto = [], []
    for d in lin(440.0, MEZZO_COFANO + aria, 16):
        z0 = MUSO_COFANO + 30.0 * (d / MEZZO_COFANO) ** 2 - aria
        riga = [(z, linea(z) - BOMBATURA * (d / MEZZO_COFANO) ** 2) for z in lin(z0, -440.0, 12)]
        basso.append([A(su - 20.0 - aria, M + d, z) for z, su in riga])
        alto.append([A(su + 60.0, M + d, z) for z, su in riga])
    return tra_griglie(basso, alto)


CENTRO_FARO = Vector((-455.0, M + 590.0, -528.0))


def fondo_faro(k):
    """Il vetro rimpicciolito verso l'interno: fondo della scatola."""
    return [[CENTRO_FARO + (q - CENTRO_FARO) * k for q in c] for c in griglia_faro()]


def _z_interno(su):
    """Quota z del bordo interno del vetro a una certa altezza: la striscia del paraurti la segue."""
    global _COLONNA
    if _COLONNA is None:
        _COLONNA = [(-q.x, q.z) for q in griglia_faro(2, 60)[0]]
    for (u0, z0), (u1, z1) in zip(_COLONNA, _COLONNA[1:]):
        if u0 <= su <= u1:
            return z0 + (z1 - z0) * (su - u0) / (u1 - u0)
    return _COLONNA[0 if su < FARO_SOTTO else -1][1]


_COLONNA = None


def _dentro_faro(su):
    """Rientro da dare a punto_paraurti perche' il paraurti stia a filo del faro."""
    z = next(q for d, q in giro_paraurti() if d and d > 470)
    return (1 - (_z_interno(su) + P_LATO) / (z + P_LATO)) * (P_MUSO - P_LATO) - 4e-5 * (su - 330.0) ** 2


def striscia():
    """Tra griglia e faro, fino al cofano: griglia di punti a filo del vetro."""
    z = next(q for d, q in giro_paraurti() if d and d > 470)
    cima = -griglia_faro(2, 3)[0][-1].x - 2.0
    def p(d, su):
        q = punto_paraurti(d, z, _dentro_faro(su), su)
        return Vector((q.x, M + d, q.z))            # dritta: non si stringe salendo
    return [[p(d, su) for su in lin(345.0, cima, 28)] for d in lin(*STRISCIA, 6)]


# Tre viti per faro, dal disegno Fiat 5540B14: una in alto e una in basso verso il centro, una di lato. Che siano M6 e dove prendano e' un'ipotesi.
S_ORECCHIA = 3.0
LINGUA_ALTA = (505.0, 507.5, M + TELAIO_Y - 3.0, M + TELAIO_Y + 32.0, -588.0, -568.0)        # saldata in fondo al telaio alto: su0, su1, y0, y1, z0, z1
LINGUA_BASSA = (TRAVE[0], TRAVE[0] + 3.0, -238.0, -196.0, -572.0, -552.0)                     # in fondo alla traversa superiore
VITI_F = [(A(LINGUA_ALTA[1] + S_ORECCHIA + 2 * GIOCO, -203.0, -578.0), SU), (A(LINGUA_BASSA[1] + S_ORECCHIA + 2 * GIOCO, -205.0, -562.0), SU),
          (A(526.0, LONGHERINA[2] + S_ORECCHIA + 2 * GIOCO, -472.0), DX)]


# --- Fendinebbia e targa ----------------------------------------------------------------------------------------------------
QNB, QCF, QPT, QTG = (quote(i) for i in ("fendinebbia", "cornice_fendinebbia", "portatarga_ant", "targa_ant"))
BAIA = (396.0, 396.0 + QCF["larghezza"] + 2.0, 29.0, 29.0 + QCF["altezza"] + 2.0)       # d0, d1, su0, su1: apertura nel paraurti
FARETTO = (458.0, 73.0)                             # (d, su) del centro


def z_paraurti(d, su, dentro=0.0):
    """Quota z della pelle del paraurti (di fronte) a distanza d dalla mezzeria."""
    p = [(q.y - M, q.z) for q in (punto_paraurti(x, z, dentro, su) for x, z in giro_paraurti() if x is not None)]
    for (d0, z0), (d1, z1) in zip(p, p[1:]):
        if d0 <= d <= d1 and d1 > d0:
            return z0 + (z1 - z0) * (d - d0) / (d1 - d0)
    raise ValueError(d)


INCASSO = 4.0                                       # la cornice sta un poco piu' dentro della pelle
def _vite_cornice(d, su):  # noqa: E302
    return A(su, M + d, z_paraurti(d, su, INCASSO) + 0.6)


VITI_CF = [(_vite_cornice(d, su), AV) for d, su in ((530.0, 109.0), (606.0, 39.0), (407.0, 39.0))]
Z_FARETTO = z_paraurti(FARETTO[0], FARETTO[1], INCASSO) + QCF["spessore"]        # dietro la cornice
Z_ORECCHIE_NB = Z_FARETTO + 12.0
VITI_NB = [(A(FARETTO[1], M + FARETTO[0] + v * QNB["interasse_orecchie"] / 2, Z_ORECCHIE_NB + 3.0 + GIOCO), IND) for v in (-1, 1)]
SU_TARGA = 188.0
Z_TARGA = min(z_paraurti(d, su) for d in (0.0, 100.0, 185.0) for su in (130.0, 188.0, 246.0)) - 0.6     # dietro il portatarga
VITI_TG = [(A(SU_TARGA, M + d, Z_TARGA - QPT["spessore"] - QTG["spessore"] - 3 * GIOCO), AV) for d in (-140.0, 140.0)]


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = Vector((0, 0, 0))
    lati = (("destro", False), ("sinistro", True))
    out = [(f"{i} {n}", i, zero, None, s) for i in ("ossatura_parafango", "parafango_ant", "passaruota_ant", "cerniera_cofano", "tampone_cofano", "cornice_fendinebbia", "fendinebbia") for n, s in lati]
    out += [(i, i, zero, None, False) for i in ("cofano_ant", "serratura_cofano", "cavo_cofano", "asta_cofano", "griglia_ant", "paraurti_ant", "portatarga_ant", "targa_ant")]
    di_la = lambda p: Vector((p.x, altro_lato(p.y), p.z))  # noqa: E731
    viti = []
    for n, s in lati:
        q, v_ = (di_la, lambda v: Vector((v.x, -v.y, v.z))) if s else (lambda p: p, lambda v: v)
        viti += [(f"vite_carrozzeria_m6 {'unione' if k == 6 else 'parafango'} {n} {k}", "vite_carrozzeria_m6", q(p), v_(v)) for k, (p, v) in enumerate(VITI_P)]
        viti += [(f"vite_carrozzeria_m6 faro {n} {k}", "vite_carrozzeria_m6", q(p), v_(v)) for k, (p, v) in enumerate(VITI_F)]
        viti += [(f"vite_autofilettante passaruota {n} {k}", "vite_autofilettante", q(p), v_(v)) for k, (p, v) in enumerate(VITI_L)]
        viti += [(f"vite_cerniera_m8 scocca {n} {k}", "vite_cerniera_m8", q(p), v_(v)) for k, (p, v) in enumerate(VITI_C)]
        viti += [(f"vite_cerniera_m8 cofano {n} {k}", "vite_cerniera_m8", q(p), v_(v)) for k, (p, v) in enumerate(VITI_D)]
        viti += [(f"vite_autofilettante cornice {n} {k}", "vite_autofilettante", q(p), v_(v)) for k, (p, v) in enumerate(VITI_CF)]
        viti += [(f"vite_autofilettante faretto {n} {k}", "vite_autofilettante", q(p), v_(v)) for k, (p, v) in enumerate(VITI_NB)]
    viti += [(f"vite_autofilettante targa {k}", "vite_autofilettante", p, v) for k, (p, v) in enumerate(VITI_TG)]
    viti += [(f"vite_carrozzeria_m6 serratura {k}", "vite_carrozzeria_m6", p, AV) for k, p in enumerate(VITI_S)]
    viti += [(f"vite_autofilettante griglia {k}", "vite_autofilettante", p, SU) for k, p in enumerate(VITI_G)]
    viti += [(f"vite_paraurti sopra {k}", "vite_paraurti", p, v) for k, (p, v) in enumerate(VITI_PA)]
    viti += [(f"vite_paraurti sotto {k}", "vite_paraurti", p, v) for k, (p, v) in enumerate(VITI_PB)]
    return out + [(n, i, p, verso_y(v), False) for n, i, p, v in viti]


if __name__ == "__main__":
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]}), **({"specchio": True} if s else {})} for n, i, p, m, s in sedi()]
    moti = {"perno_cofano": r(PERNO), "apertura": APERTURA, "oltre": 1.12, "perno_asta": r(A_PERNO), "alzata_asta": round(ALZATA, 4), "asola": r(ASOLA), "lunghezza_asta": round(L_ASTA, 3),
            "perno_scrocco": r(A(SCROCCO[1], SCROCCO[0], -606.0)), "giro_scrocco": -45.0, "scontrino": r(A(BARRA_SU, M, -606.0)), "perno_sicura": r(A(SICURA[1], SICURA[0], -621.0)), "giro_sicura": 25.0}
    testo = '{\n"nota": "Scritto da blender/carrozzeria.py: non modificare a mano. mm e gradi, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti) + ',\n"sedi": [\n  '
    testo += ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "carrozzeria.json").write_text(testo, encoding="utf-8")
    print("creato carrozzeria.json:", len(voci), "pezzi")
    print("  asta", round(L_ASTA, 1), "alzata", round(ALZATA, 1), "cavo fino a", r(percorso_cavo()[-1]))
