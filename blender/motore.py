"""Geometria comune del motore 1.2 8v. Sistema del motore, mm: x = basso, y = verso la distribuzione (lato destro dell'auto), z = indietro.

Origine: asse dell'albero motore, sul supporto di banco centrale. Dove sta il motore nell'auto lo dice `motore` in game/dati/impianto.json.
I cilindri si contano dalla distribuzione. Angoli di manovella: 0 = PMS di scoppio del cilindro 1, positivi in senso orario visti dalla distribuzione.
`python3 blender/motore.py` scrive game/dati/motore.json: posizioni di ogni pezzo e moti, letti da tests/motore.py e game/script/motore.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from auto import asta, blocco, b, giro, meno, morbida, piastra, somma, tubo  # noqa: E402,F401
from comune import DATI, MM, chiudi, estruso, fondi, materiale, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402,F401
import bmesh  # noqa: E402
import bpy  # noqa: E402
from minuteria import FASE, femmina, filetto, quote  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402,F401
from shapely import affinity  # noqa: E402,F401
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402,F401
from shapely.ops import unary_union  # noqa: E402,F401

SU, DX, AV = Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, -1))
GIU, SX, IND = -SU, -DX, -AV
GHISA = ((0.15, 0.15, 0.155), 0.4, 0.7)
GETTO = ((0.42, 0.43, 0.44), 0.7, 0.55)
LAVORATO = ((0.62, 0.62, 0.63), 1.0, 0.25)
ACCIAIO_SCURO = ((0.30, 0.30, 0.31), 1.0, 0.4)
LAMIERA = ((0.04, 0.04, 0.045), 0.5, 0.45)
NERO = ((0.05, 0.05, 0.052), 0.6, 0.45)
BIANCO = ((0.9, 0.9, 0.88), 0.0, 0.5)
PLASTICA = ((0.035, 0.035, 0.038), 0.0, 0.6)
GOMMA = ((0.022, 0.022, 0.024), 0.0, 0.75)
RAME = ((0.72, 0.42, 0.25), 1.0, 0.35)
BRONZO = ((0.60, 0.45, 0.22), 1.0, 0.35)
CERAMICA = ((0.85, 0.85, 0.83), 0.0, 0.3)


def P(u, y, z):
    """Punto da altezza sopra l'albero, posizione lungo l'albero, quota all'indietro."""
    return Vector((-u, y, z))


# --- Quote prese dalle schede -----------------------------------------------------------------------------------------
QB, QA, QR, QS = (quote(i) for i in ("blocco_motore", "albero_motore", "biella", "pistone"))
POSTO = Vector(json.loads((DATI.parent / "impianto.json").read_text(encoding="utf-8"))["motore"])     # dove sta il motore nell'auto
QT, QG, QC, QP = (quote(i) for i in ("testata", "guarnizione_testata", "albero_camme", "punteria"))
QVA, QVS = quote("valvola_aspirazione"), quote("valvola_scarico")
PASSO_CIL = QB["interasse_cilindri"]
CILINDRI = [PASSO_CIL * k for k in (1.5, 0.5, -0.5, -1.5)]      # y del cilindro 1, 2, 3, 4
BANCO = [PASSO_CIL * k for k in (2, 1, 0, -1, -2)]
PIANO = QB["altezza_piano"]
FONDO = -50.0                       # piano della coppa
MEZZO_BLOCCO = 168.0                # semilunghezza del basamento
MANOVELLA = QA["corsa"] / 2
BIELLA = QR["interasse"]
SOTTO_TESTA = PIANO + QG["spessore"]
ASSE_CAMME = SOTTO_TESTA + QT["altezza_asse_camme"]
SCOPPI = [0.0, 540.0, 180.0, 360.0]  # PMS di scoppio dei cilindri 1..4: ordine 1-3-4-2
SCARTO_VALVOLE = QT["interasse_valvole"] / 2
RIENTRO = QT["profondita_camera"] - 0.6   # faccia del fungo sopra il piano della testa


def segno_asp(i):
    """Lato (+y o -y) della valvola di aspirazione nel cilindro i: aspirazioni a coppie, 1 e 4 con lo scarico all'esterno."""
    return (-1, 1, -1, 1)[i]


VALVOLE = [(i, t, CILINDRI[i] + (segno_asp(i) if t == "a" else -segno_asp(i)) * SCARTO_VALVOLE) for i in range(4) for t in "as"]


def centro_alzata(i, tipo):
    """Angolo di manovella (0-720) in cui la valvola e' tutta aperta."""
    return (SCOPPI[i] + 360 + (QC["centro_aspirazione"] if tipo == "a" else -QC["centro_scarico"])) % 720


def alzata(gradi_camma):
    """Alzata della camma (senza gioco) a tanti gradi dalla punta. Curva stimata: quella vera non e' nei cataloghi."""
    x = gradi_camma / (QC["durata"] / 4)
    return QC["alzata"] * (1 - x * x) ** 2 if abs(x) < 1 else 0.0


def profilo_camma(naso, passi=180):
    """Contorno (su, indietro) dell'eccentrico: inviluppo esatto per una punteria piatta. naso = angolo orario della punta."""
    rb, out = QC["diametro_base"] / 2, []
    for k in range(passi):
        f = 360.0 * k / passi
        d = (f - naso + 180) % 360 - 180
        h = rb + alzata(d)
        dh = (alzata(d + 0.01) - alzata(d - 0.01)) / math.radians(0.02)
        c, s = math.cos(math.radians(f)), math.sin(math.radians(f))
        out.append((h * c - dh * s, -h * s - dh * c))
    return out


# --- Solidi con sagome shapely ----------------------------------------------------------------------------------------
def _punti(s):
    s = Polygon(s) if not hasattr(s, "exterior") else s
    return list(s.exterior.coords)[:-1]


def _lastra(s, p, x, y, spessore, smusso):
    o = piastra(_punti(s), p, x, y, spessore, smusso)
    for buco in getattr(s, "interiors", []):
        sottrai(o, piastra(list(buco.coords)[:-1], p - Vector(x).cross(Vector(y)) * 2, x, y, spessore + 4, 0))
    return o


