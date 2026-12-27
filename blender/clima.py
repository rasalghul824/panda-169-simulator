"""Climatizzatore manuale: compressore, condensatore, evaporatore, tubi, e la stazione di ricarica. Coordinate dell'auto, come blender/raffreddamento.py: x = basso, y = verso la ruota destra, z = indietro.

L'auto col clima e' un'altra versione: qui ci sono anche i pezzi che cambiano (cinghia 5PK1145, alternatore dietro al motore, supporto motore, radiatore da 580, vaschetta separata).
Disposizione dai disegni del manuale Fiat (operazioni 5040A20-5040C66), misure dai cataloghi, sagome e punti stimati: docs/parti/clima.md.
`python3 blender/clima.py` scrive game/dati/clima.json: posizioni, moti e strada del gas, letti da tests/clima.py e game/script/clima.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import motore as MO  # noqa: E402
from motore import ACCIAIO_SCURO, AV, DX, FASE, GETTO, GIU, IND, MM, SU, SX, cil, dipingi, femmina, fondi, giro, meno, pezzo, posa, scatola, somma, sottrai, verso_y  # noqa: E402,F401
from auto import GOMMA, PLASTICA, asta, b, blocco, finito, lunghezza, morbida, piastra, tubo  # noqa: E402,F401
from raffreddamento import A, MOTORE, condotto, punti_a  # noqa: E402,F401
from comune import DATI, chiudi, materiale, rifinisci, tornito, unisci, vesti  # noqa: E402,F401
from minuteria import ZINCO, esagono, filetto, genera, quote  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402,F401
from shapely.ops import unary_union  # noqa: E402,F401

ALLUMINIO = ((0.62, 0.63, 0.64), 0.95, 0.38)
GREZZO = ((0.50, 0.51, 0.52), 0.8, 0.55)
NERO = ((0.03, 0.03, 0.033), 0.0, 0.55)
VERDE_OR = ((0.03, 0.30, 0.12), 0.0, 0.5)
OTTONE = ((0.70, 0.55, 0.25), 1.0, 0.35)
OSSIDATO = ((0.42, 0.42, 0.40), 0.5, 0.8)
QC, QP, QN, QD, QE, QV, QF = (quote(i) for i in ("compressore_clima", "puleggia_clima", "cinghia_clima", "condensatore_clima", "evaporatore_clima", "valvola_espansione", "filtro_disidratatore"))
GIOCO = 0.05

# === Cinghia: albero motore, tenditore, compressore, alternatore ========================================================
YB = MOTORE.y + 248.5                               # mezzeria della cinghia a cinque gole
R_ALBERO, R_COMP, R_ALT = quote("puleggia_motore_clima")["diametro"] / 2, QP["diametro"] / 2, quote("alternatore_clima")["diametro_puleggia"] / 2
R_TEND = quote("tenditore_clima")["diametro"] / 2
ALBERO = (-MOTORE.x, MOTORE.z)                       # (su, z)
COMP = (342.0, 122.0)
ALT = (198.0, 6.0)
_d = math.dist(ALBERO, COMP)
_t = ((COMP[0] - ALBERO[0]) / _d, (COMP[1] - ALBERO[1]) / _d)
_n = (_t[1], -_t[0])                                 # verso l'alto, dalla parte del tenditore


def _ruota(c, r):
    return ((-(c[1] - MOTORE.z), c[0] + MOTORE.x), r, 1)


def _tend(s):
    return ALBERO[0] + _t[0] * 255.0 + _n[0] * s, ALBERO[1] + _t[1] * 255.0 + _n[1] * s


def _ruote(s):
    return [_ruota(ALBERO, R_ALBERO), _ruota(_tend(s), R_TEND), _ruota(COMP, R_COMP), _ruota(ALT, R_ALT)]


def _tendi():
    """Il tenditore va dove la cinghia di catalogo e' tesa."""
    lo, hi = 29.0, 70.0
    assert MO._lunga(_ruote(lo)) < QN["lunghezza"] < MO._lunga(_ruote(hi)), (MO._lunga(_ruote(lo)), MO._lunga(_ruote(hi)))
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if MO._lunga(_ruote(m)) < QN["lunghezza"] else (lo, m)
    return m


