class_name Paziente
extends RefCounted
## L'auto intera da diagnosticare: gli stessi conti di tests/paziente.py, cambiarli insieme. Dati: res://dati/diagnosi.json.
## Un guasto cambia le condizioni del motore ("p"), il circuito elettrico ("circuito") o l'esito di una prova a mano ("esiti").

const MINIMO := 820.0
const ALTO := 3000.0
const ARIA := 8.0          ## kg/h al minimo, da sano.
const PASSI := 45.0        ## Passi dell'attuatore al minimo.
const COLLETTORE := 360.0  ## mbar al minimo.
const LIMITE := 25.0       ## Correzione massima della miscela, %.
const SOGLIA := 18.0       ## Oltre questa correzione si accende la spia.
const PORTE := {"N50": "serratura guida", "N51": "serratura passeggero", "N55": "serratura dietro a sinistra", "N56": "serratura dietro a destra"}
## Oltre alle frecce: il body computer ne sente l'assorbimento.
const CONTROLLATE := ["LRN", "LTs", "LTd", "S3", "D40s", "D40t", "SD", "SS", "PD", "PS", "PAD", "PAS"]
const FRECCE := {1: ["sinistra", ["LSf", "LPs", "F20"]], 2: ["destra", ["LDf", "LPd", "F21"]]}
const NON_PARTE := "Non si può fare: il motore non parte"
const NON_GIRA := "Non si può fare: il motorino non gira"
const ALTOPARLANTI := [["P35", "davanti a sinistra"], ["P36", "davanti a destra"], ["P40", "dietro a sinistra"], ["P41", "dietro a destra"]]
const AIRBAG := [["ag1", "airbag di chi guida"], ["ag4", "airbag del passeggero"], ["ag5", "pretensionatore di guida"], ["ag6", "pretensionatore del passeggero"], ["ag7", "interruttore del passeggero"]]
const CON_MOTORE := ["strada", "fumo", "bolle", "manicotto", "pedale_tenuto", "pedale_servo", "sterzo_aiuto", "supporti", "contropressione", "scarico", "calore_ruote", "frizione_slitta", "frizione_rumore"]

static var _dati := {}
static var _sane := {}     ## Stati gia' calcolati del circuito sano: risolverlo da capo costa.

var guasto := {}           ## Il primo, se sono piu' d'uno.
var guasti := []
var id_circuito := ""
var p := {}
var esiti := {}
var circuito: Circuito
var stato := "fermo"       ## fermo, mar, minimo, alto (3000 giri).
var caldo := true
var gira := false
var acceso := false
var _fatti := {}


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/diagnosi.json"))
	return _dati


static func virgola(x: float, cifre := 1) -> String:
	return (("%." + str(cifre) + "f") % x).replace(".", ",")


static func scheda_guasto(i: String) -> Dictionary:
	for g in dati().guasti:
		if g.id == i:
			return g
	return {}


## `id_guasto`: uno, o due insieme uniti da +.
func _init(id_guasto := "") -> void:
	for i in id_guasto.split("+", false):
		var g := scheda_guasto(i)
		if g:
			guasti.append(g)
	guasto = guasti[0] if guasti else {}
	p = dati().sano.duplicate(true)
	for g: Dictionary in guasti:
		p.merge(g.get("p", {}), true)
		for k: String in g.get("esiti", {}):  # in strada si sentono tutti e due
			esiti[k] = "%s. %s" % [esiti[k], g.esiti[k]] if esiti.has(k) else g.esiti[k]
	id_circuito = "+".join(guasti.filter(func(g: Dictionary) -> bool: return g.has("circuito")).map(func(g: Dictionary) -> String: return g.circuito))
	circuito = Circuito.new(id_circuito)
	metti("fermo")


func ha(i: String) -> bool:
	return guasti.any(func(g: Dictionary) -> bool: return g.id == i)


# --- Stato dell'auto --------------------------------------------------------------------------------------------------
func metti(nuovo: String, a_caldo := true) -> Paziente:
	stato = nuovo
	caldo = a_caldo
	var c := circuito
	var fatti := _sane if c.guasto.is_empty() else _fatti
	var chiave := "%s %s %s" % [stato, _puo(), c.bruciati.keys()]
	if fatti.has(chiave):
		var f: Array = fatti[chiave]
		c.comandi = f[0].duplicate()
		c.bruciati = f[1].duplicate()
		c.chiusi = f[2]
		c.volt = f[3]
		c.ampere = f[4]
		c.acceso = f[5]
		c.gira = f[6]
		gira = f[7]
		acceso = c.acceso
		return self
	var zero := {}
	for k in c.comandi:
		zero[k] = 0
	c.comanda(zero)
	gira = false
	if stato != "fermo":
		c.comanda({"chiave": 1})
	if stato in ["minimo", "alto"]:
		c.comanda({"chiave": 2})
		gira = c.gira or c.acceso
		if c.acceso and not _puo():
			c.acceso = false
		c.comanda({"chiave": 1})
	acceso = c.acceso
	c.comanda({"strumento": 1})
	fatti[chiave] = [c.comandi.duplicate(), c.bruciati.duplicate(), c.chiusi, c.volt, c.ampere, c.acceso, c.gira, gira]
	return self


