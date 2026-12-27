class_name ClimaGas
extends RefCounted
## Il circuito del gas del climatizzatore: gli stessi conti di tests/clima_gas.py, cambiarli insieme.
##
## La curva di saturazione dell'R134a e' una tabella pubblicata; quantita' di gas e olio dal manuale Fiat. Come si spostano pressioni e temperature
## con un difetto e' un modello semplice, tarato sui valori usuali di officina: serve a imparare il ragionamento, non a progettare.
## Pressioni in bar al manometro; temperature in gradi; gas in grammi; aria = bar di aria rimasta nel circuito; acqua in grammi.

const SATURAZIONE := [[-60, 0.159], [-40, 0.512], [-26, 1.017], [-20, 1.327], [-10, 2.006], [0, 2.928], [10, 4.146], [20, 5.717], [30, 7.702], [40, 10.17], [50, 13.18], [60, 16.82], [70, 21.17], [80, 26.33], [90, 32.44], [100, 39.72]]
const ATMOSFERA := 1.013
const CARICA := 500.0
const VOLUME := 2.6        ## Litri dentro tutto il circuito, stimati.
const MINIMA := 3.0        ## Sotto e sopra la centralina tiene spento il compressore.
const MASSIMA := 28.0
const FUORI := 25.0        ## L'officina di tutte le prove.
const SANO := {"gas": 500.0, "aria": 0.0, "acqua": 0.0, "valvola": 1.0, "strozza": 1.0, "spirali": 1.0, "slitta": false, "flusso": 1.0, "ventola": true, "sensore": -1.0}


## Pressione assoluta di equilibrio tra liquido e vapore.
static func p_sat(t: float) -> float:
	t = clampf(t, SATURAZIONE[0][0], SATURAZIONE[-1][0])
	for i in SATURAZIONE.size() - 1:
		var a: float = SATURAZIONE[i][0]
		var b: float = SATURAZIONE[i + 1][0]
		if t <= b:
			var k := (1.0 / (a + 273.15) - 1.0 / (t + 273.15)) / (1.0 / (a + 273.15) - 1.0 / (b + 273.15))
			return SATURAZIONE[i][1] * pow(SATURAZIONE[i + 1][1] / SATURAZIONE[i][1], k)
	return SATURAZIONE[-1][1]


static func t_sat(p: float) -> float:
	var lo: float = SATURAZIONE[0][0]
	var hi: float = SATURAZIONE[-1][0]
	for _i in 40:
		var m := (lo + hi) / 2.0
		if p_sat(m) < p:
			lo = m
		else:
			hi = m
	return lo


## Tutto fermo da un'ora: una pressione sola. Finche' c'e' una goccia di liquido dipende dalla temperatura, NON da quanto gas c'e'.
static func fermo(x: Dictionary, t := FUORI) -> float:
	var vapore: float = x.gas / 1000.0 / 102.03 * 8.314 * (t + 273.15) / VOLUME * 10.0
	return minf(p_sat(t), vapore) + x.aria * (t + 273.15) / 293.15 - ATMOSFERA


## Quello che la centralina legge. Un sensore guasto da' sempre lo stesso numero.
static func sensore(x: Dictionary, bar: float) -> float:
	return x.sensore if x.sensore >= 0.0 else maxf(bar, 0.0)


## Uscita del sensore K120 alimentato a 5 volt: dritta tra 3,018 e 29,508 bar. I due estremi, 10 e 90 per cento, sono stimati.
static func volt(bar: float) -> float:
	return 5.0 * clampf(0.10 + 0.80 * (bar - 3.018) / (29.508 - 3.018), 0.04, 0.96)


## Clima acceso da dieci minuti, ventola dell'abitacolo alla terza, ricircolo: pressioni e temperature.
static func regime(x: Dictionary, alto := false, t := FUORI) -> Dictionary:
	var passo := 1.0 if alto else 0.92
	var nutre := clampf((x.gas - 120.0) / 310.0, 0.0, 1.0)
	var passa := minf(nutre, x.valvola * x.strozza)
	var spinge: float = x.spirali * (0.5 if x.slitta else 1.0)
	var troppo := maxf(0.0, (x.gas - 560.0) / 100.0)
	var resa := passa * spinge * passo
	var evapora: float = 1.0 + 15.0 * (1.0 - passo) - 27.0 * (1.0 - passa) * spinge + 18.0 * (1.0 - spinge) + 6.0 * troppo + 5.0 * x.aria - 11.0 * (1.0 - x.flusso)
	var cala := (4.0 + 14.0 * resa) * (1.0 if x.ventola else 3.2)
	var condensa := t + 8.0 + cala + 15.0 * troppo
	var alta: float = p_sat(condensa) + 2.2 * x.aria - ATMOSFERA
	var bassa := minf(p_sat(evapora) - ATMOSFERA, alta)
	var bocchette: float = t - resa / passo * (t - maxf(evapora, 0.0) - 4.0) * (1.0 if x.aria < 0.3 else 0.8)
	if troppo > 0.0 or not x.ventola:
		bocchette += 5.0
	return {"bassa": bassa, "alta": alta, "evapora": evapora, "condensa": condensa, "bocchette": minf(bocchette, t), "mandata": condensa + 22.0 + 14.0 * (1.0 - passa), "liquido": condensa - 6.0, "ritorno": evapora + 6.0 + 24.0 * (1.0 - passa),
		"resa": resa}


## Perche' il compressore gira o non gira: "va", "poco gas", "troppa pressione", "gela", "ghiaccio" (acqua nella valvola).
static func stato(x: Dictionary, t := FUORI) -> String:
	if sensore(x, fermo(x, t)) < MINIMA:
		return "poco gas"
	var r := regime(x, false, t)
	if sensore(x, r.alta) > MASSIMA:
		return "troppa pressione"
	if x.acqua > 1.0:
		return "ghiaccio"
	return "gela" if r.evapora < -4.0 and x.flusso < 0.6 else "va"


# --- Stazione di ricarica -------------------------------------------------------------------------------------------

## Grammi tirati fuori in tanti minuti.
static func recupera(x: Dictionary, minuti: float) -> float:
	var preso: float = x.gas * (1.0 - exp(-minuti / 4.0))
	x.gas -= preso
	if x.gas < 5.0:
		preso += x.gas
		x.gas = 0.0
		x.aria *= 0.3
	return preso


## Pompa accesa: nuova pressione assoluta in mbar. L'acqua bolle via solo sotto la sua pressione di vapore.
static func vuoto(x: Dictionary, mbar: float, minuti: float, perde := 0.0) -> float:
	var fondo := 3.0 + 60.0 * perde
	for _i in roundi(minuti * 6.0):
		mbar = fondo + (mbar - fondo) * exp(-1.0 / 6.0 / 2.2)
		if x.acqua > 0.0 and mbar < 32.0:
			x.acqua = maxf(0.0, x.acqua - 0.24 / 6.0)
			mbar = maxf(mbar, 7.0)
	x.aria = maxf(mbar - 3.0, 0.0) / 1000.0
	return mbar


## Pompa spenta: se risale e si ferma e' acqua, se risale sempre e' un buco.
static func tenuta(x: Dictionary, mbar: float, minuti: float, perde := 0.0) -> float:
	var tetto := 30.0 if x.acqua > 0.05 else mbar
	var out := maxf(mbar, tetto - (tetto - mbar) * exp(-minuti / 3.0)) + 45.0 * perde * minuti
	out = minf(out, 1013.0)
	x.aria = maxf(out - 3.0, 0.0) / 1000.0
	return out