TEND = _tend(_tendi())
RUOTE = _ruote(_tendi())


def gole(r, quante, centro):
    """Punti (r, y) di una puleggia Poly-V, passo 3,56."""
    out = []
    for k in range(quante):
        c = centro + (k - (quante - 1) / 2) * 3.56
        out += [(r, c - 1.45), (r - 2.9, c - 0.35), (r - 2.9, c + 0.35), (r, c + 1.45)]
    return out


def su_asse(c, y=0.0):
    return A(c[0], y, c[1])


# === Compressore (asse lungo y, puleggia a destra) ======================================================================
CK = su_asse(COMP)
R_CORPO = QC["diametro_corpo"] / 2
Y_FACCIA = -309.0                                    # faccia davanti, dove appoggia la bobina
Y_MEZZO, Y_DIETRO = -352.0, -432.0                   # tagli tra le tre casse
Y_FONDO = Y_FACCIA - QC["lunghezza_corpo"]
PIASTRA = (-330.0, -312.0)                           # staffa: y dietro, davanti
ORECCHIO = 30.0                                      # lunghezza degli orecchi forati
_ang = lambda c, r, g: (c[0] + r * math.cos(math.radians(g)), c[1] + r * math.sin(math.radians(g)))  # noqa: E731
ORECCHI_C = [_ang(COMP, 73.0, g) for g in (-37.0, -120.0, 168.0)]     # (su, z)
ORECCHI_A = [_ang(ALT, 75.0, g) for g in (40.0, 128.0)]
VITI_STAFFA = [(p, y) for p in (138.0, 160.0) for y in (-388.0, -426.0)]    # (su, y) sul retro del basamento
Z_BLOCCO = -74.55
Z_PIEDE = -62.0
SU_ATTACCHI = COMP[0] + R_CORPO + 9.0                # faccia dei due attacchi, in alto
MANDATA = A(SU_ATTACCHI, -392.0, 112.0)
ASPIRA = A(SU_ATTACCHI, -444.0, 130.0)
VITE_MANDATA, VITE_ASPIRA = MANDATA + IND * 19.0, ASPIRA + IND * 21.0
SP_FL = 14.0                                        # flange dei tubi sul condensatore
BLOCCHETTO = 18.0                                    # altezza delle flange dei tubi
SPINA_C = A(COMP[0] + 58.0, -326.0, COMP[1] + 30.0)

# === Davanti: radiatore da 580, condensatore ===========================================================================
MASSA = A(150.0, -656.0, -511.0)                     # centro del radiatore: 15 mm piu' indietro, il condensatore sta tra lui e la traversa del paraurti
CND = A(150.0, -672.0, -544.5)                       # centro del condensatore
CL, CH, CS = QD["larghezza"] / 2, QD["altezza"] / 2, QD["spessore"] / 2
Y_COLL = (CND.y - CL - 9.0, CND.y + CL + 9.0)        # collettori verticali: sinistro (col filtro), destro (coi raccordi)
R_COLL = 10.0
ENTRA_C = A(262.0, Y_COLL[1] + 22.0, CND.z)          # faccia dei blocchetti, verso destra
ESCE_C = A(46.0, Y_COLL[1] + 22.0, CND.z)
FILTRO = A(40.0, -1003.0, -536.0)     # fondo del filtro
SENSORE = A(46.0 - 24.0, Y_COLL[1] + 22.0, CND.z)
VITI_COND = [A(CND.x * -1 + CH + 14.0, y, CND.z) for y in (-930.0, -400.0)]

