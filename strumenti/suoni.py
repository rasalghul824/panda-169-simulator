"""Suoni dell'auto, tutti calcolati: niente registrazioni. Scrive game/suoni/*.ogg, poi lanciare l'import di Godot.

Uso: python3 strumenti/suoni.py [nome ...]
Ogni giro e' chiuso: la fine si attacca all'inizio (convoluzioni circolari, rumore filtrato in frequenza).
I ritmi sono quelli veri (scoppi, giri della ruota); il timbro e' ricostruito a orecchio di progettista, non misurato sulla Panda.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

HZ = 32000
QUI = Path(__file__).resolve().parent.parent / "game/suoni"
CIRC = np.pi * 0.578  # m, gomma 155/80 R13 da catalogo
ORDINE = [1, 3, 4, 2]


def caso(seme):
    return np.random.default_rng(seme)


def colpi(n, tempi, forze):
    """Treno di impulsi su un anello di n campioni."""
    x = np.zeros(n)
    for t, a in zip(tempi, forze):
        p = (t * HZ) % n
        i = int(p)
        x[i % n] += a * (1 - p + i)
        x[(i + 1) % n] += a * (p - i)
    return x


def suona(x, risposta):
    """Convoluzione circolare."""
    n = len(x)
    r = np.zeros(n)
    for i in range(0, len(risposta), n):
        pezzo = risposta[i:i + n]
        r[:len(pezzo)] += pezzo
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(r), n)


def campana(modi, dura):
    """Risposta di un pezzo che vibra: [(Hz, smorzamento 1/s, forza)]."""
    t = np.arange(int(dura * HZ)) / HZ
    return sum(a * np.exp(-s * t) * np.sin(2 * np.pi * f * t) for f, s, a in modi)


def soffio(n, seme, basso, alto, pende=0.0):
    """Rumore tra due frequenze, bordi dolci, gia' chiuso ad anello."""
    f = np.fft.rfftfreq(n, 1 / HZ)
    s = np.fft.rfft(caso(seme).standard_normal(n))
    g = 1 / (1 + (basso / np.maximum(f, 1)) ** 6) / (1 + (f / alto) ** 6)
    x = np.fft.irfft(s * np.sqrt(g) * (np.maximum(f, 20) / 1000) ** pende, n)
    return x / np.sqrt(np.mean(x**2))


def rumore_colpo(seme, dura, smorza, basso, alto):
    n = int(dura * HZ)
    return soffio(n, seme, basso, alto) * np.exp(-smorza * np.arange(n) / HZ)


def onda(n, cicli, fasi=0.0):
    """Seno con un numero intero di cicli nell'anello."""
    return np.sin(2 * np.pi * round(cicli) * np.arange(n) / n + fasi)


def pari(x, rms, tetto=0.92):
    x = x - x.mean()
    x = x * rms / np.sqrt(np.mean(x**2))
    return np.tanh(x / tetto) * tetto if np.abs(x).max() > tetto else x


# --- motore ---------------------------------------------------------------------------------------------------------

def scoppi(giri, cicli, morti=(), balla=0.02, seme=1):
    """Istanti e forze degli scoppi: uno ogni mezzo giro, ordine 1-3-4-2. Un cilindro morto comprime e basta."""
    c, mezzo = caso(seme), 30.0 / giri
    fissa = {n: 1 + 0.05 * k for n, k in zip(ORDINE, (0.6, -0.8, 0.9, -0.5))}
    t, a = [], []
    for i in range(4 * cicli):
        n = ORDINE[i % 4]
        t.append(i * mezzo + c.normal(0, balla * mezzo * 0.3))
        a.append((0.05 if n in morti else fissa[n]) * (1 + c.normal(0, balla * 2)))
    return t, a, int(round(4 * cicli * mezzo * HZ))