func _puo() -> bool:
	return _somma(p.compressione) / 4.0 > 6.0 and p.pressione > 1.5


func _somma(a: Array) -> float:
	return a.reduce(func(s: float, x: float) -> float: return s + x, 0.0)


func _muto(i: String) -> bool:
	return circuito.e[i].get("muto", false)


## Cilindri che non scoppiano, da 1 a 4. Le candele consumate cedono solo sotto sforzo.
func mancano() -> Array:
	return range(1, 5).filter(func(i: int) -> bool: return p.scintilla[i - 1] == 0 or p.iniettori[i - 1] == 0 or p.candela_crepata == i or p.compressione[i - 1] < 5)


func temperatura() -> float:
	return p.temperatura if caldo else 20.0


func ohm() -> float:
	return ohm_a(caldo)


## Gli ohm del sensore dell'acqua a motore caldo o freddo, col suo guasto se c'e'.
func ohm_a(a_caldo: bool) -> float:
	return p.ohm_acqua if p.ohm_acqua else ohm_buono(a_caldo)


func ohm_buono(a_caldo: bool) -> float:
	var t: Array = dati().ohm_acqua
	var x: float = p.temperatura if a_caldo else 20.0
	for i in t.size() - 1:
		if x <= t[i + 1][0]:
			return t[i][1] + (t[i + 1][1] - t[i][1]) * (x - t[i][0]) / (t[i + 1][0] - t[i][0])
	return t[-1][1]


## La temperatura che crede la centralina.
func letta() -> float:
	var t: Array = dati().ohm_acqua
	var r := ohm()
	for i in t.size() - 1:
		if r >= t[i + 1][1]:
			return t[i][0] + (t[i + 1][0] - t[i][0]) * (t[i][1] - r) / (t[i][1] - t[i + 1][1])
	return t[-1][0]


## Aria, giri, pressione nel collettore e miscela. La centralina calcola la benzina dalla pressione che legge.
func motore() -> Dictionary:
	var buoni := maxi(4 - mancano().size(), 1)
	var alto := stato == "alto"
	var vivi: Array = p.compressione.filter(func(x: float) -> bool: return x >= 5)
	var media := _somma(vivi) / maxi(vivi.size(), 1)
	var serve := ARIA * 4.0 / buoni * 12.0 / media  # meno scoppi buoni, piu' aria per stare a 820 giri
	var passi: float = 5.0 / ARIA * PASSI if p.attuatore_bloccato else maxf(PASSI * (serve - p.aria) / ARIA, 0.0)
	var giri: float = ALTO if alto else MINIMO * (passi / PASSI * ARIA + p.aria) / serve
	var vero: float = (300.0 if alto else COLLETTORE * serve / ARIA) + 80.0 * p.denti + p.tappato * (1.0 if alto else 0.1)
	var letto: float = vero + p.map_piu
	var spinta := sqrt((p.pressione + 1.0 - vero / 1000.0) / (4.5 - vero / 1000.0))  # portata degli iniettori
	var ricca: float = spinta * letto / vero * (1.0 + (p.vapori + p.gocciola) * (0.2 if alto else 1.0))
	ricca *= 1.0 - 0.06 * minf(p.aria / serve, 1.0) * (0.3 if alto else 1.0)
	if caldo and letta() < 40.0:
		ricca *= 1.2
	var correzione := (1.0 / ricca - 1.0) * 100.0
	if not mancano().is_empty():  # l'ossigeno non bruciato inganna la sonda: sembra magra
		correzione += 20.0
	if p.crepa:
		correzione += 5.0 if alto else 14.0
	var sonda: bool = p.sonda != "ferma" and caldo and circuito.ampere.K17 > 0.3
	correzione = clampf(correzione, -LIMITE, LIMITE) if sonda else 0.0
	var tempo := 3.2 * letto / COLLETTORE * (1.0 + correzione / 100.0) * (1.4 if letta() < 40.0 else 1.0)
	return {"giri": giri, "passi": 150.0 if p.attuatore_bloccato else 120.0 if alto else passi, "collettore": letto, "correzione": correzione, "chiusa": sonda, "tempo": tempo}


# --- Strumento di diagnosi --------------------------------------------------------------------------------------------
func strumento() -> bool:
	return circuito.v("o1", "31") > 9.0


func dialoga() -> bool:
	return strumento() and circuito.comandi.chiave > 0 and circuito.chiusi.M10r and not _muto("CANc")


