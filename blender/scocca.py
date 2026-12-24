"""Scocca anteriore e pianale: chi regge radiatore, vaschetta, batteria, scarico e serbatoio. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

Dal manuale Fiat vengono l'ordine di montaggio e le viti (traversa superiore M8, traversa di rinforzo M10 sui puntoni). Le sagome sono ipotesi, ricavate dai pezzi che devono reggere.
`python3 blender/scocca.py` scrive game/dati/scocca.json: posizioni lette da tests/scocca.py e game/script/scocca.gd.
"""
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from raffreddamento import A, AV, DX, FASE, GIU, IND, PIOLI, SU, SX, VASCHETTA, CORPO_Y, QW, SU_FONDO, asta, b, blocco, femmina, finito, fondi, genera, meno, piastra, posa, punto, quote, somma, verso_y  # noqa: E402,F401
from alimentazione import POMPA_Y, POMPA_Z, VITI_SERBATOIO  # noqa: E402
from elettrico import BATTERIA, QB  # noqa: E402
from scarico import APPESI, QM, QN, SU_SCUDO, VITI_SCUDO, centro_perno  # noqa: E402
from comune import DATI, lamiera  # noqa: E402,F401
from auto import PUNTI  # noqa: E402
from mathutils import Vector  # noqa: E402

MEZZERIA = PUNTI["mezzeria"]
VERNICE = ((0.62, 0.20, 0.03), 0.0, 0.35)           # la tinta della scocca, come culla e longheroni posteriori
NERO_LAMIERA = ((0.04, 0.04, 0.045), 0.4, 0.5)
RUGGINE = ((0.27, 0.13, 0.06), 0.3, 0.9)
PLASTICA_FASCIA = ((0.035, 0.035, 0.038), 0.0, 0.6)
GIOCO = 0.05                                        # tra due lamiere strette da una vite
QP, QR, QT, QSR, QSV, QSB, QC, QPI = (quote(i) for i in ("longherone_ant", "traversa_rinforzo_ant", "traversa_superiore_ant", "staffa_radiatore", "staffa_vaschetta", "supporto_batteria", "staffa_batteria", "pianale"))