# === Abitacolo =========================================================================================================
QS_ = 2.0
EVA = (398.0, 398.0 + QE["altezza"], -737.6, -737.6 + QE["larghezza"], 370.0, 370.0 + QE["spessore"])      # su0, su1, y0, y1, z0, z1
VALV = A(662.0, -640.0, 279.0)                       # centro del blocchetto della valvola
VX, VY, VZ = QV["altezza"] / 2, QV["larghezza"] / 2, QV["spessore"] / 2
BOCCA_GAS, BOCCA_LIQ = A(676.0, -640.0, VALV.z), A(644.0, -640.0, VALV.z)
DADO_VALV = A(676.0, -640.0 + 25.0, VALV.z - VZ - 12.0)
VITI_VALV = [A(657.0, -640.0 + v * 12.5, VALV.z - VZ) for v in (-1, 1)]
TERMOSTATO = A(652.0, -591.0, 376.0)
FORO_N86 = (637.5, 666.5, -546.0, -536.0, 367.0, 386.5)      # finestra nel fianco della scatola per la spina del termostato: su, y, z

# === Tubi ==============================================================================================================
R_GAS, R_CALDO, R_LIQ = 8.0, 6.5, 4.5                # raggi fuori dei tubi rigidi
_m = lambda p, v, d: p + v * d  # noqa: E731
STRADE = {
    # nome: (punti, raggio rigido, spessore, tratto di gomma [da, a] in mm dall'inizio, raggio gomma, raggio di piega)
    "tubo_aspirazione_clima": ([ASPIRA + SU * 10, ASPIRA + SU * 56, A(SU_ATTACCHI + 58, -520.0, 150.0), A(SU_ATTACCHI + 38, -575.0, 170.0), A(SU_ATTACCHI + 90, -640.0, 205.0), A(676.0, -640.0, 220.0), BOCCA_GAS + AV * (VZ + 4.5)], R_GAS, 1.4, (95.0, 215.0), 13.5, 30.0),
    "tubo_mandata_clima": ([MANDATA + SU * 10, MANDATA + SU * 50, A(SU_ATTACCHI + 52, -330.0, 124.0), A(SU_ATTACCHI + 50, -262.0, 96.0), A(462.0, -252.0, -120.0), A(452.0, -252.0, -470.0), A(330.0, -262.0, -520.0), A(262.0, -300.0, CND.z), ENTRA_C + DX * 3], R_CALDO, 1.3, (470.0, 690.0), 11.0, 24.0),
    "tubo_liquido_clima": ([ESCE_C + DX * 3, A(46.0, -320.0, CND.z), A(100.0, -317.0, -524.0), A(370.0, -316.0, -500.0), A(478.0, -274.0, -440.0), A(486.0, -274.0, -100.0), A(500.0, -266.0, 120.0), A(610.0, -300.0, 226.0), A(644.0, -560.0, 236.0), A(644.0, -640.0, 232.0), BOCCA_LIQ + AV * (VZ + 4)], R_LIQ, 1.0, None, 0.0, 22.0),
}
PRESA_HP = A(SU_ATTACCHI + BLOCCHETTO, MANDATA.y, MANDATA.z - 22.0)        # base dei due raccordi di servizio, sui blocchetti
PRESA_LP = A(SU_ATTACCHI + BLOCCHETTO, ASPIRA.y, ASPIRA.z - 24.0)
FASCE_TUBI = [A(486.0, -274.0, z) for z in (-330.0, 20.0)]

# === Stazione di ricarica: in piedi davanti al faro destro ==============================================================
TERRA = -289.0                                       # su del pavimento, come nelle viste con le gomme a terra
STAZIONE = A(TERRA, 330.0, -760.0)                   # centro della base


def strada(nome):
    p, *_, r = STRADE[nome]
    return morbida(p, r, 3.0)


def rubinetto(p, r, alto):
    """Raccordo rapido SAE J639 sopra il blocchetto: 16 mm per l'alta, 13 per la bassa. p = base."""
    h = alto
    return giro([(0, -3), (r - 1.8, -3), (r - 1.8, h - 12), (r, h - 11), (r, h - 6.5), (r - 1.6, h - 5.5), (r - 1.6, h - 3.5), (r, h - 2.5), (r, h - 0.6), (r - 0.6, h), (r - 2.6, h), (r - 2.6, h - 9), (0, h - 9)], p, SU, 40)