## Parametri letti adesso, {id: testo}; vuoto se lo strumento non dialoga col motore.
func parametri() -> Dictionary:
	if not dialoga():
		return {}
	var c := circuito
	var out := {"giri": "0", "giri_avvio": "-", "batteria": virgola(c.v("30", "31")), "acqua": "%d" % roundi(letta()), "collettore": "%d" % roundi(1013 + p.map_piu), "farfalla": "0", "passi": "-", "anticipo": "-",
		"iniezione": "-", "correzione": "-", "sonda_monte": "-", "sonda_valle": "-", "fase": "-"}
	if stato in ["minimo", "alto"]:
		out.giri_avvio = "250 a tratti" if gira and p.segnale_giri < 0.3 else "0" if _muto("K46") or not gira else "250"
	if p.farfalla_salta:
		out.farfalla = "0, poi salta aprendo piano"
	if not acceso:
		return out
	var m := motore()
	var alto := stato == "alto"
	out.giri = _giri(m) + (", trema" if not mancano().is_empty() else "")
	out.collettore = "%d" % roundi(m.collettore)
	if alto:
		out.farfalla = "9, a salti" if p.farfalla_salta else "9"
	out.passi = "%d" % roundi(m.passi)
	out.anticipo = "%d" % ((28 if alto else 8) - (6 if p.battito_muto else 0))
	out.iniezione = virgola(m.tempo)
	out.correzione = "%+d" % roundi(m.correzione) if m.chiusa else "ferma: non corregge"
	out.sonda_monte = "oscilla piano 0,3 - 0,6" if m.chiusa and p.sonda == "lenta" else "oscilla 0,1 - 0,8" if m.chiusa else "ferma a 0,45"
	out.sonda_valle = "ferma a 0,45" if not caldo or c.ampere.K18 < 0.3 else "oscilla come a monte" if p.valle == "oscilla" else "ferma a 0,65"
	out.fase = "assente" if p.fase_muta else "presente"
	return out


func _giri(m: Dictionary) -> String:
	return "%d" % (roundi(m.giri / 10.0) * 10)


## Errori della centralina motore, dopo aver provato ad avviare e un giro con l'auto calda.
func codici() -> Array:
	var prima := [stato, caldo]
	var c := circuito
	var out := {}
	metti("minimo")
	if (_muto("K46") or p.segnale_giri < 0.3) and gira:
		out["P0335"] = true
	if c.v("30", "31") < (12.9 if acceso else 10.5):
		out["P0560"] = true
	if p.ohm_acqua:
		out["P0115"] = true
	if acceso:
		var manca := mancano()
		for i in manca:
			out["P030%d" % i] = true
		for i in 4:
			if p.iniettori[i] == 0:
				out["P020%d" % (i + 1)] = true
		if manca.size() > 1 or p.scintilla_debole:
			out["P0300"] = true
		for x in [["K17", "P0135"], ["K18", "P0141"], ["L10", "P0443"]]:
			if c.ampere[x[0]] < 0.1:
				out[x[1]] = true
		for x in [[p.farfalla_salta, "P0120"], [p.sonda == "ferma", "P0130"], [p.sonda == "lenta", "P0133"], [p.battito_muto, "P0325"], [p.fase_muta, "P0340"], [p.valle == "oscilla", "P0420"], [p.attuatore_bloccato, "P0505"], [absf(p.map_piu) > 60.0, "P0105"]]:
			if x[0]:
				out[x[1]] = true
		for s in ["minimo", "alto"]:
			metti(s)
			var k: float = motore().correzione
			if absf(k) > SOGLIA and manca.is_empty():
				out["P0171" if k > 0.0 else "P0172"] = true
	var leggibili := metti("mar").dialoga()
	metti(prima[0], prima[1])
	var lista := out.keys()
	lista.sort()
	return lista if leggibili else []


## Quello che dicono ABS, servosterzo e body computer: solo descrizioni, senza codici inventati.
func altre_centraline() -> Array:
	var prima := [stato, caldo]
	metti("mar")
	var motore_risponde := dialoga()
	var acceso_ := strumento()
	metti(prima[0], prima[1])
	if not acceso_:
		return []
	var out := []
	if _muto("CANc"):
		out.append("Body computer: nessuna risposta da motore e ABS")
	elif not motore_risponde:
		out.append("Body computer: nessuna risposta dal motore")
	if p.abs != "":
		out.append("ABS: segnale assente, %s" % p.abs)
	if p.sterzo:
		out.append("Servosterzo: guasto interno del piantone")
	metti("mar")
	if circuito.v("ab", "31F") < 6.0:
		out.append("Airbag: nessuna risposta dalla centralina")
	else:
		for x in AIRBAG:
			if circuito.v(x[0], "31F") > 6.0:
				out.append("Airbag: %s, circuito interrotto" % x[1])
	metti(prima[0], prima[1])
	return out