def motore(giri, morti=(), balla=0.03, seme=1):
    cicli = max(8, int(round(4.0 * giri / 120)))
    t, a, n = scoppi(giri, cicli, morti, balla, seme)
    alto = giri > 1800
    x = colpi(n, t, a)
    # scarico: colpo di pressione nel tubo, che risuona
    tubo = campana([(62, 26, 1.0), (118, 34, 0.75), (187, 48, 0.5), (292, 70, 0.3), (455, 100, 0.16)], 0.25)
    scarico = suona(x, tubo)
    sbuffo = suona(x, rumore_colpo(3, 0.05, 90, 150, 1400)) * 0.10
    # il blocco: scoppi e valvole sentiti attraverso il ferro
    blocco = suona(x, campana([(640, 210, 0.5), (1130, 300, 0.35), (1720, 420, 0.22)], 0.05)) * (0.5 if alto else 0.32)
    c, mezzo = caso(seme + 5), 30.0 / giri
    valvole = colpi(n, [(i / 2 + 0.31 * (i % 2)) * mezzo + c.normal(0, 0.0004) for i in range(8 * cicli)], c.uniform(0.6, 1.0, 8 * cicli))
    valvole = suona(valvole, campana([(2300, 700, 0.6), (3900, 900, 0.5), (6100, 1300, 0.25)], 0.02)) * 0.10
    # aspirazione: soffio che pulsa a ogni mezzo giro
    polso = 1 + 0.6 * onda(n, 4 * cicli, 0.7)
    aria = soffio(n, seme + 9, 250, 1500, -0.3) * polso * (0.12 if alto else 0.045)
    cinghie = (onda(n, 41 * cicli) * 0.4 + onda(n, 2 * 23 * cicli) * 0.3) * (0.035 if alto else 0.012)
    forza = 1.0 / np.sqrt(np.mean(scarico**2))
    y = (scarico + sbuffo) * forza + (blocco + valvole) * forza * 0.8 + aria + cinghie
    if morti:  # il motore zoppo scuote l'auto: rimbombo a mezzo ordine
        y += onda(n, cicli * (1 if len(morti) == 1 else 2)) * 0.5
    return pari(y, 0.16)


def gira_motorino(giri, dura, comprime=1.0, fischio=1.0, fade=True):
    """Motorino: ingranaggio che ulula, frenato da ogni compressione."""
    n = int(dura * HZ)
    t = np.arange(n) / HZ
    sale = 1 - np.exp(-t * 14) if fade else 1.0
    comp = giri / 60 * 2  # compressioni al secondo
    freno = 1 - 0.20 * comprime * (0.5 + 0.5 * np.cos(2 * np.pi * comp * t)) ** 2
    f = giri / 60 * 110 * sale * freno  # 110 denti di corona: stimati
    fase = 2 * np.pi * np.cumsum(f) / HZ
    y = np.sin(fase) * 0.5 + np.sin(2 * fase) * 0.3 + np.sin(3 * fase + 1) * 0.18 + 0.12 * np.sin(5 * fase)
    y *= fischio * (0.7 + 0.5 * comprime * (1 - freno) * 5)
    y += soffio(n, 21, 200, 2500, -0.3) * 0.22 * (0.6 + 0.6 * np.cos(2 * np.pi * comp * t) ** 2)
    y += np.sin(2 * np.pi * comp * t) * 0.35 * comprime
    if fade:
        y *= np.minimum(1, t * 60) * np.minimum(1, (dura - t) * 25)
    return y


def clac(seme=2, forza=1.0):
    n = int(0.3 * HZ)
    x = np.zeros(n)
    x[20] = 1
    return forza * (suona(x, campana([(190, 38, 1), (820, 90, 0.6), (2100, 180, 0.4)], 0.28)) + rumore_colpo(seme, 0.3, 90, 300, 5000) * 0.35)


