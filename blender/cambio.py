"""Geometria comune di frizione e cambio. Stesso sistema del motore (blender/motore.py), mm: x = basso, y = distribuzione, z = indietro.

Le quote lungo l'albero si danno come s = -y: crescono dal motore verso la ruota sinistra. s = 168 e' il piano tra motore e cambio.
Gli assi (primario, secondario, differenziale) sono coppie (su, indietro). Il differenziale sta dove lo vogliono le semiassi.
`python3 blender/cambio.py` scrive game/dati/cambio.json: posizioni e moti, letti da tests/cambio.py e game/script/cambio.gd.
"""
import json
import math

from motore import (  # noqa: F401
    ACCIAIO_SCURO, BRONZO, DATI, DX, GETTO, GHISA, GIU, GOMMA, IND, LAMIERA, LAVORATO, MM, NERO, P, RAME, SU, SX, VITI_CAMPANA, VITI_SPINGIDISCO, LineString, Point, Polygon, Vector,
    affinity, b, bmesh, box, bpy, chiudi, cil, dipingi, fetta, filettato, foro, fondi, giro, meno, parete, passante, pezzo, piano, scatola, somma, sottrai, unary_union, unisci, verso_y)
from minuteria import FASE, bullone, filetto, genera, quote  # noqa: F401

TEMPRATO = ((0.50, 0.50, 0.51), 1.0, 0.28)
TEMPRATO_VECCHIO = ((0.30, 0.25, 0.20), 1.0, 0.45)
OTTONE = ((0.72, 0.55, 0.25), 1.0, 0.35)

QP, QS, QD, QM = quote("albero_primario"), quote("albero_secondario"), quote("corona_differenziale"), quote("manicotto_12")
QSC, QF, QG = quote("scatola_cambio"), quote("forcella_frizione"), quote("spingidisco")

# --- Assi -------------------------------------------------------------------------------------------------------------
PRIMARIO, DIFF = (0.0, 0.0), (-76.0, 165.0)
A1, A2 = QSC["interasse_alberi"], QSC["interasse_finale"]


def _incrocio(p, rp, q, rq, segno):
    """Punto a distanza rp da p e rq da q; segno sceglie da che parte."""
    d = math.dist(p, q)
    e = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    t = (rp * rp - rq * rq + d * d) / (2 * d)
    h = segno * math.sqrt(rp * rp - t * t)
    return p[0] + e[0] * t - e[1] * h, p[1] + e[1] * t + e[0] * h


SECONDARIO = _incrocio(PRIMARIO, A1, DIFF, A2, -1)
Z_RETRO, Z_RINVIO, Z_MANICOTTO = int(QP["denti_retro"]), int(quote("ingranaggio_retro")["denti"]), int(QM["denti_retro"])
MODULO_RETRO = 2.35
R_RETRO, R_RINVIO, R_MANICOTTO = (z * MODULO_RETRO / 2 for z in (Z_RETRO, Z_RINVIO, Z_MANICOTTO))
RINVIO = _incrocio(PRIMARIO, R_RETRO + R_RINVIO, SECONDARIO, R_RINVIO + R_MANICOTTO, -1)

# --- Stazioni lungo l'albero (s) --------------------------------------------------------------------------------------
PIANO_MOTORE = 168.0
PIANO_CAMPANA = PIANO_MOTORE + quote("campana_cambio")["profondita"]   # 262
FONDO_SCATOLA = 466.0
FINE = PIANO_MOTORE + QSC["lunghezza_cambio"]
VOLANO = 202.0 - 0.8                # faccia d'attrito del volano (62 < r < 95)
DISCO = quote("disco_frizione")["spessore_nuovo"]
PIATTO = VOLANO + DISCO             # faccia del piatto dello spingidisco
PUNTE = 234.0                       # punte del diaframma a riposo: li' tocca il reggispinta
RUOTE = {"prima": (296.0, 313.0), "seconda": (355.0, 372.0), "terza": (376.0, 393.0), "quarta": (427.0, 444.0), "quinta": (467.0, 484.0)}
DENTI = {n: (int(quote("conduttore_quinta")["denti"] if n == "quinta" else QP["denti_" + n]), int(quote("ingranaggio_" + n)["denti"])) for n in RUOTE}
PIGNONE, CORONA = (266.0, 266.0 + QS["larghezza_pignone"]), (267.0, 267.0 + QD["larghezza"])
CUSCINETTI = {"primario": (263.5, 454.5), "secondario": (254.5, 454.5), "differenziale": (202.3, 305.7)}   # centri
PARAOLI = (187.5, 320.0)
MOZZI = {"12": (323.0, 345.0), "34": (403.0, 417.0), "5": (494.0, 508.0)}
CORSA = QM["corsa"]
RETRO = (322.0, 333.0)              # denti dritti della retro in presa
CORSA_RINVIO = quote("ingranaggio_retro")["corsa"]
CENTRO_DIFF = (CUSCINETTI["differenziale"][0] + CUSCINETTI["differenziale"][1]) / 2 - 0.5   # 253,5
R_INNESTO, R_INNESTO_FONDO, N_INNESTO = 27.9, 26.2, int(quote("ingranaggio_prima")["denti_innesto"])
# Anelli sincronizzatori: (faccia dell'ingranaggio, verso del mozzo lungo s).
ANELLI = {"prima": (313.0, 1), "seconda": (355.0, -1), "terza": (393.0, 1), "quarta": (427.0, -1), "quinta": (484.0, 1)}

