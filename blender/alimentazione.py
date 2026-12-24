"""Alimentazione benzina: serbatoio, pompa, tubi, bocchettone, recupero vapori. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

Il serbatoio e' una pila di contorni con lo stesso numero di punti: cosi' ogni sezione si ricava per interpolazione, e da li' litri, livello e forma della benzina.
`python3 blender/alimentazione.py` scrive game/dati/alimentazione.json: posizioni, contorni, litri, percorsi, letti da tests/alimentazione.py e game/script/alimentazione.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from raffreddamento import ARIA, AV, BORDINO, FERRO, RUGGINE, DX, GIU, GOMMA, IND, MM, SU, SX, A, asta, b, blocco, bocchettone, condotto, dal_motore, finito, fondi, genera, giro, lunghezza, meno, morbida, punti_a, punto, quote, sottrai, verso_y, _hermite  # noqa: E402,F401
from motore import ATTACCO_RAMPA, ATTACCO_VAPORI, dipingi, pezzo  # noqa: E402
from comune import DATI, cilindro, posa, tornito  # noqa: E402,F401
from minuteria import FASE, ZINCO, femmina, filetto  # noqa: E402,F401
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

QS, QP, QG, QH, QB, QC, QV, QM = (quote(i) for i in ("serbatoio_benzina", "pompa_benzina", "guarnizione_pompa", "ghiera_pompa", "bocchettone_benzina", "canister", "valvola_vapori", "manicotto_benzina"))
POLIETILENE = ((0.03, 0.03, 0.032), 0.0, 0.6)
PLASTICA_CHIARA = ((0.42, 0.42, 0.39), 0.0, 0.55)
PLASTICA_SCURA = ((0.05, 0.05, 0.055), 0.0, 0.5)
BENZINA = ((0.85, 0.62, 0.12), 0.0, 0.12)
ACCIAIO_CHIARO = ((0.55, 0.55, 0.56), 1.0, 0.35)

# --- Serbatoio --------------------------------------------------------------------------------------------------------
# Corpo basso e largo, con una cupola sotto il sedile posteriore: la pompa e' alta 245 mm e deve starci in piedi.
SP = QS["spessore"]
SU_FONDO = -SP                      # il fondo interno sta a 0: i cavi del freno a mano passano sotto, a -12
CORPO = (-1015.0, -1015.0 + QS["lunghezza"], 1595.0, 1595.0 + QS["larghezza"], 60.0)    # y0, y1, z0, z1, raggio
CUPOLA = (-702.0, -345.0, 1655.0, 1950.0, 45.0)
POMPA_Y, POMPA_Z = -480.0, 1770.0
SPORGE_CONNETTORI = 18.0
COLLO = QP["altezza"] + 0.3 - SPORGE_CONNETTORI - 4.0 - QG["altezza"]        # bordo del collo: sopra ci stanno guarnizione, flangia e connettori
CIELO = COLLO - 22.0                # tetto della cupola


def _strati(tetto):
    """[(altezza, rientro, e' cupola, e' fondo)] dal basso in alto. tetto = altezza del tetto del corpo."""
    return [(SU_FONDO, 24.0, 0, 1), (SU_FONDO + 5, 10.0, 0, 1), (SU_FONDO + 16, 0.0, 0, 1), (tetto - 18, 0.0, 0, 0), (tetto - 5, 5.0, 0, 0), (tetto, 16.0, 0, 0),
            (tetto + 0.5, -8.0, 1, 0), (tetto + 12, 0.0, 1, 0), (CIELO - 14, 0.0, 1, 0), (CIELO - 4, 4.0, 1, 0), (CIELO, 14.0, 1, 0)]


# Incavo dietro: il tubo di scarico risale sopra l'assale proprio qui (blender/scarico.py).
INCAVO_Y, INCAVO_MEZZO = -600.0, 42.0
INCAVO_BASSO, INCAVO_ALTO = 1846.0, 1992.0       # quota z del fondo dell'incavo in basso e a su = 140


def _incavo(su, z1, rientro):
    """Punti (y, z) dell'incavo sul lato dietro, da destra a sinistra."""
    z = INCAVO_BASSO + (INCAVO_ALTO - INCAVO_BASSO) * (su - SU_FONDO) / (140.0 - SU_FONDO) - rientro * 1.42     # la parete e' inclinata a 45 gradi
    m, f = INCAVO_MEZZO + rientro, 8.0
    z = min(z, z1 - 2 * f)
    meta = [(m + f, z1), (m + 0.3 * f, z1 - 0.3 * f), (m, z1 - f), (m, z + f), (m - 0.3 * f, z + 0.3 * f), (m - f, z)]
    return [(INCAVO_Y + y, q) for y, q in meta] + [(INCAVO_Y - y, q) for y, q in reversed(meta)]