def unisci(*pezzi):
    """[(inizio in s, onda)]"""
    n = max(int(t * HZ) + len(x) for t, x in pezzi)
    y = np.zeros(n)
    for t, x in pezzi:
        i = int(t * HZ)
        y[i:i + len(x)] += x
    return y


def parte():
    """Il motore prende: sale a 1300 e scende verso il minimo."""
    dura, t, tempi, forze = 1.9, 0.0, [], []
    c = caso(8)
    while t < dura:
        giri = 820 + 560 * np.exp(-((t - 0.35) / 0.45) ** 2) - 420 * np.exp(-t * 14)
        tempi.append(t)
        forze.append(min(1.0, 0.5 + t * 2) * (1.2 - 0.12 * t) * (1 + c.normal(0, 0.06)))
        t += 30 / giri
    n = int((dura + 0.3) * HZ)
    x = colpi(n, tempi, forze)
    y = suona(x, campana([(62, 26, 1.0), (118, 34, 0.75), (187, 48, 0.5), (292, 70, 0.3), (455, 100, 0.16)], 0.25))
    y += suona(x, rumore_colpo(3, 0.05, 90, 150, 1400)) * 0.12
    y = y / np.abs(y).max()
    return y * np.minimum(1, (np.arange(n)[::-1] / HZ) / 0.35)


# --- giri di ruota --------------------------------------------------------------------------------------------------

def anello_ruota(kmh, dura):
    """(campioni, giri di ruota interi)"""
    al_secondo = kmh / 3.6 / CIRC
    giri = max(2, round(dura * al_secondo))
    return int(round(giri / al_secondo * HZ)), giri


def cuscinetto():
    n, g = anello_ruota(60, 4.0)
    # sfere che passano su una pista rovinata: circa 6 per giro (14 sfere, stimato), piu' il rombo
    sfere = colpi(n, [(i + 0.12 * np.sin(i)) * n / HZ / (6 * g) for i in range(6 * g)], caso(4).uniform(0.5, 1.0, 6 * g))
    y = suona(sfere, campana([(105, 30, 1.0), (172, 45, 0.8), (260, 60, 0.6), (410, 90, 0.35)], 0.2))
    y /= np.sqrt(np.mean(y**2))
    rombo = soffio(n, 5, 70, 330, -0.4) * (1 + 0.45 * onda(n, g))
    return pari(y * 0.7 + rombo * 0.8, 0.17)


def strofina():
    n, g = anello_ruota(60, 4.0)
    return pari(soffio(n, 6, 900, 4200, -0.2) * np.maximum(0, 0.45 + 0.7 * onda(n, g)) ** 2, 0.10)


def semiasse():
    n, g = anello_ruota(12, 4.0)
    sei = 6 * g  # sei sfere nel giunto
    x = colpi(n, [i * n / HZ / sei for i in range(sei)], [0.55 + 0.45 * (i % 6 in (0, 1)) for i in range(sei)])
    return pari(suona(x, campana([(310, 90, 0.7), (980, 170, 1.0), (1850, 260, 0.7), (3100, 420, 0.4)], 0.08)), 0.11)


def rotolamento():
    n = 4 * HZ
    return pari(soffio(n, 11, 60, 420, -0.7) + soffio(n, 12, 500, 1600, -0.5) * 0.25, 0.12)


def vento():
    n = 4 * HZ
    return pari(soffio(n, 13, 300, 2400, -0.8) * (1 + 0.25 * onda(n, 3) + 0.15 * onda(n, 7, 1)), 0.10)


def buche_a_caso(seme, quante, n):
    c = caso(seme)
    return sorted(c.uniform(0, n / HZ, quante)), c.uniform(0.45, 1.0, quante)


def sulle_buche(modi, dura, seme=31, doppio=0.0, rms=0.10, extra=None):
    """Lo stesso pave' per tutti: cambia che cosa batte."""
    n = 4 * HZ
    t, a = buche_a_caso(31, 13, n)
    x = colpi(n, t, a)
    if doppio:
        x += colpi(n, [k + doppio for k in t], a * 0.55)
    y = suona(x, campana(modi, dura))
    if extra is not None:
        y += suona(x, extra)
    return pari(y, rms)