# Pre-sincronizzatori (manuale Fiat 2110B20): molla e rullo in tre tasche dei mozzi 3-4 e 5, tre cursori con pallina nel mozzo 1-2.
QRU, QMO, QCU = quote("rullo_sincronizzatore"), quote("molla_sincronizzatore"), quote("cursore_sincronizzatore")
R_RULLO = QRU["diametro"] / 2
R_PRESSORE, FONDO_TASCA = 26.0, R_INNESTO_FONDO - 0.2 - R_RULLO * 2 - QMO["lunghezza"] + 2.25      # raggio del centro del rullo in folle, fondo della tasca
TACCA_M = R_RULLO + 0.1
SCENDE = R_PRESSORE + R_RULLO - R_INNESTO_FONDO - 0.07       # quanto rientra quando il manicotto gli scorre sopra
ANGOLI = [math.radians(20.0 + 120.0 * k) for k in range(3)]
META_MANICOTTO = {"12": (MOZZI["12"][1] - MOZZI["12"][0]) / 2 + 1.0, "34": quote("manicotto_sincronizzatore")["larghezza"] / 2, "5": quote("manicotto_sincronizzatore")["larghezza"] / 2}


def raggio(a):
    return P(math.cos(a), 0, math.sin(a))


def _pezzo_radiale(centro, a, r0, r1, tang, s0, s1):
    """Parallelepipedo lungo il raggio: tang = mezza larghezza di traverso, s0-s1 lungo l'albero."""
    from auto import piastra
    v = raggio(a)
    t = DX.cross(v)
    return piastra([(r0, -tang), (r1, -tang), (r1, tang), (r0, tang)], P(centro[0], -s1, centro[1]), v, t, s1 - s0, 0) if v.cross(t).y > 0 else piastra([(r0, -tang), (r1, -tang), (r1, tang), (r0, tang)], P(centro[0], -s0, centro[1]), v, t, s1 - s0, 0)


def tacche(asse, s):
    """Utensili: le tre tacche dentro il manicotto, in mezzo."""
    fuori = []
    for a in ANGOLI:
        t, c = DX.cross(raggio(a)), P(asse[0], -s, asse[1]) + raggio(a) * R_PRESSORE
        fuori.append(cil(c, t, -3.4, 3.4, TACCA_M, 40, 0))
    return fuori


# --- Forcelle e comando -----------------------------------------------------------------------------------------------
Z_ASTE = 146.0
ASTE = {"12": 6.0, "34": 22.0, "5r": 38.0}   # altezza (su) di ogni asta
R_ASTA = quote("forcella_12")["diametro_asta"] / 2
INIZIO_ASTE = 296.0
GOLE = {"12": 340.0, "34": 410.0, "5r": 501.0}   # centro della gola del manicotto
QC = quote("albero_comando")
COMANDO = (170.0, 376.0)            # (indietro, s) dell'albero di comando, verticale
R_DITO = QC["raggio_dito"]
FULCRO = (111.0, 329.0)             # (indietro, s) del perno della leva di retro
QL = quote("leva_retro")

# --- Scatti delle aste ------------------------------------------------------------------------------------------------
# Tre gole per asta (marcia, folle, marcia), una sfera spinta da una molla, un grano che la carica. Fori da dietro, nella parete di fondo.
QSF, QMS, QTS = quote("sfera_scatto"), quote("molla_scatto"), quote("tappo_scatto")
S_SCATTO, GOLA_SCATTO = 454.0, 1.2              # stazione, profondita' delle gole
R_SFERA = QSF["diametro"] / 2
Z_SFERA = Z_ASTE + R_ASTA - GOLA_SCATTO + R_SFERA + 0.03
FACCIA_SCATTO = 193.0                           # faccia dei grani, a filo della scatola
FONDO_TAPPO = FACCIA_SCATTO - QTS["lunghezza_filetto"]
FINE_ASTE = S_SCATTO + CORSA + 4.0

# --- Sensore di velocita' ----------------------------------------------------------------------------------------------
# Dietro il differenziale, davanti ai denti della corona. Con l'ABS c'e' solo un tappo.
_v = math.radians(110.0)
VELOCITA_VERSO = P(math.cos(_v), 0, math.sin(_v))
ANELLO_SEMIASSE = 15.4                          # dal centro del differenziale all'anello elastico, dietro il millerighe del planetario
VELOCITA_S = (CORONA[0] + CORONA[1]) / 2 + 2.0

# --- Frizione ---------------------------------------------------------------------------------------------------------
ALBERO_FRIZIONE = (-38.0, 244.0)    # (indietro, s): asse verticale della leva
PATTINO = 3.4                       # il pattino sta 3,4 mm piu' indietro dell'asse della leva
ORECCHIE = 242.8                    # faccia posteriore delle orecchie del reggispinta

# --- Attacchi dei cavi (altezza, s, indietro) --------------------------------------------------------------------------
OCCHIO = (148.0, ALBERO_FRIZIONE[1] + QF["braccio_esterno"], ALBERO_FRIZIONE[0])   # snodo del tirante sulla leva della frizione
QR = quote("rinvio_selezione")
COLLARE = 131.0                     # centro della gola sull'albero di comando, nel piano di 3a e 4a
PERNO_RINVIO = (COLLARE, COMANDO[0] + QR["braccio_forca"])                          # (altezza, indietro)
SFERA_INNESTO = (158.0, COMANDO[1] - QC["braccio_innesto"], COMANDO[0])
SFERA_SELEZIONE = (COLLARE + QR["braccio_cavo"], COMANDO[1], PERNO_RINVIO[1])
FINE_GUAINA = {"frizione": 203.0, "innesto": 295.0, "selezione": 295.0}             # indietro: dove finisce ogni guaina
PIASTRA_CAVI = (100.0, 104.0)       # altezza della staffa sulla scatola
VITI_STAFFA = [(112.0, 335.0), (112.0, 418.0), (180.0, 425.0)]                      # (indietro, s)
COLLO_CAPO = (4.0, 8.8)             # gola del capo della guaina, da dove finisce: li' stanno staffa e molletta


