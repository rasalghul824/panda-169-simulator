"""Impianto elettrico: posizioni, connettori e forme comuni. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

Ogni connettore e' una `PORTA`: punto della faccia, verso in cui si infila la spina, numero di vie. I cablaggi partono da li'.
`python3 blender/elettrico.py` scrive game/dati/elettrico.json (sedi e porte). I percorsi dei cavi li trova strumenti/percorsi_elettrici.py.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from auto import ACCIAIO, ALLUMINIO, GOMMA, NERO, PLASTICA, PUNTI, asta, b, blocco, finito, giro, meno, piastra, punto, somma, tubo  # noqa: E402,F401
from comune import DATI, curva, fondi, posa, sottrai, unisci  # noqa: E402,F401
from minuteria import ZINCO, esagono, genera, quote  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402,F401
import cambio as C  # noqa: E402
import motore as M  # noqa: E402
from mobiletto_comune import VASCHETTA_SU, VASCHETTA_Y, Z_PRESA  # noqa: E402
from alimentazione import INERZIALE, POMPA_Y, POMPA_Z, SPORGE_CONNETTORI, SU_FLANGIA, VALVOLA  # noqa: E402

V = Vector
DX, SU, DIETRO = V((0, 1, 0)), V((-1, 0, 0)), V((0, 0, 1))
SX, GIU, AVANTI = -DX, -SU, -DIETRO
MEZZERIA = PUNTI["mezzeria"]
RAME = ((0.72, 0.42, 0.25), 1.0, 0.35)
OTTONE = ((0.78, 0.62, 0.32), 1.0, 0.35)
PIOMBO = ((0.36, 0.37, 0.39), 0.9, 0.55)
GRIGIO = ((0.22, 0.23, 0.24), 0.0, 0.55)
VETRO = ((0.75, 0.78, 0.80), 0.1, 0.08)
OSSIDO = ((0.35, 0.62, 0.55), 0.0, 0.95)
BRUCIATO = ((0.06, 0.045, 0.035), 0.0, 0.95)
NASTRO = ((0.03, 0.03, 0.032), 0.0, 0.8)


class Terna:
    """Sistema locale: origine o, assi u, v e w = u x v. Le forme si danno in mm locali."""

    def __init__(self, o, u, v):
        self.o, self.u = V(o), V(u).normalized()
        self.v = (V(v) - self.u * V(v).dot(self.u)).normalized()
        self.w = self.u.cross(self.v)

    def p(self, u=0.0, v=0.0, w=0.0):
        return self.o + self.u * u + self.v * v + self.w * w

    def verso(self, d):
        return self.u * d[0] + self.v * d[1] + self.w * d[2]

    def box(self, u0, u1, v0, v1, w0, w1, smusso=1.0):
        return piastra([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], self.o + self.w * w0, self.u, self.v, w1 - w0, smusso)

    def lastra(self, contorno, w0, w1, smusso=0.6):
        return piastra(contorno, self.o + self.w * w0, self.u, self.v, w1 - w0, smusso)

    def cil(self, da, a, r, lati=32, smusso=0.3):
        return asta(self.p(*da), self.p(*a), r, lati, smusso)

    def giro(self, profilo, da=(0, 0, 0), verso=(0, 0, 1), lati=48):
        return giro(profilo, self.p(*da), self.verso(verso), lati)


def tondo(a, h, r, n=5):
    """Rettangolo di semilati a, h con gli angoli raccordati."""
    return [(sx * (a - r) + r * math.cos(t), sy * (h - r) + r * math.sin(t)) for sx, sy, k in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (math.pi / 2 * (k + i / n) for i in range(n + 1))]


def trasparente(nome, colore, alfa):
    """Vetro o plastica in cui si vede attraverso."""
    from comune import materiale
    m = materiale(nome, colore, 0.0, 0.08)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = alfa
    m.surface_render_method = "BLENDED"
    return m


# --- Connettori -------------------------------------------------------------------------------------------------------
def misure_spina(vie):
    """Semilarghezza, semialtezza e profondita' della spina volante."""
    return next(m for n, m in ((1, (3.6, 3.6, 10)), (2, (8.5, 6.5, 12)), (4, (12, 6.5, 18)), (8, (15, 9, 22)), (16, (21, 10, 24)), (99, (34, 11, 28))) if vie <= n)


def terna_porta(p, verso, largo=None):
    """w = verso della spina. largo = direzione del lato lungo."""
    w = V(verso).normalized()
    u = V(largo) if largo else (DX if abs(w.y) < 0.8 else DIETRO)
    u = (u - w * u.dot(w)).normalized()
    return Terna(p, u, w.cross(u))