def strada_rotta():
    n = 4 * HZ
    t, a = buche_a_caso(31, 13, n)
    x = colpi(n, t, a)
    y = suona(x, campana([(48, 16, 1.0), (83, 24, 0.7), (130, 40, 0.3)], 0.35))
    return pari(y / np.sqrt(np.mean(y**2)) + soffio(n, 32, 60, 500, -0.6) * 0.5, 0.13)


# --- fischi, soffi, strusci -----------------------------------------------------------------------------------------

def fischio(f0, giri_anello, vibra, sporco, dura=3.0, armoniche=(1, 0.45, 0.25), rms=0.09):
    n = int(dura * HZ)
    dev = vibra * onda(n, giri_anello) + 0.4 * vibra * onda(n, giri_anello * 3, 1)
    fase = 2 * np.pi * (round(f0 * dura) * np.arange(n) / n + np.cumsum(dev) / HZ)
    y = sum(a * np.sin((k + 1) * fase) for k, a in enumerate(armoniche))
    return y * (1 + sporco * soffio(n, 41, 10, 60)) + soffio(n, 42, f0 * 0.8, f0 * 1.6) * sporco * 0.5, rms


def cinghia():
    y, r = fischio(1650, 40, 60, 0.35, armoniche=(1, 0.7, 0.5, 0.3))
    n = len(y)
    return pari(y * (0.35 + 0.65 * np.maximum(0, onda(n, 20)) ** 0.6), r)  # stride a ogni passaggio della crepa


def tenditore():
    y, r = fischio(780, 82, 12, 0.15, armoniche=(1, 0.3, 0.35, 0.12))
    return pari(y + soffio(len(y), 44, 1500, 4000) * 0.25, r)


def sibilo():
    n = 3 * HZ
    return pari(soffio(n, 45, 2300, 6500) * (1 + 0.18 * onda(n, 82)) + soffio(n, 46, 900, 1500) * 0.2, 0.08)


def soffio_pedale():
    n = 3 * HZ
    return pari(soffio(n, 47, 500, 2600, -0.4), 0.09)


def crepa():
    """Ticchettio secco dal collettore: un cilindro solo, a 820 giri."""
    cicli = 27
    n = int(round(cicli * 120 / 820 * HZ))
    c = caso(48)
    x = colpi(n, [i * 120 / 820 + c.normal(0, 0.0006) for i in range(cicli)], c.uniform(0.75, 1.0, cicli))
    return pari(suona(x, campana([(1450, 260, 1.0), (2700, 380, 0.7), (4300, 600, 0.35)], 0.04) + rumore_colpo(49, 0.04, 130, 900, 6000)[:int(0.04 * HZ)] * 0.5), 0.07)


def punterie():
    cicli = 27
    n = int(round(cicli * 120 / 820 * HZ))
    c = caso(50)
    t = [(i + (0.0, 0.13, 0.24, 0.38, 0.5, 0.63, 0.74, 0.88)[k]) * 120 / 820 for i in range(cicli) for k in range(8)]
    x = colpi(n, t, c.uniform(0.4, 1.0, len(t)))
    return pari(suona(x, campana([(2600, 520, 1.0), (4400, 800, 0.7), (1250, 300, 0.4)], 0.03)), 0.07)


def scoppiettio(dentro, sporco, rms):
    """Scarico aperto: gli scoppi senza piu' il silenziatore."""
    t, a, n = scoppi(820, 27, (), 0.05, 61)
    x = colpi(n, t, a)
    y = suona(x, campana(dentro, 0.3))
    y /= np.sqrt(np.mean(y**2))
    s = suona(x, rumore_colpo(62, 0.09, 45, 90, 2600))
    return pari(y + s / np.sqrt(np.mean(s**2)) * sporco, rms)