def corsa_frizione(pedale):
    """Corsa del reggispinta (mm, verso il motore) con la leva girata di `pedale` (0-1) del suo angolo."""
    a = math.radians(QF["angolo"]) * pedale
    return QF["braccio_interno"] * math.sin(a) + PATTINO * (1 - math.cos(a))


def flessione(r, corsa):
    """Spostamento verso il motore di un punto del diaframma a distanza r dall'asse: bilancia sul fulcro del coperchio."""
    return corsa * (QG["raggio_fulcro"] - r) / (QG["raggio_fulcro"] - QG["raggio_punte"])


# --- Viti -------------------------------------------------------------------------------------------------------------
TESTA_SPINGIDISCO = 203.6
TESTA_CAMPANA = 186.0
VITI_CORONA = [(DIFF[0] + 65.0 * math.cos(math.radians(45 * k)), DIFF[1] + 65.0 * math.sin(math.radians(45 * k))) for k in range(8)]
VITI_TELAIO = [(62.0, 177.0), (-3.0, 177.0)]
VITI_SUPPORTO = [(395.0, 24.0), (395.0, 60.0), (440.0, 42.0)]    # (s, indietro)
R_CAVO = 91.0                       # vano della corona, che arriva a 87
TETTO = 86.0                        # piano d'appoggio del supporto sopra la scatola
I20, I20_VERSO = Vector((4.0, -438.0, -54.0)), Vector((0, 0, -1))     # interruttore della retromarcia: faccia della borchia
TAPPI = {"carico": ((-14.0, -53.0), Vector((0, 0, -1)), 390.0), "scarico": ((DIFF[0] - R_CAVO - 9, DIFF[1]), GIU, 280.0)}   # (su, indietro), verso, s


# --- Solidi -----------------------------------------------------------------------------------------------------------
def C(asse, s0, s1, r, lati=64, smusso=0.4):
    return cil(P(asse[0], 0, asse[1]), SX, s0, s1, r, lati, smusso)


def G(asse, profilo, lati=96):
    """Solido di rivoluzione [(r, s)] attorno a un asse del cambio."""
    return giro(profilo, P(asse[0], 0, asse[1]), SX, lati)


def L(sagoma, s0, s1, smusso=0.4):
    """Sagoma (su, indietro) tra due stazioni."""
    return fetta(sagoma, -s1, -s0, smusso)


def piastra_su(sagoma, u0, u1, smusso=0.4):
    """Sagoma (indietro, s) estrusa in altezza."""
    return piano(affinity.scale(sagoma, 1, -1, origin=(0, 0)), u0, u1, smusso)


def tondo(asse, r, passi=32):
    return Point(*asse).buffer(r, passi)