SOTTO_ANTENNA = 0.95                              # spessore del tetto piu' un filo d'aria


def asse_antenna():
    """Il tetto li' sale verso dietro: la base sta dritta sulla lamiera."""
    from superfici import tetto
    return (SU - DIETRO * ((tetto(ANTENNA_Z + 5, 0.0) - tetto(ANTENNA_Z - 5, 0.0)) / 10)).normalized()


def presa(porta, lungo=8.0, gioco=1.4):
    """Bocca fissa sul pezzo: finisce sulla faccia della porta."""
    p, verso, vie, largo = PORTE[porta][:4]
    a, h, _ = misure_spina(vie)
    return terna_porta(p, verso, largo).lastra(tondo(a - gioco, h - gioco, 1.2, 3), -lungo, 0, 0.3)


def spina(porta):
    """Spina volante del cablaggio, con la sua linguetta."""
    p, verso, vie, largo = PORTE[porta][:4]
    a, h, n = misure_spina(vie)
    t = terna_porta(V(p) + V(verso).normalized() * 0.15, verso, largo)
    o = t.lastra(tondo(a, h, 1.8, 3), 0, n, 0.4)
    if vie > 1:
        fondi(o, t.box(-a * 0.35, a * 0.35, h - 0.6, h + 1.6, 1.5, n - 3, 0.3))
    return o


def ingombro(porta):
    """Gli otto angoli della spina volante, per chi stende i cavi."""
    p, verso, vie, largo = PORTE[porta][:4]
    a, h, n = misure_spina(vie)
    t = terna_porta(p, verso, largo)
    return [[round(c, 2) for c in t.p(u, v, w)] for u in (-a, a) for v in (-h, h + 1.6) for w in (0, n)]


def uscita_cavo(porta):
    """Punto e verso da cui il cavo esce dalla spina."""
    p, verso, vie, _, esce = PORTE[porta]
    v = V(verso).normalized()
    n = misure_spina(vie)[2]
    return (V(p) + v * (n - 2), v) if esce is None else (V(p) + v * n / 2, V(esce).normalized())


# --- Dove stanno i pezzi ----------------------------------------------------------------------------------------------
QB = quote("batteria")
BATTERIA = Terna(V((-305.0, -891.5, -49.0)), SX, AVANTI)       # w = giu'; origine al centro del fondo. A sinistra, sopra il cambio
POLO_P = BATTERIA.p(QB["lunghezza"] / 2 - 24, QB["larghezza"] / 2 - 30, -QB["altezza"] + 18)
POLO_N = BATTERIA.p(-QB["lunghezza"] / 2 + 24, QB["larghezza"] / 2 - 30, -QB["altezza"] + 18)
B1 = Terna(V((-405.0, -855.0, -257.0)), DX, AVANTI)            # w = su; scatola fusibili davanti alla batteria
M10 = Terna(V((-400.0, -455.0, 262.0)), SX, SU)                # w = avanti (contro la paratia)
M1 = Terna(V((-400.0, -1250.0, 400.0)), SX, SU)                # w = avanti
E50 = Terna(V((-770.0, -988.0, 618.0)), SX, SU)                # w = avanti
PIANTONE = (punto("volante") - punto("piantone_basso")).normalized()
_lato = PIANTONE.cross(SU).normalized()
LATO = _lato if _lato.y > 0 else -_lato
H5 = Terna(punto("volante") - PIANTONE * 88.0, LATO, PIANTONE.cross(LATO))      # w = PIANTONE
H1 = Terna(punto("volante") - PIANTONE * 185.0, PIANTONE, LATO)
MOTORE = punto("motore")


def dal_motore(u, y, z):
    return V((-u, y, z)) + MOTORE