## Le spie che restano accese dopo l'avviamento (o in MAR, se non parte).
func spie() -> Array:
	var prima := [stato, caldo]
	var errori := codici()
	metti("minimo")
	var out := []
	if acceso:
		if circuito.luce("E50s") > 0.1:
			out.append("batteria")
		if not mancano().is_empty() or p.scintilla_debole:
			out.append("motore, lampeggiante")
		elif not errori.is_empty():
			out.append("motore, fissa")
		if p.olio[0] < 0.4 or p.spia_olio:
			out.append("olio")
		if p.scalda:
			out.append("temperatura")
	elif _muto("CANc"):
		out.append("chiave")
	elif circuito.v("e1", "31") > 6.0 and not circuito.chiusi.M10r:
		out.append("motore spenta anche in MAR")
	if ([CONTROLLATE] + FRECCE.values().map(func(f: Array) -> Array: return f[1])).any(func(f: Array) -> bool: return f.any(func(i: String) -> bool: return circuito.e[i].get("r", 0.0) >= 1e9)):  # le controlla il body computer, da solo
		out.append("avaria luci")
	if circuito.luce("E50a") > 0.5:
		out.append("airbag")
	for x in [[p.abs != "", "ABS"], [p.sterzo, "servosterzo"], [p.livello_freni, "freni"]]:
		if x[0]:
			out.append(x[1])
	metti(prima[0], prima[1])
	return out


# --- Prove ------------------------------------------------------------------------------------------------------------
static func scheda_prova(i: String) -> Dictionary:
	for d in dati().prove:
		if d.id == i:
			return d
	return {}


## Il risultato di una prova, come lo si legge o lo si sente.
func prova(i: String) -> String:
	if esiti.has(i):
		return esiti[i]
	var d := scheda_prova(i)
	var r: String
	if d.has("sano"):
		r = d.sano if not i in CON_MOTORE or metti("minimo").acceso else NON_PARTE
	else:
		r = call("_" + i)
	metti("fermo")
	return r


func _avviamento() -> String:
	metti("minimo")
	if acceso:
		return "Parte subito"
	if gira:
		return "Il motorino gira velocissimo, a vuoto. Non parte" if _somma(p.compressione) < 8.0 else "Il motorino gira bene, non parte"
	return "Il motorino non ce la fa: un clic, o un giro lentissimo"


func _minimo() -> String:
	if not metti("minimo").acceso:
		return NON_PARTE
	var m := motore()
	var giri := _giri(m) + " giri"
	if not mancano().is_empty():
		return giri + ", trema: mancano dei colpi"
	if p.attuatore_bloccato:
		return giri + ", quasi si spegne"
	if m.passi < 5.0:
		return giri + ", alto e ballerino"
	return giri + (", ruvido" if p.denti else ", appena mosso" if m.passi < 30.0 else ", regolare")


func _coda() -> String:
	if not metti("minimo").acceso:
		return NON_PARTE
	if not circuito.comanda({"motore_caldo": 1}).ampere.N12a > 3.0:
		return "Sale oltre 105 °C, la ventola non parte"
	return "La ventola parte, ma la temperatura sale ancora" if p.scalda else "La ventola parte a 95 °C e la temperatura scende"


func _batteria_riposo() -> String:
	metti("fermo")
	return virgola(circuito.v("30")) + " V"


## Senza relè dell'iniezione il motore non parte: si misura con calma.
func _batteria_avvio() -> String:
	metti("fermo")
	var c := circuito
	var r: float = c.e.T09.get("r", 0.003)
	c.e.T09.r = 1e9
	c.comanda({"chiave": 2})
	var x := c.v("30")
	c.e.T09.r = r
	c.comanda({"chiave": 0})
	return virgola(x) + " V"


func _ricarica() -> String:
	if not metti("minimo").acceso:
		return NON_PARTE
	circuito.comanda({"luci": 2})
	return virgola(circuito.v("30")) + " V"


func _massa_motore() -> String:
	metti("fermo")
	var c := circuito.comanda({"chiave": 2})
	var x := absf(c.v("31M")) if c.comandi.chiave == 2 else 0.0  # partito subito: caduta trascurabile
	return "Meno di 0,5 V" if x < 0.5 else virgola(x) + " V"


func _masse() -> String:
	metti("minimo")
	var c := circuito.comanda({"luci": 2, "freno": 1, "retro": 1, "ventola": 4, "lunotto": 1, "clacson": 1, "tergi": 1, "fendinebbia": 1, "retronebbia": 1, "tergilunotto": 1})
	var out := []
	for x in [["morsetto della batteria", "n1", "0"], ["riscaldamento (C16)", "31C", "31"], ["fanale destro", "rd", "31"], ["fanale sinistro", "rs", "31"], ["centralina motore", "31E", "31"], ["fendinebbia (C11)", "31A", "31"], ["piedi del passeggero (C20)", "31D", "31"], ["portellone", "31T", "31"]]:
		if absf(c.v(x[1], x[2])) > 0.3:
			out.append(x[0])
	return "Caduta su: " + ", ".join(out) if out else "Tutte sotto 0,3 V"


func _fusibili() -> String:
	_servizi()
	metti("minimo")
	var c := circuito
	var out := c.e.keys().filter(func(i: String) -> bool: return c.e[i].tipo == "fusibile" and (c.bruciati.has(i) or c.e[i].get("r", 0.0) >= 1e9))
	out.sort()
	return "Bruciato: " + ", ".join(out) if out else "Tutti interi"