def tubo_clima(nome, sporco=False):
    """Tubo d'alluminio cavo, con l'eventuale pezzo di gomma e le due bussole pressate."""
    _, r, s, gomma, rg, _ = STRADE[nome]
    l = strada(nome)
    n = lunghezza(l)
    pezzi = []
    tratti = [(0.0, n)] if gomma is None else [(0.0, gomma[0]), (gomma[1], n)]
    passi = lambda a, c, d: [a + (c - a) * i / max(2, int((c - a) / d)) for i in range(max(2, int((c - a) / d)) + 1)]  # noqa: E731
    rigidi = [condotto(l, [(d, r - s, r) for d in passi(a, c, 4.0)], 32) for a, c in tratti]
    colore = ALLUMINIO if not sporco else OSSIDATO
    pezzi += [(o, "alluminio", colore) for o in rigidi]
    if gomma:
        a, c = gomma
        pezzi.append((condotto(l, [(d, r - s, rg) for d in passi(a + 0.05, c - 0.05, 4.0)], 32), "gomma", GOMMA))
        for v, e in ((1, a), (-1, c)):
            # bussola pressata: tre strozzature
            st = [(e - v * 6.0, r + 0.03, r + 2.5)] + [(e + v * d, (r + 0.03 if d < 0 else rg + 0.08), rg + (2.2 if k % 2 else 1.3)) for k, d in enumerate((0.1, 3, 6, 9, 12, 15, 18, 21, 24))]
            st = [(d, i if v * (d - e) < 0 else rg + 0.08, f) for d, i, f in st]
            pezzi.append((condotto(l, sorted(st), 40), "bussole", GREZZO))
    return pezzi


def flangia(centro, lato, lungo, largo, alto, r_foro, vite, r_vite):
    """Blocchetto su una faccia orizzontale: centro del foro, direzione del foro della vite."""
    x, y = lato, SU.cross(lato)
    c = LineString([(0, 0), ((vite - centro).dot(lato), 0)]).buffer(largo / 2, 12)
    return meno(piastra(list(c.exterior.coords)[:-1], centro, *((x, y) if x.cross(y).dot(SU) > 0 else (y, x)), alto, 1.0), [asta(vite - SU * 5, vite + SU * (alto + 5), r_vite, 32, 0.1)])


# === Posizioni =========================================================================================================
INTERI = ("compressore_clima", "bobina_clima", "puleggia_clima", "seeger_clima", "piattello_clima", "staffa_clima", "tenditore_clima", "cinghia_clima", "puleggia_motore_clima", "alternatore_clima", "supporto_motore_clima",
          "radiatore_clima", "elettroventola_clima", "vaschetta_clima", "condensatore_clima", "filtro_disidratatore", "staffa_filtro_clima", "sensore_pressione_clima",
          "tubo_mandata_clima", "tubo_aspirazione_clima", "tubo_liquido_clima", "valvola_espansione", "evaporatore_clima", "termostato_clima", "filtro_abitacolo", "scatola_clima", "vaschetta_condensa", "comandi_clima", "cablaggio_clima", "stazione_clima")
VITI_FILTRO = [A(196.0 + v * 7.0, Y_COLL[0] + 3.0, CND.z - R_COLL - 3.0) for v in (-1, 1)]
VITI_CONDENSA = [A(su, -748.0, z) for su, z in ((384.0, 362.0), (384.0, 436.0), (634.0, 362.0), (634.0, 436.0))]