def elicoidale(sagoma, s0, s1, giro_mm=0.0, centro=(0.0, 0.0)):
    """Sagoma chiusa [(su, indietro)] attorno a `centro`, estrusa tra s0 e s1 ruotando di giro_mm radianti per mm. Al centro della fascia e' diritta."""
    strati = max(1, math.ceil(abs(giro_mm) * (s1 - s0) / math.radians(1.6)))
    bm = bmesh.new()
    giri = []
    for k in range(strati + 1):
        s = s0 + (s1 - s0) * k / strati
        a = giro_mm * (s - (s0 + s1) / 2)
        c, n = math.cos(a), math.sin(a)
        giri.append([bm.verts.new(b(P(centro[0] + (u - centro[0]) * c - (z - centro[1]) * n, -s, centro[1] + (u - centro[0]) * n + (z - centro[1]) * c)) * MM) for u, z in sagoma])
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    n = len(sagoma)
    for p, q in zip(giri, giri[1:]):
        for i in range(n):
            bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("ruota")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("ruota", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def ruota(z1, z2, interasse, elica=0.0, centro=(0.0, 0.0), fase=0.0, motrice=True, gioco=0.12, scheggiata=False, fondo=None):
    """Sagoma a evolvente di una ruota della coppia z1/z2, con il centro di un dente nella direzione `fase` (rad, in (su, indietro)).

    motrice = si disegna z1 (corretta +0,35), altrimenti z2 (corretta -0,35). La testa si ferma dove l'altra ruota perderebbe il contatto giusto.
    """
    mt = 2 * interasse / (z1 + z2)
    be = math.radians(elica)
    mn, at = mt * math.cos(be), math.atan(math.tan(math.radians(20)) / math.cos(be))
    x = 0.35 if z2 - z1 > 6 else 0.0
    z, zz, x = (z1, z2, x) if motrice else (z2, z1, -x)
    r, rr = z * mt / 2, zz * mt / 2
    rb, rrb = r * math.cos(at), rr * math.cos(at)
    ra = min(r + mn * (1 + x), math.sqrt(rb * rb + (interasse * math.sin(at)) ** 2) - 0.02)
    altra = min(rr + mn * (1 - x), math.sqrt(rrb * rrb + (interasse * math.sin(at)) ** 2) - 0.02)
    rf = interasse - altra - 0.22 * mn if fondo is None else fondo
    inv = lambda q: math.tan(q) - q  # noqa: E731
    mezzo = lambda q: (math.pi / 2 + 2 * x * math.tan(math.radians(20)) * mn / mt) / z - gioco / (2 * r) + inv(at) - inv(math.acos(min(1.0, rb / q)))  # noqa: E731
    while mezzo(ra) < 0.18 * mn / ra:
        ra -= 0.05
    base = max(rb, rf + 0.05)
    raggi = [rf] + [base + (ra - base) * k / 5 for k in range(6)]
    out = []
    for k in range(z):
        a = fase + 2 * math.pi * k / z
        cima = 0.82 * ra if scheggiata and k % 5 in (0, 1) else ra
        fianco = [(min(q, max(cima, rf + 0.1)), mezzo(max(q, rb))) for q in raggi]
        for q, m in [(q, -m) for q, m in fianco] + [(q, m) for q, m in reversed(fianco)]:
            p = (centro[0] + q * math.cos(a + m), centro[1] + q * math.sin(a + m))
            if not out or math.dist(p, out[-1]) > 1e-3:
                out.append(p)
    return out, r, rf, ra


def torsione(elica, r, verso):
    """Radianti per mm di una ruota di raggio primitivo r. verso = +1 motrice, -1 condotta."""
    return verso * math.tan(math.radians(elica)) / r


def direzione(da, a):
    return math.atan2(a[1] - da[1], a[0] - da[0])


ELICA = QP["angolo_elica"]


def coppia(n, motrice, scheggiata=False):
    """Ruota della marcia n gia' in sede, con i denti in presa: (oggetto, raggio di fondo)."""
    z1, z2 = DENTI[n]
    f = direzione(PRIMARIO, SECONDARIO)
    centro = PRIMARIO if motrice else SECONDARIO
    # Nella condotta e' un vano, non un dente, a guardare il primario.
    fase = f if motrice else f + math.pi + math.pi / z2
    sag, r, rf, _ = ruota(z1, z2, A1, ELICA, centro, fase, motrice, scheggiata=scheggiata)
    return elicoidale(sag, *RUOTE[n], torsione(ELICA, r, 1 if motrice else -1), centro), rf


def finale(motrice, scheggiata=False):
    z1, z2 = int(QS["denti_pignone"]), int(QD["denti"])
    f = direzione(SECONDARIO, DIFF)
    centro, fase = (SECONDARIO, f) if motrice else (DIFF, f + math.pi + math.pi / z2)
    sag, r, rf, ra = ruota(z1, z2, A2, 25.0, centro, fase, motrice, 0.15, scheggiata)
    return elicoidale(sag, *(PIGNONE if motrice else CORONA), torsione(25.0, r, -1 if motrice else 1), centro), rf


def fase_rinvio():
    """Il rinvio mostra un vano al dente del primario."""
    return direzione(RINVIO, PRIMARIO) + math.pi / Z_RINVIO


def millerighe(n, re, ri, asse=(0, 0), aria=0.0, sfasa=0.0):
    """Sagoma scanalata con un dente verso +indietro, spostato di `sfasa` denti. aria > 0 = femmina."""
    p = []
    passo = 2 * math.pi / n
    for k in range(n):
        for f, r in ((-0.33, ri), (-0.17, re), (0.17, re), (0.33, ri)):
            a = math.pi / 2 + passo * (k + sfasa + f * (1 if not aria else 1 + 2 * aria / (passo * re)))
            p.append((asse[0] + (r + aria) * math.cos(a), asse[1] + (r + aria) * math.sin(a)))
    return p


def scanala(o, n, re, ri, asse, s0, s1, aria=0.06):
    sottrai(o, elicoidale(millerighe(n, re, ri, asse, aria), s0, s1))
    return o


def folle(id_, n, variante, foro, mozzo):
    """Ingranaggio folle del secondario: denti elicoidali, dentini d'innesto e cono del sincronizzatore. mozzo = (s0, s1)."""
    o, rf = coppia(n, False)
    faccia, v = ANELLI[n]
    # Alleggerito tra corona e mozzo.
    if rf > 38:
        s0, s1 = RUOTE[n]
        for da, a in ((s0 - 3, s0 + 4), (s1 - 4, s1 + 3)):
            sottrai(o, G(SECONDARIO, [(30.5, da), (rf - 5, da), (rf - 5, a), (30.5, a)]))
    fondi(o, G(SECONDARIO, [(foro - 1, mozzo[0]), (22.0, mozzo[0]), (22.0, mozzo[1]), (foro - 1, mozzo[1])], 64))
    f = lambda t: faccia + v * t  # noqa: E731
    fondi(o, G(SECONDARIO, [(foro - 1, f(-3)), (24.6, f(-3)), (24.6, f(5.0)), (23.7, f(9.6)), (foro - 1, f(9.6))]))
    punta = 0.0 if variante == "nuovo" else 0.8
    fondi(o, elicoidale(millerighe(N_INNESTO, R_INNESTO - punta, R_INNESTO_FONDO, SECONDARIO), *sorted((f(0.8), f(5.0)))))
    fondi(o, G(SECONDARIO, [(20, f(-2)), (R_INNESTO_FONDO + 0.4, f(-2)), (R_INNESTO_FONDO + 0.4, f(0.6)), (20, f(0.6))]))
    sottrai(o, C(SECONDARIO, mozzo[0] - 5, mozzo[1] + 5, foro, 96, 0.1))
    return pezzo(id_, [(o, "acciaio", TEMPRATO if variante == "nuovo" else TEMPRATO_VECCHIO)])


def mozzo_sincro(id_, chiave, n, re, ri):
    """Mozzo calettato sul secondario, con i denti su cui scorre il manicotto."""
    s0, s1 = MOZZI[chiave]
    o = elicoidale(millerighe(N_INNESTO, R_INNESTO, R_INNESTO_FONDO, SECONDARIO), s0, s1)
    for da, a in ((s0 - 5, s0 + 3.6), (s1 - 3.6, s1 + 5)):   # posto per anelli e coni
        if chiave == "5" and a > s1:
            continue
        sottrai(o, G(SECONDARIO, [(23.0, da), (25.0, da), (25.0, a), (23.0, a)]))
    m = (s0 + s1) / 2
    for a in ANGOLI:
        if chiave == "12":
            sottrai(o, _pezzo_radiale(SECONDARIO, a, 20.5, 32.0, QCU["larghezza"] / 2 + 0.1, s0 - 4, s1 + 4))
        else:
            sottrai(o, _pezzo_radiale(SECONDARIO, a, FONDO_TASCA, 32.0, QRU["lunghezza"] / 2 + 0.15, m - R_RULLO - 0.15, m + R_RULLO + 0.15))
    scanala(o, n, re, ri, SECONDARIO, s0 - 3, s1 + 3)
    return pezzo(id_, [(o, "acciaio", TEMPRATO)])


def manicotto(asse, s0, s1, r, gola, tacca=None):
    """Manicotto scorrevole con la gola della forcella."""
    o = C(asse, s0, s1, r, 96, 0.8)
    sottrai(o, G(asse, [(r - 4.5, gola - 3), (r + 6, gola - 3), (r + 6, gola + 3), (r - 4.5, gola + 3)]))
    sottrai(o, elicoidale(millerighe(N_INNESTO, R_INNESTO, R_INNESTO_FONDO, asse, 0.12), s0 - 3, s1 + 3))
    for u in tacche(asse, gola if tacca is None else tacca):
        sottrai(o, u)
    return o


def forcella(id_, k, variante, r, gola, fine):
    """Forcella che entra nella gola del manicotto, in un pezzo con la sua asta. r = raggio del manicotto."""
    u = ASTE[k]
    asse, g, m = (u, Z_ASTE), GOLE[k], quote(id_)["spessore_pattini"] / 2
    a0 = direzione(SECONDARIO, asse)
    arco = [(SECONDARIO[0] + 80 * math.cos(a0 + math.radians(a)), SECONDARIO[1] + 80 * math.sin(a0 + math.radians(a))) for a in range(-85, 86, 10)]
    esterno = tondo(SECONDARIO, r + 4.2)
    settore = Polygon([SECONDARIO, *arco])
    braccio = tondo(asse, 7.5).union(tondo((SECONDARIO[0] + r * math.cos(a0), SECONDARIO[1] + r * math.sin(a0)), 9)).convex_hull
    sagoma = esterno.intersection(settore).union(braccio).difference(tondo(SECONDARIO, r + 0.6))
    # Pattini: solo le due punte e il centro entrano nella gola.
    for a in (-72, 0, 72):
        d = (math.cos(a0 + math.radians(a)), math.sin(a0 + math.radians(a)))
        p = LineString([(SECONDARIO[0] + d[0] * (gola + 0.3), SECONDARIO[1] + d[1] * (gola + 0.3)), (SECONDARIO[0] + d[0] * (r + 2.5), SECONDARIO[1] + d[1] * (r + 2.5))]).buffer(9, cap_style="flat")
        sagoma = sagoma.union(p.intersection(settore).difference(tondo(SECONDARIO, gola + 0.25)))
    o = L(sagoma.buffer(0.3).buffer(-0.3).simplify(0.02), g - m, g + m)
    fondi(o, C(asse, g - 7, g + 7, 8.4, 48, 0.8))
    if variante != "nuova":
        for da, a in ((g - m - 3, g - m + 0.9), (g + m - 0.9, g + m + 3)):
            sottrai(o, G(SECONDARIO, [(gola - 2, da), (r - 0.4, da), (r - 0.4, a), (gola - 2, a)]))
    if k == "5r":   # la forcella della quinta e' un pezzo a parte, fermato con una spina: altrimenti l'asta non uscirebbe dalla scatola
        sottrai(o, C(asse, g - 12, g + 12, R_ASTA + 0.03, 48, 0.1))
        return pezzo(id_, [(o, "acciaio", ACCIAIO_SCURO), (cil(P(u - 8.2, -g, Z_ASTE), SU, -0.6, 1.4, 2.0, 24, 0.3), "spina", LAVORATO)])
    fondi(o, asta(k, fine))
    return pezzo(id_, [(o, "acciaio", ACCIAIO_SCURO)])


def asta(k, fine):
    """Asta con la tacca per il dito del comando."""
    u = ASTE[k]
    asse = (u, Z_ASTE)
    o = C(asse, INIZIO_ASTE, fine, R_ASTA, 48, 0.8)
    c = R_ASTA - GOLA_SCATTO + R_SFERA
    for s in (-CORSA, 0.0, CORSA):
        sottrai(o, G(asse, [(c + (R_SFERA + 0.03) * math.cos(a), S_SCATTO + s + (R_SFERA + 0.03) * math.sin(a)) for a in (2 * math.pi * i / 24 for i in range(24))], 48))
    zc, sc = COMANDO
    fondi(o, L(box(u - 5.75, Z_ASTE - 6.5, u + 5.75, zc - 13), sc - 12, sc + 12, 0.6))
    sottrai(o, L(box(u - 9, Z_ASTE + 0.7, u + 9, zc + 5), sc - 5.0, sc + 5.0, 0))
    if k == "5r":   # tacca lunga: la leva di retro si muove solo in un verso
        z1, s1 = FULCRO[0] + math.sqrt(QL["braccio_asta"] ** 2 - 16), FULCRO[1] - 4
        fondi(o, L(box(u, z1 - 7, u + 17, z1 + 7), s1 - 6.8, s1 + 15.0, 0.6))
        sottrai(o, L(box(u + 5.8, z1 - 12, u + 30, z1 + 12), s1 - 3.04, s1 + 11.3, 0))
    return o


def cuscinetto(id_, variante):
    """Centrato nell'origine, asse lungo +Y del pezzo. Il gioco fa girare anello interno e rulli."""
    q = quote(id_)
    ri, re, h, n = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["larghezza"] / 2, int(q["rulli"])
    rm, rr = (ri + re) / 2, (re - ri) * 0.235
    dentro = giro([(ri, -h), (rm - rr - 0.03, -h), (rm - rr - 0.03, h), (ri, h)], (0, 0, 0), DX, 96)
    fuori = giro([(rm + rr + 0.03, -h), (re, -h), (re, h), (rm + rr + 0.03, h)], (0, 0, 0), DX, 96)
    rulli = [cil(P(rm * math.cos(2 * math.pi * k / n), 0, rm * math.sin(2 * math.pi * k / n)), DX, -h * 0.75, h * 0.75, rr, 20, 0.5) for k in range(n)]
    tinta = LAVORATO if variante == "nuovo" else ((0.36, 0.30, 0.24), 1.0, 0.5)
    return pezzo(id_, [(fuori, "anello_esterno", LAVORATO), (dentro, "anello_interno", tinta), (unisci(rulli, "rulli"), "rulli", tinta)])


def paraolio(id_, variante):
    """Asse lungo +Y, labbro verso +Y. Centrato."""
    q = quote(id_)
    ri, re, h = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["larghezza"] / 2
    o = giro([(re, -h), (re, h), (re - 2.5, h), (re - 2.5, -h + 2.2), (ri + 2.6, -h + 2.2), (ri + 2.2, h * 0.3), (ri + 0.05, h * 0.1), (ri + 0.6, -h * 0.4), (ri + 1.2, -h)], (0, 0, 0), DX, 72)
    return pezzo(id_, [(o, "gomma", ((0.20, 0.07, 0.03), 0.0, 0.5) if variante == "nuovo" else ((0.05, 0.035, 0.02), 0.0, 0.2))])


def conico(q, altri, planetario):
    """Ingranaggio conico dritto: la sagoma a denti si rimpicciolisce verso il centro del differenziale, che sta nell'origine. Dorso sferico."""
    n, m = int(q["denti"]), 2 * 26.0 / quote("planetario")["denti"]
    r = n * m / 2
    alto = altri * m / 2                       # distanza dal centro del piano primitivo grande
    k = math.hypot(r, alto) / alto             # ruota piana equivalente (cono complementare)
    ze = n * k
    # Profilo sul cono complementare, riportato sul piano: gli angoli si allargano di k.
    rv, rb = r * k, r * k * math.cos(math.radians(22))
    inv = lambda a: math.tan(a) - a  # noqa: E731
    mezzo = lambda a: math.pi / 2 / ze - 0.45 / (2 * rv) + inv(math.radians(22)) - inv(math.acos(min(1.0, rb / max(a, rb))))  # noqa: E731
    d = r / math.hypot(r, alto)
    fase = math.pi / n if planetario else 0.0
    sag, quote_ = [], []
    for i in range(n):
        a0 = fase + 2 * math.pi * i / n
        for h, lato_ in [(h, -1) for h in (-1.55, -0.6, 0.0, 0.3, 0.65)] + [(h, 1) for h in (0.65, 0.3, 0.0, -0.6, -1.55)]:
            a = a0 + lato_ * mezzo(rv + h * m) * k
            # h millimetri lungo il cono complementare: fuori dall'asse e verso l'apice.
            sag.append((r + h * m * alto / math.hypot(r, alto), a))
            quote_.append(alto - h * m * d)
    bm = bmesh.new()
    giri = []
    for f in (0.60, 1.0):
        giri.append([bm.verts.new(b(Vector((-f * g * math.cos(a), f * y, f * g * math.sin(a)))) * MM) for (g, a), y in zip(sag, quote_)])
    n_ = len(sag)
    for i in range(n_):
        j = (i + 1) % n_
        bm.faces.new((giri[0][i], giri[0][j], giri[1][j], giri[1][i]))
    for g, y in ((giri[0], 0.60 * alto), (giri[1], alto)):
        c = bm.verts.new(b(Vector((0, y, 0))) * MM)
        for i in range(n_):
            bm.faces.new((g[i], g[(i + 1) % n_], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("conico")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("conico", mesh)
    bpy.context.scene.collection.objects.link(o)
    # Dorso: cilindro col fondo sferico che striscia nella scatola.
    rd, R = r - 2.8 * m * alto / math.hypot(r, alto), 37.85
    dorso = [(0, alto - 1.5), (rd, alto - 1.5)] + [(rd * (1 - i / 6), math.sqrt(R * R - (rd * (1 - i / 6)) ** 2)) for i in range(7)]
    fondi(o, giro(dorso, (0, 0, 0), DX, 64))
    if planetario:
        # Battuta per l'anello elastico della semiasse, sul lato interno.
        sottrai(o, cil((0, 0, 0), DX, 2, ANELLO_SEMIASSE + 1.05, 15.0, 64, 0.1))
        utensile = elicoidale(millerighe(22, 14.0, 12.4, (0, 0), 0.12, 0.5), -60, -5)
    else:
        utensile = cil((0, 0, 0), DX, -5, 60, q["diametro_foro"] / 2, 64, 0.1)
    sottrai(o, utensile)
    return o


# --- Diaframma --------------------------------------------------------------------------------------------------------
def linea_diaframma(r):
    """Stazione s della faccia verso il motore del diaframma a riposo."""
    rf, rp = QG["raggio_fulcro"], QG["raggio_punte"]
    return PUNTE - QG["spessore_diaframma"] - 9.5 * max(0.0, (r - rp) / (rf - rp))


# --- Involucro --------------------------------------------------------------------------------------------------------
PARETE = QSC["spessore_parete"]
VELOCITA = P(DIFF[0], -VELOCITA_S, DIFF[1]) + VELOCITA_VERSO * (R_CAVO + PARETE + 8.0)     # faccia della borchia
_ingr = unary_union([tondo(PRIMARIO, 42), tondo(SECONDARIO, 64.5), tondo(RINVIO, 31.5), box(38, 8, 69, 95)])
_leve = box(-13, 92, 80, 189)
CAVO_INGRANAGGI = unary_union([_ingr, _leve]).buffer(14, 16).buffer(-14, 16).simplify(0.05)
CAVO_CORONA = tondo(DIFF, R_CAVO, 64)
FUORI_INGRANAGGI = CAVO_INGRANAGGI.buffer(PARETE, 16).simplify(0.05)
FUORI_CORONA = tondo(DIFF, R_CAVO + PARETE, 64)
FUORI = unary_union([FUORI_INGRANAGGI, FUORI_CORONA]).buffer(8, 16).buffer(-8, 16).simplify(0.05)


def lungo_bordo(sagoma, d, n, da=0.0):
    """n punti equidistanti sul contorno della sagoma allargata di d."""
    a = sagoma.buffer(d, 16).exterior
    return [(p.x, p.y) for p in (a.interpolate(((k + da) / n) % 1.0, normalized=True) for k in range(n))]


VITI_CAMBIO = lungo_bordo(FUORI, 9.3, 10, 0.175)
TESTA_CAMBIO = PIANO_CAMPANA + 28.0
COPERCHIO = unary_union([tondo(PRIMARIO, 43.5), tondo(SECONDARIO, 41.5), tondo((ASTE["5r"], Z_ASTE), 13), tondo((ASTE["12"], Z_ASTE), 9)]).convex_hull
VITI_COPERCHIO = lungo_bordo(COPERCHIO, 9.0, 8, -0.01)       # la vite in alto passa tra due fori degli scatti
TESTA_COPERCHIO = FONDO_SCATOLA + 2.0
AVVIAMENTO_NASO = (25.0, 132.0)


def lancia_avviamento(d=0.0):
    """Contorno della flangia del motorino d'avviamento (come in motorino_avviamento.py)."""
    s = affinity.translate(unary_union([Point(0, 0).buffer(38, 48), Point(-30, 48).buffer(12), Point(36, -30).buffer(12)]).convex_hull, *AVVIAMENTO_NASO)
    return s.buffer(d)


# --- Posizioni --------------------------------------------------------------------------------------------------------
def sedi():
    """[(nome, id, posizione, base)] in folle, pedale su. base None = assi del motore."""
    out = []

    def metti(nome, id_, p=(0, 0, 0), asse=None):
        out.append((nome, id_, Vector(p), None if asse is None else verso_y(asse)))
    for id_ in ("campana_cambio", "scatola_cambio", "coperchio_quinta", "supporto_cambio", "albero_primario", "albero_secondario", "ingranaggio_prima", "ingranaggio_seconda", "ingranaggio_terza",
                "ingranaggio_quarta", "ingranaggio_quinta", "conduttore_quinta", "mozzo_12", "mozzo_34", "mozzo_5", "manicotto_12", "ingranaggio_retro", "perno_retro", "forcella_12", "forcella_34",
                "forcella_5", "asta_5r", "leva_retro", "telaio_forcelle", "albero_comando", "staffa_cavi", "rinvio_selezione", "corona_differenziale", "scatola_differenziale", "perno_satelliti", "disco_frizione", "spingidisco", "reggispinta",
                "forcella_frizione"):
        metti(id_, id_)
    for k, s in (("34", 410.0), ("5", 501.0)):
        metti(f"manicotto_sincronizzatore {k}", "manicotto_sincronizzatore", P(SECONDARIO[0], -s, SECONDARIO[1]))
    for k in ("12", "34", "5"):
        s = (MOZZI[k][0] + MOZZI[k][1]) / 2
        for j, a in enumerate(ANGOLI):
            c, v = P(SECONDARIO[0], -s, SECONDARIO[1]), raggio(a)
            base = verso_y(v, DX)
            if k == "12":
                out.append((f"cursore_sincronizzatore {k} {j}", "cursore_sincronizzatore", c, base))
                continue
            out.append((f"rullo_sincronizzatore {k} {j}", "rullo_sincronizzatore", c + v * R_PRESSORE, base))
            out.append((f"molla_sincronizzatore {k} {j}", "molla_sincronizzatore", c + v * FONDO_TASCA, base))
    for n, (s, v) in ANELLI.items():
        metti(f"anello_sincronizzatore {n}", "anello_sincronizzatore", P(SECONDARIO[0], -s, SECONDARIO[1]), SX if v > 0 else DX)
    for k, asse in (("primario", PRIMARIO), ("secondario", SECONDARIO), ("differenziale", DIFF)):
        for i, s in enumerate(CUSCINETTI[k]):
            metti(f"cuscinetto_{k} {i}", f"cuscinetto_{k}", P(asse[0], -s, asse[1]))
    for i, s in enumerate(PARAOLI):
        metti(f"paraolio_semiasse {i}", "paraolio_semiasse", P(DIFF[0], -s, DIFF[1]), SX if i == 0 else DX)
    metti("paraolio_primario", "paraolio_primario", P(0, -253.2, 0), SX)
    # Satelliti con un dente verso il planetario sinistro: 11 denti, quindi un vano verso il destro, che e' girato di mezzo dente.
    centro, mezzo = P(DIFF[0], -CENTRO_DIFF, DIFF[1]), math.pi / quote("planetario")["denti"]
    out.append(("planetario 0", "planetario", centro, verso_y(DX, (math.sin(mezzo), 0, math.cos(mezzo)))))
    metti("planetario 1", "planetario", centro, SX)
    out += [("satellite 0", "satellite", centro, verso_y(SU, (0, 0, 1))), ("satellite 1", "satellite", centro, verso_y(GIU, (0, 0, -1)))]
    for k, (u, z) in enumerate(VITI_SPINGIDISCO):
        metti(f"vite_spingidisco {k}", "vite_spingidisco", P(u, -TESTA_SPINGIDISCO, z), SX)
    for k, (u, z) in enumerate(VITI_CAMPANA):
        metti(f"vite_campana {k}", "vite_campana", P(u, -TESTA_CAMPANA, z), SX)
    for k, (u, z) in enumerate(VITI_CAMBIO):
        metti(f"vite_cambio {k}", "vite_cambio", P(u, -TESTA_CAMBIO, z), SX)
    for k, (u, z) in enumerate(VITI_COPERCHIO):
        metti(f"vite_coperchio_quinta {k}", "vite_coperchio_quinta", P(u, -TESTA_COPERCHIO, z), SX)
    for k, (u, z) in enumerate(VITI_CORONA):
        metti(f"vite_corona {k}", "vite_corona", P(u, -283.0, z), SX)
    for k, (u, z) in enumerate(VITI_TELAIO):
        metti(f"vite_telaio_forcelle {k}", "vite_telaio_forcelle", P(u, -297.0, z), DX)
    for k, (s, z) in enumerate(VITI_SUPPORTO):
        metti(f"vite_supporto_cambio {k}", "vite_supporto_cambio", P(TETTO + 8.0, -s, z), SU)
    for k, (z, s) in enumerate(VITI_STAFFA):
        metti(f"vite_staffa_cavi {k}", "vite_staffa_cavi", P(PIASTRA_CAVI[1], -s, z), SU)
    for k, u in ASTE.items():
        metti(f"sfera_scatto {k}", "sfera_scatto", P(u, -S_SCATTO, Z_SFERA), IND)
        metti(f"molla_scatto {k}", "molla_scatto", P(u, -S_SCATTO, FONDO_TAPPO - 0.05), IND)
        metti(f"tappo_scatto {k}", "tappo_scatto", P(u, -S_SCATTO, FACCIA_SCATTO), IND)
    metti("sensore_velocita", "sensore_velocita", VELOCITA, VELOCITA_VERSO)
    for i, v in enumerate((DX, SX)):
        metti(f"anello_semiasse {i}", "anello_semiasse", P(DIFF[0], -CENTRO_DIFF, DIFF[1]) + v * ANELLO_SEMIASSE, v)
    for n, (p, v, s) in TAPPI.items():
        metti(f"tappo_cambio {n}", "tappo_cambio", P(p[0], -s, p[1]), v)
    metti("dado_quinta primario", "dado_quinta", P(0, -486.2, 0), DX)
    metti("dado_quinta secondario", "dado_quinta", P(SECONDARIO[0], -508.2, SECONDARIO[1]), DX)
    return out


def moti():
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    return {"secondario": r(SECONDARIO), "differenziale": r(DIFF), "rinvio": r(RINVIO), "centro_differenziale": CENTRO_DIFF,
            "marce": {str(k + 1): list(DENTI[n]) for k, n in enumerate(RUOTE)}, "retro": [Z_RETRO, Z_RINVIO, Z_MANICOTTO], "finale": [int(QS["denti_pignone"]), int(QD["denti"])],
            "avvitamento_corona": round(math.degrees(math.tan(math.radians(25.0)) / (A2 * QD["denti"] / (QD["denti"] + QS["denti_pignone"]))), 5),
            "denti_innesto": N_INNESTO, "corsa": CORSA, "corsa_rinvio": CORSA_RINVIO, "piani": {"1": ASTE["12"], "2": ASTE["12"], "3": ASTE["34"], "4": ASTE["34"], "5": ASTE["5r"], "R": ASTE["5r"]},
            "piano_folle": ASTE["34"], "comando": list(COMANDO), "raggio_dito": R_DITO, "fulcro": list(FULCRO), "braccio_asta": QL["braccio_asta"],
            "rinvio_selezione": {"perno": list(PERNO_RINVIO), "braccio": QR["braccio_forca"]},
            "bevel": [int(quote("planetario")["denti"]), int(quote("satellite")["denti"])],
            "sincro": {"raggio": R_RULLO, "scende": round(SCENDE, 4), "molla": round(R_PRESSORE - R_RULLO - FONDO_TASCA, 4), "meta": META_MANICOTTO},
            "scatto": {"sfera": R_SFERA, "gola": GOLA_SCATTO, "molla": QMS["lunghezza"]},
            "frizione": {"albero": list(ALBERO_FRIZIONE), "angolo": QF["angolo"], "braccio": QF["braccio_interno"], "pattino": PATTINO, "fulcro": QG["raggio_fulcro"], "punte": QG["raggio_punte"], "piatto": QG["raggio_piatto"]}}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    testo = '{\n"nota": "Scritto da blender/cambio.py: non modificare a mano. mm, assi del motore: x basso, y distribuzione, z indietro.",\n"moti": ' + json.dumps(moti(), indent=1)
    testo += ',\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "cambio.json").write_text(testo, encoding="utf-8")
    print("creato cambio.json:", len(voci), "pezzi")