func _rele() -> String:
	metti("minimo")
	var c := circuito
	var out := {}
	for k in [{"luci": 3, "clacson": 1, "motore_caldo": 1, "fendinebbia": 1, "ventola": 1, "clima": 1}, {"motore_caldo": 2}]:
		c.comanda(k)
		for i: String in c.e:
			if c.e[i].tipo == "rele" and i[0] == "T" and c.chiusi[i] and c.e[i].get("r", 0.0) >= 1e9:
				out[i] = true
	var lista := out.keys()
	lista.sort()
	return "Scatta ma non fa passare corrente: " + ", ".join(lista) if lista else "Tutti chiudono"


func _giro_luci() -> String:
	metti("mar")
	var c := circuito
	var male := []
	for x in [["luci", 1, "PD PS PAD PAS LTs LTd"], ["luci", 2, "LDa LSa"], ["luci", 3, "LDb LSb"], ["freno", 1, "SD SS S3"], ["retro", 1, "RD"]]:
		var k := {"luci": 0, "freno": 0, "retro": 0}
		k[x[0]] = x[1]
		c.comanda(k)
		for i in x[2].split(" "):
			if c.luce(i) < 0.5:
				male.append(c.e[i].nome.split(" (")[0].to_lower())
	c.comanda({"luci": 1, "retro": 0, "fendinebbia": 1})
	for x in [["F15", "fendinebbia sinistro"], ["F16d", "fendinebbia destro"]]:
		if c.luce(x[0]) < 0.5:
			male.append(x[1])
	c.comanda({"luci": 2, "fendinebbia": 0, "retronebbia": 1})
	if c.luce("LRN") < 0.5:
		male.append("retronebbia (spia %s)" % ("accesa" if c.luce("E50r") > 0.5 else "spenta"))
	c.comanda({"luci": 0, "retronebbia": 0})
	for k in FRECCE:
		c.comanda({"frecce": k})
		var spente: Array = FRECCE[k][1].filter(func(i: String) -> bool: return c.luce(i) < 0.5)
		if spente.size() == 3:
			male.append("tutte le frecce a " + FRECCE[k][0])
		else:
			male.append_array(spente.map(func(i: String) -> String: return c.e[i].nome.split(" (")[0].to_lower()))
	c.comanda({"frecce": 0, "emergenza": 1})
	if FRECCE.values().all(func(f: Array) -> bool: return f[1].all(func(i: String) -> bool: return c.luce(i) < 0.5)):
		male.append("emergenza")
	c.comanda({"emergenza": 0})
	return "Spente o fioche: " + ", ".join(male) if male else "Tutte accese"


func _servizi() -> Array:
	metti("mar")
	var c := circuito
	var male := []
	for x in [["clacson", 1, "N30", 2, "clacson"], ["tergi", 1, "N15a", 2, "tergi lento"], ["tergi", 2, "N15b", 4, "tergi veloce"], ["lava", 1, "N22", 1, "lavavetri"], ["lava", 2, "N22", 1, "lavalunotto"], ["tergilunotto", 1, "N16", 2, "tergilunotto"], ["lunotto", 1, "LUN", 6, "lunotto"],
			["ventola", 1, "N85", 2, "ventola alla 1"], ["ventola", 2, "N85", 4, "ventola alla 2"], ["ventola", 3, "N85", 6, "ventola alla 3"], ["ventola", 4, "N85", 10, "ventola alla 4"],
			["vetro_guida", 1, "N60", 5, "vetro guida (alza)"], ["vetro_guida", 2, "N60", 5, "vetro guida (abbassa)"], ["vetro_pass", 1, "N61", 5, "vetro passeggero (alza)"], ["vetro_pass", 2, "N61", 5, "vetro passeggero (abbassa)"],
			["serrature", 1, "N50 N51 N55 N56", 2, "chiudi"], ["serrature", 2, "N50 N51 N55 N56", 2, "apri"]]:
		c.comanda({x[0]: x[1]})
		var motorini: Array = x[2].split(" ")
		var fermi := motorini.filter(func(m: String) -> bool: return absf(c.ampere[m]) < x[3])
		if fermi and motorini.size() == 1:
			male.append(x[4])
		elif fermi.size() == 4:
			male.append("serrature (%s)" % x[4])
		elif fermi:  # delle quattro serrature dice quali
			male.append(", ".join(fermi.map(func(m: String) -> String: return "%s (%s)" % [PORTE[m], x[4]])))
		c.comanda({x[0]: 0})
	if absf(c.comanda({"tergi": 1, "retro": 1}).ampere.N16) < 2.0:
		male.append("tergilunotto in retromarcia")
	c.comanda({"tergi": 0, "retro": 0})
	if c.v("f6", "31T") > 6.0:
		male.append("tergilunotto (si ferma dove capita)")
	if c.v("o1", "31") < 9.0:
		male.append("radio")
	return male


