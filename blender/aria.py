"""Aria: filtro del motore e riscaldamento dell'abitacolo. Coordinate dell'auto, come blender/scocca.py: x = basso, y = verso la ruota destra, z = indietro. Qui `su` = -x.

Dal manuale Fiat vengono la disposizione (scatola del filtro sopra la farfalla, due viti dietro, presa d'aria sulla traversa; radiatore del riscaldamento che si sfila di lato coi suoi due tubi,
ventola, tre sportelli comandati da cavi) e l'ordine dei lavori; dai cataloghi le misure di filtro, radiatore e ventola. Le sagome delle scatole sono ipotesi.
`python3 blender/aria.py` scrive game/dati/aria.json: posizioni e moti letti da tests/aria.py e game/script/aria.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import motore as MO  # noqa: E402
from scocca import A, AV, DX, GIOCO, GIU, IND, MEZZERIA, SU, SX, TRAVE, asta, b, blocco, dado_saldato, filettato, finito, fondi, foro, genera, meno, piastra, quote, scatola, somma, verso_y  # noqa: E402,F401
from auto import BORDINO, GOMMA, bocchettone, giro, lunghezza, morbida, tubo  # noqa: E402,F401
from raffreddamento import ARIA, D_RITORNO, FERRO, INNESTO, MOTORE, RITORNO, RITORNO_LUNGO, condotto, _hermite, dal_motore, punti_a, ramo_sottile  # noqa: E402,F401
from comune import DATI, lamiera, unisci  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402

M = MEZZERIA
PLASTICA_NERA = ((0.035, 0.035, 0.038), 0.0, 0.6)
PLASTICA_CHIARA = ((0.16, 0.17, 0.18), 0.0, 0.6)        # scatola del riscaldatore: grigia, per distinguerla
PLASTICA_SPORTELLO = ((0.42, 0.30, 0.10), 0.0, 0.6)     # sportelli ocra: sull'auto sono neri
SPUGNA = ((0.05, 0.05, 0.052), 0.0, 0.95)
ALLUMINIO = ((0.62, 0.63, 0.64), 0.9, 0.4)
ACCIAIO = ((0.62, 0.62, 0.63), 1.0, 0.3)
CARTA = ((0.86, 0.80, 0.62), 0.0, 0.9)
QF, QS, QC, QM, QP, QO = (quote(i) for i in ("filtro_aria", "scatola_filtro", "coperchio_filtro", "manicotto_aria", "presa_aria", "tubo_vapori_olio"))
QR, QT, QV, QG, QRI, QRM = (quote(i) for i in ("radiatore_riscaldamento", "tubi_riscaldamento", "ventola_abitacolo", "mezza_scatola_dx", "manicotto_riscaldamento", "manicotto_ritorno"))


# === Filtro aria ======================================================================================================
S = QS["spessore"]
FARFALLA = dal_motore(MO.FARFALLA)                      # faccia bassa del corpo farfallato, sul polmone
BOCCA = FARFALLA + SU * quote("corpo_farfallato")["lunghezza"]      # sua bocca, in alto
FONDO = 527.0                                           # fuori, sopra coperchio punterie e tubi della benzina
SEDE = 575.0                                            # ci appoggia il bordo del filtro
TAGLIO = 585.0                                          # tra scatola e coperchio
Y0, Y1, Z0, Z1 = -705.0, -412.0, -194.0, 12.0           # scatola, fuori
YF, ZF = -558.5, -129.0                                 # centro del filtro
FL, FP, FH = QF["lunghezza"] / 2, QF["larghezza"] / 2, QF["altezza"]
BORDO_F = QF["spessore_bordo"]
Z_MURO = (-66.8, -63.0)                                 # parete tra aria sporca e aria pulita
INGRESSO = (-764.0, -124.0)                             # l'aria entra da qui: y0, z1
D_ARIA = QM["diametro"]
PRESA_S = A(555.0, -733.0, Z0)                          # bocchettone della scatola, verso avanti
LUNGA_PRESA = 30.0
VAPORI_S = A(562.0, Y1, -30.0)                          # attacco dei vapori d'olio, verso destra
VAPORI_C = dal_motore(MO.VAPORI_OLIO)                   # e quello sul coperchio punterie, in alto
D_VAPORI, LUNGA_VAPORI = QO["diametro_interno"], MO.VAPORI_OLIO_LUNGO
ORECCHIE = [A(531.0 + GIOCO, y, dal_motore(p).z) for p in MO.PIEDI_FILTRO for y in (dal_motore(p).y,)]       # sotto-testa delle due viti dietro
GANCI = [-655.0, -465.0]
SU_GANCI = (572.0, 600.0)                               # labbri di scatola e coperchio presi dal gancio
CERNIERE = [-560.0, -490.0]
CIELO = QC["altezza"] + TAGLIO

# Presa d'aria: sta tra le due traverse, dietro la griglia, avvitata su quella bassa.
PRESA = A(446.0, -790.0, -538.0)                        # bocchettone, verso dietro
VITE_PRESA = A(TRAVE[1] + GIOCO + QP["spessore"] + GIOCO, -743.0, -571.0)


def linea_aria():
    """Dal bocchettone della scatola a quello della presa."""
    h = 24.0
    a, u = PRESA_S + AV * (LUNGA_PRESA - h), AV
    c, v = PRESA + IND * (LUNGA_PRESA - h), IND
    k = h + 4.0
    return [a + u * k * i / 6 for i in range(6)] + _hermite(a + u * k, u, c + v * k, v, 95.0, 2.0) + [c + v * k * i / 6 for i in range(5, -1, -1)]


def linea_vapori():
    h = LUNGA_VAPORI - 3.1
    a, c = VAPORI_C + SU * 3.1, VAPORI_S + DX * 3.1
    return [a + SU * (h + 4) * i / 6 for i in range(6)] + _hermite(a + SU * (h + 4), SU, c + DX * (h + 4), DX, 48.0, 2.0) + [c + DX * (h + 4) * i / 6 for i in range(5, -1, -1)]


# === Riscaldamento ====================================================================================================
T = QG["spessore"]
CASSA = (365.0, 690.0, -737.0, -540.0, 345.0, 560.0)    # su0, su1, y0, y1, z0, z1: camera del radiatore e di miscela
PRESA_AB = (500.0, 685.0, -542.0, -485.0, 332.0, 545.0)     # camera d'ingresso: aria da fuori o da dentro
ASSE_V = (590.0, 445.0)                                 # asse della ventola (su, z), lungo y
CHIOCCIOLA = (92.0, -487.0, -413.0)                     # raggio, y0, y1
CONDOTTO = (375.0, 497.0, -542.0, -480.0, 350.0, 447.0)
SPACCO = -600.0                                         # piano tra le due mezze scatole
# Radiatore
RL, RH, RS = QR["lunghezza_massa"], QR["larghezza_massa"], QR["spessore_massa"]
RY = (-735.0, -735.0 + RL)
RSU = 464.0                                             # centro
RZ = 473.0
VANO = (RSU - RH / 2 - 2.0, RSU + RH / 2 + 2.0, RZ - RS / 2 - 2.0, RZ + RS / 2 + 2.0)      # guide: su0, su1, z0, z1
Y_FLANGIA = (-740.0, CASSA[2] - GIOCO)
Y_TUBI = -753.0
SU_TUBI = (RSU - QT["interasse"] / 2, RSU + QT["interasse"] / 2)      # mandata, ritorno
DAVANTI_SERBATOIO = 449.0
D_TUBO = QT["diametro"]
Z_PIASTRA = (440.0, 446.0)
FINE_TUBI = 236.0                                       # bocche nel vano motore
VITE_TUBI = A(RSU - 6.0, Y_TUBI, Z_PIASTRA[0] - GIOCO)
SPURGO = A(SU_TUBI[1] + D_TUBO / 2 + 8.0, Y_TUBI, 293.0)        # faccia d'appoggio della vite di spurgo
Z_SPUGNA = (312.0, 331.5)
# Sportelli: perni lungo y (su, z)
PERNO_M = (560.0, 449.0)
PERNO_ALTO = (683.0, 553.0)
PERNO_PIEDI = (446.0, 553.0)
PERNO_R = (679.5, 337.5)
SOGLIA = 640.0                                          # bordo alto del passaggio freddo
CORSE = {"miscela": 33.0, "alto": 90.0, "piedi": 50.0, "ricircolo": 90.0}
Y_LEVE = (-743.0, -740.5)
BOCCA_ALTA = (-705.0, -575.0, 507.0, 549.0)             # y, z: parabrezza
BOCCA_CENTRO = (-712.0, -563.0, 638.0, 679.0)           # y, su: bocchette
BOCCA_PIEDI = (-705.0, -575.0, 388.0, 441.0)
FUORI = (-533.0, -493.0, 600.0, 676.0)                  # y, su: finestra verso l'esterno
DENTRO = (-533.0, -493.0, 342.0, 418.0)                 # y, z: finestra del ricircolo
Y_VENTOLA = (-481.0, -481.0 + QV["altezza"])
Y_FLANGIA_V = CHIOCCIOLA[2] + GIOCO
ATTACCHI = [(-700.0, 474.0), (-630.0, 474.0)]             # y, z delle due borchie per la traversa della plancia (blender/plancia.py)
SU_ATTACCHI = 714.0                                     # loro faccia alta
RESISTENZA = A(432.0, CHIOCCIOLA[2], 398.0)
_lunga = quote("vite_riscaldatore")["lunghezza"]
LINGUETTE = [(697.0, 385.0), (697.0, 492.0), (358.0, 385.0), (358.0, 530.0), (592.0, 567.0)]       # (su, z) sul bordo dello spacco
VITI_SCATOLA = [(A(su, SPACCO - 5.0 - GIOCO, z), SX) for su, z in LINGUETTE]
VITI_RIPARO = [(A(su, CASSA[2] - 2.5 - 2 * GIOCO, z), SX) for su, z in ((374.0, 421.0), (400.0, 508.0), (530.0, 508.0))]
VITI_VENTOLA = [(A(ASSE_V[0] + 71.0 * math.sin(math.radians(a)), Y_FLANGIA_V + 4.0 + GIOCO, ASSE_V[1] + 71.0 * math.cos(math.radians(a))), DX) for a in (200.0,)]
VITI_RESISTENZA = [(RESISTENZA + DX * (3.0 + 2 * GIOCO) + SU * d, DX) for d in (-29.0, 29.0)]
# Comandi sulla plancia
PANNELLO = (512.0, 588.0, -768.0, -588.0, 733.0, 738.0)     # sulla consolle centrale, che sporge verso chi guida (blender/plancia.py)
SU_MANOPOLE = 543.0
MANOPOLE = {"manopola_temperatura": -738.0, "manopola_ventola": M, "manopola_aria": -618.0}
GIRO_MANOPOLE = {"manopola_temperatura": 240.0, "manopola_ventola": 180.0, "manopola_aria": 180.0}
SELETTORE = (512.0, -608.0)                             # su della faccia bassa, y: spina H80
CURSORE = (577.0, -700.0, 34.0)                         # su, y iniziale, corsa


def in_su(p, su):
    return Vector((-su, p.y, p.z))


# --- Manicotti dell'acqua -----------------------------------------------------------------------------------------------
CALDA = dal_motore(MO.P(MO.SOTTO_TESTA + 32, -200, 30))         # bocchettone del termostato verso l'abitacolo, all'indietro
CALZA_R = 28.0
RITORNO_VERSO = SX                                      # capo del tubo di ferro, davanti alla campana (blender/raffreddamento.py)
CAPI = {
    "manicotto_riscaldamento": ((CALDA + IND * (62.0 - CALZA_R), IND, quote("termostato")["diametro_bocchettone"]), (A(SU_TUBI[0], Y_TUBI, FINE_TUBI + CALZA_R), AV, D_TUBO)),
    "manicotto_ritorno": ((RITORNO + RITORNO_VERSO * (RITORNO_LUNGO - CALZA_R), RITORNO_VERSO, D_RITORNO), (A(SU_TUBI[1], Y_TUBI, FINE_TUBI + CALZA_R), AV, D_TUBO)),
}
# Dal capo del tubo di ferro sale davanti al cambio e lo scavalca. E' il passaggio piu' corto trovato ad almeno 9 mm da tutto, a comandi mossi: e' un'ipotesi.
STRADA_RITORNO = [A(261, -788, -250), A(275, -786, -234), A(281, -781, -215), A(286, -726, -86), A(328, -697, -23), A(413, -709, 83), A(462, -730, 149)]


def linea_acqua(nome):
    (a, u, _), (c, v, _) = CAPI[nome]
    h = CALZA_R + 3.0
    capo = lambda p, w: [p + w * h * i / 6 for i in range(6)]  # noqa: E731
    if nome == "manicotto_riscaldamento":
        mezzo = _hermite(a + u * h, u, c + v * h, v, 110.0, 3.0)
    else:
        mezzo = morbida([a + u * h, *STRADA_RITORNO, c + v * h], 45.0, 5.0)
    return capo(a, u) + mezzo + capo(c, v)[::-1]


def manicotto_acqua(nome, gonfio=0.0):
    """Gomma calzata ai due capi: dentro prende la forma del bocchettone, col bordino."""
    l, s = linea_acqua(nome), quote(nome)["spessore"]
    (_, _, d0), (_, _, d1) = CAPI[nome]
    n, h = lunghezza(l), CALZA_R
    r0, r1 = d0 / 2 + ARIA, d1 / 2 + ARIA
    st = []
    for r, da in ((r0, lambda t: t), (r1, lambda t: n - t)):
        q = [(da(t), r + (BORDINO if h - 8.2 <= t <= h - 3.8 else 0.0)) for t in (0.0, h - 9.4, h - 8.2, h - 3.8, h - 2.0, h + 3.0)]
        st += q
    k = max(8, int((n - 2 * h - 20) / 6.0))
    st += [(h + 10 + (n - 2 * h - 20) * i / k, r0 + (r1 - r0) * i / k) for i in range(k + 1)]
    st.sort()
    g = lambda d: gonfio * math.exp(-((d - (n - h - 30)) / 12.0) ** 2)  # noqa: E731
    return condotto(l, [(d, r + g(d) * 0.8, r + s + g(d)) for d, r in st], 36)


def fascette():
    """[(nome, id, centro, asse)]: quella sul termostato e' la stessa dei manicotti del radiatore."""
    out = []
    for n in CAPI:
        for k, (p, v, d) in enumerate(CAPI[n]):
            out.append((f"{'fascetta_media' if d > 20 else 'fascetta_riscaldamento'} {n} {k}", "fascetta_media" if d > 20 else "fascetta_riscaldamento", p + v * 10.5, v))
    return out


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = Vector((0, 0, 0))
    interi = ("filtro_aria", "scatola_filtro", "coperchio_filtro", "guarnizione_farfalla", "manicotto_aria", "presa_aria", "tubo_vapori_olio",
              "mezza_scatola_dx", "mezza_scatola_sx", "radiatore_riscaldamento", "tubi_riscaldamento", "riparo_tubi", "guarnizione_paratia", "sportello_miscela", "sportelli_aria",
              "ventola_abitacolo", "resistenza_ventola", "comandi_riscaldatore", "cavi_riscaldatore", "manicotto_riscaldamento", "manicotto_ritorno")
    out = [(i, i, zero, None, False) for i in interi]
    out += [(f"gancio_filtro {k}", "gancio_filtro", Vector((0, y, 0)), None, False) for k, y in enumerate(GANCI)]
    out += [(n, i, p, verso_y(v, SU if abs(v.dot(SU)) < 0.95 else IND), False) for n, i, p, v in fascette()]
    viti = [(f"vite_filtro_aria scatola {k}", "vite_filtro_aria", p, SU) for k, p in enumerate(ORECCHIE)] + [("vite_filtro_aria presa", "vite_filtro_aria", VITE_PRESA, SU)]
    viti += [("vite_spurgo_riscaldamento", "vite_spurgo_riscaldamento", SPURGO, SU), ("vite_riscaldatore tubi", "vite_riscaldatore", VITE_TUBI, AV)]
    for n, l in (("scatola", VITI_SCATOLA), ("riparo", VITI_RIPARO), ("ventola", VITI_VENTOLA), ("resistenza", VITI_RESISTENZA)):
        viti += [(f"vite_riscaldatore {n} {k}", "vite_riscaldatore", p, v) for k, (p, v) in enumerate(l)]
    return out + [(n, i, p, verso_y(v), False) for n, i, p, v in viti]