K36 = Terna(M.K36 + MOTORE, DX, DIETRO)                         # base sulla borchia del termostato
K36_VERSO = M.K36_VERSO
K43 = Terna(M.K43 + MOTORE, DX, AVANTI)                         # w = su, sopra il polmone
K56 = Terna(M.raddrizza(V((-460.1, -676.0, -25.0)) - MOTORE) + MOTORE, SU, M.raddrizza_verso(DIETRO))      # w = indietro, sull'alberino della farfalla; la spina guarda in basso
N74 = Terna(M.N74 + MOTORE, M.raddrizza_verso(DX), M.raddrizza_verso(SU))      # w = verso il cambio
K30 = Terna(M.K30 + MOTORE, DX, SU)
K50 = Terna(M.K50 + MOTORE, DX, SU)
I20 = Terna(C.I20 + MOTORE, SX, SU)                             # w = avanti
I30 = Terna(V((-500.0, -895.0, 438.0)), DX, SU)                # w = indietro, dal braccio del pedale
I40 = Terna(V((-12.0, -698.0, 1230.0)), DX, DIETRO)
K72 = Terna(V((-60.0, -16.0, 2250.0)), SU, DIETRO)
F11 = Terna(V((-430.0, -75.0, -560.0)), SX, SU)                # w = avanti; il faro destro
F31 = Terna(V((-790.0, 20.0, 2740.0)), DX, SU)                 # w = indietro; il fanale destro
N30 = Terna(V((-240.0, -1130.0, -520.0)), SX, SU)
N15 = Terna(V((-790.0, -678.0, 222.0)) + V((-0.5896 * -72.0 - 0.8077 * -96.0, -286.0, 0.8077 * -72.0 - 0.5896 * -96.0)), SX, V((-0.8077, 0, -0.5896)))      # u = sinistra, v = verso il vetro; stesso posto di MANOVELLA e W_MOTORE in blender/tergi.py
N22 = Terna(V((-90.0, 5.0, -500.0)), DX, DIETRO)
# Comandi sulla faccia della plancia: w = verso chi guida. Tutti sulla consolle centrale (CONSOLLE in blender/plancia.py), posti misurati in foto.
H42 = Terna(V((-484.0, MEZZERIA - 93.0, 745.0)), DX, SU)      # alzacristallo di chi guida, in fondo alla consolle; H43, del passeggero, e' lo specchio
H43 = Terna(V((-484.0, MEZZERIA + 93.0, 745.0)), DX, SU)
F21 = Terna(V((-520.0, 109.55, 275.0)), DIETRO, SU)           # w = verso il motore; freccia laterale destra, sulla pelle del parafango (`fianco` in blender/carrozzeria.py)
F31_FRECCIA = 31.0                                              # altezza della freccia nel fanale, dal suo centro
F11_FRECCIA = Terna(V((-568.0, 20.0, -468.0)), DX, SU)       # w = indietro; freccia davanti, dietro lo schermo arancione del faro
H90 = Terna(V((-649.0, MEZZERIA, 733.0)), DX, SU)               # mostrina dei pulsanti, tra le due bocchette centrali
# Luci interne. G10: sotto il cielo, w = giu'. G40: sul fianco sinistro del bagagliaio, w = verso il centro (superfici in blender/superfici.py).
G10 = Terna(V((-1258.2, MEZZERIA, 1040.0)), DX, V((-0.0938, 0, 1.0)))
G40 = Terna(V((-660.0, -1380.4, 2470.0)), SU, V((0, 0.05, 1.0)))
# Presa accendisigari, in piedi nella mostrina davanti alla torretta della leva (nel disegno Fiat 7040L20 sta davanti al freno a mano). w = su, v = avanti; w = 0 = faccia della mostrina.
P50 = Terna(V((-(VASCHETTA_SU[1] + 3.0), sum(VASCHETTA_Y) / 2, Z_PRESA)), DX, AVANTI)
# Radio (E3510): spine dietro la radio, che sta nella sede di blender/plancia.py; antenna sul tetto, davanti alla prima centina.
Z_AUTORADIO = 565.4                                              # fondo della cassa
ANTENNA_Z = 920.0
# Airbag (E7030). M60 sul tunnel, sotto il riscaldatore; H75 nel fianco destro del cassetto, w = verso la porta.
M60 = (116.0, 466.0, 562.0, -776.0, -622.0)                   # su della base, z0, z1, y0, y1
DADI_M60 = [(478.0, -782.5), (550.0, -782.5), (514.0, -615.5)]  # z, y
H75 = Terna(V((-552.0, -53.0, 622.0)), SU, DIETRO)
MASSE = {"C50": (V((-117.2, -704.0, 582.0)), SU, DIETRO), "C3": (V((-250.0, 2 * MEZZERIA + 40.0, -420.0)), SU), "C2": (V((-262.0, -985.0, 60.0)), SU), "C60": (V((-470.0, -330.0, 300.0)), AVANTI),
         "C15": (V((-330.0, -1370.0, 420.0)), DIETRO), "C16": (V((-470.0, -300.0, 320.0)), DIETRO), "C11": (V((-130.0, -150.9, -400.0)), DX), "C20": (V((-160.0, 19.5, 375.0)), SX), "C30": (V((-20.0, -1330.0, 1900.0)), SU)}