def sedi():
    """[(nome, id, posizione, base)]. base None = gia' in sede."""
    out = [(i, i, Vector((0, 0, 0)), None) for i in INTERI]
    v = [(f"vite_clima_m10 compressore {k}", "vite_clima_m10", A(p[0], PIASTRA[0] - ORECCHIO - GIOCO, p[1]), SX) for k, p in enumerate(ORECCHI_C)]
    v += [(f"vite_clima_m10 alternatore {k}", "vite_clima_m10", A(p[0], PIASTRA[0] - ORECCHIO - GIOCO, p[1]), SX) for k, p in enumerate(ORECCHI_A)]
    v += [(f"vite_staffa_clima {k}", "vite_staffa_clima", A(su, y, Z_PIEDE + GIOCO), IND) for k, (su, y) in enumerate(VITI_STAFFA)]
    v += [("vite_clima_m6 mandata", "vite_clima_m6", VITE_MANDATA + SU * (BLOCCHETTO + GIOCO), SU), ("vite_clima_m6 aspirazione", "vite_clima_m6", VITE_ASPIRA + SU * (BLOCCHETTO + GIOCO), SU)]
    v += [(f"vite_clima_m6 condensatore {k}", "vite_clima_m6", p + AV * (6.0 + GIOCO), AV) for k, p in enumerate(VITI_COND)]
    v += [(f"vite_clima_m6 filtro {k}", "vite_clima_m6", p, AV) for k, p in enumerate(VITI_FILTRO)]
    v += [(f"vite_valvola_clima {k}", "vite_valvola_clima", p + AV * GIOCO, AV) for k, p in enumerate(VITI_VALV)]
    v += [(f"vite_condensa_clima {k}", "vite_condensa_clima", p, SX) for k, p in enumerate(VITI_CONDENSA)]
    v += [("vite_piattello_clima", "vite_piattello_clima", su_asse(COMP, Y_NASO), DX)]
    d = [("dado_clima_m6 entrata", ENTRA_C + GIU * 20.0 + DX * (SP_FL + GIOCO), SX), ("dado_clima_m6 uscita", ESCE_C + SU * 18.0 + DX * (SP_FL + GIOCO), SX), ("dado_clima_m6 valvola", DADO_VALV + AV * GIOCO, IND)]
    out += [(n, i, p, verso_y(w)) for n, i, p, w in v] + [(n, "dado_clima_m6", p, verso_y(w)) for n, p, w in d]
    out += [("tappo_alta_clima", "tappo_alta_clima", PRESA_HP + SU * 24.0, verso_y(SU)), ("tappo_bassa_clima", "tappo_bassa_clima", PRESA_LP + SU * 24.0, verso_y(SU))]
    g, p_ = "or_clima_grande", "or_clima_piccolo"
    out += [("or_clima_grande aspirazione", g, ASPIRA - SU * 4.0, verso_y(SU)), ("or_clima_grande valvola", g, BOCCA_GAS + AV * (VZ - 4.0), verso_y(AV)),
            ("or_clima_medio mandata", "or_clima_medio", MANDATA - SU * 4.0, verso_y(SU)), ("or_clima_medio entrata", "or_clima_medio", ENTRA_C + SX * 4.0, verso_y(DX)),
            ("or_clima_piccolo uscita", p_, ESCE_C + SX * 4.0, verso_y(DX)), ("or_clima_piccolo valvola", p_, BOCCA_LIQ + AV * (VZ - 4.0), verso_y(AV))]
    return out


Y_NASO = -272.0                                      # sotto-testa della vite del piattello