def barattolo():
    """Pezzi di ceramica sciolti nel catalizzatore."""
    n = int(round(27 * 120 / 820 * HZ))
    c = caso(63)
    t = [i * 30 / 820 + c.uniform(0, 0.014) for i in range(108) for _ in range(3)]
    x = colpi(n, t, c.exponential(0.5, len(t)))
    return pari(suona(x, campana([(1900, 170, 1.0), (2850, 210, 0.8), (4700, 320, 0.6), (740, 120, 0.4)], 0.07)), 0.08)


def reggispinta():
    n = 3 * HZ
    y = soffio(n, 64, 700, 2300, 0.2) * (1 + 0.5 * onda(n, 41) + 0.25 * onda(n, 123, 1))
    return pari(y + onda(n, 3 * 980) * 0.5 + onda(n, 3 * 1470, 1) * 0.3, 0.08)


def stridio():
    """Ferro su ferro in frenata."""
    n, g = anello_ruota(50, 3.0)
    y = soffio(n, 65, 1200, 5500) * (0.7 + 0.5 * onda(n, g))
    fase = 2 * np.pi * (round(2350 * n / HZ) * np.arange(n) / n) + 1.2 * onda(n, g * 2)
    return pari(y + np.sin(fase) * 1.1 * (0.6 + 0.4 * onda(n, g, 2)) + suona(colpi(n, np.arange(9 * g) * n / HZ / (9 * g), caso(66).uniform(0, 1, 9 * g)), campana([(620, 120, 3)], 0.05)), 0.12)


def disco_storto():
    n, g = anello_ruota(100, 3.0)
    return pari(soffio(n, 67, 60, 260, -0.4) * np.maximum(0, onda(n, 2 * g)) ** 1.5 + onda(n, 2 * g) * 0.7, 0.15)


def fischio_vento():
    y, r = fischio(1150, 5, 45, 0.5, 4.0, (1, 0.15))
    n = len(y)
    return pari(y * (1 + 0.4 * onda(n, 3)) + soffio(n, 68, 900, 1700) * 0.8, 0.07)


def plastica():
    n = 4 * HZ
    c = caso(69)
    x = np.zeros(n)
    for _ in range(9):  # cigolii: scatti fittissimi che rallentano
        t, passo = c.uniform(0, 4), c.uniform(0.003, 0.006)
        for i in range(c.integers(12, 30)):
            x += colpi(n, [t], [c.uniform(0.4, 1)])
            t += passo * (1 + i * 0.03)
    return pari(suona(x, campana([(760, 160, 1.0), (1480, 240, 0.7), (2500, 380, 0.4)], 0.05)), 0.07)


def fischio_radio():
    n = 3 * HZ
    return pari(onda(n, 3 * 820) + 0.6 * onda(n, 3 * 1640, 1) + 0.35 * onda(n, 3 * 2460, 2) + soffio(n, 70, 300, 5000, -0.4) * 0.12, 0.05)


def pompa():
    dura = 3.0
    n = int(dura * HZ)
    t = np.arange(n) / HZ
    f = 330 * (1 - np.exp(-t * 18))
    fase = 2 * np.pi * np.cumsum(f) / HZ
    y = np.sin(fase) + 0.6 * np.sin(2 * fase + 1) + 0.35 * np.sin(3 * fase) + soffio(n, 71, 200, 1200) * 0.3
    y *= np.minimum(1, t * 30) * np.minimum(1, (dura - t) * 18)
    return unisci((0, pari(y, 0.09)), (0, clac(72, 0.18)))


def innesto():
    return pari(unisci((0, clac(73, 0.5)), (0.10, clac(74, 0.9))), 0.09)