# punto della faccia, verso, vie, lato lungo, verso del cavo (None = dritto)
PORTE = {
    # Pezzi gia' esistenti: motore, ABS, piantone.
    **{f"N70 {i + 1}": (V((-371.2, y, -81.0)), DX, 2, DIETRO, V((0, 0.0, 1))) for i, y in enumerate(sorted((-619.4, -577.4, -463.4, -421.4), reverse=True))},
    "A30": (V((-401.0, -754.2, -149.0)), SX, 4, SU, None),
    "K46": (V((-101.5, -311.0, -42.8)), DIETRO, 2, DX, None),
    "K47": (V((-500.0, -618.0, -187.2)), AVANTI, 3, DX, None),
    "K17": (V((-303.4, -555.0, -458.4)), AVANTI, 4, DX, SU),
    "A10 D": (V((-66.0, -430.2, -331.0)), SX, 2, DIETRO, GIU),
    "A20 50": (V((-167.0, -595.8, 3.5)), DX, 1, None, None),
    "M50": (V((-316.0, -1136.3, -129.0)), SX, 26, SU, None),
    "M86": (H1.o + PIANTONE * (328.3 - 375.0) + LATO * 58.96 - PIANTONE.cross(LATO) * 49.35, LATO, 8, PIANTONE, None),
    "K70 dx": (V((-352.7, -234.4, 109.0)), V((-0.3, -0.95, 0)), 2, DIETRO, None),
    "K70 sx": (V((-352.0, 2 * MEZZERIA + 234.4, 109.0)), V((-0.3, 0.95, 0)), 2, DIETRO, None),
    # Pezzi dell'alimentazione: pompa, valvola dei vapori, interruttore inerziale.
    "N40": (V((-(SU_FLANGIA + 4 + SPORGE_CONNETTORI), POMPA_Y + 26, POMPA_Z + 14)), SU, 4, DX, None),
    "L10": (V((VALVOLA.x + 6, VALVOLA.y, VALVOLA.z + 25)), DIETRO, 2, SU, None),
    "I50": (V((INERZIALE.x, INERZIALE.y, INERZIALE.z - 26)), AVANTI, 3, DX, None),
    # Pezzi nuovi.
    "B1 X": (B1.p(-52, 0, -14.2), GIU, 26, DIETRO, None),
    "B1 Y": (B1.p(-18, 0, -14.2), GIU, 26, DIETRO, None),
    "M10 A": (M10.p(-38, 0, 34.2), AVANTI, 26, SU, None),
    "M10 B": (M10.p(38, 0, 34.2), AVANTI, 26, SU, None),
    "M1 A": (M1.p(-48, 10, 26.2), AVANTI, 26, SU, None),
    "M1 C": (M1.p(24, 10, 26.2), AVANTI, 26, SU, None),
    "E50": (E50.p(0, -10, 34.2), AVANTI, 12, DX, None),
    "H1": (H1.p(-14, 78.2, 0), LATO, 6, PIANTONE, None),
    "H5": (H5.p(0, -38.2, -4), -H5.v, 12, LATO, None),
    "K36": (K36.o + K36_VERSO * 40.2, K36_VERSO, 2, DX, None),
    "K43": (K43.p(22.2, 0, 13), DX, 4, DIETRO, None),
    "K56": (K56.p(-30.2, 0, 11), GIU, 3, DX, None),
    "N74": (N74.p(0, 0, 42.2), SX, 4, DIETRO, None),
    "K30": (K30.p(0, 0, 40.2), DIETRO, 1, None, None),
    "K50": (K50.p(0, 14.2 + 14, 9), SU, 2, DX, None),
    "I20": (I20.p(0, 0, 36.2), AVANTI, 2, DX, None),
    "I30": (I30.p(0, 0, 44.2), DIETRO, 2, DX, None),
    "I40": (I40.p(0, 0, 0) + V((22.2, 0, -9.2)), AVANTI, 1, None, None),
    "K72 dx": (K72.o + V((-14, -22.2, 0)), SX, 2, DIETRO, None),
    "K72 sx": (V((K72.o.x - 14, 2 * MEZZERIA - (K72.o.y - 22.2), K72.o.z)), DX, 2, DIETRO, None),
    "F11 a": (F11.p(0, 0, -72.2), DIETRO, 3, DX, None),
    "F11 b": (F11.p(80, 45, -44.2), DIETRO, 2, DX, None),
    "N30": (N30.p(0, 34.2, -14), SU, 2, DX, None),
    "N15": (N15.p(82.2, 0, 0), SX, 4, N15.v, None),
    "N22": (V((-122.2, 5.0, -500.0)), SU, 2, DX, None),
    "F31": (F31.p(0, -30, -40.2), AVANTI, 6, SU, None),
    "N12": (V((-245.0, -523.0, -484.0)), DIETRO, 4, DX, None),      # blocchetto sul telaio dell'elettroventola
    # Ventola dell'abitacolo, sua resistenza e selettore sui comandi (blender/aria.py).
    "N85": (V((-646.0, -388.95, 445.0)), DX, 2, DIETRO, None),
    "O30": (V((-432.0, -392.95, 398.0)), DX, 4, SU, None),
    "H80": (V((-511.8, -608.0, 725.0)), GIU, 5, DX, None),
    # Fendinebbia: la presa sporge dietro il faretto (blender/parti/fendinebbia.py).
    "F16": (V((-49.0, -220.0, -621.9)), DIETRO, 2, DX, None),
    "B1 Z": (B1.p(16, 0, -14.2), GIU, 4, DIETRO, None),
    # Porte: comandi sulla plancia, body computer e innesti ai piedi dei montanti (blender/parti/cablaggio_porta_*.py).
    "M1 M": (M1.p(-12, 10, 26.2), AVANTI, 26, SU, None),
    "H42": (H42.p(0, 0, -17.2), -H42.w, 4, SU, GIU),
    "H43": (H43.p(0, 0, -17.2), -H43.w, 4, SU, GIU),
    "H90": (H90.p(0, -29.2, -13), GIU, 4, DX, AVANTI),
    "D31": (V((-75.0, 7.8, 375.0)), SX, 8, DIETRO, None),
    "D36": (V((-230.0, 45.0, 1374.2)), DIETRO, 4, SU, None),
    # Frecce laterali e portellone. PTL e' una sigla nostra: l'innesto sotto il tetto (INNESTO_P in blender/portellone_comune.py).
    "M1 F": (M1.p(-30, -43, 26.2), AVANTI, 16, DX, None),
    "F21": (F21.p(0, 0, 36.2), F21.w, 2, DIETRO, None),
    "PTL": (V((-1150.0, MEZZERIA - 566.0, 2556.0)), GIU, 16, DIETRO, None),
    "G10": (G10.p(-42.2, 0, -12.0), -G10.u, 4, DIETRO, None),
    "G40": (G40.p(-18.2, 0, 9.5), GIU, 2, DIETRO, None),
    # Airbag: due spine della centralina, body computer (F50 e presa di diagnosi), quadro, contatto a spirale, modulo, interruttore, arrotolatori.
    "M60 A": (V((-(M60[0] + 18.0), -738.0, M60[1] - 0.2)), AVANTI, 24, DX, None),
    "M60 B": (V((-(M60[0] + 18.0), -660.0, M60[1] - 0.2)), AVANTI, 24, DX, None),
    "M1 G": (M1.p(35, -43, 26.2), AVANTI, 6, DX, None),
    "E50 B": (E50.p(62, -10, 34.2), AVANTI, 4, DX, None),
    "D110": (H5.p(36, -38.2, -4), -H5.v, 2, LATO, None),
    "M94": (V((-746.0, MEZZERIA - 20.0, Z_AUTORADIO - 0.2)), AVANTI, 16, DX, None),
    "M94 C": (V((-748.0, MEZZERIA + 32.0, Z_AUTORADIO - 0.2)), AVANTI, 1, None, None),
    "P25": (V((-1258.5, MEZZERIA + 48.0, ANTENNA_Z)), DX, 1, None, None),
    "Q11": (V((-660.0, -234.6, 646.0)), DX, 2, DIETRO, None),
    "H75": (V((-552.0, -31.0, 622.0)), DX, 2, SU, None),
    "Q21": (V((-91.8, 9.5, 1318.0)), GIU, 2, DIETRO, None),
    "P50": (P50.p(0, 15.2, -50.0), AVANTI, 3, DX, None),
    "K18": (M.SPINA_VALLE + MOTORE, M.SPINA_VALLE_VERSO, 4, DX, None),      # sonda a valle, in fondo al suo cavo
}
for _n, _s in (("F11 a", "F10 a"), ("F11 b", "F10 b"), ("F31", "F30"), ("F16", "F15"), ("D31", "D30"), ("D36", "D35"), ("F21", "F20"), ("Q21", "Q20")):   # il lato sinistro e' lo specchio
    _p, _v, _k, _l, _e = PORTE[_n]
    PORTE[_s] = (V((_p.x, 2 * MEZZERIA - _p.y, _p.z)), V((_v[0], -_v[1], _v[2])), _k, _l, _e)