## Una porta alla volta, poi tutto chiuso con la lente nelle tre posizioni, poi il portellone.
func _luci_interne() -> String:
	metti("mar")
	var c := circuito
	var male := []
	var buie := []
	for k in 4:
		if c.comanda({"porta": k + 1}).luce("LPI") < 0.5:
			buie.append(["guida", "passeggero", "dietro sinistra", "dietro destra"][k])
	if buie.size() == 4:
		male.append("nessuna porta la accende")
	elif buie:
		male.append("non si accende con: " + ", ".join(buie))
	if c.comanda({"porta": 0}).luce("LPI") > 0.5:
		male.append("accesa a porte chiuse" + (", anche con la lente su spenta" if c.comanda({"plafoniera": 1}).luce("LPI") > 0.5 else ""))
	if c.comanda({"plafoniera": 2}).luce("LPI") < 0.5:
		male.append("spenta anche su 'sempre accesa'")
	c.comanda({"plafoniera": 0})
	if c.luce("E50p") > 0.5:
		male.append("spia delle porte accesa a tutto chiuso")
	if c.comanda({"bagagliaio": 1}).luce("LBA") < 0.5:
		male.append("bagagliaio buio, spia " + ("accesa" if c.luce("E50p") > 0.5 else "spenta"))
	c.comanda({"bagagliaio": 0})
	if male.is_empty():
		return "Ogni porta accende, tutto chiuso si spegne"
	var testo := "; ".join(male)
	return testo[0].to_upper() + testo.substr(1).to_lower()


func _prova_radio() -> String:
	metti("mar")
	circuito.comanda({"radio": 1})
	var muti := []
	for x in ALTOPARLANTI:
		if absf(circuito.ampere[x[0]]) < 0.2:
			muti.append(x[1])
	metti("fermo")
	var ora := circuito.v("o1", "31D") > 6.0
	circuito.comanda({"radio": 0})
	if muti.size() == 4:
		return "Non si accende"
	return ("Suonano tutti e quattro" if muti.is_empty() else "Muto: " + ", ".join(muti)) + (", l'ora resta" if ora else ", l'ora si perde")


func _spia_airbag() -> String:
	metti("mar")
	var out := "Avaria accesa fissa" if circuito.luce("E50a") > 0.5 else "Avaria spenta"
	var accesa := circuito.comanda({"airbag_pass": 1}).luce("E50d") > 0.5
	var spenta := circuito.comanda({"airbag_pass": 0}).luce("E50d") < 0.5
	return out + (", la spia gialla segue l'interruttore" if accesa and spenta else ", la spia gialla non si accende")


func _presa_corrente() -> String:
	metti("mar")
	var c := circuito.comanda({"luci": 1})
	var out := ["Tensione presente" if c.v("pb", "31D") > 11.0 else "Niente tensione", "anello acceso" if c.luce("LP50") > 0.5 else "anello spento"]
	out.insert(1, "il pomello scalda e scatta fuori" if c.comanda({"accendisigari": 1}).ampere.ACC > 5.0 else "il pomello resta freddo")
	c.comanda({"accendisigari": 0, "luci": 0})
	return ", ".join(out)


func _portellone() -> String:
	metti("mar")
	var c := circuito.comanda({"portellone": 1})
	var scatta := "Scatta" if absf(c.ampere.N57) > 2.0 else "Non scatta: %s V alla sua spina" % virgola(absf(c.v("tp2", "31T")))
	c.comanda({"portellone": 0})
	return scatta + (". Da chiuso la luce resta accesa" if c.luce("LBA") > 0.5 else ". Da chiuso la luce è spenta")


func _giro_servizi() -> String:
	var male := _servizi()
	return "Non vanno: " + ", ".join(male) if male else "Tutto funziona"


func _pompa_va() -> bool:
	metti("mar")
	return circuito.ampere.N40 > 3.0


func _pompa() -> String:
	return "Ronza circa 3 secondi, poi tace" if _pompa_va() else "Silenzio"


func _inerziale() -> String:
	return "Scattato" if circuito.e.I50.get("r", 0.0) >= 1e9 else "Premuto, a posto"


func _scintilla() -> String:
	var c := metti("mar").circuito.comanda({"chiave": 2})
	if not (c.gira or c.acceso):
		return NON_GIRA
	if not c.ampere.A30 > 1.5 or _muto("K46") or _muto("CANc"):
		return "Assente su tutti e quattro"
	var senza := range(1, 5).filter(func(i: int) -> bool: return p.scintilla[i - 1] == 0)
	return "Manca su: " + ", ".join(senza) if senza else "Scocca su tutti e quattro"


func _bar(k: String) -> String:
	return " - ".join(p[k].map(func(x: float) -> String: return virgola(x))) + " bar"


func _compressione() -> String:
	metti("fermo")
	circuito.comanda({"chiave": 2})
	return _bar("compressione") if circuito.gira or circuito.acceso else NON_GIRA


func _ohm_iniettori() -> String:
	return " - ".join(p.iniettori.map(func(x: float) -> String: return "14,5" if x else "interrotto")) + " ohm"