def moti():
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    return {"perni": {"miscela": list(PERNO_M), "alto": list(PERNO_ALTO), "piedi": list(PERNO_PIEDI), "ricircolo": list(PERNO_R)}, "corse": CORSE, "asse_ventola": list(ASSE_V),
            "manopole": {k: r(A(SU_MANOPOLE, y, 0)) for k, y in MANOPOLE.items()}, "giri_manopole": GIRO_MANOPOLE, "corsa_ricircolo": CURSORE[2]}


def linee():
    """Strade di aria e acqua per il gioco."""
    ym = (CASSA[2] + CASSA[3]) / 2
    prima = [A(446, -790, -640), *linea_aria()[::-1], A(552, -733, -150), A(550, -640, -130), A(552, YF, ZF)]
    dopo = [A(610, YF, ZF), A(615, -600, -60), A(600, BOCCA.y, BOCCA.z), A(-BOCCA.x - 60, BOCCA.y, BOCCA.z)]
    entra = [A(638, -513, 250), A(638, -513, 345), A(600, -513, 420), A(ASSE_V[0], -470, ASSE_V[1]), A(540, -452, 372), A(436, -452, 398), A(436, -560, 398)]
    return {"aria motore": prima + dopo, "ingresso": entra, "caldo": [A(436, ym, 400), A(RSU, ym, 430), A(RSU, ym, 520)], "freddo": [A(470, ym, 385), A(600, ym, 420), A(600, ym, 500)],
            "parabrezza": [A(640, ym, 528), A(690, ym, 528), A(760, ym, 515)], "bocchette": [A(650, ym, 530), A(658, ym, 565), A(660, ym, 650)], "piedi": [A(430, ym, 530), A(414, ym, 565), A(330, ym, 600)],
            "acqua": linea_acqua("manicotto_riscaldamento") + [A(SU_TUBI[0], Y_TUBI, 445), A(SU_TUBI[0], Y_TUBI, RZ), A(SU_TUBI[0], RY[1] - 10, RZ), A(SU_TUBI[1], RY[1] - 10, RZ), A(SU_TUBI[1], Y_TUBI, RZ), A(SU_TUBI[1], Y_TUBI, 445)] + linea_acqua("manicotto_ritorno")[::-1] + ramo_sottile()[::-1] + [INNESTO, INNESTO + DX * 14.0]}


if __name__ == "__main__":
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m, _ in sedi()]
    testo = '{\n"nota": "Scritto da blender/aria.py: non modificare a mano. mm e gradi, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti()) + ',\n"sedi": [\n  '
    testo += ",\n  ".join(json.dumps(v) for v in voci) + '\n],\n"linee": {\n  ' + ",\n  ".join(f'"{k}": {json.dumps([[round(c, 2) for c in p] for p in v])}' for k, v in linee().items()) + "\n}\n}\n"
    (DATI.parent / "aria.json").write_text(testo, encoding="utf-8")
    print("creato aria.json:", len(voci), "pezzi")
    for n, l in (("manicotto_aria", linea_aria()), ("tubo_vapori_olio", linea_vapori()), *((n, linea_acqua(n)) for n in CAPI)):
        curva = max((q - p).normalized().angle((s - q).normalized(), 0) / ((s - p).length / 2) for p, q, s in zip(l, l[1:], l[2:]))
        print(f"  {n}: {lunghezza(l):.0f} mm, curva piu' stretta {1 / max(curva, 1e-6):.0f} mm")