# --- Fusibili e rele' ---------------------------------------------------------------------------------------------------
FILE_MINI = ["F10", "F11", "F14", "F16", "F17", "F18", "F19", "F22", "F23", "F24", "F30", "F42", "F44", "F08"]
MAXI = ["F01", "F04", "F05", "F06", "F07"]
RELE = ["T02", "T03", "T05", "T06", "T07", "T08", "T09", "T14"]
FILE_PLANCIA = ["F12", "F13", "F31", "F35", "F37", "F38", "F39", "F40", "F43", "F47", "F48", "F49", "F50", "F51", "F52", "F53"]
# Ampere dal manuale Fiat; il libretto del 2007 ha F12 e F13 da 7,5 e chiama F85 e F87 gli ultimi due della prima fila.
AMPERE = {"F01": 70, "F04": 60, "F05": 60, "F06": 30, "F07": 40, "F08": 30, "F10": 15, "F11": 15, "F12": 10, "F13": 10, "F14": 15, "F16": 7.5, "F17": 10, "F18": 7.5, "F19": 7.5, "F22": 20, "F23": 20, "F24": 10, "F30": 15,
          "F31": 5, "F35": 7.5, "F37": 10, "F38": 20, "F39": 10, "F40": 30, "F42": 7.5, "F43": 30, "F44": 20, "F47": 20, "F48": 20, "F49": 7.5, "F50": 7.5, "F51": 5, "F52": 15, "F53": 15}
