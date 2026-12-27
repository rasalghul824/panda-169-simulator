"""Schema elettrico calcolato: gli stessi conti di game/script/circuito.gd, cambiarli insieme. Dati: game/dati/schema_elettrico.json.

Metodo dei nodi con sole resistenze; rele', comandi elettronici, diodi dell'alternatore e fusibili si aggiornano finche' nulla cambia piu'.
"""
import json

import numpy as np
from misure import GAME

DATI = json.loads((GAME / "dati/schema_elettrico.json").read_text(encoding="utf-8"))
APERTO, PERDITA = 1e9, 1e-6     # ohm di un contatto aperto; siemens verso il polo negativo, per i nodi rimasti isolati
SCATTO, FUSIONE = 7.0, 1.35     # volt che attirano un rele'; quante volte la portata prima che il fusibile bruci
AVVIA_AMPERE, AVVIA_VOLT = 100.0, 7.5


def rami():
    """[(elemento, nodo, nodo)] di tutte le tavole."""
    out = []
    for t in DATI["tavole"]:
        for r in t["rami"]:
            p = r.split()
            out += [(p[i], p[i - 1], p[i + 1]) for i in range(1, len(p), 2)]
    return out


class Circuito:
    def __init__(self, guasto=None):
        self.e = {k: dict(v) for k, v in DATI["elementi"].items()}
        self.rami = rami()
        self.comandi = {c["id"]: 0 for c in DATI["comandi"]}
        self.bruciati, self.chiusi, self.acceso, self.gira = set(), {}, False, False
        guasti = [g for g in DATI["guasti"] if g["id"] in (guasto or "").split("+")]      # anche due insieme
        self.guasto = guasti[0] if guasti else None
        for g in guasti:
            f = g["effetto"]
            if "corto" in f:
                self.e["corto"] = {"nome": "Filo a massa", "tipo": "filo", "r": 0.02}
                self.rami.append(("corto", *f["corto"]))
            for i in f.get("cambia", [g["colpevole"]]):
                self.e[i] |= {k: v for k, v in f.items() if k not in ("corto", "cambia")}
        self.nodi = sorted({n for _, a, b in self.rami for n in (a, b)} - {"0"})
        self.indice = {n: i for i, n in enumerate(self.nodi)}
        self.calcola()

    def comanda(self, **k):
        self.comandi |= k
        self.calcola()
        return self

    def v(self, a, b="0"):
        """Volt tra due nodi, come il tester: puntale rosso su a, nero su b."""
        return self.volt[a] - self.volt[b]

    def corrente(self, i):
        return self.ampere[i]

    def _resistenza(self, i):
        d = self.e[i]
        t = d["tipo"]
        if d.get("r", 0) >= APERTO or i in self.bruciati:
            return APERTO
        if t in ("batteria", "generatore", "filo"):
            if t == "batteria" and self.chiusi.get(i):
                return d["r_carica"]
            return d["r"] if t != "generatore" or self.chiusi.get(i) else APERTO
        if t == "carico" and "ohm_riposo" in d and self.comandi["chiave"] == 0:      # a chiave tolta le centraline dormono
            return d["ohm_riposo"]
        if t == "carico":
            return d["ohm"] if "ohm" in d else 144.0 / d["watt"]
        if t == "fusibile":
            return 0.05 / d["ampere"]
        return d.get("r", 0.004) if self.chiusi.get(i) else APERTO

    def _risolvi(self):
        n = len(self.nodi)
        g, c = np.eye(n) * PERDITA, np.zeros(n)
        for i, a, b in self.rami:
            y = 1.0 / self._resistenza(i)
            spinta = self.e[i].get("volt", 0.0) * y if self.e[i]["tipo"] in ("batteria", "generatore") and y > 1.0 / APERTO else 0.0
            for p, q, s in ((a, b, -1), (b, a, 1)):
                if p != "0":
                    g[self.indice[p], self.indice[p]] += y
                    c[self.indice[p]] += s * spinta
                    if q != "0":
                        g[self.indice[p], self.indice[q]] -= y
        x = np.linalg.solve(g, c)
        self.volt = {"0": 0.0, **{k: float(x[i]) for k, i in self.indice.items()}}
        self.ampere = {}
        for i, a, b in self.rami:     # positiva dal primo nodo al secondo
            r = self._resistenza(i)
            f = self.e[i].get("volt", 0.0) if self.e[i]["tipo"] in ("batteria", "generatore") else 0.0
            self.ampere[i] = (self.volt[a] - self.volt[b] + f) / r if r < APERTO else 0.0

    def _comandato(self, d):
        return all(self.comandi[k] in v for k, v in d.get("quando", {}).items())

    def _stati(self):
        """Quali contatti sono chiusi, date le tensioni di adesso."""
        out = {}
        tra = {i: abs(self.volt[a] - self.volt[b]) for i, a, b in self.rami}
        for i, d in self.e.items():
            t = d["tipo"]
            if t == "interruttore":
                out[i] = self._comandato(d)
            elif t == "rele":
                out[i] = tra[d["bobina"]] > SCATTO
            elif t == "batteria":       # chiuso = la sta caricando l'alternatore: oppone piu' resistenza
                out[i] = self.acceso and self.volt["a1"] > d["volt"]
            elif t == "generatore":
                out[i] = self.acceso and not d.get("spento", False)
            elif t == "pilotato":
                ok = self._comandato(d) and all(self.volt[a] - self.volt[b] > v for a, b, v in d.get("se", []))
                if "uno" in d:              # ne basta una
                    ok = ok and any(self.volt[a] - self.volt[b] > v for a, b, v in d["uno"])
                if d.get("fermo"):
                    ok = not self.acceso or self.e["A10"].get("spento", False)
                if d.get("gira"):
                    ok = ok and (self.acceso or self.gira)
                if d.get("acceso"):
                    ok = ok and self.acceso
                out[i] = ok
        return out

    def _equilibrio(self):
        for _ in range(40):
            nuovi = self._stati() if hasattr(self, "volt") else {i: False for i in self.e}
            self.chiusi = nuovi
            self._risolvi()
            fuso = [i for i, d in self.e.items() if d["tipo"] == "fusibile" and i not in self.bruciati and abs(self.ampere[i]) > FUSIONE * d["ampere"]]
            if fuso:      # brucia per primo il piu' caricato
                self.bruciati.add(max(fuso, key=lambda i: abs(self.ampere[i]) / self.e[i]["ampere"]))
            elif self._stati() == nuovi:
                return
        # Un rele' che attacca e stacca senza fermarsi (batteria scarica): si resta all'ultimo stato.

    def puo_andare(self):
        """Il motore resta acceso se ha pompa, iniettori, bobina, centralina e segnale di giri."""
        return self.ampere["N40"] > 3.0 and self.ampere["N70"] > 0.4 and self.ampere["A30"] > 1.5 and self.chiusi["M10r"] and not self.e["K46"].get("muto", False) and not self.e["CANc"].get("muto", False)

    def calcola(self):
        if self.comandi["chiave"] == 0:
            self.acceso = False
        self.gira = False
        self._equilibrio()
        if self.comandi["chiave"] == 2 and not self.acceso:
            self.gira = self.ampere["A20m"] > AVVIA_AMPERE and self.v("m1", "31M") > AVVIA_VOLT
            if self.gira:
                self._equilibrio()
                self.acceso = self.puo_andare()
        if self.acceso:
            if self.comandi["chiave"] == 2:      # partito: chi guida lascia la chiave
                self.comandi["chiave"] = 1
            self._equilibrio()
            if not self.puo_andare():
                self.acceso = False
                self._equilibrio()

    def cambia_fusibili(self):
        self.bruciati.clear()
        self.calcola()

    def luce(self, i):
        """Quanto fa luce una lampada: 1 = potenza di targa."""
        return self.ampere[i] ** 2 * self._resistenza(i) / self.e[i]["watt"] if abs(self.ampere[i]) > 0 else 0.0