## Compressione relativa: si confrontano i cilindri tra loro, quindi quattro cilindri bassi uguali sembrano buoni.
func _relativa() -> String:
	if not "bar" in _compressione():
		return NON_GIRA
	var k: Array = p.compressione
	if _somma(k) < 8.0:
		return "Corrente piatta: nessuna compressione"
	var bassi := range(1, 5).filter(func(i: int) -> bool: return k[i - 1] < 0.8 * k.max())
	return "Picchi bassi su: " + ", ".join(bassi) if bassi else "Quattro picchi uguali"


func _onda_giri() -> String:
	metti("fermo")
	var c := circuito.comanda({"chiave": 2})
	if not (c.gira or c.acceso):
		return NON_GIRA
	return virgola(0.0 if _muto("K46") else 1.9 * p.segnale_giri) + " V"


func _ondulazione() -> String:
	if not metti("minimo").acceso:
		return NON_PARTE
	return "Meno di 0,1 V" if p.ondulazione < 0.1 or circuito.e.A10.get("spento", false) else virgola(p.ondulazione) + " V"


## Ampere che escono dalla batteria a chiave tolta, senza lo strumento collegato.
func assorbe() -> float:
	metti("fermo")
	var x := absf(circuito.comanda({"strumento": 0}).ampere.A1)
	circuito.comanda({"strumento": 1})
	return x


func _assorbimento() -> String:
	return "%d mA" % (roundi(assorbe() * 100.0) * 10)


## Il ramo che consuma: quello che da solo fa piu' di 50 mA.
func _togli_fusibili() -> String:
	metti("fermo")
	var c := circuito.comanda({"strumento": 0})
	var chi := c.e.keys().filter(func(i: String) -> bool: return c.e[i].tipo == "fusibile" and absf(c.ampere[i]) > 0.05 and i != "F01")
	chi.sort()
	var tanto := absf(c.ampere.A1) > 0.05
	c.comanda({"strumento": 1})
	return "Crolla sfilando " + ", ".join(chi) if chi else "Crolla sfilando F01: tutta la plancia" if tanto else "Nessuno la cambia"


func _volt_can() -> String:
	metti("mar")
	if not circuito.chiusi.M10r:
		return "0,0 V e 0,0 V: la centralina motore è spenta"
	return "0,0 V e 5,0 V" if _muto("CANc") else "0,4 V e 4,6 V"


func _caduta(comandi: Dictionary, a: String, b: String) -> String:
	metti("mar")
	circuito.comanda(comandi)
	var x := absf(circuito.v(a, b))
	return "Meno di 0,3 V" if x < 0.3 else virgola(x) + " V"


func _caduta_pompa() -> String:
	return _caduta({}, "p1", "p3")


func _caduta_ventola() -> String:
	return _caduta({"motore_caldo": 1}, "v2", "v8")


func _volt_faro() -> String:
	metti("mar")
	circuito.comanda({"luci": 2})
	var x := circuito.v("lq", "fd")
	return "Più di 11 V" if x > 11.0 else virgola(x) + " V"


func _massa_sensori() -> String:
	return "Meno di 0,1 V" if p.massa_sensori else "4,7 V"


func _compressione_olio() -> String:
	return _bar("compressione_olio") if "bar" in _compressione() else NON_GIRA


func _pressione_benzina() -> String:
	return virgola(p.pressione if _pompa_va() else 0.0) + " bar"


func _tenuta_benzina() -> String:
	return "Cala di %s bar" % virgola(p.tenuta_benzina) if _pompa_va() else "Non si può fare: la pompa non va"


func _attuatore() -> String:
	if not metti("minimo").dialoga():
		return "Non si può fare: lo strumento non dialoga"
	if not acceso:
		return NON_PARTE
	return "I giri non cambiano" if p.attuatore_bloccato else "I giri salgono e scendono"


func _ohm_acqua() -> String:
	metti("minimo")
	caldo = acceso
	return "%d ohm, motore a %d °C" % [roundi(ohm()), roundi(temperatura())]


func _pressione_olio() -> String:
	if not metti("minimo").acceso:
		return NON_PARTE
	return "%s bar al minimo, %s a 4000 giri" % [virgola(p.olio[0], 2), virgola(p.olio[1])]


# --- Climatizzatore: fisica in clima_gas.gd ---------------------------------------------------------------------------
## Clima acceso, ventola alla terza, motore al minimo. Vuoto se il motore non parte. perche: "va", "poco gas", "troppa pressione", "gela", "ghiaccio", "corrente".
func clima() -> Dictionary:
	if not metti("minimo").acceso:
		return {}
	var c := circuito.comanda({"ventola": 3, "clima": 1})
	var x := {}
	for k: String in ["gas", "aria", "acqua", "valvola", "strozza", "spirali", "flusso", "sensore"]:
		x[k] = float(p["cl_" + k])
	x.ventola = absf(c.ampere.N12a) > 3.0
	x.slitta = p.cl_traferro > 0.9 or absf(c.ampere.L20) > 0.5 and absf(c.ampere.L20) < 2.6
	var perche := ClimaGas.stato(x)
	if perche == "poco gas":
		c.comanda({"pressione_gas": 1})
	var va := absf(c.ampere.L20) > 1.0
	return {"x": x, "va": va, "spia": c.luce("H80l") > 0.3, "perche": perche if va or perche == "poco gas" else "corrente", "volt": c.v("cl6", "31A"), "r": ClimaGas.regime(x)}


