"""L'auto intera da diagnosticare: gli stessi conti di game/script/paziente.gd, cambiarli insieme. Dati: game/dati/diagnosi.json.

Un guasto cambia le condizioni del motore ('p'), il circuito elettrico ('circuito') o l'esito di una prova a mano ('esiti'). Strumento, spie e prove si calcolano da li'.
"""
import json
from math import sqrt

import clima_gas as G
from circuito import Circuito
from misure import GAME

DATI = json.loads((GAME / "dati/diagnosi.json").read_text(encoding="utf-8"))
MINIMO, ALTO = 820.0, 3000.0
ARIA, PASSI, COLLETTORE = 8.0, 45.0, 360.0      # al minimo da sano: aria in kg/h, passi dell'attuatore, mbar
PORTE = {"N50": "serratura guida", "N51": "serratura passeggero", "N55": "serratura dietro a sinistra", "N56": "serratura dietro a destra"}
FRECCE = {1: ("sinistra", "LSf LPs F20"), 2: ("destra", "LDf LPd F21")}
CONTROLLATE = "LRN LTs LTd S3 D40s D40t SD SS PD PS PAD PAS"      # oltre alle frecce: il body computer ne sente l'assorbimento
ALTOPARLANTI = [("P35", "davanti a sinistra"), ("P36", "davanti a destra"), ("P40", "dietro a sinistra"), ("P41", "dietro a destra")]
AIRBAG = [("ag1", "airbag di chi guida"), ("ag4", "airbag del passeggero"), ("ag5", "pretensionatore di guida"), ("ag6", "pretensionatore del passeggero"), ("ag7", "interruttore del passeggero")]
LIMITE, SOGLIA = 25.0, 18.0                     # correzione massima della miscela, e oltre quale si accende la spia (%)


def virgola(x, cifre=1):
    return f"{x:.{cifre}f}".replace(".", ",")


