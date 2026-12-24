"""Plancia: traversa, rivestimento, bocchette e condotti dell'aria. Coordinate dell'auto, come blender/scocca.py: x = basso, y = verso la ruota destra, z = indietro. Qui `su` = -x.

Dalle fonti Fiat vengono l'elenco delle uscite dell'aria (libretto: parabrezza, due bocchette centrali, due laterali, due diffusori fissi per i vetri delle porte, piedi), i pezzi e l'ordine dei lavori
(manuale 7040A10, 7040A97, 7040A98: cornice del quadro, cassetto, bocchette, vano centrale; piantone tenuto da dadi davanti e viti dietro; body computer e riscaldatore appesi alla traversa).
Tutte le sagome e le misure sono ipotesi, ricavate dallo spazio lasciato dai pezzi gia' modellati.
`python3 blender/plancia.py` scrive game/dati/plancia.json: posizioni e moti letti da tests/plancia.py e game/script/plancia.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from aria import A, ATTACCHI, AV, BOCCA_ALTA, BOCCA_CENTRO, BOCCA_PIEDI, DX, GIOCO, GIU, IND, MEZZERIA, SU, SU_ATTACCHI, SX, T as T_SCATOLA, asta, b, blocco, dado_saldato, filettato, finito, fondi, foro, genera, giro, lamiera, linee as linee_aria, meno, piastra, quote, scatola, verso_y  # noqa: E402,F401
from comune import DATI  # noqa: E402
from elettrico import M1  # noqa: E402
from piantone_sterzo import LATO, SOPRA  # noqa: E402
from sterzo import GIUNTO_ALTO, PIANTONE, VOLANTE  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

M = MEZZERIA
NERO_PLANCIA = ((0.045, 0.047, 0.052), 0.0, 0.75)
GRIGIO_PLANCIA = ((0.20, 0.21, 0.23), 0.0, 0.65)
CONDOTTO = ((0.10, 0.12, 0.15), 0.0, 0.6)
TRAVERSA = ((0.10, 0.10, 0.11), 0.6, 0.45)
QT, QPL, QB, QC = (quote(i) for i in ("traversa_plancia", "rivestimento_plancia", "bocchetta_plancia", "condotto_centrale"))
T = QC["spessore"]


def specchio(p):
    return Vector((p.x, 2 * M - p.y, p.z))


def profilo(punti, y0, y1, smusso=0.0):
    """Sagoma chiusa [(z, su)] estrusa tra due posizioni di lato."""
    return piastra(punti, (0, y1, 0), IND, SU, y1 - y0, smusso)


def anello(su_a, z_a, su_b, z_b, y0, y1):
    """Sezione rettangolare di un condotto: due spigoli lunghi, in a e in b, tra y0 e y1."""
    return [A(su_a, y0, z_a), A(su_a, y1, z_a), A(su_b, y1, z_b), A(su_b, y0, z_b)]


def _raccordo(anelli):
    bm = bmesh.new()
    giri = [[bm.verts.new(b(p) * 0.001) for p in a] for a in anelli]
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for p, q in zip(giri, giri[1:]):
        for i in range(4):
            bm.faces.new((p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("raccordo")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("raccordo", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def _stringi(a, t):
    out = []
    for i, p in enumerate(a):
        out.append(p + (a[(i + 1) % 4] - p).normalized() * t + (a[i - 1] - p).normalized() * t)
    return out


def canale(anelli, t):
    """Condotto aperto ai due capi, con parete t."""
    o = _raccordo(anelli)
    d = [_stringi(a, t) for a in anelli]
    c = lambda a: sum(a, Vector()) / 4  # noqa: E731
    prima, dopo = (c(d[0]) - c(d[1])).normalized() * 3, (c(d[-1]) - c(d[-2])).normalized() * 3
    return meno(o, [_raccordo([[p + prima for p in d[0]], *d, [p + dopo for p in d[-1]]])])


# === Traversa =========================================================================================================
TUBO = (750.0, 440.0)                                   # su, z dell'asse
R_TUBO = QT["diametro"] / 2
Y_FLANGIA = 44.0                                        # faccia interna della flangia destra; la sinistra e' lo specchio
S_FLANGIA = QT["spessore_flangia"]
FLANGIA = (686.0, 814.0, 412.0, 468.0)                  # su0, su1, z0, z1
VITI_MONTANTE = [A(TUBO[0] + d, Y_FLANGIA - GIOCO, TUBO[1]) for d in (-43.0, 43.0)]     # destra: la testa guarda il centro
Y_MONTANTE = Y_FLANGIA + S_FLANGIA + GIOCO
S_MONTANTE = 2.0
# Piantone: la sua staffa si appoggia da sotto. Davanti due prigionieri coi dadi, dietro due viti (manuale 7040A98).
QPS = quote("piantone_sterzo")
_rt = QPS["diametro_tubo"] / 2
_ua = (VOLANTE - GIUNTO_ALTO).length - 148.0
_l = QPS["larghezza"] / 2 - 32.0
_segno = PIANTONE.cross(LATO).dot(SOPRA)
S_ALTO, S_BASSO = (_rt + 3.0, _rt - 2.0) if _segno > 0 else (_rt - 2.0, _rt - 7.0)       # facce dell'ala della staffa


def sul_piantone(u, l, s):
    return GIUNTO_ALTO + PIANTONE * (_ua + u) + LATO * l + SOPRA * s


L_FORI = _l - 14.0
S_PIEDE = QT["spessore_staffe"]
VITI_PIANTONE = [sul_piantone(18.0, l, S_BASSO - GIOCO) for l in (-L_FORI, L_FORI)]
DADI_PIANTONE = [sul_piantone(-18.0, l, S_BASSO - GIOCO) for l in (-L_FORI, L_FORI)]
SPORGE_PRIGIONIERO = 16.0
Y_BRACCI = [sul_piantone(0.0, l, S_ALTO).y for l in (-_l - 1.0, _l + 1.0)]
# Riscaldatore: due staffe a L sotto il tubo, avvitate nelle borchie della scatola.
S_STAFFA = 2.5
VITI_RISCALDATORE = [A(SU_ATTACCHI + GIOCO + S_STAFFA + GIOCO, y, z) for y, z in ATTACCHI]
# Body computer: due bandelle che scendono davanti alle sue orecchie.
_a = quote("body_computer")["larghezza"] / 2 + 7.0
VITI_BODY = [M1.p(d * _a, 48.0, 10.0 - GIOCO) for d in (-1, 1)]     # sotto-testa, dal lato di chi guida
# Rivestimento: due viti in alto, nascoste dal vano centrale, e due ai fianchi, che si vedono solo a porte aperte.
SU_CIELO = 876.0
S_PL = QPL["spessore"]
Y_MONTANTINI = [M - 130.0, M + 130.0]
VITI_CIELO = [A(SU_CIELO + GIOCO, y, 524.0) for y in Y_MONTANTINI]
Y_FIANCO = M + QPL["larghezza"] / 2                     # faccia esterna del fianco destro
VITE_FIANCO = A(766.0, Y_FIANCO + GIOCO, 560.0)

# === Rivestimento =====================================================================================================
Z_FACCIA = 627.0
PELLE = [(402.0, 868.0), (440.0, SU_CIELO), (585.0, SU_CIELO), (612.0, 866.0), (Z_FACCIA, 848.0), (Z_FACCIA, 640.0), (612.0, 600.0), (608.0, 480.0)]
FINESTRA_QUADRO = (698.0, 840.0, -1146.0, -830.0)       # su0, su1, y0, y1
VARCO_PIANTONE = (662.0, -1112.0, -850.0)               # fino a questa altezza: su, y0, y1
VARCO_COMANDI = (592.0, -773.0, -583.0)
FINESTRA_CASSETTO = (512.0, 638.0, -385.0, -45.0)
CERNIERA = (513.0, 612.5)                               # su, z dell'asse dello sportello del cassetto
FESSURA = (429.0, 447.0, M - 322.0, M + 322.0)          # z0, z1, y0, y1: aria al parabrezza
FESSURA_LATO = (706.0, 764.0, 594.0, 614.0)             # su, z: aria al vetro della porta
R_FORO = QB["diametro"] / 2 - 4.5
SU_BOCCHETTE = 730.0
BOCCHETTE = {"sinistra": M - 590.0, "centro sinistra": M - 62.0, "centro destra": M + 62.0, "destra": M + 590.0}
VANO = (SU_CIELO + GIOCO, SU_CIELO + 24.0, M - 158.0, M + 158.0, 500.0, 584.0)
CORSA_CASSETTO, CORSA_BOCCHETTE = QPL["apertura_cassetto"], 180.0

# === Condotti =========================================================================================================
LARGO = (644.0, 774.0, M - 125.0, M + 125.0, 590.0, 618.0)      # camera dietro le due bocchette centrali
GOLA = (634.0, 690.0, BOCCA_CENTRO[0] - 6.0, BOCCA_CENTRO[1] + 6.0, 570.3, 600.0)     # dalla scatola alla camera
RAMO = (644.0, 696.0, 590.0, 618.0)                     # su0, su1, z0, z1 dei condotti laterali
Y_RAMO = (M + 125.3, M + 528.0)
TESTA = (644.0, 774.0, M + 526.0, M + 642.0, 590.0, 618.0)
Y_PIEDI = (-812.0, -470.0)
PIEDI = [(570.3, 358.0), (570.3, 439.0), (576.0, 439.0), (592.0, 418.0), (592.0, 358.0)]        # z, su
SCARICHI_PIEDI = [(-809.0, -779.0), (-600.0, -474.0)]   # bocche verso il basso, ai lati della leva del cambio


def parabrezza():
    y0, y1, z0, z1 = BOCCA_ALTA
    k = T_SCATOLA + 0.3 + T
    return [anello(692.0, z0 - k, 692.0, z1 + k, y0 - k, y1 + k), anello(738.0, z0 - k, 738.0, z1 + k, y0 - k, y1 + k),
            anello(785.0, 480.0, 797.0, 520.0, M - 130.0, M + 130.0), anello(868.0, 426.0, 868.0, 450.0, M - 326.0, M + 326.0)]


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = Vector((0, 0, 0))
    out = [(i, i, zero, None, False) for i in ("traversa_plancia", "rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "condotto_parabrezza", "condotto_centrale", "condotto_piedi")]
    for i in ("montante_plancia", "condotto_laterale"):
        out += [(f"{i} destro", i, zero, None, False), (f"{i} sinistro", i, zero, None, True)]
    out += [(f"bocchetta_plancia {n}", "bocchetta_plancia", A(SU_BOCCHETTE, y, Z_FACCIA + GIOCO), verso_y(IND), False) for n, y in BOCCHETTE.items()]
    viti = [(f"vite_traversa_plancia destra {k}", "vite_traversa_plancia", p, SX) for k, p in enumerate(VITI_MONTANTE)]
    viti += [(f"vite_traversa_plancia sinistra {k}", "vite_traversa_plancia", specchio(p), DX) for k, p in enumerate(VITI_MONTANTE)]
    viti += [(f"vite_traversa_plancia piantone {k}", "vite_traversa_plancia", p, -SOPRA) for k, p in enumerate(VITI_PIANTONE)]
    viti += [(f"dado_piantone {k}", "dado_piantone", p, SOPRA) for k, p in enumerate(DADI_PIANTONE)]
    viti += [(f"vite_plancia cielo {k}", "vite_plancia", p, SU) for k, p in enumerate(VITI_CIELO)]
    viti += [("vite_plancia fianco destro", "vite_plancia", VITE_FIANCO, DX), ("vite_plancia fianco sinistro", "vite_plancia", specchio(VITE_FIANCO), SX)]
    viti += [(f"vite_plancia riscaldatore {k}", "vite_plancia", p, SU) for k, p in enumerate(VITI_RISCALDATORE)]
    viti += [(f"vite_plancia body {k}", "vite_plancia", p, IND) for k, p in enumerate(VITI_BODY)]
    return out + [(n, i, p, verso_y(v, SU if abs(v.dot(SU)) < 0.95 else IND), False) for n, i, p, v in viti]


def linee():
    """Strade dell'aria per il gioco: dall'uscita della scatola a ogni bocchetta."""
    da = linee_aria()
    su, z = (RAMO[0] + RAMO[1]) / 2, (RAMO[2] + RAMO[3]) / 2
    out = {"ingresso": da["ingresso"], "freddo": da["freddo"]}
    alto = da["parabrezza"][:2]
    out["parabrezza"] = [alto + [A(738, M + 0.15 * d + 38, 528), A(791, M + 0.33 * d, 500), A(866, M + d, 438), A(960, M + d * 1.05, 455)] for d in (-290.0, -145.0, 0.0, 145.0, 290.0)]
    entra = [A(650, -638, 530), A(658, -638, 580), A(668, -638, z)]
    out["bocchette"] = []
    for n, y in BOCCHETTE.items():
        meta = [A(700, y, z)] if n.startswith("centro") else [A(su, M + math.copysign(140, y - M), z), A(su, M + math.copysign(515, y - M), z), A(SU_BOCCHETTE, y, z)]
        out["bocchette"].append(entra + meta + [A(SU_BOCCHETTE, y, 616), A(SU_BOCCHETTE, y, 790)])
    for s in (-1, 1):       # e dai due capi il diffusore fisso, sul vetro della porta
        out["bocchette"].append(entra + [A(su, M + s * 140, z), A(su, M + s * 515, z), A(735, M + s * 600, z), A(735, M + s * 692, z), A(790, M + s * 715, z + 40)])
    out["piedi"] = []
    for y0, y1 in SCARICHI_PIEDI:
        y = (y0 + y1) / 2
        out["piedi"].append([A(414, -640, 540), A(414, -640, 577), A(390, -640, 582), A(390, y, 582), A(350, y, 584), A(200, y, 610)])
    return out


def moti():
    return {"cerniera": list(CERNIERA), "corsa_cassetto": CORSA_CASSETTO, "corsa_bocchette": CORSA_BOCCHETTE}


if __name__ == "__main__":
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]}), **({"specchio": True} if s else {})} for n, i, p, m, s in sedi()]
    strade = {k: (v if isinstance(v[0], list) else [v]) for k, v in linee().items()}
    testo = '{\n"nota": "Scritto da blender/plancia.py: non modificare a mano. mm e gradi, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti()) + ',\n"sedi": [\n  '
    testo += ",\n  ".join(json.dumps(v) for v in voci) + '\n],\n"linee": {\n  ' + ",\n  ".join(f'"{k}": {json.dumps([[r(p) for p in l] for l in v])}' for k, v in strade.items()) + "\n}\n}\n"
    (DATI.parent / "plancia.json").write_text(testo, encoding="utf-8")
    print("creato plancia.json:", len(voci), "pezzi")