def giro_del_gas():
    """La strada del refrigerante, un tratto per stato. Dentro lo scambiatore va a serpentina."""
    def serpe(su0, su1, y0, y1, z, passate):
        out = []
        for k in range(passate):
            su = su0 + (su1 - su0) * (k + 0.5) / passate
            out += [A(su, y0, z), A(su, y1, z)] if k % 2 == 0 else [A(su, y1, z), A(su, y0, z)]
        return out
    ez = (EVA[4] + EVA[5]) / 2
    return {
        "compressore": [ASPIRA, A(COMP[0] + 40, ASPIRA.y, COMP[1]), A(COMP[0], -410.0, COMP[1] - 38), A(COMP[0] - 30, -400.0, COMP[1]), A(COMP[0], -395.0, COMP[1] + 20), A(COMP[0] + 30, -392.0, COMP[1]), MANDATA],
        "mandata": strada("tubo_mandata_clima"),
        "condensatore": [ENTRA_C, *serpe(ENTRA_C.x * -1, 40.0, Y_COLL[1], Y_COLL[0], CND.z, 5), FILTRO + SU * 30, FILTRO + SU * 150, FILTRO + SU * 10, A(22.0, Y_COLL[0], CND.z), A(22.0, Y_COLL[1], CND.z), ESCE_C],
        "liquido": strada("tubo_liquido_clima"),
        "valvola": [BOCCA_LIQ + AV * VZ, BOCCA_LIQ, BOCCA_LIQ + IND * VZ, A(-BOCCA_LIQ.x, -640.0, 385.0), A(EVA[1] - 6, -640.0, ez - 10)],
        "evaporatore": serpe(EVA[1] - 12, EVA[0] + 12, EVA[2] + 6, EVA[3] - 6, ez, 6) + [A(EVA[0] + 8, EVA[2] + 4, ez + 14), A(-BOCCA_GAS.x, EVA[2] + 10, ez + 10), A(-BOCCA_GAS.x, -640.0, ez + 10), BOCCA_GAS + IND * VZ, BOCCA_GAS + AV * VZ],
        "aspirazione": strada("tubo_aspirazione_clima")[::-1],
    }


def quadranti():
    """Centro del perno, verso di chi guarda e raggio dei quattro strumenti della stazione, piu' lo schermo: gli stessi conti di clima_forme.stazione_clima."""
    q = quote("stazione_clima")
    H, Pz = q["altezza"], q["profondita"]
    fronte, lato = SX, IND
    vers = (SU * (H - 760) + fronte * -90).normalized()
    fuori = (fronte * (H - 760) + SU * 90).normalized()
    centro = STAZIONE + SU * 700 + fronte * (Pz / 2 - 30) + vers * 150
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    out = {n: {"p": r(centro + vers * a + lato * c), "raggio": g} for n, (a, c, g) in {"alta": (62, 176, 44), "bassa": (62, -176, 44), "vuoto": (-62, -176, 34), "bombola": (-62, 176, 34)}.items()}
    return {**out, "schermo": {"p": r(centro + vers * 35), "largo": 172, "alto": 114}, "su": r(vers), "lato": r(lato), "fuori": r(fuori)}


def moti():
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    return {"asse_compressore": list(COMP), "asse_alternatore": list(ALT), "asse_tenditore": r(TEND), "asse_albero": list(ALBERO), "raggi": {"albero": R_ALBERO, "compressore": R_COMP, "alternatore": R_ALT, "tenditore": R_TEND},
            "traferro": QP["traferro"], "orbita": QC["orbita"], "asse_ventola": r(A(150.0, VENTOLA_Y, 0)), "presa_alta": r(PRESA_HP), "presa_bassa": r(PRESA_LP), "stazione": r(STAZIONE), "quadranti": quadranti()}


VENTOLA_Y = -676.0


if __name__ == "__main__":
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    testo = '{\n"nota": "Scritto da blender/clima.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti()) + ',\n"sedi": [\n  '
    testo += ",\n  ".join(json.dumps(v) for v in voci) + '\n],\n"linee": {\n  ' + ",\n  ".join(f'"{k}": {json.dumps([[round(c, 2) for c in p] for p in v])}' for k, v in giro_del_gas().items()) + "\n}\n}\n"
    (DATI.parent / "clima.json").write_text(testo, encoding="utf-8")
    print("creato clima.json:", len(voci), "pezzi")
    print("  cinghia:", round(MO._lunga(RUOTE), 1), "mm, tenditore a", [round(c, 1) for c in TEND])
    for n in STRADE:
        print(f"  {n}: {lunghezza(strada(n)):.0f} mm")