FACCIA_B1, FACCIA_M1 = 30.0, -26.0   # piano dove si infilano i fusibili


def sede_fusibile(nome):
    """Punto della faccia e base (colonne x, y, z del pezzo; +Y = fuori dalla sede, X = lato lungo)."""
    if nome in FILE_MINI:
        i = FILE_MINI.index(nome)
        return B1.p(-66 + 13.0 * (i % 7), 34 - 22.0 * (i // 7), FACCIA_B1), (B1.v, B1.w, B1.v.cross(B1.w))
    if nome in MAXI:
        return B1.p(-64 + 17.0 * MAXI.index(nome), -26, FACCIA_B1), (B1.v, B1.w, B1.v.cross(B1.w))
    if nome in RELE:
        i = RELE.index(nome)
        return B1.p(36.2 + 24.4 * (i % 2), 28 - 17.0 * (i // 2), FACCIA_B1), (B1.v, B1.w, B1.v.cross(B1.w))
    i = FILE_PLANCIA.index(nome)
    fuori = -M1.w
    return M1.p(-52 + 15.0 * (i % 8), -28 - 22.0 * (i // 8), FACCIA_M1), (M1.v, fuori, M1.v.cross(fuori))


# Presa di diagnosi R10, sotto la scatola dei fusibili della plancia: il manuale la mette in quella scatola, in basso sul montante sinistro.
R10 = Terna(M1.p(0, -82.0, -2.0), M1.u, M1.v)     # w = avanti; chi guida la vede da -w


def sedi():
    """[(nome, id, posizione, base, specchiato)]. base None = gia' in sede."""
    zero = V((0, 0, 0))
    in_sede = ["batteria", "vaschetta_batteria", "morsetto_positivo", "morsetto_negativo", "cavo_positivo", "cavo_alternatore", "cavo_massa", "centralina_vano_motore", "centralina_motore", "body_computer", "presa_diagnosi", "quadro_strumenti",
               "blocchetto_accensione", "devioguida", "sensore_temperatura", "sensore_pressione", "pressostato_olio", "sensore_detonazione", "sensore_farfalla", "attuatore_minimo", "interruttore_retromarcia", "interruttore_stop",
               "interruttore_freno_mano", "clacson", "motorino_tergicristallo", "pompa_lavavetri",
               "cablaggio_motore", "cablaggio_anteriore", "cablaggio_plancia", "cablaggio_posteriore",
               "cablaggio_fendinebbia", "cablaggio_porte", "cablaggio_frecce", "pulsantiera_plancia", "cablaggio_airbag", "centralina_airbag", "interruttore_airbag", "autoradio", "antenna", "cavo_antenna"]
    out = [(i, i, zero, None, False) for i in in_sede]
    for i in ("faro_ant", "lampada_h4", "fanale_post", "sensore_abs_post", "freccia_laterale"):
        out += [(f"{i} destro", i, zero, None, False), (f"{i} sinistro", i, zero, None, True)]
    out += [(f"interruttore_alzacristallo {n}", "interruttore_alzacristallo", t.o, (t.u, t.v, t.w), False) for n, t in (("guida", H42), ("passeggero", H43))]
    # Lampade delle frecce: +Y del pezzo = verso il bulbo.
    fondo = quote("fanale_post")["profondita"] / 2 - 11.0
    for i, p, v in (("lampada_py21w davanti", F11_FRECCIA.o, AVANTI), ("lampada_py21w dietro", F31.p(0, F31_FRECCIA, -fondo + 0.05), DIETRO), ("lampada_wy5w", F21.p(0, 0, 25.0), -F21.w)):
        x = SU
        base = (x, V(v), x.cross(V(v)))
        out += [(f"{i} {n}", i.split()[0], p, base, s) for n, s in (("destra", False), ("sinistra", True))]
    # P21W trasparenti: retronebbia solo nel fanale sinistro, retromarcia in quello destro.
    z = -fondo + 0.05
    out += [(f"lampada_p21w {n}", "lampada_p21w", F31.p(u, v, z), (SU, DIETRO, SU.cross(DIETRO)), s) for n, u, v, s in (("retronebbia", 0, -108, True), ("retromarcia", 28, -25, False))]
    from superfici import tetto, verso_y
    n = asse_antenna()
    out += [("dado_antenna", "dado_antenna", V((-tetto(ANTENNA_Z, 0.0), MEZZERIA, ANTENNA_Z)) - n * SOTTO_ANTENNA, verso_y(n), False)]
    out += [(f"dado_airbag {k}", "dado_airbag", V((-(M60[0] + 3.1), y, z)), (V((0, 0, -1)), SU * -1.0, V((0, 0, -1)).cross(SU * -1.0)), False) for k, (z, y) in enumerate(DADI_M60)]
    for n in FILE_MINI + FILE_PLANCIA:
        out.append((f"fusibile {n}", "fusibile", *sede_fusibile(n), False))
    out += [(f"fusibile {n}", "maxifusibile", *sede_fusibile(n), False) for n in MAXI]
    return out + [(f"rele {n}", "rele", *sede_fusibile(n), False) for n in RELE]


def tratti(cablaggio):
    """Percorso di un cablaggio, scritto da strumenti/percorsi_elettrici.py."""
    return json.loads((DATI.parent / "percorsi_elettrici.json").read_text(encoding="utf-8"))["cablaggi"][cablaggio]


def fascio(id_, variante="nuovo", rovinato=None):
    """Modello di un cablaggio: un solido chiuso per tratto, piu' le spine."""
    c, voci = tratti(id_), []
    for t in c["tratti"]:
        voci.append((tubo([V(p) for p in t["punti"]], t["raggio"], 14 if t["raggio"] > 4 else 10), t["nome"], NASTRO if t["fili"] > 2 else GRIGIO))
    spine = [spina(p) for p in c["porte"]]
    voci.append((unisci(spine, "spine"), "spine", ((0.10, 0.10, 0.11), 0.0, 0.5)))
    if c["masse"]:
        voci.append((unisci([occhiello(*MASSE[m]) for m in c["masse"]], "occhielli"), "occhielli", ((0.62, 0.62, 0.60), 1.0, 0.35)))
    return voci


def terna_anello(p, verso, via):
    """w = asse della vite, u = dove parte il cavo."""
    return Terna(p, via, V(verso).cross(V(via)))


def anello(p, verso, via, r, grosso, dado):
    """Capocorda infilato su un perno di raggio r. dado = spessore del dado sopra, 0 se lo stringe quello del cavo dopo."""
    t = terna_anello(p, verso, via)
    o = t.cil((0, 0, 0), (0, 0, 2.0), r + 4.0, 32, 0.2)
    fondi(o, t.box(0, r + 14, -3.4, 3.4, 0.15, 1.85, 0.2))
    fondi(o, t.cil((r + 9, 0, grosso + 1.2), (r + 19, 0, grosso + 1.2), grosso + 0.8, 24, 0.3))
    if dado:
        fondi(o, giro([(0, 1.0), (r * 1.95, 1.0), (r * 1.95, 2 + dado), (0, 2 + dado)], t.o, t.w, 6))
    sottrai(o, t.cil((0, 0, -5), (0, 0, 40), r + 0.12, 32, 0))
    return o


# Capicorda dei cavi grossi: perno, asse, direzione del cavo, raggio del perno, raggio del cavo, dado.
CAPICORDA = {
    "contatto": (V((-177.0, -595.8, -7.0)), DX, SU, 4.0, 5.5, 0),
    "contatto alternatore": (V((-177.0, -593.7, -7.0)), DX, V((-0.6, 0, -0.8)), 4.0, 4.5, 4),
    "B+": (V((-95.7, -423.2, -348.6)), SX, SU, 3.9, 4.5, 4),
    "B1 +": (B1.p(-75.15, 27, 14), SX, GIU, 4.0, 5.5, 4),
}
DAI_POLI = {"+": (POLO_P, QB["polo_positivo"]), "-": (POLO_N, QB["polo_negativo"])}


def capo(nome):
    """Punto e verso di partenza di un cavo grosso."""
    if nome in DAI_POLI:
        p, d = DAI_POLI[nome]
        return p + SU * 9.3 + AVANTI * (d / 2 + 5.1), AVANTI
    p, verso, via, r, grosso, _ = CAPICORDA[nome]
    t = terna_anello(p, verso, via)
    return t.p(r + 18, 0, grosso + 1.2), t.u


def cavo_grosso(id_):
    """Cavo di batteria o alternatore: tratti, capicorda e boccole verso i morsetti."""
    c = tratti(id_)
    colore = {"cavo_positivo": ((0.45, 0.02, 0.02), 0, 0.5), "cavo_alternatore": ((0.35, 0.03, 0.03), 0, 0.5)}.get(id_, NASTRO)
    voci = [(tubo([V(p) for p in t["punti"]], t["raggio"], 18), t["nome"], colore) for t in c["tratti"]]
    capi = [anello(*CAPICORDA[k]) for k in (c["sorgente"], *c["strade"]) if k in CAPICORDA]
    for k in DAI_POLI:
        if k == c["sorgente"]:
            p, v = capo(k)
            capi.append(asta(p, p + v * 9, 7.2, 24, 0.4))
    capi += [occhiello(*MASSE[m]) for m in c["masse"]]
    return voci + [(unisci(capi, "occhielli"), "occhielli", RAME)]


def occhiello(p, verso, largo=None, r=4.2):
    """Capocorda ad anello stretto da una vite: il cavo arriva di lato."""
    t = terna_porta(p, verso, largo)
    o = t.cil((0, 0, 0), (0, 0, 2.0), r + 4.5, 32, 0.2)
    fondi(o, t.cil((0, 0, 1.0), (0, 0, 7.0), r + 2.6, 6, 0.4))
    fondi(o, t.box(-3.2, 3.2, 0, r + 14, 0.15, 1.85, 0.2))
    fondi(o, t.cil((0, r + 8, 3.0), (0, r + 18, 3.0), 3.4, 20, 0.3))
    return o


def capo_massa(m):
    """Punto e verso da cui il filo esce dall'occhiello."""
    t = terna_porta(*MASSE[m])
    return t.p(0, 4.2 + 17, 3.0), t.v


if __name__ == "__main__":
    r = lambda p: [round(c, 3) for c in p]  # noqa: E731
    voci = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]}), **({"specchio": True} if s else {}), **({"ampere": AMPERE[n[-3:]]} if n[-3:] in AMPERE else {})} for n, i, p, m, s in sedi()]
    porte = {n: {"p": r(p), "verso": [round(c, 5) for c in V(v).normalized()], "vie": k, "spina": ingombro(n), "cavo": [r(c) for c in uscita_cavo(n)]} for n, (p, v, k, _, _) in PORTE.items()}
    masse = {n: {"p": r(p), "cavo": [r(c) for c in capo_massa(n)]} for n, (p, *_) in MASSE.items()}
    capi = {n: [r(c) for c in capo(n)] for n in (*CAPICORDA, *DAI_POLI)}
    testo = '{\n"nota": "Scritto da blender/elettrico.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"poli": ' + json.dumps({"+": r(POLO_P), "-": r(POLO_N)})
    for titolo, d in (("porte", porte), ("masse", masse), ("capi", capi)):
        testo += f',\n"{titolo}": {{\n  ' + ",\n  ".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in d.items()) + "\n}"
    testo += ',\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "elettrico.json").write_text(testo, encoding="utf-8")
    print("creato elettrico.json:", len(voci), "pezzi,", len(porte), "connettori")