def fetta(sagoma, y0, y1, smusso=0.4):
    """Sagoma (su, indietro) estrusa lungo l'albero."""
    return _lastra(sagoma, Vector((0, y0, 0)), SU, IND, y1 - y0, smusso)


def piano(sagoma, u0, u1, smusso=0.4):
    """Sagoma (indietro, y) estrusa verso l'alto."""
    return _lastra(sagoma, Vector((-u0, 0, 0)), IND, DX, u1 - u0, smusso)


def parete(sagoma, z0, z1, smusso=0.4):
    """Sagoma (y, su) estrusa all'indietro."""
    return _lastra(sagoma, Vector((0, 0, z0)), DX, SU, z1 - z0, smusso)


def scatola(u0, u1, y0, y1, z0, z1, smusso=0.4):
    return blocco(P((u0 + u1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((u1 - u0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), smusso)


def cil(p, verso, da, a, r, lati=48, smusso=0.4):
    """Cilindro sull'asse (p, verso) tra le distanze da e a."""
    v = Vector(verso).normalized()
    return asta(Vector(p) + v * da, Vector(p) + v * a, r, lati, smusso)


def anello(p, verso, da, a, r0, r1, lati=48):
    return giro([(r0, da), (r1, da), (r1, a), (r0, a)], p, verso, lati)


def verso_y(asse, z=(0, 0, 1)):
    """Base con +Y del pezzo (il verso della testa di una vite) lungo asse. Colonne x, y, z."""
    y = Vector(asse).normalized()
    z = Vector(z) if abs(y.dot(Vector(z))) < 0.95 else Vector((1, 0, 0))
    x = y.cross(z).normalized()
    return x, y, x.cross(y)


def _in_vite(o, p, asse):
    return posa(o, b(p), b(Vector(asse).normalized()).to_track_quat("Z", "Y"))


def filettato(id_vite, p, asse, da, a, fondo=2.0):
    """Utensile: foro filettato in fase con la vite `id_vite` che ha il sotto-testa in p. da, a = profondita' sotto la testa."""
    q = quote(id_vite)
    lungo_ = q.get("lunghezza", q.get("lunghezza_filetto"))
    return _in_vite(femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -a - fondo, -da, -lungo_ + FASE), p, asse)


def prigioniero(p, fuori, r, passo, sporge, dentro):
    """Perno filettato fuori e liscio dentro. p = faccia d'appoggio del dado, che si avvita dal verso `fuori` ed e' fatto con dado(..., 0, sporge)."""
    f = filetto(r, passo, -sporge + FASE - passo / 2, -0.5, -sporge + FASE)
    profilo = [(0, -sporge), (r - 1.1, -sporge), *f, (r - 0.05, f[-1][1] + 0.6), (r - 0.05, dentro - 0.5), (r - 0.55, dentro), (0, dentro)]
    return _in_vite(tornito("prigioniero", profilo, 48), p, -Vector(fuori))


def foro(q, p, asse, a, fondo=1.0):
    """Utensile: foro per un pezzo avvitato fatto con `minuteria.gambo`. q = quote con diametro, passo e lunghezza del filetto; p = faccia d'appoggio; a = profondita'."""
    return _in_vite(femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -a - fondo, 1.0, -q["lunghezza_filetto"] + FASE), p, asse)


def tubo_cavo(punti, r):
    return tubo(morbida(punti, 30.0, 5.0), r, 24)


def dipingi(ogg, nome, colore, *altri):
    """Un solido, piu' materiali: altri = (nome, colore, regola(centro (su, y, indietro) in mm, normale)). Il primo che risponde si' vince."""
    vesti(ogg, colore if hasattr(colore, "node_tree") else materiale(nome, *colore))
    chiudi(ogg)
    for n, c, _ in altri:
        ogg.data.materials.append(c if hasattr(c, "node_tree") else materiale(n, *c))
    for f in ogg.data.polygons:
        c, v = f.center / MM, f.normal
        for k, (_, _, regola) in enumerate(altri):
            if regola((-c.x, c.z, -c.y), (-v.x, v.z, -v.y)):
                f.material_index = k + 1
                break
    return ogg


def pezzo(nome, voci, angolo=35):
    """Come auto.finito, ma un oggetto gia' dipinto (senza nome di materiale) resta com'e'."""
    for v in voci:
        if len(v) > 1:
            dipingi(v[0], v[1], v[2])
    ogg = unisci([v[0] for v in voci], nome)
    rifinisci(ogg, angolo)
    return ogg


def guscio(nome, r, spessore, larghezza, vecchio=False):
    """Mezzo cuscinetto liscio: asse lungo x del pezzo, dorso verso +Y. Il piano di taglio sta 0,02 mm sopra lo zero."""
    fuori = [((r - 0.005) * math.cos(a), max(0.02, (r - 0.005) * math.sin(a))) for a in (math.pi * k / 48 for k in range(49))]
    ri = r - spessore
    dentro = [(ri * math.cos(a), max(0.02, ri * math.sin(a))) for a in (math.pi * k / 48 for k in range(48, -1, -1))]
    o = piastra([(y, z) for z, y in fuori + dentro], (-larghezza / 2, 0, 0), (0, 1, 0), (0, 0, 1), larghezza, 0)
    interno = lambda c, n: math.hypot(c[1], c[2]) < ri + 0.1 and abs(n[0]) > -1  # noqa: E731
    dipingi(o, "acciaio", ACCIAIO_SCURO, ("strisciamento", ((0.48, 0.48, 0.49), 1.0, 0.35) if not vecchio else ((0.62, 0.32, 0.16), 1.0, 0.5), interno))
    return pezzo(nome, [(o,)])


def gola_semiconi(s, n):
    """Cima del gambo di una valvola lunga n e di raggio s: la gola dove mordono i semiconi."""
    return [(s, n - 9.05), (s - 0.6, n - 8.95), (s - 0.6, n - 7.05), (s, n - 6.95), (s, n - 0.5), (s - 0.5, n), (0, n)]


def anello_chiuso(nome, stazioni, uv=None):
    """Mesh ad anello: stazioni = giri di punti (su, y, indietro), tutti con lo stesso numero di punti. uv(i, k) in ogni vertice."""
    bm = bmesh.new()
    strato = bm.loops.layers.uv.new("UVMap")
    n, m = len(stazioni), len(stazioni[0])
    giri = [[bm.verts.new(b(P(*q)) * MM) for q in s] for s in stazioni]
    for i in range(n):
        for k in range(m):
            f = bm.faces.new((giri[i][k], giri[(i + 1) % n][k], giri[(i + 1) % n][(k + 1) % m], giri[i][(k + 1) % m]))
            if uv:
                for loop, c in zip(f.loops, ((i, k), (i + 1, k), (i + 1, (k + 1) % m), (i, (k + 1) % m))):
                    loop[strato].uv = uv(*c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def passante(p, asse, r, da, a, lati=32):
    return cil(p, -Vector(asse), da, a, r, lati, 0.1)


def sagoma_flangia(foro, fori=True):
    """Flangia dello scarico nel piano (FLANGIA_X, FLANGIA_Y): triangolo tondo, un foro in mezzo e, se serve, uno per prigioniero."""
    punti = [Point(p.dot(FLANGIA_X), p.dot(FLANGIA_Y)) for p in PRIGIONIERI]
    s = unary_union([Point(0, 0).buffer(31, 32)] + [p.buffer(9.5, 16) for p in punti]).convex_hull
    return s.difference(unary_union(([Point(0, 0).buffer(foro, 32)] if foro else []) + ([p.buffer(4.4, 16) for p in punti] if fori else [])))


def flangia(sagoma, da, a, smusso=0.4):
    """Lastra tra due distanze dalla faccia del catalizzatore, positive verso il tubo centrale."""
    return _lastra(sagoma, USCITA_SCARICO[-1] + VERSO_SCARICO * da, FLANGIA_X, FLANGIA_Y, a - da, smusso)


# --- Distribuzione: ruote e percorso della cinghia --------------------------------------------------------------------
QK = quote("cinghia_distribuzione")
PASSO = QK["passo_denti"]
Z_ALBERO, Z_CAMME, Z_POMPA = (int(quote(i)["denti"]) for i in ("ingranaggio_albero_motore", "puleggia_camme", "pompa_acqua"))
PLD = 0.686                         # dalla linea primitiva alla cima dei denti della puleggia, profilo da 8 mm
DORSO = 2.2                         # spessore del nastro
MEZZO_CINGHIA = 207.0               # y della cinghia
POMPA = P(95, 0, -72)
R_TENDITORE = quote("tenditore")["diametro"] / 2


def _tangente(c1, r1, s1, c2, r2, s2):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    th = math.atan2(dy, dx) - math.asin((s2 * r2 - s1 * r1) / math.hypot(dx, dy))
    n = (-math.sin(th), math.cos(th))
    return (c1[0] - s1 * r1 * n[0], c1[1] - s1 * r1 * n[1]), (c2[0] - s2 * r2 * n[0], c2[1] - s2 * r2 * n[1]), th


def _tratti(ruote):
    n = len(ruote)
    t = [_tangente(*ruote[i], *ruote[(i + 1) % n]) for i in range(n)]
    out = []
    for i, (c, r, s) in enumerate(ruote):
        a0, a1 = t[i - 1][2], t[i][2]
        out.append(("arco", c, r, s, a0, (s * (a1 - a0)) % (2 * math.pi)))
        out.append(("retta", t[i][0], t[i][1], t[i][2]))
    return out


def _lunga(ruote):
    return sum(q[2] * q[5] if q[0] == "arco" else math.dist(q[1], q[2]) for q in _tratti(ruote))


def _ruote(z_tenditore):
    """In coordinate (avanti, su), antiorario: albero, pompa, camme, tenditore. La cinghia corre al contrario: dopo l'albero viene il tenditore, sul ramo lento."""
    rp = lambda n: n * PASSO / (2 * math.pi)  # noqa: E731
    return [((0, 0), rp(Z_ALBERO), 1), ((-POMPA.z, -POMPA.x), rp(Z_POMPA), 1), ((0, ASSE_CAMME), rp(Z_CAMME), 1), ((-z_tenditore, 170.0), R_TENDITORE + DORSO - PLD, -1)]


def _tendi():
    """Il tenditore va dove una cinghia con 129 denti e' tesa: piu' va avanti, piu' cinghia prende."""
    lo, hi = -60.0, 40.0
    voluta = QK["denti"] * PASSO
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if _lunga(_ruote(m)) < voluta else (m, hi)
    return m


Z_TENDITORE = _tendi()
RUOTE = _ruote(Z_TENDITORE)
TENDITORE = P(170.0, 0, Z_TENDITORE)
CAMME = P(ASSE_CAMME, 0, 0)


def percorso(ruote=None, passo=1.0):
    """Linea primitiva: [(su, indietro, normale su, normale indietro)], un punto ogni `passo` mm, normale verso l'esterno.

    Parte dal primo punto di contatto sull'albero motore e gira in senso antiorario visto dalla distribuzione.
    """
    ruote = ruote or RUOTE
    tr, tot, out = _tratti(ruote), _lunga(ruote), []
    n = round(tot / passo)
    for k in range(n):
        s = tot * k / n
        for q in tr:
            l = q[2] * q[5] if q[0] == "arco" else math.dist(q[1], q[2])
            if s <= l:
                break
            s -= l
        if q[0] == "arco":
            _, c, r, v, a0, _ = q
            a = a0 + v * s / r
            m = (-math.sin(a), math.cos(a))
            p = (c[0] - v * r * m[0], c[1] - v * r * m[1])
        else:
            a = q[3]
            p = (q[1][0] + math.cos(a) * s, q[1][1] + math.sin(a) * s)
            m = (-math.sin(a), math.cos(a))
        out.append((p[1], -p[0], -m[1], m[0]))  # normale esterna = destra del moto
    return out


def contatto(j):
    """Ruota j: (ascissa del primo contatto, angolo in (avanti, su) di quel punto visto dal centro)."""
    s = 0.0
    for k, q in enumerate(_tratti(RUOTE)):
        if k == 2 * j:
            _, c, r, v, a0, _ = q
            return s, a0 - v * math.pi / 2
        s += q[2] * q[5] if q[0] == "arco" else math.dist(q[1], q[2])


def ruota_dentata(j, denti):
    """Sagoma (su, indietro) centrata, con i vani in fase coi denti della cinghia a motore al PMS."""
    r = denti * PASSO / (2 * math.pi) - PLD
    s0, a0 = contatto(j)
    # Denti della cinghia alle ascisse k * PASSO. Sulla ruota l'ascissa s sta all'angolo a0 + (s - s0) / r primitivo.
    rp = r + PLD
    k0 = math.ceil(s0 / PASSO)
    vani = []
    for k in range(denti):
        a = a0 + (k0 * PASSO - s0) / rp + 2 * math.pi * k / denti
        vani += [Point((r - 0.75) * math.sin(a), -(r - 0.75) * math.cos(a)).buffer(2.75, 10), Polygon(_quad(a, r - 0.75, r + 2, 2.75))]
    return Point(0, 0).buffer(r, 96).difference(unary_union(vani)).buffer(-0.25, 4).buffer(0.25, 4).simplify(0.01)


def _quad(a, r0, r1, m):
    """Rettangolo radiale in (su, indietro): angolo a misurato in (avanti, su)."""
    e, t = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    return [(e[0] * r + t[0] * k, e[1] * r + t[1] * k) for r, k in ((r0, -m), (r1, -m), (r1, m), (r0, m))]


def nastro(linea, dentro, fuori):
    """Sagoma chiusa attorno a una linea [(su, ind, nu, ni)] tra due distanze dalla primitiva (positive = fuori)."""
    e = Polygon([(u + a * fuori, z + c * fuori) for u, z, a, c in linea])
    i = Polygon([(u + a * dentro, z + c * dentro) for u, z, a, c in linea])
    return e, i


# --- Cinghia servizi: albero motore e alternatore ---------------------------------------------------------------------
QN, QU, QL = quote("cinghia_servizi"), quote("puleggia_albero_motore"), quote("alternatore")
MEZZO_SERVIZI = 245.0


def _interasse():
    lo, hi = 110.0, 300.0
    rg, rp = QU["diametro"] / 2, QL["diametro_puleggia"] / 2
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if _lunga([((0, 0), rg, 1), ((m, 0), rp, 1)]) < QN["lunghezza"] else (lo, m)
    return m


INTERASSE_ALTERNATORE = _interasse()
ALTERNATORE = P(INTERASSE_ALTERNATORE * math.sin(math.radians(-7)), 0, -INTERASSE_ALTERNATORE * math.cos(math.radians(-7)))
RUOTE_SERVIZI = [((0, 0), QU["diametro"] / 2, 1), ((-ALTERNATORE.z, -ALTERNATORE.x), QL["diametro_puleggia"] / 2, 1)]


# --- Moti --------------------------------------------------------------------------------------------------------------
def stantuffo(gradi):
    """Altezza dello spinotto sopra l'albero."""
    a = math.radians(gradi)
    return MANOVELLA * math.cos(a) + math.sqrt(BIELLA ** 2 - (MANOVELLA * math.sin(a)) ** 2)


def fase_cilindro(i):
    """Sfasamento della manovella: 1 e 4 insieme, 2 e 3 opposti."""
    return (0.0, 180.0, 180.0, 0.0)[i]


# --- Posizioni dei pezzi ----------------------------------------------------------------------------------------------
ALTO_TESTA = SOTTO_TESTA + QT["altezza_asse_camme"]   # il piano del coperchio passa per l'asse a camme
SEDE_VITE_TESTA = SOTTO_TESTA + 56.0
VITI_TESTA = [(y, z) for y in BANCO for z in (-43.0, 43.0)]
VITI_BANCO = [(y, z) for y in BANCO for z in (-34.0, 34.0)]
SEDE_VITE_BANCO = -38.0
SEMICORPO = 28.0                    # viti di biella: distanza dal centro
SEDE_VITE_BIELLA = -21.0
SUPPORTI_CAMME = [2 * PASSO_CIL, 0.0, -2 * PASSO_CIL]
# Gole delle fasce: distanza dal cielo dello stantuffo al bordo alto.
GOLE = [5.0, 9.7, 14.4]
SEDE_VITE_CAMME = ALTO_TESTA + 12.0
VITI_VOLANO = [(27.0 * math.cos(math.radians(60 * k + 30)), 27.0 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
# Attacco del cambio, in comune con blender/cambio.py: (su, indietro).
VITI_SPINGIDISCO = [(105.0 * math.cos(math.radians(a)), 105.0 * math.sin(math.radians(a))) for a in range(20, 380, 60)]
VITI_CAMPANA = [(115.0, 96.0), (138.0, -66.0), (-34.0, -146.0)]
VITI_PULEGGIA = [(20.5 * math.cos(math.radians(120 * k + 90)), 20.5 * math.sin(math.radians(120 * k + 90))) for k in range(3)]
FACCIA_VOLANO = -184.0
VITI_COPPA = [(z, y) for y in (-150.0, -75.0, 0.0, 75.0, 150.0) for z in (-85.0, 85.0)] + [(z, y) for y in (-175.0, 180.0) for z in (-45.0, 45.0)]
VITI_COPERCHIO = [(z, y) for y in (-120.0, 40.0, 120.0) for z in (-53.0, 53.0)]
VITI_POMPA_OLIO = [(38.0, -40.0), (38.0, 40.0), (-20.0, -62.0), (-20.0, 62.0)]           # (su, indietro)
VITI_CARTER = [(245.0, -45.0, 189.0), (55.0, -35.0, 182.0), (60.0, 45.0, 182.0)]         # (su, indietro, y del sotto-testa)
VITI_SUPPORTO = [(125.0, 156.0), (162.0, 156.0), (125.0, 100.0)]                        # (su, y)
VITI_ASPIRAZIONE = [(SOTTO_TESTA + 13.0, y) for y in (-125.0, 0.0, 125.0)] + [(SOTTO_TESTA + 50.0, y) for y in (-78.0, 78.0)]
POLMONE = P(SOTTO_TESTA + 104, 0, 138)                # asse del polmone di aspirazione
RAMPA = P(SOTTO_TESTA + 94, 0, 84)
# Il corpo farfallato sta in piedi sul polmone, con la bocca in alto: sopra ci va la scatola del filtro (manuale Fiat 1048A10, guida Autodoc).
# Il pezzo si disegna coricato, con l'asse lungo y e la flangia a y = -112, poi si raddrizza: il lato del cambio va in alto, l'alto va indietro, il dietro va verso il cambio.
FARFALLA = P(-POLMONE.x + 38.6, -116.0, POLMONE.z)    # centro della faccia sul polmone


def raddrizza_verso(v):
    v = Vector(v)
    return SU * -v.y + IND * -v.x + SX * v.z


def raddrizza(p):
    return FARFALLA + raddrizza_verso(Vector(p) - Vector((POLMONE.x, -112.0, POLMONE.z)))


def raddrizza_pezzo(o):
    for q in o.data.vertices:
        g = q.co / MM
        q.co = b(raddrizza((g.x, g.z, -g.y))) * MM
    return o


# Attacchi rapidi dell'alimentazione, in comune con blender/alimentazione.py: base, il bocchettone da 22 mm guarda in alto.
ATTACCO_RAMPA = RAMPA + DX * -168 + SU * 28
ATTACCO_VAPORI = POLMONE + SU * 35.5 + DX * 40
# Presa del servofreno sul polmone, in comune con blender/freni.py: in alto e all'indietro.
VERSO_DEPRESSIONE = (SU + IND).normalized()
ATTACCO_DEPRESSIONE = POLMONE + VERSO_DEPRESSIONE * 35.5
CATALIZZATORE = P(0, -15, -150)
AVVIAMENTO = P(25, 0, 132)
VITI_POMPA_ACQUA = [(95 + 38.0 * math.cos(math.radians(a)), -72 + 38.0 * math.sin(math.radians(a))) for a in (-75, 45, 180)]
# Attacchi del raffreddamento, in comune con blender/raffreddamento.py.
BOCCA_CALDA, BOCCA_CALDA_VERSO, BOCCA_CALDA_LUNGA = P(SOTTO_TESTA + 32, -200, 30), P(-0.25, 0, -1).normalized(), 66.0   # termostato, verso il radiatore
# Il tubo di ferro si infila di lato nella sede della pompa (foto e disegno in docs/parti/raffreddamento.md); la sua unica vite sta all'altro capo, verso il cambio.
INGRESSO_POMPA, VITE_TUBO_ACQUA = P(112, 124, -82), P(92, -130, -103)
CANDELA_VERSO = P(math.sin(math.radians(50)), 0, -math.cos(math.radians(50)))
PORTO = SOTTO_TESTA + 36.0          # altezza dei condotti sulle facce della testa
SCARICHI = [CILINDRI[i] - segno_asp(i) * SCARTO_VALVOLE for i in range(4)]
ASPIRAZIONI = [CILINDRI[i] + segno_asp(i) * SCARTO_VALVOLE for i in range(4)]
DADI_COLLETTORE = [(PORTO + 10, 152.0), (PORTO + 10, 0.0), (PORTO + 10, -152.0)] + [(PORTO - 15, SCARICHI[i] + segno_asp(i) * 14.0) for i in range(4)]  # (su, y)
# Uscita del catalizzatore: tubo, poi flangia con i prigionieri che reggono il tubo centrale (blender/scarico.py).
USCITA_SCARICO = [P(48, -15, -150), P(15, -15, -150), P(-40, -42, -132), P(-86, -45, -124)]
VERSO_SCARICO = (USCITA_SCARICO[-1] - USCITA_SCARICO[-2]).normalized()
FLANGIA_X = (-IND + VERSO_SCARICO * IND.dot(VERSO_SCARICO)).normalized()
FLANGIA_Y = VERSO_SCARICO.cross(FLANGIA_X)
Q_TUBO = quote("tubo_scarico_centrale")
PRIGIONIERI = [(FLANGIA_X * math.cos(a) + FLANGIA_Y * math.sin(a)) * Q_TUBO["cerchio_prigionieri"] / 2 for a in (2 * math.pi * k / Q_TUBO["numero_prigionieri"] for k in range(int(Q_TUBO["numero_prigionieri"])))]
DADO_FLANGIA = quote("guarnizione_scarico")["spessore"] + Q_TUBO["spessore_flangia"] + 0.15   # dalla flangia del catalizzatore alla faccia dei dadi
BORCHIE = [Vector((0, math.sin(a), -math.cos(a))) for a in (math.radians(-50), math.radians(50))]   # viti del paracalore, a U_BORCHIE sopra l'albero
U_BORCHIE, FACCIA_BORCHIE = 115.0, quote("paracalore_scarico")["raggio"] - 0.45
# Staffa tra basamento e tubo d'uscita del catalizzatore, in comune con blender/scarico.py: sotto-testa delle viti.
FACCIA_STAFFA, FIANCO_STAFFA = -97.0, 8.0                  # piano sul basamento (indietro) e piano della borchia sul tubo (y)
Q_STAFFA = quote("staffa_catalizzatore")
VITI_STAFFA_BLOCCO = [P(u, -2.0, FACCIA_STAFFA - Q_STAFFA["spessore"] - 0.05) for u in (-20.0, 14.0)]
_tubo = min(morbida(USCITA_SCARICO, 30.0, 5.0), key=lambda c: abs(-c.x + 18))
VITE_STAFFA_TUBO = Vector((_tubo.x, FIANCO_STAFFA + Q_STAFFA["spessore"] + 0.05, _tubo.z))
FILTRO, FILTRO_VERSO = P(12, 62, -110), P(-0.35, 0, -1).normalized()

# Filtro aria, in comune con blender/aria.py: attacco dei vapori d'olio in cima al coperchio punterie e i due piedi sul collettore che reggono la scatola.
VAPORI_OLIO, VAPORI_OLIO_LUNGO = P(ALTO_TESTA + quote("coperchio_punterie")["altezza"] - 0.5, 156, 30), 20.0
PIEDI_FILTRO = [P(527.0 + POSTO.x, y, 187.0) for y in (-65.0, 100.0)]       # faccia alta, sotto le orecchie della scatola


def candela(i):
    """Punta della filettatura (sulla parete della camera) e scostamento: dalla parte dell'aspirazione, lontana dal condotto di scarico."""
    return P(SOTTO_TESTA + 5.0, CILINDRI[i] + segno_asp(i) * 6.0, -19.0)


def sedi():
    """[(nome, id, posizione, base)] a motore fermo al PMS del cilindro 1. base None = assi del motore."""
    out = []

    def metti(nome, id_, p=(0, 0, 0), asse=None):
        out.append((nome, id_, Vector(p), None if asse is None else verso_y(asse)))
    for id_ in ("blocco_motore", "albero_motore", "pompa_olio", "pescante_olio", "coppa_olio", "flangia_paraolio", "volano", "guarnizione_testata", "testata",
                "albero_camme", "coperchio_punterie", "puleggia_camme", "ingranaggio_albero_motore", "cinghia_distribuzione", "tenditore", "pompa_acqua", "carter_distribuzione",
                "puleggia_albero_motore", "cinghia_servizi", "alternatore", "motorino_avviamento", "collettore_aspirazione", "corpo_farfallato", "rampa_iniettori",
                "collettore_scarico", "sonda_valle", "termostato", "bobina_accensione", "astina_olio", "supporto_motore"):
        metti(id_, id_)
    for k, y in enumerate(BANCO):
        metti(f"cappello_banco {k}", "cappello_banco", (0, y, 0))
        for s, v in (("alto", SU), ("basso", GIU)):
            metti(f"semicuscinetto_banco {s} {k}", "semicuscinetto_banco", (0, y, 0), v)
    for k, (y, z) in enumerate(VITI_BANCO):
        metti(f"vite_banco {k}", "vite_banco", P(SEDE_VITE_BANCO, y, z), GIU)
    for i, y in enumerate(CILINDRI):
        f = 1 if fase_cilindro(i) == 0 else -1
        metti(f"pistone {i}", "pistone", P(stantuffo(fase_cilindro(i)), y, 0))
        metti(f"fasce_pistone {i}", "fasce_pistone", P(stantuffo(fase_cilindro(i)), y, 0))
        c = P(f * MANOVELLA, y, 0)
        metti(f"biella {i}", "biella", c)
        for s, v in (("alto", SU), ("basso", GIU)):
            metti(f"semicuscinetto_biella {s} {i}", "semicuscinetto_biella", c, v)
        for n, z in enumerate((-SEMICORPO, SEMICORPO)):
            metti(f"vite_biella {i} {n}", "vite_biella", c + P(SEDE_VITE_BIELLA, 0, z), GIU)
        t = candela(i)
        metti(f"candela {i}", "candela", t + CANDELA_VERSO * quote("candela")["lunghezza_filetto"], CANDELA_VERSO)
    for k, (y, z) in enumerate(VITI_TESTA):
        metti(f"vite_testata {k}", "vite_testata", P(SEDE_VITE_TESTA, y, z), SU)
    for i, t, y in VALVOLE:
        n = f"{t}{i}"
        metti(f"valvola {n}", "valvola_aspirazione" if t == "a" else "valvola_scarico", P(SOTTO_TESTA + CIMA_ASP - (QVA if t == "a" else QVS)["lunghezza"], y, 0))
        for id_ in ("paraolio_valvola", "molla_valvola", "piattello_valvola", "punteria"):
            metti(f"{id_} {n}", id_, P(SOTTO_TESTA + QUOTE_VALVOLA[id_], y, 0))
    for k, y in enumerate(SUPPORTI_CAMME):
        metti(f"cappello_camme {k}", "cappello_camme", P(ASSE_CAMME, y, 0))
        for n, z in enumerate((-25.0, 25.0)):
            metti(f"vite_camme {k} {n}", "vite_camme", P(SEDE_VITE_CAMME, y, z), SU)
    for k, (r, s) in enumerate(VITI_VOLANO):
        metti(f"vite_volano {k}", "vite_volano", P(r, FACCIA_VOLANO - 9.0, s), SX)
    for k, (r, s) in enumerate(VITI_PULEGGIA):
        metti(f"vite_puleggia {k}", "vite_puleggia", P(r, 230.0, s), DX)
    metti("vite_ingranaggio", "vite_ingranaggio", (0, 218.0, 0), DX)
    metti("vite_puleggia_camme", "vite_puleggia_camme", P(ASSE_CAMME, 212.0, 0), DX)
    for k, (z, y) in enumerate(VITI_COPPA):
        metti(f"vite_coppa {k}", "vite_coppa", P(FONDO - 6.5, y, z), GIU)
    metti("tappo_coppa", "tappo_coppa", P(-112, -90, 84), IND)
    metti("filtro_olio", "filtro_olio", FILTRO, FILTRO_VERSO)
    for k, (u, z) in enumerate(VITI_POMPA_OLIO):
        metti(f"vite_pompa_olio {k}", "vite_pompa_olio", P(u, 180.0, z), DX)
        metti(f"vite_pompa_olio {k + 4}", "vite_pompa_olio", P(u, -176.0, z), SX)
    for k, (u, z) in enumerate(VITI_POMPA_ACQUA):
        metti(f"vite_pompa_acqua {k}", "vite_pompa_acqua", P(u, 177.0, z), DX)
    metti("dado_tenditore", "dado_tenditore", P(170, 222.0, Z_TENDITORE), SX)
    for k, (z, y) in enumerate(VITI_COPERCHIO):
        metti(f"vite_coperchio {k}", "vite_coperchio", P(ALTO_TESTA + 8.0, y, z), SU)
    for k, (u, y) in enumerate(DADI_COLLETTORE):
        metti(f"dado_collettore {k}", "dado_collettore", P(u, y, -73.0), IND)
    for k, (u, z, y) in enumerate(VITI_CARTER):
        metti(f"vite_carter {k}", "vite_carter", P(u, y, z), DX)
    for k, (u, y) in enumerate(VITI_SUPPORTO):
        metti(f"vite_accessori supporto {k}", "vite_accessori", P(u, y, 75.0), IND)
    for k, (u, y) in enumerate(VITI_ASPIRAZIONE):
        metti(f"vite_accessori aspirazione {k}", "vite_accessori", P(u, y, 75.0), IND)
    metti("vite_accessori alternatore", "vite_accessori", P(44, 162.0, -108), DX)
    metti("sonda_lambda", "sonda_lambda", SONDA, SONDA_VERSO)
    metti("sensore_giri", "sensore_giri", SENSORE_GIRI, SENSORE_GIRI_VERSO)
    metti("sensore_fase", "sensore_fase", P(ALTO_TESTA + 52.0, SENSORE_FASE_Y, 0), SU)
    return out


# Altezze sopra il piano della testa, a valvola chiusa: gambo, molla, piattello, punteria.
CIMA_ASP = RIENTRO + QVA["lunghezza"]
QUOTE_VALVOLA = {"paraolio_valvola": 74.0, "molla_valvola": 66.0, "piattello_valvola": CIMA_ASP - 4.0,
                 "punteria": QT["altezza_asse_camme"] - QC["diametro_base"] / 2 - QP["gioco"]}
SONDA, SONDA_VERSO = P(196, -15, -205), P(0.5, 0, -1).normalized()
# Seconda sonda, sul tubo che esce dal catalizzatore: guarda il cambio, un poco verso l'alto perche' l'acqua non ristagni.
SONDA_VALLE_VERSO = P(0.2, -1, 0).normalized()
SONDA_VALLE = min(morbida(USCITA_SCARICO, 30.0, 5.0), key=lambda c: abs(-c.x - 8)) + SONDA_VALLE_VERSO * 30
SPINA_VALLE, SPINA_VALLE_VERSO = P(120, -195, -200), SU             # dove finisce il cavo della sonda, e verso della spina (K18)
# Sensori avvitati nei getti, in comune con blender/elettrico.py: faccia della borchia e verso in cui sporge il sensore.
K36, K36_VERSO = Vector((-251.6, -191.0, 38.0)) + Vector((-0.94, 0, 0.34)).normalized() * 7.0, Vector((-0.94, 0, 0.34)).normalized()      # temperatura, sul termostato
K43 = POLMONE + SU * 37.5 + DX * -50                # pressione aria, sul polmone
K30, K50 = P(142, 39, 71), P(142, -122, 71)         # pressione olio e detonazione, dietro il basamento
N74_CORICATO = P(337, -137, 166)                    # minimo, sul corpo farfallato prima di raddrizzarlo
N74 = raddrizza(N74_CORICATO)
VITE_K43 = 18.0                                     # dal becco alla vite, verso il cambio
SENSORE_GIRI, SENSORE_GIRI_VERSO = P(0, 229.0, 76.0 + 26.0), IND
SENSORE_FASE_Y = -78.0


# --- Olio in pressione ------------------------------------------------------------------------------------------------
# Percorso ipotizzato, ma forato davvero nei getti: (nome, punti, raggio, pezzi forati). Pompa, filtro, canale principale, supporti; poi su nella testata attorno a una vite, e camme cave.
CANALE = P(52, 0, -76)              # canale principale, lungo il fianco davanti del basamento
_y = lambda p, y: Vector((p.x, y, p.z))  # noqa: E731
FILTRO_DENTRO = FILTRO - FILTRO_VERSO * 14
VITE_OLIO = (0.0, 43.0)             # la vite della testata attorno a cui sale l'olio
OLIO = [
    ("pompa", [P(20, 175.0, -20), P(20, 175.0, -49), P(20, 155, -49)], 3.4, ("pompa_olio",)),
    ("mandata", [P(20, 170, -49), P(20, 157, -49), P(20, 157, -93), P(20, 80, -93), P(20, 80, -93) - FILTRO_VERSO * -30], 4.0, ("blocco_motore",)),
    ("dal filtro", [FILTRO + FILTRO_VERSO * 18, FILTRO_DENTRO, _y(CANALE, FILTRO.y)], 3.5, ("blocco_motore",)),
    ("canale", [_y(CANALE, -172), _y(CANALE, 160)], 4.5, ("blocco_motore",)),
    *[(f"banco {k}", [_y(CANALE, y), P(40, y, -20), P(20, y, -10)], 3.0, ("blocco_motore",)) for k, y in enumerate(BANCO)],
    ("traversa", [P(40, 0, -20), P(40, 0, 56.5), P(188, 0, 56.5), P(188, *VITE_OLIO)], 2.5, ("blocco_motore",)),
    ("pressostato", [P(142, 0, 56.5), P(142, 39, 56.5), P(142, 39, 62)], 2.5, ("blocco_motore",)),
    ("camme", [P(SOTTO_TESTA + 30, *VITE_OLIO), P(SOTTO_TESTA + 30, 0, 38), P(ASSE_CAMME - 11, 0, 0)], 2.0, ("testata",)),
]
R_VITE_OLIO = 6.5                   # foro allargato attorno alla vite: la corona libera e' il condotto
R_CAMME_CAVE, R_FORI_CAMME, R_FORI_ALBERO = 3.5, 1.5, 2.5


def fora_olio(ogg, id_pezzo, *altri):
    """Fora tutti i condotti di un pezzo in un colpo solo. Il risolutore MANIFOLD regge meglio di EXACT i tubi che si incontrano."""
    utensili = [tubo(morbida(punti, 4.0, 1.5), r, 24) for _, punti, r, pezzi in OLIO if id_pezzo in pezzi] + list(altri)
    for o, operazione in [(utensili[0], None)] + [(u, "UNION") for u in utensili[1:]] + [(ogg, "DIFFERENCE")]:
        if operazione:
            primo, secondo = (ogg, utensili[0]) if operazione == "DIFFERENCE" else (utensili[0], o)
            m = primo.modifiers.new("olio", "BOOLEAN")
            m.operation, m.solver, m.object = operazione, "MANIFOLD", secondo
            bpy.context.view_layer.objects.active = primo
            bpy.ops.object.modifier_apply(modifier=m.name)
            assert len(primo.data.polygons), f"{id_pezzo}: getto o condotti non chiusi"
            bpy.data.objects.remove(secondo, do_unlink=True)
    return ogg


def corona_olio(u0, u1):
    return cil(P(0, *VITE_OLIO), SU, u0, u1, R_VITE_OLIO, 32, 0.1)


def strade_olio():
    """Linee per il gioco: dal fondo della coppa ai perni, a passi di 12 mm. Ogni ramo dice da che ramo e a che distanza parte."""
    fondo = FONDO - quote("coppa_olio")["profondita"] + 12
    d = {n: p for n, p, _, _ in OLIO}
    su = [P(188, *VITE_OLIO), P(SOTTO_TESTA + 30, *VITE_OLIO)]
    tronco = [P(fondo, 60, 0), P(-88, 60, 0), P(-88, 120, 0), P(-88, 174.5, 0), P(-26, 174.5, 0), P(-2, 174.5, -29), *d["pompa"][:2], *d["mandata"][1:], FILTRO + DX * 18 + FILTRO_VERSO * 40, FILTRO + FILTRO_VERSO * 60, *d["dal filtro"]]
    y0 = FILTRO.y
    rami = [("tronco", None, tronco)]
    rami += [(f"canale {v}", "tronco", [_y(CANALE, y0), _y(CANALE, y)]) for v, y in (("destro", BANCO[0]), ("sinistro", BANCO[-1]))]
    for k, y in enumerate(BANCO):
        m = [_y(CANALE, y), P(40, y, -20), P(0, y, 0)]
        if k < 4:                   # dal perno di banco a quello di biella, lungo il braccio dell'albero
            m.append(P(MANOVELLA * math.cos(math.radians(fase_cilindro(k))), CILINDRI[k], 0))
        rami.append((f"banco {k}", "canale destro" if y > y0 else "canale sinistro", m))
    rami.append(("testata", "banco 2", [*d["traversa"][:-1], *su, *d["camme"][1:], P(ASSE_CAMME, 0, 0)]))
    rami += [(f"camme {v}", "testata", [P(ASSE_CAMME, 0, 0), P(ASSE_CAMME, y, 0)]) for v, y in (("destra", 156), ("sinistra", -156))]
    rami.append(("pressostato", "testata", d["pressostato"][:2]))
    fatti, arrivo = [], {}
    for n, da, p in rami:
        s = 0.0
        if da:                      # distanza dalla coppa del punto da cui il ramo si stacca
            linea = arrivo[da]
            s = min(linea, key=lambda v: (v[1] - p[0]).length)[0]
        resto = 0.0
        arrivo[n] = [(s, p[0])]
        for a, c in zip(p, p[1:]):
            l = (c - a).length
            while resto <= l:
                q = a.lerp(c, resto / l) if l else a
                arrivo[n].append((s + resto, q))
                fatti.append([round(s + resto, 1), *[round(x, 2) for x in q]])
                resto += 12.0
            s += l
            resto -= l
        arrivo[n].append((s, p[-1]))
    return sorted(fatti)


def moti():
    """Numeri che servono a gioco e test per far girare il motore."""
    r = lambda x: round(x, 4)  # noqa: E731
    return {"manovella": MANOVELLA, "biella": BIELLA, "asse_camme": r(ASSE_CAMME), "fase_cilindri": [fase_cilindro(i) for i in range(4)], "scoppi": SCOPPI, "cilindri": CILINDRI,
            "alzata": QC["alzata"], "semidurata_camma": QC["durata"] / 4, "gioco": {"a": QP["gioco"], "s": QP["gioco"]},
            "valvole": {f"{t}{i}": centro_alzata(i, t) for i, t, _ in VALVOLE},
            "pompa": [95.0, -72.0], "tenditore": [170.0, r(Z_TENDITORE)], "alternatore": [r(-ALTERNATORE.x), r(ALTERNATORE.z)],
            "rapporti": {"camme": Z_ALBERO / Z_CAMME, "pompa": Z_ALBERO / Z_POMPA, "tenditore": -Z_ALBERO * PASSO / (2 * math.pi * R_TENDITORE), "alternatore": QU["diametro"] / QL["diametro_puleggia"]},
            "passo_cinghia": PASSO, "giro_cinghia": Z_ALBERO * PASSO, "mezzo_cinghia": MEZZO_CINGHIA,
            "condotti_olio": [{"nome": n, "raggio": r_, "pezzi": list(z), "punti": [[r(c) for c in q] for q in p]} for n, p, r_, z in OLIO]}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    righe = ",\n  ".join(json.dumps(v) for v in voci)
    linea = [[round(c, 4) for c in q] for q in percorso()]
    testo = '{\n"nota": "Scritto da blender/motore.py: non modificare a mano. mm, assi del motore: x basso, y distribuzione, z indietro.",\n"moti": ' + json.dumps(moti(), indent=1)
    testo += ',\n"sedi": [\n  ' + righe + '\n],\n"cinghia": ' + json.dumps(linea) + ',\n"olio": ' + json.dumps(strade_olio()) + "\n}\n"
    (DATI.parent / "motore.json").write_text(testo, encoding="utf-8")
    print("creato motore.json:", len(voci), "pezzi")