func _clima_comando() -> String:
	var k := clima()
	if k.is_empty():
		return NON_PARTE
	if not k.spia:
		return "La spia del pulsante non si accende, nessun clac"
	if not k.va:
		return "Spia accesa, nessun clac: il compressore non attacca"
	if k.x.slitta:
		return "Clac, poi stride e puzza di bruciato"
	return {"ghiaccio": "Clac, aria fredda. Dopo dieci minuti si scalda, poi torna fredda da sola", "gela": "Clac, poi attacca e stacca di continuo",
		"troppa pressione": "Clac, dopo un minuto stacca, poi riattacca"}.get(k.perche, "Clac, i giri calano un attimo e tornano su")


func _clima_bocchette() -> String:
	var k := clima()
	if k.is_empty():
		return NON_PARTE
	var t: float = k.r.bocchette if k.va else ClimaGas.FUORI
	return "%d °C, fuori ce ne sono 25" % roundi(t) + (", ma a volte sale a 20" if k.perche == "ghiaccio" else "") + (", e ne esce poca" if k.x.flusso < 0.6 else "")


func _clima_fermo() -> String:
	return "%s bar su tutti e due" % virgola(ClimaGas.fermo({"gas": p.cl_gas, "aria": p.cl_aria}))


func _clima_manometri() -> String:
	var k := clima()
	if k.is_empty():
		return NON_PARTE
	if not k.va:
		return "Fermi tutti e due a %s bar" % virgola(ClimaGas.fermo(k.x))
	if k.perche == "troppa pressione":
		return "Bassa %s, alta sale fino a 28 bar e il compressore stacca" % virgola(k.r.bassa)
	return "Bassa %s, alta %s bar" % [virgola(k.r.bassa), virgola(k.r.alta)] + (". Dopo dieci minuti la bassa crolla sotto zero, poi si riprende" if k.perche == "ghiaccio" else "")


func _clima_tubi() -> String:
	var k := clima()
	if k.is_empty():
		return NON_PARTE
	if not k.va:
		return "Tutti a 25 °C"
	return "Mandata %d, liquido %d, ritorno %d °C" % [roundi(k.r.mandata), roundi(k.r.liquido), roundi(k.r.ritorno)] + (". Il tubo del liquido è freddo dopo la piega" if p.cl_strozza < 0.6 else ". Brina sulla valvola" if p.cl_valvola < 0.6 else "")


func _clima_perdite() -> String:
	return "Suona e luccica: " + p.cl_dove if p.cl_dove else "Nessuna traccia"


func _clima_recupero() -> String:
	return "%d grammi" % (roundi(p.cl_gas / 10.0) * 10) + (", e molta aria" if p.cl_aria > 0.3 else "")


func _clima_tenuta() -> String:
	var x := {"gas": 0.0, "aria": 0.0, "acqua": float(p.cl_acqua)}
	var m := ClimaGas.vuoto(x, 1013.0, 15.0, p.cl_perde)
	return "%d mbar, dopo dieci minuti %d" % [roundi(m), roundi(ClimaGas.tenuta(x, m, 10.0, p.cl_perde))]


func _clima_sensore() -> String:
	if not metti("mar").dialoga():
		return "Non si può fare: lo strumento non dialoga"
	var x := {"gas": p.cl_gas, "aria": p.cl_aria, "sensore": p.cl_sensore}
	var v := maxf(ClimaGas.fermo(x), 0.0)
	return "Strumento %s, manometro %s bar" % [virgola(ClimaGas.sensore(x, v)), virgola(v)]


func _clima_traferro() -> String:
	return virgola(p.cl_traferro) + " mm"


func _clima_bobina() -> String:
	metti("fermo")
	return "interrotta" if circuito.e.L20.get("r", 0.0) >= 1e9 else "3,7 ohm"


func _clima_volt() -> String:
	var k := clima()
	if k.is_empty():
		return NON_PARTE
	return "Più di 12 V" if k.volt > 12.0 else virgola(absf(k.volt)) + " V"


func _clima_filtro() -> String:
	return "Pulito, aria forte" if p.cl_flusso > 0.9 else "Intasato di foglie e polvere, aria fiacca" if p.cl_flusso < 0.6 else "Pulito, ma l'aria è un po' fiacca"


## Tutto quello che si puo' sapere di quest'auto.
func firma() -> Dictionary:
	var out := {}
	for d in dati().prove:
		out["prova " + d.id] = prova(d.id)
	for s in ["mar", "minimo", "alto"]:
		var x := metti(s).parametri()
		for k in x:
			out[s + " " + k] = x[k]
	out.spie = ", ".join(spie())
	out.codici = ", ".join(codici())
	out.altre = ", ".join(altre_centraline())
	out.strumento = "acceso" if metti("mar").strumento() else "spento"
	metti("fermo")
	return out