def grattata():
    n = int(0.55 * HZ)
    t = np.arange(n) / HZ
    c = caso(75)
    denti = colpi(n, np.cumsum(c.uniform(0.0055, 0.0085, 70)), c.uniform(0.6, 1.0, 70))
    y = suona(denti, campana([(520, 110, 1.0), (1350, 190, 0.9), (2600, 300, 0.6), (4200, 500, 0.3)], 0.06))
    return unisci((0, pari(y * np.minimum(1, t * 40) * np.minimum(1, (0.55 - t) * 20), 0.16)), (0.5, clac(74, 0.35)))


def parti_sano():
    """Partenza: giri che salgono, poi il motore si carica."""
    dura, t, tempi, forze = 2.4, 0.0, [], []
    while t < dura:
        giri = 820 + 900 * min(1, t / 0.7) - 350 * np.exp(-((t - 1.0) / 0.25) ** 2) + 500 * max(0, t - 1.1)
        tempi.append(t)
        forze.append(0.6 + 0.6 * min(1, t / 1.0))
        t += 30 / giri
    n = int((dura + 0.3) * HZ)
    x = colpi(n, tempi, forze)
    y = suona(x, campana([(62, 26, 1.0), (118, 34, 0.8), (187, 48, 0.6), (292, 70, 0.4), (455, 100, 0.22)], 0.25))
    y = y / np.sqrt(np.mean(y**2)) + suona(x, rumore_colpo(3, 0.05, 90, 150, 1400)) * 0.15
    s = np.arange(n) / HZ
    return pari(y * np.minimum(1, s * 12) * np.minimum(1, s[::-1] / 0.5), 0.15)


def colpo_motore():
    n = int(0.6 * HZ)
    x = np.zeros(n)
    x[10] = 1
    y = suona(x, campana([(58, 14, 1.0), (96, 20, 0.8), (165, 32, 0.6), (430, 70, 0.3)], 0.55))
    return y / np.abs(y).max()


def parti_supporto():
    return np.clip(unisci((0, parti_sano()), (0.92, colpo_motore() * 0.75), (1.28, colpo_motore() * 0.35)), -0.95, 0.95)


def molla_scatta():
    n = 4 * HZ
    x = colpi(n, [0.5, 1.35, 2.6, 3.3], [1, 0.7, 0.9, 0.6])
    return pari(suona(x, campana([(140, 9, 1.0), (223, 11, 0.9), (347, 14, 0.8), (512, 18, 0.5), (905, 30, 0.35)], 0.9)), 0.10)


def braccio():
    n = 4 * HZ
    x = colpi(n, [0.4, 2.4], [1, 0.8])
    return pari(suona(x, campana([(92, 20, 1.0), (240, 45, 0.8), (690, 90, 0.4)], 0.4)), 0.09)


