"""Plancia: traversa, rivestimento, bocchette e condotti dell'aria. Coordinate dell'auto, come blender/scocca.py: x = basso, y = verso la ruota destra, z = indietro. Qui `su` = -x.

Dalle fonti Fiat vengono l'elenco delle uscite dell'aria (libretto: parabrezza, due bocchette centrali, due laterali, due diffusori fissi per i vetri delle porte, piedi), i pezzi e l'ordine dei lavori
(manuale 7040A10, 7040A97, 7040A98: cornice del quadro, cassetto, bocchette, vano centrale; piantone tenuto da dadi davanti e viti dietro; body computer e riscaldatore appesi alla traversa).
Profondita' e posti sulla consolle (radio, bocchette centrali, pulsanti, interruttori) vengono da una ricostruzione 3D di tre foto dello stesso ricambio, 735320567, con scala dall'apertura radio DIN da 182 mm: docs/parti/plancia.md.
Dalle feritoie del parabrezza alla faccia della radio 325 mm (+-20); i lati stanno 37 mm piu' avanti della consolle. Le altre sagome sono ipotesi.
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
# Rivestimento: due viti dietro il vano della radio e due ai fianchi, che si vedono solo a porte aperte.
SU_CIELO = 876.0
S_PL = QPL["spessore"]
Y_MONTANTINI = [M - 130.0, M + 130.0]                   # passano ai lati del ventaglio del parabrezza e della radio
Z_ORECCHIE = 698.0                                      # faccia, verso chi guida, delle due orecchie dentro il vano della radio
VITI_CIELO = [A(787.0, M + d, Z_ORECCHIE + GIOCO) for d in (-94.0, 94.0)]     # si raggiungono tolto il vano con la radio (disegno 2047151)
Y_FIANCO = M + QPL["larghezza"] / 2                     # faccia esterna del fianco destro
VITE_FIANCO = A(766.0, Y_FIANCO + GIOCO, 560.0)

# === Rivestimento =====================================================================================================
Z_FACCIA = 685.0                                        # ai lati: quadro, cassetto, bocchette laterali
PELLE = [(397.0, 868.0), (404.0, SU_CIELO), (643.0, SU_CIELO), (670.0, 866.0), (Z_FACCIA, 848.0), (Z_FACCIA, 614.0), (671.0, 598.0), (666.0, 480.0)]
# Consolle centrale: tre facce verticali, per radio, bocchette coi pulsanti, comandi. (z, su)
MEZZA_CONSOLLE = 142.0
Z_RADIO, Z_BOCCHETTE, Z_COMANDI = 725.0, 733.0, 745.0
CONSOLLE = [(597.0, 868.0), (612.0, 880.0), (668.0, 878.0), (704.0, 862.0), (721.0, 834.0), (Z_RADIO, 820.0), (Z_RADIO, 688.0), (Z_BOCCHETTE, 680.0), (Z_BOCCHETTE, 598.0), (Z_COMANDI, 593.0), (Z_COMANDI, 455.0)]
GUANCIA = [(598.5, 866.5), (613.0, 878.4), (667.5, 876.4), (702.8, 860.8), (719.5, 833.4), (Z_RADIO - 1.5, 819.8), (Z_RADIO - 1.5, 687.4), (Z_BOCCHETTE - 1.5, 679.4), (Z_BOCCHETTE - 1.5, 597.0), (Z_COMANDI - 1.5, 592.0), (Z_COMANDI - 1.5, 456.5), (667.5, 456.5), (663.0, 480.0), (668.0, 610.0), (676.0, 850.0), (640.0, 866.5)]
VANO_CONSOLLE = (300.0, 873.6, M - 138.8, M + 138.8, 622.0, 700.0)      # il guscio e' aperto dietro la consolle
FINESTRA_RADIO = (692.0, 810.0, M - 101.0, M + 101.0)
RADIO = (708.0, 762.0, M - 92.5, M + 92.5)              # apertura DIN nel vano: 185 x 54 per una radio da 182 x 53
PROFONDITA_RADIO = 160.0                                # corpo della radio dietro la faccia, piu' 30 di spine: deve restare libero
FINESTRA_QUADRO = (698.0, 840.0, -1146.0, -830.0)       # su0, su1, y0, y1
VARCO_PIANTONE = (686.0, -1112.0, -850.0)               # fino a questa altezza: su, y0, y1
VARCO_COMANDI = (508.0, 592.0, -773.0, -583.0)
FINESTRA_CASSETTO = (490.0, 606.0, -385.0, -45.0)
FINESTRA_AIRBAG = (614.5, 699.5, -446.0, -222.0)      # sportello dell'airbag del passeggero, dalle foto
MODULO_AIRBAG = (626.0, 696.3, -425.0, -243.0, 622.8, 676.0)      # su0, su1, y0, y1, z0, z1 della scatola
VITI_AIRBAG = [(640.0, -434.0), (666.0, -434.0), (652.0, -234.0)]        # z, y; da sotto
CERNIERA = (491.0, 671.0)                               # su, z dell'asse dello sportello del cassetto
FESSURA = (408.0, 426.0, M - 322.0, M + 322.0)          # z0, z1, y0, y1: aria al parabrezza
FESSURA_LATO = (706.0, 764.0, 594.0, 614.0)             # su, z: aria al vetro della porta
R_FORO = QB["diametro"] / 2 - 4.5
SU_BOCCHETTE = {"centro": 638.0, "lato": 658.0}
BOCCHETTE = {"sinistra": M - 538.0, "centro sinistra": M - 94.0, "centro destra": M + 94.0, "destra": M + 538.0}


def bocca(nome):
    """(su, y, z) della faccia dove appoggia una bocchetta."""
    c = nome.startswith("centro")
    return SU_BOCCHETTE["centro" if c else "lato"], BOCCHETTE[nome], Z_BOCCHETTE if c else Z_FACCIA



CORSA_CASSETTO, CORSA_BOCCHETTE = QPL["apertura_cassetto"], 180.0

# === Condotti =========================================================================================================
LARGO = (598.0, 698.0, M - 133.0, M + 133.0, 590.0, 650.0)      # camera da cui partono i rami laterali
AVANTI_LARGO = [(598.0, 677.0, M - 133.0, M - 55.0, 646.0, 727.0), (598.0, 677.0, M + 55.0, M + 133.0, 646.0, 727.0)]      # e due bracci verso le bocchette centrali, piu' bassi: sopra c'e' la radio, in mezzo i pulsanti
GOLA = (634.0, 690.0, BOCCA_CENTRO[0] - 6.0, BOCCA_CENTRO[1] + 6.0, 570.3, 600.0)     # dalla scatola alla camera
RAMO = (644.0, 696.0, 590.0, 618.0)                     # su0, su1, z0, z1 dei condotti laterali
Y_RAMO = (M + 133.3, M + 494.0)
TESTA = (616.0, 774.0, M + 492.0, M + 642.0, 590.0, 679.0)
Y_PIEDI = (-812.0, -470.0)
PIEDI = [(570.3, 358.0), (570.3, 439.0), (576.0, 439.0), (592.0, 418.0), (592.0, 358.0)]        # z, su
SCARICHI_PIEDI = [(-809.0, -779.0), (-600.0, -474.0)]   # bocche verso il basso, ai lati della leva del cambio


def parabrezza():
    y0, y1, z0, z1 = BOCCA_ALTA
    k = T_SCATOLA + 0.3 + T
    return [anello(692.0, z0 - k, 692.0, z1 + k, y0 - k, y1 + k), anello(715.0, z0 - k, 715.0, z1 + k, y0 - k, y1 + k),
            anello(748.0, 470.0, 750.0, 508.0, M - 114.0, M + 114.0),     # subito in avanti: dietro ci sono le spine della radio
            anello(868.0, 405.0, 868.0, 429.0, M - 326.0, M + 326.0)]


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = Vector((0, 0, 0))
    out = [(i, i, zero, None, False) for i in ("traversa_plancia", "rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "condotto_parabrezza", "condotto_centrale", "condotto_piedi", "airbag_guida", "airbag_passeggero", "staffa_airbag")]
    for i in ("montante_plancia", "condotto_laterale"):
        out += [(f"{i} destro", i, zero, None, False), (f"{i} sinistro", i, zero, None, True)]
    out += [(f"bocchetta_plancia {n}", "bocchetta_plancia", A(*bocca(n)) + IND * GIOCO, verso_y(IND), False) for n in BOCCHETTE]
    viti = [(f"vite_traversa_plancia destra {k}", "vite_traversa_plancia", p, SX) for k, p in enumerate(VITI_MONTANTE)]
    viti += [(f"vite_traversa_plancia sinistra {k}", "vite_traversa_plancia", specchio(p), DX) for k, p in enumerate(VITI_MONTANTE)]
    viti += [(f"vite_traversa_plancia piantone {k}", "vite_traversa_plancia", p, -SOPRA) for k, p in enumerate(VITI_PIANTONE)]
    viti += [(f"dado_piantone {k}", "dado_piantone", p, SOPRA) for k, p in enumerate(DADI_PIANTONE)]
    viti += [(f"vite_plancia cielo {k}", "vite_plancia", p, IND) for k, p in enumerate(VITI_CIELO)]
    viti += [("vite_plancia fianco destro", "vite_plancia", VITE_FIANCO, DX), ("vite_plancia fianco sinistro", "vite_plancia", specchio(VITE_FIANCO), SX)]
    viti += [(f"vite_plancia riscaldatore {k}", "vite_plancia", p, SU) for k, p in enumerate(VITI_RISCALDATORE)]
    viti += [(f"vite_airbag {k}", "vite_airbag", A(MODULO_AIRBAG[1] + 0.05, y, z), GIU) for k, (z, y) in enumerate(VITI_AIRBAG)]
    viti += [(f"vite_plancia body {k}", "vite_plancia", p, IND) for k, p in enumerate(VITI_BODY)]
    return out + [(n, i, p, verso_y(v, SU if abs(v.dot(SU)) < 0.95 else IND), False) for n, i, p, v in viti]


def linee():
    """Strade dell'aria per il gioco: dall'uscita della scatola a ogni bocchetta."""
    da = linee_aria()
    su, z = (RAMO[0] + RAMO[1]) / 2, (RAMO[2] + RAMO[3]) / 2
    out = {"ingresso": da["ingresso"], "freddo": da["freddo"]}
    alto = da["parabrezza"][:2]
    out["parabrezza"] = [alto + [A(714, M + 0.15 * d + 38, 526), A(750, M + 0.33 * d, 489), A(866, M + d, 417), A(930, M + d, 440)] for d in (-290.0, -145.0, 0.0, 145.0, 290.0)]
    entra = [A(650, -638, 530), A(658, -638, 580), A(668, -638, z)]
    out["bocchette"] = []
    for n in BOCCHETTE:
        h, y, f = bocca(n)
        meta = [A(h, y, z + 40)] if n.startswith("centro") else [A(su, M + math.copysign(140, y - M), z), A(su, M + math.copysign(515, y - M), z), A(h, y, z + 20)]
        out["bocchette"].append(entra + meta + [A(h, y, f - 11), A(h, y, f + 163)])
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