def _contorno(r, rientro, su=None, n=8):
    """Rettangolo raccordato (y, z), sempre con gli stessi punti. su = altezza dello strato del corpo, che ha l'incavo; None = cupola, lato dritto."""
    y0, y1, z0, z1, raggio = r
    y0, y1, z0, z1 = y0 + rientro, y1 - rientro, z0 + rientro, z1 - rientro
    k = max(raggio - rientro, 12.0)
    out = []
    for cy, cz, a in ((y1 - k, z1 - k, 0), (y0 + k, z1 - k, 90), (y0 + k, z0 + k, 180), (y1 - k, z0 + k, 270)):
        out += [(cy + k * math.cos(math.radians(a + 90 * i / n)), cz + k * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
        if a == 0:
            fine, inizio = y1 - k, y0 + k
            out += _incavo(su, z1, rientro) if su is not None else [(fine + (inizio - fine) * i / 13, z1) for i in range(1, 13)]
    return out


def strati(tetto, dentro=0.0):
    """[(altezza, contorno)] della pelle esterna, o di quella `dentro` mm piu' interna."""
    return [(su + (dentro if fondo else -dentro), _contorno(CUPOLA if cupola else CORPO, r + dentro, None if cupola else su + (dentro if fondo else -dentro))) for su, r, cupola, fondo in _strati(tetto)]


def sezione(pila, su):
    """Contorno alla quota su, interpolato tra due strati."""
    for (a, p), (c, q) in zip(pila, pila[1:]):
        if a <= su <= c and c > a:
            t = (su - a) / (c - a)
            return [(y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for (y0, z0), (y1, z1) in zip(p, q)]
    return pila[0][1] if su < pila[0][0] else pila[-1][1]


def litri_a(pila, su, passo=0.5):
    """Litri sotto la quota su."""
    fondo = pila[0][0]
    su = min(su, pila[-1][0])
    n = max(1, round((su - fondo) / passo))
    h = (su - fondo) / n
    return sum(Polygon(sezione(pila, fondo + h * (k + 0.5))).area for k in range(n)) * h / 1e6


def _tetto():
    """Tetto del corpo che da' la capacita' di catalogo piu' il cuscino d'aria."""
    lo, hi = 90.0, CIELO - 30.0
    voluto = QS["capacita"] + QS["aria"]
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if litri_a(strati(m, SP), 1e3, 1.0) < voluto else (lo, m)
    assert abs(litri_a(strati(m, SP), 1e3) - voluto) < 0.1, m
    return m


TETTO = _tetto()
FUORI, DENTRO = strati(TETTO), strati(TETTO, SP)
TABELLA = [(DENTRO[0][0] + k * (DENTRO[-1][0] - DENTRO[0][0]) / 80, 0) for k in range(81)]
TABELLA = [(su, litri_a(DENTRO, su)) for su, _ in TABELLA]


def livello(litri):
    """Quota del pelo della benzina."""
    for (a, p), (c, q) in zip(TABELLA, TABELLA[1:]):
        if p <= litri <= q:
            return a + (c - a) * (litri - p) / (q - p)
    return TABELLA[-1][0]


LITRI_MODELLO = 20.0


def pila(strati_):
    """Solido chiuso da [(altezza, contorno)]."""
    bm = bmesh.new()
    giri = [[bm.verts.new(b(A(su, y, z)) * MM) for y, z in c] for su, c in strati_]
    n = len(giri[0])
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for p, q in zip(giri, giri[1:]):
        for k in range(n):
            bm.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("pila")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("pila", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def incidi(ogg, piani):
    """Aggiunge spigoli lungo i piani [(punto, normale)], senza togliere niente: cosi' una macchia dipinta ha il bordo dritto."""
    bm = bmesh.new()
    bm.from_mesh(ogg.data)
    for p, n in piani:
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-7, plane_co=b(p) * MM, plane_no=b(n))
    bm.to_mesh(ogg.data)
    bm.free()


def benzina(litri):
    """La benzina ferma in piano, un pelo staccata dalle pareti."""
    su = livello(litri)
    p = strati(TETTO, SP + 0.3)
    return [s for s in p if s[0] < su - 0.2] + [(su, sezione(p, su))]


BOCCA_S = A(171.0, CUPOLA[1] - 1.0, 1790.0)          # bocchettone del serbatoio, base sulla parete della cupola
SFIATO_S = A(166.0, CUPOLA[1] - 1.0, 1730.0)
PLURI = A(CIELO, -385.0, 1690.0)                            # valvola plurifunzioni, sul punto piu' alto
SU_PLURI = 11.0
VITI_SERBATOIO = [A(100.0, y, z) for y, z in ((-930.0, CORPO[2] - 13.0), (-560.0, CORPO[2] - 13.0), (-930.0, CORPO[3] + 13.0), (-420.0, CORPO[3] + 13.0))]      # sotto-testa, si svitano verso il basso

# --- Pompa ------------------------------------------------------------------------------------------------------------
SU_FLANGIA = COLLO + QG["altezza"]              # faccia sotto della flangia
MANDATA = A(SU_FLANGIA + 16.0, POMPA_Y, POMPA_Z - 8.0)       # attacco rapido, verso avanti
MANDATA_LUNGA = 47.0
BRACCIO = QP["braccio_galleggiante"]
PERNO_G = A(62.0, POMPA_Y - QP["diametro_cestello"] / 2 - 8.0, POMPA_Z)
RAGGIO_G = 13.0
CORSA_G = (15.0, 150.0)                         # quote estreme del centro del galleggiante


def angolo_galleggiante(su):
    """Gradi sopra l'orizzontale: il galleggiante sta mezzo immerso."""
    su = min(max(su, CORSA_G[0]), CORSA_G[1])
    return math.degrees(math.asin(max(-1.0, min(1.0, (su + PERNO_G.x) / BRACCIO))))


# --- Bocchettone ------------------------------------------------------------------------------------------------------
D_B = QB["diametro"]
H_B = 34.0                          # bocchettoni del manicotto
CALZA_B = 27.0
_giu = Vector(A(178.0, -262.0, 1790.0))
ASSE_B = morbida([_giu, A(187.0, -175.0, 1790.0), A(245.0, -92.0, 1800.0), A(410.0, -92.0, 1862.0), A(530.0, -20.0, 2010.0), A(650.0, 78.0, 2130.0)], 70.0, 3.0)
VERSO_BOCCA = (ASSE_B[-1] - ASSE_B[-2]).normalized()
BOCCA = ASSE_B[-1]
VERSO_FONDO_B = (ASSE_B[0] - ASSE_B[1]).normalized()        # verso il serbatoio
LUNGA_BOCCA = 60.0
SFIATO_B = BOCCA - VERSO_BOCCA * (LUNGA_BOCCA + 22.0)        # stacco dello sfiato, sull'asse

# --- Filtro a carboni -------------------------------------------------------------------------------------------------
FIANCO_SCOCCA = punto("posteriore").y - 195.5               # faccia del longherone, come in scocca_post
CANISTER = A(165.0 + QC["altezza"] / 2, FIANCO_SCOCCA + 3.0 + QC["larghezza"] / 2, 1950.0)
DAVANTI_C = CANISTER.z - QC["profondita"] / 2
DAL_SERBATOIO = A(300.0, CANISTER.y - 35.0, DAVANTI_C)
AL_MOTORE = A(262.0, CANISTER.y - 35.0, DAVANTI_C)
VITI_CANISTER = [A(280.0, FIANCO_SCOCCA + 3.05, CANISTER.z + v * (QC["profondita"] / 2 + 13.0)) for v in (-1, 1)]     # sotto-testa

# --- Elettrovalvola ---------------------------------------------------------------------------------------------------
VALVOLA = A(505.0, -440.0, 60.0)
MEZZA_V = QV["lunghezza"] / 2
ATTACCO = 22.0                      # lunghezza di ogni attacco rapido

INERZIALE = A(30.0, -1010.0, 950.0)     # base, sotto il sedile di guida


# --- Tubi con attacchi rapidi -----------------------------------------------------------------------------------------
# nome: (base e verso del primo attacco, punti in mezzo, base e verso del secondo)
_TUBI = {
    "tubo_mandata": ((MANDATA + AV * (MANDATA_LUNGA - ATTACCO), AV), [A(MANDATA.x * -1, POMPA_Y, 1590.0), A(200.0, -440.0, 1552.0), A(-20.0, -400.0, 1552.0), A(-20.0, -400.0, 288.0), A(480.0, -400.0, 288.0), A(486.0, -560.0, 130.0), A(503.0, -716.0, 10.0), A(503.0, dal_motore(ATTACCO_RAMPA).y, dal_motore(ATTACCO_RAMPA).z)], (dal_motore(ATTACCO_RAMPA), SU)),
    "tubo_vapori_serbatoio": ((PLURI + SU * SU_PLURI + DX * 15.0, DX), [A(CIELO + SU_PLURI, -255.0, 1690.0), A(300.0, DAL_SERBATOIO.y, 1755.0)], (DAL_SERBATOIO, AV)),
    "tubo_vapori_motore": ((AL_MOTORE, AV), [A(262.0, AL_MOTORE.y, 1725.0), A(-20.0, -200.0, 1610.0), A(-20.0, -200.0, 1480.0), A(-20.0, -384.0, 1330.0), A(-20.0, -384.0, 288.0), A(480.0, -384.0, 288.0), A(505.0, -335.0, 170.0), A(505.0, -335.0, 60.0)], (VALVOLA + DX * (MEZZA_V - ATTACCO), DX)),
    "tubo_vapori_aspirazione": ((VALVOLA + SX * (MEZZA_V - ATTACCO), SX), [A(505.0, -530.0, 60.0), A(518.0, -530.0, 0.0), A(518.0, dal_motore(ATTACCO_VAPORI).y, dal_motore(ATTACCO_VAPORI).z)], (dal_motore(ATTACCO_VAPORI), SU)),
    "tubo_sfiato_serbatoio": ((SFIATO_S + DX, DX), [A(166.0, -190.0, 1730.0), A(215.0, -60.0, 1745.0), A(410.0, -50.0, 1795.0), A(-SFIATO_B.x, SFIATO_B.y, SFIATO_B.z - 95.0)], (SFIATO_B + AV * (D_B / 2 + 11), AV)),
}
RAGGI = {"tubo_mandata": 28.0, "tubo_sfiato_serbatoio": 40.0}
CONNETTORE = 34.0                   # lunghezza del raccordo rapido
DENTRO_CONNETTORE = 19.0            # quanto copre l'attacco


def capi(nome):
    """[(centro della bocca del raccordo, verso in cui va il tubo)] alle due estremita'."""
    (p, u), _, (q, v) = _TUBI[nome]
    return [(Vector(p) + Vector(u) * (ATTACCO - DENTRO_CONNETTORE), Vector(u)), (Vector(q) + Vector(v) * (ATTACCO - DENTRO_CONNETTORE), Vector(v))]


def linea(nome):
    """Linea d'asse da una punta all'altra del tubo; comincia dentro il raccordo, oltre l'attacco."""
    (a, u), (c, v) = capi(nome)
    via = DENTRO_CONNETTORE + 4.0
    return morbida([a + u * via, *(Vector(p) for p in _TUBI[nome][1]), c + v * via], RAGGI.get(nome, 32.0), 3.0)


def tubo_rapido(nome, colore, variante_colore=None):
    """Tubo cavo e due raccordi rapidi infilati sugli attacchi: la gola interna prende il bordino."""
    q = quote(nome)
    d, re, s = q["diametro_attacco"] / 2, q["diametro_esterno"] / 2, q["spessore"]
    l = linea(nome)
    n = lunghezza(l)
    passi = max(8, round(n / 7.0))
    tubo_ = condotto(l, [(n * k / passi, re - s, re) for k in range(passi + 1)], 20)
    raccordi = []
    for p, v in capi(nome):
        r = d + ARIA
        # Dentro: liscio, poi la gola che prende il bordino; in fondo la sede del tubo.
        g = DENTRO_CONNETTORE - 8.2
        profilo = [(r, 0), (r + 3.0, 0), (r + 3.0, CONNETTORE - 3), (r + 1.8, CONNETTORE), (re + 0.05, CONNETTORE), (re + 0.05, DENTRO_CONNETTORE + 3.9), (d - 0.8, DENTRO_CONNETTORE + 3.9), (d - 0.8, DENTRO_CONNETTORE + 0.6), (r + BORDINO, DENTRO_CONNETTORE + 0.6), (r + BORDINO, g), (r, g)]
        raccordi.append(giro(profilo, p, v, 40))
    from comune import unisci
    return finito(nome, [(tubo_, "tubo", colore), (unisci(raccordi, "r"), "raccordi", variante_colore or ((0.10, 0.10, 0.11), 0.0, 0.5))])


# --- Manicotto --------------------------------------------------------------------------------------------------------
def capi_manicotto():
    """[(centro del bordo, verso in cui va la gomma, diametro)]: dal serbatoio al bocchettone."""
    return [(BOCCA_S + DX * (H_B + 1.0 - CALZA_B), DX.copy(), QS["diametro_bocchettone"]), (ASSE_B[0] - VERSO_FONDO_B * CALZA_B, VERSO_FONDO_B.copy(), D_B)]


def linea_manicotto():
    """Dritta sui due bocchettoni, dolce in mezzo."""
    (p, u, _), (q, v, _) = capi_manicotto()
    h = CALZA_B
    return [p + u * h * i / 6 for i in range(6)] + _hermite(p + u * h, u, q + v * h, v, 18.0, 1.5) + [q + v * h * i / 6 for i in range(5, -1, -1)]


def fascette():
    """[(nome, centro, asse)]"""
    return [(f"fascetta_benzina {k}", p + v * 10.0, v) for k, (p, v, _) in enumerate(capi_manicotto())]


def sedi():
    """[(nome, id, posizione, base)]. base None = gia' in sede."""
    interi = ("serbatoio_benzina", "pompa_benzina", "bocchettone_benzina", "manicotto_benzina", *_TUBI, "canister", "valvola_vapori", "interruttore_inerziale")
    out = [(i, i, Vector((0, 0, 0)), None) for i in interi]
    asse = A(COLLO, POMPA_Y, POMPA_Z)
    out += [("guarnizione_pompa", "guarnizione_pompa", asse + SU * (QG["altezza"] / 2), verso_y(SU)), ("ghiera_pompa", "ghiera_pompa", asse, verso_y(SU)), ("tappo_benzina", "tappo_benzina", BOCCA, verso_y(VERSO_BOCCA))]
    out += [(n, "fascetta_benzina", p, verso_y(v, SU)) for n, p, v in fascette()]
    out += [(f"vite_serbatoio {k}", "vite_serbatoio", p, verso_y(GIU)) for k, p in enumerate(VITI_SERBATOIO)]
    out += [(f"vite_canister {k}", "vite_canister", p, verso_y(DX)) for k, p in enumerate(VITI_CANISTER)]
    return out


def moti():
    r = lambda x: round(x, 4)  # noqa: E731
    return {"capacita": QS["capacita"], "riserva": QS["riserva"], "aria": QS["aria"], "pressione": QP["pressione"], "portata": QP["portata"], "litri_modello": LITRI_MODELLO,
            "perno_galleggiante": [r(c) for c in PERNO_G], "braccio": BRACCIO, "corsa_galleggiante": list(CORSA_G), "angolo_modello": r(angolo_galleggiante(livello(LITRI_MODELLO))),
            "tetto": r(TETTO), "cielo": r(CIELO), "valvola": r(-PLURI.x), "bocca": [r(c) for c in BOCCA], "mezzo_canister": r(-CANISTER.x)}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    cestello = [A(12.0, POMPA_Y, POMPA_Z), A(SU_FLANGIA + 16.0, POMPA_Y, POMPA_Z)]
    fino = lambda n: [capi(n)[0][0], *linea(n), capi(n)[1][0]]  # noqa: E731
    linee = {"mandata": cestello + fino("tubo_mandata"), "vapori": [A(TETTO, PLURI.y - 40, PLURI.z + 60), PLURI + SU * SU_PLURI] + fino("tubo_vapori_serbatoio") + [CANISTER.copy()],
             "lavaggio": [A(172.0, CANISTER.y, CANISTER.z), CANISTER.copy(), A(-AL_MOTORE.x, CANISTER.y - 20, DAVANTI_C + 12)] + fino("tubo_vapori_motore") + [VALVOLA.copy()] + fino("tubo_vapori_aspirazione") + [dal_motore(ATTACCO_VAPORI) + GIU * 40],
             "pieno": [p.copy() for p in ASSE_B[::-1]] + [BOCCA_S.copy(), BOCCA_S + SX * 60 + GIU * 40], "sfiato": fino("tubo_sfiato_serbatoio")}
    linee = {k: [[round(c, 2) for c in p] for p in v] for k, v in linee.items()}
    contorni = [[round(su, 3), [[round(y, 2), round(z, 2)] for y, z in c]] for su, c in strati(TETTO, SP + 0.3)]
    testo = '{\n"nota": "Scritto da blender/alimentazione.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro. contorni = [altezza, [[y, z]]] dell\'interno del serbatoio; litri = [altezza, litri].",\n"moti": ' + json.dumps(moti(), indent=1)
    testo += ',\n"litri": ' + json.dumps([[round(a, 3), round(v, 4)] for a, v in TABELLA]) + ',\n"contorni": [\n  ' + ",\n  ".join(json.dumps(v) for v in contorni)
    testo += '\n],\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + '\n],\n"linee": {\n  ' + ",\n  ".join(f'"{k}": {json.dumps(v)}' for k, v in linee.items())
    testo += '\n},\n"tubi": {\n  ' + ",\n  ".join(f'"{n}": {json.dumps([[round(c, 2) for c in p] for p in linea(n)])}' for n in _TUBI) + "\n}\n}\n"
    (DATI.parent / "alimentazione.json").write_text(testo, encoding="utf-8")
    print("creato alimentazione.json:", len(voci), "pezzi")
    print(f"  tetto {TETTO:.1f}, cielo {CIELO:.1f}, pieno a {livello(35):.1f}, riserva a {livello(5):.1f}, collo {COLLO:.1f}")
    for n in _TUBI:
        l = linea(n)
        print(f"  {n}: {lunghezza(l):.0f} mm")