class Paziente:
    def __init__(self, guasto=""):
        """`guasto`: un id, o due insieme uniti da +."""
        guasti = [next(g for g in DATI["guasti"] if g["id"] == i) for i in guasto.split("+") if i]
        self.guasto = guasti[0] if guasti else {}
        self.p, self.esiti = dict(DATI["sano"]), {}
        for g in guasti:
            self.p |= g.get("p", {})
            for k, x in g.get("esiti", {}).items():      # in strada si sentono tutti e due
                self.esiti[k] = f"{self.esiti[k]}. {x}" if k in self.esiti else x
        self.circuito = Circuito("+".join(g["circuito"] for g in guasti if "circuito" in g))
        self.metti("fermo")

    # --- stato dell'auto -------------------------------------------------------------------------------------------
    def metti(self, stato, caldo=True):
        """stato: fermo, mar, minimo, alto (3000 giri)."""
        self.stato, self.caldo = stato, caldo
        c = self.circuito
        c.comanda(**{k: 0 for k in c.comandi})
        self.gira = False
        if stato != "fermo":
            c.comanda(chiave=1)
        if stato in ("minimo", "alto"):
            c.comanda(chiave=2)
            self.gira = c.gira or c.acceso
            if c.acceso and not self._puo():
                c.acceso = False
            c.comanda(chiave=1)
        self.acceso = c.acceso
        c.comanda(strumento=1)
        return self

    def _puo(self):
        return sum(self.p["compressione"]) / 4 > 6 and self.p["pressione"] > 1.5

    def mancano(self):
        """Cilindri che non scoppiano, da 1 a 4. Le candele consumate cedono solo sotto sforzo."""
        return [i + 1 for i in range(4) if not self.p["scintilla"][i] or not self.p["iniettori"][i] or self.p["candela_crepata"] == i + 1 or self.p["compressione"][i] < 5]

    def temperatura(self):
        return float(self.p["temperatura"]) if self.caldo else 20.0

    def ohm(self):
        if self.p["ohm_acqua"]:
            return float(self.p["ohm_acqua"])
        t = DATI["ohm_acqua"]
        x = self.temperatura()
        for (a, ra), (b, rb) in zip(t, t[1:]):
            if x <= b:
                return ra + (rb - ra) * (x - a) / (b - a)
        return float(t[-1][1])

    def letta(self):
        """La temperatura che crede la centralina."""
        t, r = DATI["ohm_acqua"], self.ohm()
        for (a, ra), (b, rb) in zip(t, t[1:]):
            if r >= rb:
                return a + (b - a) * (ra - r) / (ra - rb)
        return float(t[-1][0])

    def motore(self):
        """Aria, giri, pressione nel collettore e miscela. La centralina calcola la benzina dalla pressione che legge."""
        p = self.p
        buoni = 4 - len(self.mancano())
        alto = self.stato == "alto"
        vivi = [x for x in p["compressione"] if x >= 5]
        media = sum(vivi) / max(len(vivi), 1)
        serve = ARIA * 4.0 / max(buoni, 1) * 12.0 / media        # meno scoppi buoni, piu' aria per stare a 820 giri
        passi = 5.0 / ARIA * PASSI if p["attuatore_bloccato"] else max(PASSI * (serve - p["aria"]) / ARIA, 0.0)
        giri = ALTO if alto else MINIMO * (passi / PASSI * ARIA + p["aria"]) / serve
        vero = (300.0 if alto else COLLETTORE * serve / ARIA) + 80.0 * p["denti"] + p["tappato"] * (1.0 if alto else 0.1)
        letto = vero + p["map_piu"]
        spinta = sqrt((p["pressione"] + 1.0 - vero / 1000.0) / (4.5 - vero / 1000.0))      # portata degli iniettori
        ricca = spinta * letto / vero * (1.0 + (p["vapori"] + p["gocciola"]) * (0.2 if alto else 1.0))
        ricca *= 1.0 - 0.06 * min(p["aria"] / serve, 1.0) * (0.3 if alto else 1.0)
        if self.caldo and self.letta() < 40:
            ricca *= 1.2
        correzione = (1.0 / ricca - 1.0) * 100.0
        if self.mancano():      # l'ossigeno non bruciato inganna la sonda: sembra magra
            correzione += 20.0
        if p["crepa"]:
            correzione += 5.0 if alto else 14.0
        sonda = p["sonda"] != "ferma" and self.caldo and self.circuito.ampere["K17"] > 0.3
        correzione = max(-LIMITE, min(LIMITE, correzione)) if sonda else 0.0
        tempo = 3.2 * letto / COLLETTORE * (1.0 + correzione / 100.0) * (1.4 if self.letta() < 40 else 1.0)
        return {"giri": giri, "passi": 150.0 if p["attuatore_bloccato"] else 120.0 if alto else passi, "collettore": letto, "correzione": correzione, "chiusa": sonda, "tempo": tempo}

    # --- strumento di diagnosi -------------------------------------------------------------------------------------
    def strumento(self):
        return self.circuito.v("o1", "31") > 9

    def dialoga(self):
        c = self.circuito
        return self.strumento() and c.comandi["chiave"] > 0 and c.chiusi["M10r"] and not c.e["CANc"].get("muto", False)

    def parametri(self):
        """{id: testo} dei parametri letti adesso; vuoto se lo strumento non dialoga col motore."""
        if not self.dialoga():
            return {}
        c, p = self.circuito, self.p
        out = {"giri": "0", "giri_avvio": "-", "batteria": virgola(c.v("30", "31")), "acqua": "%d" % round(self.letta()), "collettore": "%d" % round(1013 + p["map_piu"]), "farfalla": "0", "passi": "-", "anticipo": "-",
               "iniezione": "-", "correzione": "-", "sonda_monte": "-", "sonda_valle": "-", "fase": "-"}
        if self.stato in ("minimo", "alto"):
            out["giri_avvio"] = "250 a tratti" if self.gira and p["segnale_giri"] < 0.3 else "0" if c.e["K46"].get("muto", False) or not self.gira else "250"
        if p["farfalla_salta"]:
            out["farfalla"] = "0, poi salta aprendo piano"
        if not self.acceso:
            return out
        m, alto = self.motore(), self.stato == "alto"
        out["giri"] = "%d" % (round(m["giri"] / 10) * 10) + (", trema" if self.mancano() else "")
        out["collettore"] = "%d" % round(m["collettore"])
        if alto:
            out["farfalla"] = "9, a salti" if p["farfalla_salta"] else "9"
        out["passi"] = "%d" % round(m["passi"])
        out["anticipo"] = "%d" % ((28 if alto else 8) - (6 if p["battito_muto"] else 0))
        out["iniezione"] = virgola(m["tempo"])
        out["correzione"] = "%+d" % round(m["correzione"]) if m["chiusa"] else "ferma: non corregge"
        out["sonda_monte"] = "oscilla piano 0,3 - 0,6" if m["chiusa"] and p["sonda"] == "lenta" else "oscilla 0,1 - 0,8" if m["chiusa"] else "ferma a 0,45"
        out["sonda_valle"] = "ferma a 0,45" if not self.caldo or c.ampere["K18"] < 0.3 else "oscilla come a monte" if p["valle"] == "oscilla" else "ferma a 0,65"
        out["fase"] = "assente" if p["fase_muta"] else "presente"
        return out

    def codici(self):
        """Errori della centralina motore, dopo aver provato ad avviare e un giro con l'auto calda."""
        prima = (self.stato, self.caldo)
        p, c, out = self.p, self.circuito, set()
        self.metti("minimo")
        if (c.e["K46"].get("muto", False) or p["segnale_giri"] < 0.3) and self.gira:
            out.add("P0335")
        if c.v("30", "31") < (12.9 if self.acceso else 10.5):
            out.add("P0560")
        if p["ohm_acqua"]:
            out.add("P0115")
        if self.acceso:
            manca = self.mancano()
            out |= {"P030%d" % i for i in manca}
            out |= {"P020%d" % (i + 1) for i in range(4) if not p["iniettori"][i]}
            if len(manca) > 1 or p["scintilla_debole"]:
                out.add("P0300")
            for i, k in (("K17", "P0135"), ("K18", "P0141"), ("L10", "P0443")):
                if c.ampere[i] < 0.1:
                    out.add(k)
            for v, k in ((p["farfalla_salta"], "P0120"), (p["sonda"] == "ferma", "P0130"), (p["sonda"] == "lenta", "P0133"), (p["battito_muto"], "P0325"), (p["fase_muta"], "P0340"), (p["valle"] == "oscilla", "P0420"), (p["attuatore_bloccato"], "P0505"), (abs(p["map_piu"]) > 60, "P0105")):
                if v:
                    out.add(k)
            for s in ("minimo", "alto"):
                self.metti(s)
                x = self.motore()["correzione"]
                if abs(x) > SOGLIA and not manca:
                    out.add("P0171" if x > 0 else "P0172")
        leggibili = self.metti("mar").dialoga()
        self.metti(*prima)
        return sorted(out) if leggibili else []

    def altre_centraline(self):
        """Quello che dicono ABS, servosterzo e body computer: solo descrizioni, senza codici inventati."""
        prima = (self.stato, self.caldo)
        self.metti("mar")
        muta, motore, acceso = self.circuito.e["CANc"].get("muto", False), self.dialoga(), self.strumento()
        self.metti(*prima)
        if not acceso:
            return []
        out = []
        if muta:
            out.append("Body computer: nessuna risposta da motore e ABS")
        elif not motore:
            out.append("Body computer: nessuna risposta dal motore")
        if self.p["abs"]:
            out.append("ABS: segnale assente, %s" % self.p["abs"])
        if self.p["sterzo"]:
            out.append("Servosterzo: guasto interno del piantone")
        prima = (self.stato, self.caldo)
        c = self.metti("mar").circuito
        if c.v("ab", "31F") < 6:
            out.append("Airbag: nessuna risposta dalla centralina")
        else:
            out += ["Airbag: %s, circuito interrotto" % n for k, n in AIRBAG if c.v(k, "31F") > 6]
        self.metti(*prima)
        return out

    def spie(self):
        """Le spie che restano accese dopo l'avviamento (o in MAR, se non parte)."""
        prima = (self.stato, self.caldo)
        errori = self.codici()
        self.metti("minimo")
        c, p, out = self.circuito, self.p, []
        if self.acceso:
            if c.luce("E50s") > 0.1:
                out.append("batteria")
            if self.mancano() or p["scintilla_debole"]:
                out.append("motore, lampeggiante")
            elif errori:
                out.append("motore, fissa")
            if p["olio"][0] < 0.4 or p["spia_olio"]:
                out.append("olio")
            if p["scalda"]:
                out.append("temperatura")
        elif c.e["CANc"].get("muto", False):
            out.append("chiave")
        elif c.v("e1", "31") > 6 and not c.chiusi["M10r"]:
            out.append("motore spenta anche in MAR")
        if any(c.e[i].get("r", 0) >= 1e9 for lampade in [CONTROLLATE, *[x for _, x in FRECCE.values()]] for i in lampade.split()):      # le controlla il body computer, da solo
            out.append("avaria luci")
        if c.luce("E50a") > 0.5:
            out.append("airbag")
        for v, n in ((p["abs"], "ABS"), (p["sterzo"], "servosterzo"), (p["livello_freni"], "freni")):
            if v:
                out.append(n)
        self.metti(*prima)
        return out

    # --- prove -----------------------------------------------------------------------------------------------------
    def prova(self, i):
        """Il risultato di una prova, come lo si legge o lo si sente."""
        if i in self.esiti:
            return self.esiti[i]
        d = next(x for x in DATI["prove"] if x["id"] == i)
        if "sano" in d:
            self.metti("minimo")
            serve_acceso = i in ("strada", "fumo", "bolle", "manicotto", "pedale_tenuto", "pedale_servo", "sterzo_aiuto", "supporti", "contropressione", "scarico", "calore_ruote", "frizione_slitta", "frizione_rumore")
            r = d["sano"] if self.acceso or not serve_acceso else "Non si può fare: il motore non parte"
        else:
            r = getattr(self, "_" + i)()
        self.metti("fermo")
        return r

    def _avviamento(self):
        self.metti("minimo")
        if self.acceso:
            return "Parte subito"
        if self.gira:
            return "Il motorino gira velocissimo, a vuoto. Non parte" if sum(self.p["compressione"]) < 8 else "Il motorino gira bene, non parte"
        return "Il motorino non ce la fa: un clic, o un giro lentissimo"

    def _minimo(self):
        if not self.metti("minimo").acceso:
            return "Non si può fare: il motore non parte"
        m = self.motore()
        giri = "%d giri" % (round(m["giri"] / 10) * 10)
        if self.mancano():
            return giri + ", trema: mancano dei colpi"
        if self.p["attuatore_bloccato"]:
            return giri + ", quasi si spegne"
        if m["passi"] < 5:
            return giri + ", alto e ballerino"
        return giri + (", ruvido" if self.p["denti"] else ", appena mosso" if m["passi"] < 30 else ", regolare")

    def _coda(self):
        if not self.metti("minimo").acceso:
            return "Non si può fare: il motore non parte"
        va = self.circuito.comanda(motore_caldo=1).ampere["N12a"] > 3
        if not va:
            return "Sale oltre 105 °C, la ventola non parte"
        return "La ventola parte, ma la temperatura sale ancora" if self.p["scalda"] else "La ventola parte a 95 °C e la temperatura scende"

    def _batteria_riposo(self):
        self.metti("fermo")
        return virgola(self.circuito.v("30")) + " V"

    def _batteria_avvio(self):
        """Senza relè dell'iniezione il motore non parte: si misura con calma."""
        self.metti("fermo")
        c = self.circuito
        r = c.e["T09"].get("r", 0.003)
        c.e["T09"]["r"] = 1e9
        c.comanda(chiave=2)
        x = c.v("30")
        c.e["T09"]["r"] = r
        c.comanda(chiave=0)
        return virgola(x) + " V"

    def _ricarica(self):
        if not self.metti("minimo").acceso:
            return "Non si può fare: il motore non parte"
        self.circuito.comanda(luci=2)
        return virgola(self.circuito.v("30")) + " V"

    def _massa_motore(self):
        self.metti("fermo")
        c = self.circuito.comanda(chiave=2)
        x = abs(c.v("31M")) if c.comandi["chiave"] == 2 else 0.0      # partito subito: caduta trascurabile
        return "Meno di 0,5 V" if x < 0.5 else virgola(x) + " V"

    def _tutto(self):
        self.metti("minimo")
        return self.circuito.comanda(luci=2, freno=1, retro=1, ventola=4, lunotto=1, clacson=1, tergi=1, fendinebbia=1, retronebbia=1, tergilunotto=1)

    def _masse(self):
        c = self._tutto()
        out = [n for n, a, b in (("morsetto della batteria", "n1", "0"), ("riscaldamento (C16)", "31C", "31"), ("fanale destro", "rd", "31"), ("fanale sinistro", "rs", "31"), ("centralina motore", "31E", "31"), ("fendinebbia (C11)", "31A", "31"), ("piedi del passeggero (C20)", "31D", "31"), ("portellone", "31T", "31")) if abs(c.v(a, b)) > 0.3]
        return "Caduta su: " + ", ".join(out) if out else "Tutte sotto 0,3 V"

    def _fusibili(self):
        self._servizi()
        self.metti("minimo")
        c = self.circuito
        out = sorted(i for i, d in c.e.items() if d["tipo"] == "fusibile" and (i in c.bruciati or d.get("r", 0) >= 1e9))
        return "Bruciato: " + ", ".join(out) if out else "Tutti interi"

    def _rele(self):
        self.metti("minimo")
        c, out = self.circuito, set()
        for k in ({"luci": 3, "clacson": 1, "motore_caldo": 1, "fendinebbia": 1, "ventola": 1, "clima": 1}, {"motore_caldo": 2}):
            c.comanda(**k)
            out |= {i for i, d in c.e.items() if d["tipo"] == "rele" and i[0] == "T" and c.chiusi[i] and d.get("r", 0) >= 1e9}
        return "Scatta ma non fa passare corrente: " + ", ".join(sorted(out)) if out else "Tutti chiudono"

    def _giro_luci(self):
        self.metti("mar")
        c, male = self.circuito, []
        for k, v, nomi in (("luci", 1, "PD PS PAD PAS LTs LTd"), ("luci", 2, "LDa LSa"), ("luci", 3, "LDb LSb"), ("freno", 1, "SD SS S3"), ("retro", 1, "RD")):
            c.comanda(**{"luci": 0, "freno": 0, "retro": 0, k: v})
            male += [c.e[i]["nome"].split(" (")[0].lower() for i in nomi.split() if c.luce(i) < 0.5]
        c.comanda(luci=1, retro=0, fendinebbia=1)
        male += [n for i, n in (("F15", "fendinebbia sinistro"), ("F16d", "fendinebbia destro")) if c.luce(i) < 0.5]
        c.comanda(luci=2, fendinebbia=0, retronebbia=1)
        if c.luce("LRN") < 0.5:
            male.append("retronebbia (spia %s)" % ("accesa" if c.luce("E50r") > 0.5 else "spenta"))
        c.comanda(luci=0, retronebbia=0)
        for k, (lato, lampade) in FRECCE.items():
            c.comanda(frecce=k)
            spente = [i for i in lampade.split() if c.luce(i) < 0.5]
            male += [f"tutte le frecce a {lato}"] if len(spente) == 3 else [c.e[i]["nome"].split(" (")[0].lower() for i in spente]
        c.comanda(frecce=0, emergenza=1)
        if all(c.luce(i) < 0.5 for _, lampade in FRECCE.values() for i in lampade.split()):
            male.append("emergenza")
        c.comanda(emergenza=0)
        return "Spente o fioche: " + ", ".join(male) if male else "Tutte accese"

    def _servizi(self):
        self.metti("mar")
        c, male = self.circuito, []
        for k, v, i, soglia, nome in (("clacson", 1, "N30", 2, "clacson"), ("tergi", 1, "N15a", 2, "tergi lento"), ("tergi", 2, "N15b", 4, "tergi veloce"), ("lava", 1, "N22", 1, "lavavetri"), ("lava", 2, "N22", 1, "lavalunotto"), ("tergilunotto", 1, "N16", 2, "tergilunotto"), ("lunotto", 1, "LUN", 6, "lunotto"),
                                      ("ventola", 1, "N85", 2, "ventola alla 1"), ("ventola", 2, "N85", 4, "ventola alla 2"), ("ventola", 3, "N85", 6, "ventola alla 3"), ("ventola", 4, "N85", 10, "ventola alla 4"),
                                      ("vetro_guida", 1, "N60", 5, "vetro guida (alza)"), ("vetro_guida", 2, "N60", 5, "vetro guida (abbassa)"), ("vetro_pass", 1, "N61", 5, "vetro passeggero (alza)"), ("vetro_pass", 2, "N61", 5, "vetro passeggero (abbassa)"),
                                      ("serrature", 1, "N50 N51 N55 N56", 2, "chiudi"), ("serrature", 2, "N50 N51 N55 N56", 2, "apri")):
            c.comanda(**{k: v})
            fermi = [x for x in i.split() if abs(c.ampere[x]) < soglia]
            if fermi:       # delle quattro serrature dice quali, se non sono ferme tutte
                male.append(nome if len(i.split()) == 1 else f"serrature ({nome})" if len(fermi) == 4 else ", ".join(f"{PORTE[x]} ({nome})" for x in fermi))
            c.comanda(**{k: 0})
        if abs(c.comanda(tergi=1, retro=1).ampere["N16"]) < 2:
            male.append("tergilunotto in retromarcia")
        c.comanda(tergi=0, retro=0)
        if c.v("f6", "31T") > 6:
            male.append("tergilunotto (si ferma dove capita)")
        if c.v("o1", "31") < 9:
            male.append("radio")
        return male

    def _luci_interne(self):
        """Una porta alla volta, poi tutto chiuso con la lente nelle tre posizioni, poi il portellone."""
        self.metti("mar")
        c, male = self.circuito, []
        buie = [n for k, n in enumerate(("guida", "passeggero", "dietro sinistra", "dietro destra"), 1) if c.comanda(porta=k).luce("LPI") < 0.5]
        if len(buie) == 4:
            male.append("nessuna porta la accende")
        elif buie:
            male.append("non si accende con: " + ", ".join(buie))
        if c.comanda(porta=0).luce("LPI") > 0.5:
            male.append("accesa a porte chiuse" + (", anche con la lente su spenta" if c.comanda(plafoniera=1).luce("LPI") > 0.5 else ""))
        if c.comanda(plafoniera=2).luce("LPI") < 0.5:
            male.append("spenta anche su 'sempre accesa'")
        c.comanda(plafoniera=0)
        if c.luce("E50p") > 0.5:
            male.append("spia delle porte accesa a tutto chiuso")
        if c.comanda(bagagliaio=1).luce("LBA") < 0.5:
            male.append("bagagliaio buio, spia " + ("accesa" if c.luce("E50p") > 0.5 else "spenta"))
        c.comanda(bagagliaio=0)
        return "; ".join(male).capitalize() if male else "Ogni porta accende, tutto chiuso si spegne"

    def _prova_radio(self):
        c = self.metti("mar").circuito.comanda(radio=1)
        muti = [n for i, n in ALTOPARLANTI if abs(c.corrente(i)) < 0.2]
        ora = self.metti("fermo").circuito.v("o1", "31D") > 6
        c.comanda(radio=0)
        if len(muti) == 4:
            return "Non si accende"
        return ("Muto: " + ", ".join(muti) if muti else "Suonano tutti e quattro") + (", l'ora resta" if ora else ", l'ora si perde")

    def _spia_airbag(self):
        c = self.metti("mar").circuito
        out = ["Avaria accesa fissa" if c.luce("E50a") > 0.5 else "Avaria spenta"]
        gialla = [c.comanda(airbag_pass=k).luce("E50d") > 0.5 for k in (1, 0)]
        out.append("la spia gialla segue l'interruttore" if gialla == [True, False] else "la spia gialla non si accende")
        return ", ".join(out)

    def _presa_corrente(self):
        self.metti("mar")
        c = self.circuito.comanda(luci=1)
        out = ["Tensione presente" if c.v("pb", "31D") > 11 else "Niente tensione", "anello acceso" if c.luce("LP50") > 0.5 else "anello spento"]
        out.insert(1, "il pomello scalda e scatta fuori" if c.comanda(accendisigari=1).ampere["ACC"] > 5 else "il pomello resta freddo")
        c.comanda(accendisigari=0, luci=0)
        return ", ".join(out)

    def _portellone(self):
        self.metti("mar")
        c = self.circuito.comanda(portellone=1)
        scatta = "Scatta" if abs(c.ampere["N57"]) > 2 else "Non scatta: %s V alla sua spina" % virgola(abs(c.v("tp2", "31T")))
        c.comanda(portellone=0)
        return scatta + (". Da chiuso la luce resta accesa" if c.luce("LBA") > 0.5 else ". Da chiuso la luce è spenta")

    def _giro_servizi(self):
        male = self._servizi()
        return "Non vanno: " + ", ".join(male) if male else "Tutto funziona"

    def _pompa(self):
        self.metti("mar")
        return "Ronza circa 3 secondi, poi tace" if self.circuito.ampere["N40"] > 3 else "Silenzio"

    def _inerziale(self):
        return "Scattato" if self.circuito.e["I50"].get("r", 0) >= 1e9 else "Premuto, a posto"

    def _scintilla(self):
        c = self.metti("mar").circuito.comanda(chiave=2)
        if not (c.gira or c.acceso):
            return "Non si può fare: il motorino non gira"
        if not c.ampere["A30"] > 1.5 or c.e["K46"].get("muto", False) or c.e["CANc"].get("muto", False):
            return "Assente su tutti e quattro"
        s = self.p["scintilla"]
        return "Scocca su tutti e quattro" if all(s) else "Manca su: " + ", ".join(str(i + 1) for i in range(4) if not s[i])

    def _bar(self, k):
        return " - ".join(virgola(x) for x in self.p[k]) + " bar"

    def _compressione(self):
        self.metti("fermo")
        self.circuito.comanda(chiave=2)
        return self._bar("compressione") if self.circuito.gira or self.circuito.acceso else "Non si può fare: il motorino non gira"

    def _ohm_iniettori(self):
        return " - ".join("14,5" if x else "interrotto" for x in self.p["iniettori"]) + " ohm"

    def _relativa(self):
        """Compressione relativa: si confrontano i cilindri tra loro, quindi quattro cilindri bassi uguali sembrano buoni."""
        if "bar" not in self._compressione():
            return "Non si può fare: il motorino non gira"
        k = self.p["compressione"]
        if sum(k) < 8:
            return "Corrente piatta: nessuna compressione"
        bassi = [str(i + 1) for i in range(4) if k[i] < 0.8 * max(k)]
        return "Picchi bassi su: " + ", ".join(bassi) if bassi else "Quattro picchi uguali"

    def _onda_giri(self):
        self.metti("fermo")
        c = self.circuito.comanda(chiave=2)
        if not (c.gira or c.acceso):
            return "Non si può fare: il motorino non gira"
        return virgola(0.0 if c.e["K46"].get("muto", False) else 1.9 * self.p["segnale_giri"]) + " V"

    def _ondulazione(self):
        if not self.metti("minimo").acceso:
            return "Non si può fare: il motore non parte"
        x = self.p["ondulazione"]
        return "Meno di 0,1 V" if x < 0.1 or self.circuito.e["A10"].get("spento", False) else virgola(x) + " V"

    def assorbe(self):
        """Ampere che escono dalla batteria a chiave tolta, senza lo strumento collegato."""
        self.metti("fermo")
        x = abs(self.circuito.comanda(strumento=0).ampere["A1"])
        self.circuito.comanda(strumento=1)
        return x

    def _assorbimento(self):
        return "%d mA" % (round(self.assorbe() * 100) * 10)

    def _togli_fusibili(self):
        """Il ramo che consuma: quello che da solo fa piu' di 50 mA."""
        self.metti("fermo")
        c = self.circuito.comanda(strumento=0)
        chi = sorted(i for i, d in c.e.items() if d["tipo"] == "fusibile" and abs(c.ampere[i]) > 0.05 and i != "F01")
        tanto = abs(c.ampere["A1"]) > 0.05
        c.comanda(strumento=1)
        return "Crolla sfilando " + ", ".join(chi) if chi else "Crolla sfilando F01: tutta la plancia" if tanto else "Nessuno la cambia"

    def _volt_can(self):
        self.metti("mar")
        if not self.circuito.chiusi["M10r"]:
            return "0,0 V e 0,0 V: la centralina motore è spenta"
        return "0,0 V e 5,0 V" if self.circuito.e["CANc"].get("muto", False) else "0,4 V e 4,6 V"

    def _caduta(self, comandi, a, b):
        x = abs(self.metti("mar").circuito.comanda(**comandi).v(a, b))
        return "Meno di 0,3 V" if x < 0.3 else virgola(x) + " V"

    def _caduta_pompa(self):
        return self._caduta({}, "p1", "p3")

    def _caduta_ventola(self):
        return self._caduta({"motore_caldo": 1}, "v2", "v8")

    def _volt_faro(self):
        x = self.metti("mar").circuito.comanda(luci=2).v("lq", "fd")
        return "Più di 11 V" if x > 11 else virgola(x) + " V"

    def _massa_sensori(self):
        return "Meno di 0,1 V" if self.p["massa_sensori"] else "4,7 V"

    def _compressione_olio(self):
        return self._bar("compressione_olio") if "bar" in self._compressione() else "Non si può fare: il motorino non gira"

    def _pressione_benzina(self):
        self.metti("mar")
        return virgola(self.p["pressione"] if self.circuito.ampere["N40"] > 3 else 0.0) + " bar"

    def _tenuta_benzina(self):
        self.metti("mar")
        return "Cala di %s bar" % virgola(self.p["tenuta_benzina"]) if self.circuito.ampere["N40"] > 3 else "Non si può fare: la pompa non va"

    def _attuatore(self):
        if not self.metti("minimo").dialoga():
            return "Non si può fare: lo strumento non dialoga"
        if not self.acceso:
            return "Non si può fare: il motore non parte"
        return "I giri non cambiano" if self.p["attuatore_bloccato"] else "I giri salgono e scendono"

    def _ohm_acqua(self):
        self.metti("minimo")
        self.caldo = self.acceso
        return "%d ohm, motore a %d °C" % (round(self.ohm()), round(self.temperatura()))

    def _pressione_olio(self):
        if not self.metti("minimo").acceso:
            return "Non si può fare: il motore non parte"
        return "%s bar al minimo, %s a 4000 giri" % (virgola(self.p["olio"][0], 2), virgola(self.p["olio"][1]))

    # --- climatizzatore: fisica in clima_gas.py ----------------------------------------------------------------------
    def clima(self):
        """Clima acceso, ventola alla terza, motore al minimo. None se il motore non parte. perche: "va", "poco gas", "troppa pressione", "gela", "ghiaccio", "corrente"."""
        if not self.metti("minimo").acceso:
            return None
        c, p = self.circuito.comanda(ventola=3, clima=1), self.p
        x = {k: p["cl_" + k] for k in ("gas", "aria", "acqua", "valvola", "strozza", "spirali", "flusso", "sensore")}
        x |= {"ventola": abs(c.ampere["N12a"]) > 3.0, "slitta": p["cl_traferro"] > 0.9 or 0.5 < abs(c.ampere["L20"]) < 2.6}
        perche = G.stato(x)
        if perche == "poco gas":
            c.comanda(pressione_gas=1)
        va = abs(c.ampere["L20"]) > 1.0
        return {"x": x, "va": va, "spia": c.luce("H80l") > 0.3, "perche": perche if va or perche == "poco gas" else "corrente", "volt": c.v("cl6", "31A"), "r": G.regime(x)}

    def _clima_comando(self):
        k = self.clima()
        if k is None:
            return "Non si può fare: il motore non parte"
        if not k["spia"]:
            return "La spia del pulsante non si accende, nessun clac"
        if not k["va"]:
            return "Spia accesa, nessun clac: il compressore non attacca"
        if k["x"]["slitta"]:
            return "Clac, poi stride e puzza di bruciato"
        return {"ghiaccio": "Clac, aria fredda. Dopo dieci minuti si scalda, poi torna fredda da sola", "gela": "Clac, poi attacca e stacca di continuo",
                "troppa pressione": "Clac, dopo un minuto stacca, poi riattacca"}.get(k["perche"], "Clac, i giri calano un attimo e tornano su")

    def _clima_bocchette(self):
        k = self.clima()
        if k is None:
            return "Non si può fare: il motore non parte"
        t = k["r"]["bocchette"] if k["va"] else G.FUORI
        return "%d °C, fuori ce ne sono 25" % round(t) + (", ma a volte sale a 20" if k["perche"] == "ghiaccio" else "") + (", e ne esce poca" if k["x"]["flusso"] < 0.6 else "")

    def _clima_fermo(self):
        x = {"gas": self.p["cl_gas"], "aria": self.p["cl_aria"]}
        return "%s bar su tutti e due" % virgola(G.fermo(x))

    def _clima_manometri(self):
        k = self.clima()
        if k is None:
            return "Non si può fare: il motore non parte"
        if not k["va"]:
            return "Fermi tutti e due a %s bar" % virgola(G.fermo(k["x"]))
        b, a = virgola(k["r"]["bassa"]), virgola(k["r"]["alta"])
        if k["perche"] == "troppa pressione":
            return f"Bassa {b}, alta sale fino a 28 bar e il compressore stacca"
        return f"Bassa {b}, alta {a} bar" + (". Dopo dieci minuti la bassa crolla sotto zero, poi si riprende" if k["perche"] == "ghiaccio" else "")

    def _clima_tubi(self):
        k = self.clima()
        if k is None:
            return "Non si può fare: il motore non parte"
        if not k["va"]:
            return "Tutti a 25 °C"
        r = k["r"]
        return "Mandata %d, liquido %d, ritorno %d °C" % (round(r["mandata"]), round(r["liquido"]), round(r["ritorno"])) + (". Il tubo del liquido è freddo dopo la piega" if self.p["cl_strozza"] < 0.6 else ". Brina sulla valvola" if self.p["cl_valvola"] < 0.6 else "")

    def _clima_perdite(self):
        return "Suona e luccica: " + self.p["cl_dove"] if self.p["cl_dove"] else "Nessuna traccia"

    def _clima_recupero(self):
        return "%d grammi" % (round(self.p["cl_gas"] / 10) * 10) + (", e molta aria" if self.p["cl_aria"] > 0.3 else "")

    def _clima_tenuta(self):
        x = {"gas": 0.0, "aria": 0.0, "acqua": self.p["cl_acqua"]}
        m = G.vuoto(x, 1013.0, 15.0, self.p["cl_perde"])
        return "%d mbar, dopo dieci minuti %d" % (round(m), round(G.tenuta(x, m, 10.0, self.p["cl_perde"])))

    def _clima_sensore(self):
        if not self.metti("mar").dialoga():
            return "Non si può fare: lo strumento non dialoga"
        x = {"gas": self.p["cl_gas"], "aria": self.p["cl_aria"], "sensore": self.p["cl_sensore"]}
        v = max(G.fermo(x), 0.0)
        return "Strumento %s, manometro %s bar" % (virgola(G.sensore(x, v)), virgola(v))

    def _clima_traferro(self):
        return virgola(self.p["cl_traferro"]) + " mm"

    def _clima_bobina(self):
        self.metti("fermo")
        r = self.circuito.e["L20"].get("r", 0)
        return "interrotta" if r >= 1e9 else "3,7 ohm"

    def _clima_volt(self):
        k = self.clima()
        if k is None:
            return "Non si può fare: il motore non parte"
        return "Più di 12 V" if k["volt"] > 12 else virgola(abs(k["volt"])) + " V"

    def _clima_filtro(self):
        return "Pulito, aria forte" if self.p["cl_flusso"] > 0.9 else "Intasato di foglie e polvere, aria fiacca" if self.p["cl_flusso"] < 0.6 else "Pulito, ma l'aria è un po' fiacca"

    # --- tutto insieme ---------------------------------------------------------------------------------------------
    def firma(self):
        """Tutto quello che si puo' sapere di quest'auto."""
        out = {"prova " + d["id"]: self.prova(d["id"]) for d in DATI["prove"]}
        for s in ("mar", "minimo", "alto"):
            out |= {f"{s} {k}": v for k, v in self.metti(s).parametri().items()}
        out |= {"spie": ", ".join(self.spie()), "codici": ", ".join(self.codici()), "altre": ", ".join(self.altre_centraline()), "strumento": "acceso" if self.metti("mar").strumento() else "spento"}
        self.metti("fermo")
        return out
