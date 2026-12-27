"""Il circuito del gas: gli stessi conti di game/script/clima_gas.gd, cambiarli insieme.

La curva di saturazione dell'R134a e' una tabella pubblicata; quantita' di gas e olio dal manuale Fiat. Come si spostano pressioni e temperature con un difetto e' un modello semplice,
tarato sui valori usuali di officina: serve a imparare il ragionamento, non a progettare.
Pressioni in bar al manometro se non e' scritto `assoluta`; temperature in gradi; gas in grammi; aria = bar di aria rimasta nel circuito; acqua in grammi.
"""
import math

SATURAZIONE = [(-60, 0.159), (-40, 0.512), (-26, 1.017), (-20, 1.327), (-10, 2.006), (0, 2.928), (10, 4.146), (20, 5.717), (30, 7.702), (40, 10.17), (50, 13.18), (60, 16.82), (70, 21.17), (80, 26.33), (90, 32.44), (100, 39.72)]
ATMOSFERA, CARICA, VOLUME = 1.013, 500.0, 2.6     # bar; grammi; litri dentro tutto il circuito (stimati)
MINIMA, MASSIMA = 3.0, 28.0                       # sotto e sopra la centralina tiene spento il compressore
FUORI = 25.0                                      # l'officina di tutte le prove
SANO = {"gas": 500.0, "aria": 0.0, "acqua": 0.0, "valvola": 1.0, "strozza": 1.0, "spirali": 1.0, "slitta": False, "flusso": 1.0, "ventola": True, "sensore": -1.0}


def p_sat(t):
    """Pressione assoluta di equilibrio tra liquido e vapore."""
    s = SATURAZIONE
    t = min(max(t, s[0][0]), s[-1][0])
    for (a, p), (b, q) in zip(s, s[1:]):
        if t <= b:
            k = (1 / (a + 273.15) - 1 / (t + 273.15)) / (1 / (a + 273.15) - 1 / (b + 273.15))
            return p * (q / p) ** k


def t_sat(p):
    lo, hi = SATURAZIONE[0][0], SATURAZIONE[-1][0]
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if p_sat(m) < p else (lo, m)
    return lo


def fermo(x, t=FUORI):
    """Tutto fermo da un'ora: una pressione sola. Finche' c'e' una goccia di liquido dipende dalla temperatura, NON da quanto gas c'e'."""
    vapore = x["gas"] / 1000.0 / 102.03 * 8.314 * (t + 273.15) / VOLUME * 10.0
    return min(p_sat(t), vapore) + x["aria"] * (t + 273.15) / 293.15 - ATMOSFERA


def sensore(x, bar):
    """Quello che la centralina legge. Un sensore guasto da' sempre lo stesso numero."""
    return x["sensore"] if x["sensore"] >= 0.0 else max(bar, 0.0)


def volt(bar):
    """Uscita del sensore K120 alimentato a 5 volt: dritta tra 3,018 e 29,508 bar. I due estremi, 10 e 90 per cento, sono stimati."""
    return 5.0 * min(max(0.10 + 0.80 * (bar - 3.018) / (29.508 - 3.018), 0.04), 0.96)


def regime(x, alto=False, t=FUORI):
    """Clima acceso da dieci minuti, ventola dell'abitacolo alla terza, ricircolo: pressioni e temperature."""
    passo = 1.0 if alto else 0.92
    nutre = min(max((x["gas"] - 120.0) / 310.0, 0.0), 1.0)
    passa = min(nutre, x["valvola"] * x["strozza"])
    spinge = x["spirali"] * (0.5 if x["slitta"] else 1.0)
    troppo = max(0.0, (x["gas"] - 560.0) / 100.0)
    resa = passa * spinge * passo
    evapora = 1.0 + 15.0 * (1.0 - passo) - 27.0 * (1.0 - passa) * spinge + 18.0 * (1.0 - spinge) + 6.0 * troppo + 5.0 * x["aria"] - 11.0 * (1.0 - x["flusso"])
    cala = (4.0 + 14.0 * resa) * (1.0 if x["ventola"] else 3.2)
    condensa = t + 8.0 + cala + 15.0 * troppo
    alta = p_sat(condensa) + 2.2 * x["aria"] - ATMOSFERA
    bassa = min(p_sat(evapora) - ATMOSFERA, alta)
    bocchette = t - resa / passo * (t - max(evapora, 0.0) - 4.0) * (1.0 if x["aria"] < 0.3 else 0.8)
    if troppo or not x["ventola"]:
        bocchette += 5.0
    return {"bassa": bassa, "alta": alta, "evapora": evapora, "condensa": condensa, "bocchette": min(bocchette, t), "mandata": condensa + 22.0 + 14.0 * (1.0 - passa), "liquido": condensa - 6.0, "ritorno": evapora + 6.0 + 24.0 * (1.0 - passa),
            "resa": resa}


def stato(x, t=FUORI):
    """Perche' il compressore gira o non gira: "va", "poco gas", "troppa pressione", "gela", "ghiaccio" (acqua nella valvola)."""
    if sensore(x, fermo(x, t)) < MINIMA:
        return "poco gas"
    r = regime(x, False, t)
    if sensore(x, r["alta"]) > MASSIMA:
        return "troppa pressione"
    if x["acqua"] > 1.0:
        return "ghiaccio"
    return "gela" if r["evapora"] < -4.0 and x["flusso"] < 0.6 else "va"


# --- Stazione di ricarica -----------------------------------------------------------------------------------------------

def recupera(x, minuti):
    """Grammi tirati fuori in tanti minuti."""
    preso = x["gas"] * (1.0 - math.exp(-minuti / 4.0))
    x["gas"] -= preso
    if x["gas"] < 5.0:
        preso += x["gas"]
        x["gas"], x["aria"] = 0.0, x["aria"] * 0.3
    return preso


def vuoto(x, mbar, minuti, perde=0.0):
    """Pompa accesa: nuova pressione assoluta in mbar. L'acqua bolle via solo sotto la sua pressione di vapore."""
    fondo = 3.0 + 60.0 * perde
    for _ in range(int(round(minuti * 6))):
        mbar = fondo + (mbar - fondo) * math.exp(-1.0 / 6.0 / 2.2)
        if x["acqua"] > 0.0 and mbar < 32.0:
            x["acqua"] = max(0.0, x["acqua"] - 0.24 / 6.0)
            mbar = max(mbar, 7.0)
    x["aria"] = max(mbar - 3.0, 0.0) / 1000.0
    return mbar


def tenuta(x, mbar, minuti, perde=0.0):
    """Pompa spenta: se risale e si ferma e' acqua, se risale sempre e' un buco."""
    tetto = 30.0 if x["acqua"] > 0.05 else mbar
    out = max(mbar, tetto - (tetto - mbar) * math.exp(-minuti / 3.0)) + 45.0 * perde * minuti
    out = min(out, 1013.0)
    x["aria"] = max(out - 3.0, 0.0) / 1000.0
    return out