def scatola(su0, su1, y0, y1, z0, z1, smusso=0.8):
    """Parallelepipedo tra due altezze, due posizioni di lato e due quote indietro."""
    return blocco((-(su0 + su1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((su1 - su0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), smusso)


def altro_lato(y):
    return 2 * MEZZERIA - y


def foro(p, asse, r, n=20.0):
    return asta(p - asse * n, p + asse * n, r, 32, 0.1)


def dado_saldato(p, verso, vite, stretto):
    """Dado saldato dietro la lamiera. p = sotto-testa, verso = dove guarda la testa, stretto = spessore delle lamiere strette."""
    q = quote(vite)
    d = q["diametro_filetto"]
    return asta(p - verso * (stretto - 0.4), p - verso * (stretto + d * 1.1), d * 0.85, 6, 0.4)


def filettato(p, verso, vite):
    """Utensile: foro filettato in fase con la vite che ha il sotto-testa in p."""
    q = quote(vite)
    return posa(femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -q["lunghezza"] - 6, 1.0, -q["lunghezza"] + FASE), b(p), b(verso).to_track_quat("Z", "Y"))


# --- Puntoni (fine dei longheroni) -------------------------------------------------------------------------------------
# Lato destro; il sinistro e' lo specchio, ma prosegue indietro: li' poggiano centralina ABS e batteria.
P_Y0, P_Y1 = -226.0, -156.0                         # tratto davanti
P_SU0, P_SU1 = 85.0, 165.0
P_Z0, P_Z1 = -492.0, -292.0
FLANGIA = P_Z0 - 2.9                                # faccia davanti: ci si appoggia la traversa di rinforzo
SOPRA = 239.8                                       # faccia del tratto alto, sotto la staffa dell'ABS
FINE_SX = 60.0
MONTANTE = (-300.0, -235.0, -590.0, -550.0)         # y0, y1, z0, z1: colonna tra radiatore e faro
SU_MONTANTE = 352.0


# --- Traverse ---------------------------------------------------------------------------------------------------------
BARRA = (90.0, 160.0, -592.0, -556.0)               # su0, su1, z0, z1
FACCIA_BARRA = FLANGIA - GIOCO
SPESSORE_FLANGIA = 2.5
VITI_M10 = [A(125.0, y, FACCIA_BARRA - SPESSORE_FLANGIA - GIOCO) for y in (P_Y0 + 6.0, P_Y1 - 6.0)]
VITI_M10 += [Vector((p.x, altro_lato(p.y), p.z)) for p in VITI_M10]
GOLA = (1.0, 3.0)                                   # la lamiera sta nella gola del gommino, distanze dal suo centro verso fuori (vedi gommino_radiatore)
Z_PIOLI = PIOLI[0][0].z
H_GOMMINO = quote("gommino_radiatore")["altezza"] / 2 + 0.3
R_GOMMINO = quote("gommino_radiatore")["diametro_esterno"] / 2 - 4.0 + 0.1


def nella_gola(k):
    """Altezze delle due facce della lamiera che regge il gommino k."""
    p, v = PIOLI[k]
    c = -(p + v * H_GOMMINO).x
    s = 1 if v.dot(SU) > 0 else -1
    # La gola va da -2 a +1 lungo l'asse: la lamiera da 2 mm ci sta con mezzo millimetro per lato.
    return tuple(sorted((c - s * 1.5, c + s * 0.5)))


TRAVE = (SU_MONTANTE + GIOCO, SU_MONTANTE + 40.0, MONTANTE[2], MONTANTE[3])
VITI_TRAVERSA = [A(TRAVE[0] + QT["spessore_attacco"] + GIOCO, y, -570.0) for y in (-285.0, -250.0)]
VITI_TRAVERSA += [Vector((p.x, altro_lato(p.y), p.z)) for p in VITI_TRAVERSA]
Z_STAFFE = TRAVE[3] + GIOCO                         # faccia dietro della traversa: ci si avvitano le staffe del radiatore
SU_VITE_STAFFA = 374.0
VITI_STAFFE = [A(SU_VITE_STAFFA, PIOLI[k][0].y - 6.0, Z_STAFFE + QSR["spessore"] + GIOCO) for k in (0, 1)]

# --- Vaschetta --------------------------------------------------------------------------------------------------------
SOTTO_ORECCHIE = SU_FONDO + 18.0 - GIOCO
_sp = QW["lunghezza"] / 2 - CORPO_Y
ORECCHIE = [VASCHETTA.y + v * (CORPO_Y + _sp * 0.55) for v in (-1, 1)]
VITI_VASCHETTA = [A(SU_FONDO + 22.0 + GIOCO, y, VASCHETTA.z) for y in ORECCHIE]
PIEDE_V = [A(SOPRA + GIOCO + QSV["spessore"] + GIOCO, y, -325.0) for y in (-1187.0, -1157.0)]

# --- Batteria ---------------------------------------------------------------------------------------------------------
SU_PIANO_B = -BATTERIA.o.x - 1.6 - GIOCO            # sotto la lamiera della vaschetta
PIEDE_B = [A(SOPRA + GIOCO + QSB["spessore"] + GIOCO, -1090.0, z) for z in (-42.0, 12.0)]
Y_CINGHIA = BATTERIA.o.y - 32.0
SU_COPERCHIO = -BATTERIA.o.x + QB["altezza"] - 18.0             # faccia alta del coperchio
Z_DAVANTI, Z_DIETRO = BATTERIA.o.z - 93.3, BATTERIA.o.z + 93.3
BORDO_B = Z_DIETRO + 0.6                            # il piano finisce qui: la cinghia ci si aggancia sotto
VITE_CINGHIA = A(SU_PIANO_B + GIOCO + QC["spessore"] + GIOCO, Y_CINGHIA, -163.0)

# --- Pianale ----------------------------------------------------------------------------------------------------------
SU_GANCI = [-(centro_perno(f, v) + SU * QM["interasse_fori"]).x + QN["altezza_gancio"] + 2.5 for _, f, v in APPESI]     # faccia alta della piastra di ogni gancio
SU_DAVANTI = SU_GANCI[0]
SU_SERBATOIO, SU_CODA = 255.0, 190.0
Z_PARATIA, Z_GRADINO, Z_PARETE, Z_FINE = 320.0, 1508.0, 2060.0, 2580.0
LARGO = (2 * MEZZERIA + 28.0, -28.0)                # davanti
STRETTO = (2 * MEZZERIA + 308.0, -308.0)            # dietro, tra i due longheroni
FERITOIA = (-766.0, -630.0, 1166.0, 1414.0)        # leva e tiranti del freno a mano, e il filo del suo interruttore
SU_ORECCHIE = -VITI_SERBATOIO[0].x + 10.0 + GIOCO


# Sedili anteriori: ogni guida ha due piedi, avvitati nei dadi saldati sotto il piano (blender/interni.py).
SU_PIEDE = SU_DAVANTI + 5.3                         # sopra le nervature
PIEDI_SEDILE = [MEZZERIA + 340.0 + v * 200.0 for v in (-1, 1)]      # y delle due guide di destra
Z_PIEDI = (890.0, 1320.0)
S_PIEDE = quote("guida_sedile")["spessore"]
VITI_SEDILE = [A(SU_PIEDE + S_PIEDE + GIOCO, y, z) for y in PIEDI_SEDILE for z in Z_PIEDI]


def viti_serbatoio():
    return [p.copy() for p in VITI_SERBATOIO]


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = Vector((0, 0, 0))
    out = [("longherone_ant destro", "longherone_ant", zero, None, False), ("longherone_ant sinistro", "longherone_ant", zero, None, True)]
    out += [(i, i, zero, None, False) for i in ("traversa_rinforzo_ant", "traversa_superiore_ant", "staffa_vaschetta", "supporto_batteria", "staffa_batteria", "pianale")]
    out += [(f"staffa_radiatore {k}", "staffa_radiatore", Vector((0, PIOLI[k][0].y, 0)), None, False) for k in (0, 1)]
    viti = [(f"vite_scocca_m10 {k}", "vite_scocca_m10", p, AV) for k, p in enumerate(VITI_M10)]
    viti += [(f"vite_scocca_m8 traversa {k}", "vite_scocca_m8", p, SU) for k, p in enumerate(VITI_TRAVERSA)]
    viti += [(f"vite_scocca_m8 supporto {k}", "vite_scocca_m8", p, SU) for k, p in enumerate(PIEDE_B)]
    viti += [("vite_scocca_m8 batteria", "vite_scocca_m8", VITE_CINGHIA, SU)]
    viti += [(f"vite_scocca_m6 radiatore {k}", "vite_scocca_m6", p, IND) for k, p in enumerate(VITI_STAFFE)]
    viti += [(f"vite_scocca_m6 vaschetta {k}", "vite_scocca_m6", p, SU) for k, p in enumerate(VITI_VASCHETTA)]
    viti += [(f"vite_scocca_m6 piede {k}", "vite_scocca_m6", p, SU) for k, p in enumerate(PIEDE_V)]
    return out + [(n, i, p, verso_y(v), False) for n, i, p, v in viti]


if __name__ == "__main__":
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]}), **({"specchio": True} if s else {})} for n, i, p, m, s in sedi()]
    testo = '{\n"nota": "Scritto da blender/scocca.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"sedi": [\n  '
    testo += ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "scocca.json").write_text(testo, encoding="utf-8")
    print("creato scocca.json:", len(voci), "pezzi")
    print("  ganci a", [round(x, 1) for x in SU_GANCI], "gola", nella_gola(0), nella_gola(2))