SUONI = {
    "minimo": lambda: motore(820), "alto": lambda: motore(3000),
    "minimo_tre": lambda: motore(820, (3,), 0.06), "alto_tre": lambda: motore(3000, (3,), 0.04),
    "minimo_due": lambda: motore(820, (1, 4), 0.08), "alto_due": lambda: motore(3000, (1, 4), 0.05),
    "minimo_ruvido": lambda: motore(820, (), 0.22, 6),
    "avvia": lambda: unisci((0, pari(gira_motorino(230, 0.95), 0.13)), (0, clac(2, 0.25)), (0.85, parte() * 0.6)),
    "avvia_lungo": lambda: unisci((0, pari(gira_motorino(225, 3.4), 0.13)), (0, clac(2, 0.25)), (3.3, parte() * 0.6)),
    "non_parte": lambda: unisci((0, pari(gira_motorino(230, 3.2), 0.13)), (0, clac(2, 0.25))),
    "gira_a_vuoto": lambda: unisci((0, pari(gira_motorino(390, 2.4, 0.03, 1.2), 0.13)), (0, clac(2, 0.25))),
    "non_ce_la_fa": lambda: unisci((0, clac(2, 0.6)), (0.12, pari(gira_motorino(55, 1.1, 1.6), 0.10)), (1.6, clac(3, 0.6)), (2.2, clac(4, 0.55))),
    "pompa": pompa, "rotolamento": rotolamento, "vento": vento, "strada_rotta": strada_rotta,
    "cuscinetto": cuscinetto, "strofina": strofina, "semiasse": semiasse,
    "toc_secco": lambda: sulle_buche([(520, 75, 1.0), (1180, 130, 0.9), (2050, 220, 0.5)], 0.12, doppio=0.045, rms=0.07),
    "colpo_sordo": lambda: sulle_buche([(74, 17, 1.0), (126, 26, 0.8), (205, 45, 0.4)], 0.4, rms=0.15),
    "tintinnio": lambda: sulle_buche([(2150, 26, 0.8), (3480, 34, 1.0), (5230, 48, 0.6)], 0.25, doppio=0.03, rms=0.035),
    "mensola": lambda: sulle_buche([(180, 40, 1.0), (390, 60, 0.9), (870, 110, 0.5)], 0.2, doppio=0.07, rms=0.10),
    "tonfo": lambda: sulle_buche([(52, 12, 1.0), (88, 17, 0.9), (150, 34, 0.3)], 0.5, rms=0.16),
    "lamiera": lambda: sulle_buche([(240, 32, 1.0), (515, 45, 0.9), (1240, 80, 0.6), (2300, 140, 0.3)], 0.25, doppio=0.05, rms=0.09),
    "molla_scatta": molla_scatta, "braccio": braccio,
    "cinghia": cinghia, "tenditore": tenditore, "sibilo": sibilo, "soffio_pedale": soffio_pedale, "crepa": crepa, "punterie": punterie,
    "trattore": lambda: scoppiettio([(55, 18, 1.0), (98, 24, 0.9), (176, 34, 0.8), (331, 55, 0.6), (620, 90, 0.4)], 0.8, 0.20),
    "marmitta": lambda: scoppiettio([(48, 14, 1.0), (81, 18, 0.8), (143, 28, 0.5)], 0.45, 0.17),
    "barattolo": barattolo, "reggispinta": reggispinta, "stridio": stridio, "disco_storto": disco_storto,
    "fischio_vento": fischio_vento, "plastica": plastica, "fischio_radio": fischio_radio,
    "innesto": innesto, "grattata": grattata, "parti": parti_sano, "parti_supporto": parti_supporto,
}


def parte_alta(x, da=350):
    f = np.fft.rfftfreq(len(x), 1 / HZ)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (da / np.maximum(f, 1)) ** 8) ** 0.5, len(x))


def per_telefono(x, quota=0.16):
    """L'altoparlante di un telefono sotto i 350 Hz e' muto: ai suoni bassi si aggiungono le armoniche, che l'orecchio completa."""
    for _ in range(4):
        sopra = np.mean(parte_alta(x) ** 2) / np.mean(x**2)
        if sopra >= quota * 0.9:
            break
        a = parte_alta(np.tanh(5 * x / np.abs(x).max()))
        x = x + a * np.sqrt((quota - sopra) * np.mean(x**2) / np.mean(a**2))
    return x * min(1, 0.95 / np.abs(x).max())


def crea(nome):
    return per_telefono(SUONI[nome]())


def salva(nome, x):
    crudo = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                    "-serial_offset", "1", "-c:a", "libvorbis", "-q:a", "4", str(QUI / f"{nome}.ogg")], input=crudo, check=True)


if __name__ == "__main__":
    QUI.mkdir(exist_ok=True)
    for n in sys.argv[1:] or SUONI:
        x = crea(n)
        salva(n, x)
        print(f"creato {n}: {len(x) / HZ:.2f} s, picco {np.abs(x).max():.2f}, medio {np.sqrt(np.mean(x**2)):.3f}")
