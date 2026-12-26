class_name SchemaElettrico
extends Node3D
## Schema elettrico interattivo: tavole, comandi, tester e guasti da trovare. I conti li fa Circuito.
## Si apre nel visore come le altre viste, ma disegna su un foglio al posto dell'auto.

const FONDO := Color("10151c")
const FILO := Color("6b7785")
const PIENO := Color("ffb340")     ## Filo in tensione.
const MASSA := Color("4fa3ff")
const SCELTO := Color("6fcf97")
const MOTORI := ["A20m", "N40", "N15a", "N15b", "N22", "N12a", "N12b", "M86s", "N85", "N60", "N61", "N50", "N51", "N55", "N56", "N16", "N57"]
const PASSI := [
	["Gira la chiave su MAR", "chiave", 1.0, "Leggi dall'alto in basso: batteria in alto, massa in basso. Arancione = tensione, azzurro = massa. In MAR si accende la linea 15, quella sotto chiave."],
	["Avvia il motore", "chiave", 2.0, "Guarda la spia E50s e la linea 30. In AVV la corrente piccola del pin 3 chiude il contatto grande del motorino."],
	["Vai all'iniezione", "tavola", 1.0, "Motore acceso: ora l'alternatore carica, la linea 30 sta vicino ai 14 volt."],
	["Vai ai fari", "tavola", 2.0, "T09 è chiuso e alimenta tre fusibili. Se un guasto spegne tutti e tre i rami, il difetto sta prima di loro. Se ne spegne uno, sta dopo."],
	["Accendi gli anabbaglianti", "luci", 2.0, "Due rami uguali, un fusibile per lato: il confronto tra destra e sinistra è già mezza diagnosi."],
	["Accendi gli abbaglianti", "luci", 3.0, "Un comando debole muove il relè T02, il relè porta la corrente forte."],
	["Vai a stop e fanali", "tavola", 3.0, "Il fusibile F14 qui è uno solo per tutti e due i fari: se brucia, si spengono insieme."],
	["Premi il freno", "freno", 1.0, "Lo stop passa da F37, dal pedale e dal body computer."],
	["Lascia il freno", "freno", 0.0, "Segui i punti rd e rs: tutte le lampade di un fanale finiscono sulla stessa massa. Tocca un filo col puntale: il tester legge i volt rispetto alla scocca."],
	["Spegni le luci", "luci", 0.0, "Regola del tester: su un ramo sano la tensione cade tutta sull'utilizzatore. Se cade altrove, il difetto è lì."],
	["Vai ai servizi", "tavola", 4.0, "Prova da solo: suona, aziona i tergi, misura prima e dopo ogni pezzo."],
	["Vai ai grandi consumi", "tavola", 5.0, "Clacson e tergi: i circuiti più semplici per fare pratica."],
	["Vai alla ventola interna", "tavola", 6.0, "Ventola del radiatore, ABS, servosterzo. Il servosterzo sotto sforzo chiede decine di ampere."],
	["Ventola alla 1", "ventola", 1.0, "Qui il positivo c'è sempre e si comanda la massa. T08 è chiuso perché la chiave è su MAR."],
	["Ventola alla 4", "ventola", 4.0, "Alla 1 la corrente attraversa tutta la resistenza O30, che scalda: per questo sta nel flusso d'aria. Tocca N85 e guarda gli ampere."],
	["Spegni la ventola", "ventola", 0.0, "Alla 4 la massa è diretta. Se una ventola va SOLO alla 4, è aperto il termofusibile O30t. Se non va mai: T08, F08, spina, massa C16. Se è morta anche la presa accendisigari è T08."],
	["Vai alla presa", "tavola", 7.0, "Tre prove col tester: positivo prima e dopo T08, volt ai capi della ventola, volt tra 31C e scocca."],
	["Collega lo strumento", "strumento", 1.0, "La presa ha positivo e masse sue: si accende anche a chiave tolta. Per leggere le centraline però la chiave va su MAR."],
	["Scollega lo strumento", "strumento", 0.0, "Se resta spento: F39, poi le masse ai pin 4 e 5. Se si accende ma non dialoga: chiave su MAR, poi la rete tra le centraline."],
	["Vai ai fendinebbia", "tavola", 8.0, "La vista 'Diagnosi' usa questi stessi circuiti dentro un'auto intera, con sintomi, strumento e prove d'officina."],
	["Accendi le posizioni", "luci", 1.0, "Senza posizioni il body computer ignora il pulsante: non è un guasto."],
	["Premi il pulsante", "fendinebbia", 1.0, "Ora guarda il punto o11: 12 volt a riposo, zero col pulsante premuto."],
	["Vai agli alzacristalli", "tavola", 9.0, "Una lampada fioca può essere lei. Due fioche insieme: massa C11."],
	["Alza il vetro di guida", "vetro_guida", 1.0, "A riposo i due fili del motorino sono a massa tutti e due."],
	["Abbassalo", "vetro_guida", 2.0, "Tocca vg2 e vg4: uno a 12 volt, l'altro a zero."],
	["Lascia l'interruttore", "vetro_guida", 0.0, "I due punti si sono scambiati: la corrente gira al contrario, il motorino pure."],
	["Vai alle serrature", "tavola", 10.0, "Prova vera sull'auto: se dopo F47 c'è tensione ma al motorino non arriva, apri il soffietto della porta."],
	["Apri la porta", "porta", 1.0, "Il contatto è dentro la serratura: porta aperta = ingresso H23 a massa."],
	["Prova a chiudere", "serrature", 1.0, "Il body computer sa che la porta è aperta."],
	["Chiudi la porta", "porta", 0.0, "Non succede niente: è giusto così, per non chiudere dentro le chiavi."],
	["Lascia la chiave", "serrature", 0.0, "Adesso i quattro motorini ricevono corrente insieme, da F38."],
	["Vai alle frecce", "tavola", 11.0, "Fendinebbia, vetri, frecce e serrature hanno in comune la massa C20 dei comandi: se muoiono insieme, si parte da lì."],
	["Freccia a destra", "frecce", 2.0, "Sei luci, tre per lato. La leva manda solo una massa: tocca p9, ora è a 12 volt."],
	["Rimetti la leva", "frecce", 0.0, "p9 è a zero e si sono accese le tre lampade destre. Sull'auto lampeggiano: qui restano fisse, per misurarle."],
	["Premi l'emergenza", "emergenza", 1.0, "Un lato morto con la leva ma vivo con l'emergenza: è la leva. Il contrario: è il pulsante."],
	["Spegni l'emergenza", "emergenza", 0.0, "Tutte e sei. Andrebbero anche a chiave tolta."],
	["Vai al portellone", "tavola", 12.0, "Una freccia sola spenta è quasi sempre la lampada. Conta anche la piccola sul parafango."],
	["Premi la maniglia", "portellone", 1.0, "La maniglia non tira niente: chiude I33, e il body computer dà corrente a N57."],
	["Lascia la maniglia", "portellone", 0.0, "Tocca tp2: 12 volt solo mentre si preme. Se ci sono e non scatta, è il motorino. Se non ci sono, risali."],
	["Vai al tergilunotto", "tavola", 13.0, "31T è la massa di tutto il portellone e passa nel soffietto: se si spezza muoiono serratura e tergi insieme."],
	["Accendi il tergilunotto", "tergilunotto", 1.0, "f6 è a zero: la spazzola è in basso, a riposo."],
	["Spegni il tergilunotto", "tergilunotto", 0.0, "f6 a 12 volt = spazzola lontana dal riposo: finché resta così il body computer non toglie corrente, e la corsa finisce."],
	["Vai al retronebbia", "tavola", 14.0, "Parte da solo anche in retromarcia, se i tergi davanti lavorano. Prova: Tergicristallo lento e Retromarcia inserita."],
	["Premi il pulsante", "retronebbia", 1.0, "Con le sole posizioni non si accende: il body computer vuole gli anabbaglianti."],
	["Accendi gli anabbaglianti", "luci", 2.0, "n7 è già a zero: il pulsante lavora. Manca il consenso delle luci."],
	["Vai a targa e terzo stop", "tavola", 15.0, "Una lampada sola, a sinistra, con la massa del fanale. Spia accesa e lampada spenta: il pulsante è scagionato."],
	["Premi il freno", "freno", 1.0, "Le due luci targa sono già accese: vanno con le posizioni. Tocca po e ptg, prima e dopo il soffietto."],
	["Lascia il freno", "freno", 0.0, "Il terzo stop ha un'uscita sua: se manca solo lui, pedale e F37 sono buoni."],
	["Vai alle luci interne", "tavola", 16.0, "Tre lampade, una massa: 31T. Se la targa si accende fioca azionando il tergi, è quella massa che manca."],
	["Apri la porta dietro a sinistra", "porta", 3.0, "Tutto chiuso: h23, h21, g15 e g4 sono a 12 volt, la plafoniera è spenta."],
	["Chiudila", "porta", 0.0, "g15 è a zero, ne basta uno: il body computer dà corrente a pl1. E si è accesa la spia delle porte."],
	["Lente su 'sempre accesa'", "plafoniera", 2.0, "Sull'auto si spegne dopo una decina di secondi. Ora guarda da dove passa la corrente senza il body computer."],
	["Lente al centro", "plafoniera", 0.0, "Arriva da F39, lo stesso della radio. Se la lampada non va nemmeno così, è lei."],
	["Vai alla presa accendisigari", "tavola", 17.0, "Luce sempre accesa: premi la lente su spenta. Si spegne? È un contatto di porta. Resta accesa? È la plafoniera."],
	["Premi l'accendisigari", "accendisigari", 1.0, "Con le posizioni accese l'anello è illuminato. T08 è chiuso: 12 volt in pb, anche senza niente infilato."],
	["Scatta fuori", "accendisigari", 0.0, "Dieci ampere in F44. Sull'auto dura pochi secondi, poi il bimetallo lo libera."],
	["Vai agli airbag", "tavola", 18.0, "Presa e ventola morte insieme: T08. Solo la presa: F44, e guarda se c'è una moneta in fondo."],
	["Disattiva il passeggero", "airbag_pass", 1.0, "ATTENZIONE: qui il tester è finto. Sull'auto non si misura MAI un filo dell'airbag. Tocca ag1: quasi zero volt, la corrente di prova passa."],
	["Riattivalo", "airbag_pass", 0.0, "Spia gialla accesa: serve solo col seggiolino girato all'indietro. ag7 è cambiato: è l'altra resistenza dell'interruttore."],
	["Vai alla radio", "tavola", 19.0, "Se un innesco si interrompe, il suo punto sale a 12 volt e si accende la spia avaria. Sull'auto lo dice lo strumento, non il tester."],
	["Accendi la radio", "radio", 1.0, "o1 è sempre a 12 volt: è la memoria. ra1 c'è solo in MAR. Togli la chiave e guarda quale dei due sparisce."],
	["Spegni la radio", "radio", 0.0, "Quattro rami uguali. Uno muto: altoparlante o filo nella porta. Tutti muti: radio, spina o massa C20."],
	["Spegni il retronebbia", "retronebbia", 0.0, "Perde ora e stazioni a chiave tolta? Manca F39, o le due alimentazioni sono scambiate nella spina: capita con le radio cambiate."],
	["Spegni i fendinebbia", "fendinebbia", 0.0, "Il retronebbia si usa con nebbia fitta, sotto i 50 metri di visibilità: con l'aria limpida acceca chi segue."],
	["Spegni le posizioni", "luci", 0.0, "I fendinebbia accesi con l'aria limpida abbagliano e si prende la multa."],
	["Torna all'avviamento", "tavola", 0.0, "Venti tavole, un metodo solo: positivo, comando, utilizzatore, massa."],
	["Spegni il motore", "chiave", 0.0, "Ora premi 'Trova il guasto' qui sopra: sintomo, comandi e tester, come con un cliente vero."],
]

## Usati dal visore, come nelle altre viste di tutta l'auto.
var centro := Vector3.ZERO
const SGUARDI := {}

var circuito: Circuito
var passi := PASSI
var esercizio := false
var risolto := false
var foglio: Control
var rosso := ""            ## Nodo toccato dal puntale rosso.
var nero := "31"
var scelto := ""           ## Elemento selezionato.
var _pagina := 0
var _nodi := {}            ## nodo -> [y, x minima, x massima]
var _fili := []            ## [nodo, Vector2, Vector2]
var _altrove := {}         ## nodo che continua in un'altra tavola -> nome della tavola
var _simboli := []         ## [elemento, Rect2]
var _barra: HFlowContainer
var _tavole: HFlowContainer
var _lettura: Label
var _nome: Label
var _colpevole: Button
var _fusibile: Button
var _puntale: Button
var _tocca_nero := false

var tavola := 0.0:
	set(v):
		tavola = v
		if foglio and roundi(v) != _pagina:
			mostra_tavola(roundi(v))
var indizio := 0.0
var soluzione := 0.0:
	set(v):
		soluzione = v
		if v >= 1.0 and not risolto:
			accusa(circuito.guasto.colpevole)
var nuovo_guasto := 0.0:
	set(v):
		nuovo_guasto = v
		if v >= 1.0:
			nuovo_guasto = 0.0
			scegli_guasto()


func _set(nome: StringName, v: Variant) -> bool:
	if circuito == null or not circuito.comandi.has(String(nome)):
		return false
	if circuito.comandi[String(nome)] != roundi(v):
		imposta(String(nome), roundi(v))
	return true


func _get(nome: StringName) -> Variant:
	return float(circuito.comandi[String(nome)]) if circuito and circuito.comandi.has(String(nome)) else null


func monta(guasto: bool) -> void:
	esercizio = guasto
	circuito = Circuito.new()
	var strato := CanvasLayer.new()
	add_child(strato)
	var fondo := PanelContainer.new()
	var stile := StyleBoxFlat.new()
	stile.bg_color = FONDO
	stile.set_content_margin_all(10)
	fondo.add_theme_stylebox_override("panel", stile)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondo.offset_left = 520
	strato.add_child(fondo)
	var colonna := VBoxContainer.new()
	fondo.add_child(colonna)
	_tavole = HFlowContainer.new()
	colonna.add_child(_tavole)
	for i in Circuito.dati().tavole.size():
		var b := _bottone(Circuito.dati().tavole[i].breve)
		b.pressed.connect(mostra_tavola.bind(i))
		_tavole.add_child(b)
	foglio = Control.new()
	foglio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	foglio.clip_contents = true
	foglio.mouse_filter = Control.MOUSE_FILTER_STOP
	foglio.draw.connect(_disegna)
	foglio.gui_input.connect(_tocco)
	foglio.resized.connect(_impagina)
	colonna.add_child(foglio)
	var sotto := HBoxContainer.new()
	colonna.add_child(sotto)
	_lettura = Label.new()
	_lettura.custom_minimum_size.x = 250
	_lettura.add_theme_font_size_override("font_size", 20)
	sotto.add_child(_lettura)
	_puntale = _bottone("Puntale: rosso")
	_puntale.toggle_mode = true
	_puntale.toggled.connect(func(v: bool) -> void:
		_tocca_nero = v
		_puntale.text = "Puntale: nero" if v else "Puntale: rosso")
	sotto.add_child(_puntale)
	_nome = Label.new()
	_nome.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_nome.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_nome.add_theme_font_size_override("font_size", 13)
	sotto.add_child(_nome)
	_fusibile = _bottone("Fusibili nuovi")
	_fusibile.pressed.connect(func() -> void:
		circuito.cambia_fusibili()
		_aggiorna())
	sotto.add_child(_fusibile)
	_colpevole = _bottone("È lui il guasto")
	_colpevole.pressed.connect(func() -> void: accusa(scelto))
	sotto.add_child(_colpevole)
	_barra = HFlowContainer.new()
	colonna.add_child(_barra)
	for c in Circuito.dati().comandi:
		var b := _bottone("")
		b.set_meta("comando", c.id)
		b.pressed.connect(func() -> void: imposta(c.id, (int(circuito.comandi[c.id]) + 1) % c.valori.size()))
		_barra.add_child(b)
	if esercizio:
		scegli_guasto()
	mostra_tavola(0)


func _bottone(testo: String) -> Button:
	var b := Button.new()
	b.text = testo
	b.custom_minimum_size.y = 28
	b.add_theme_font_size_override("font_size", 12)
	return b


## Un guasto preciso, o uno a caso diverso dall'ultimo.
func scegli_guasto(id := "") -> void:
	var prima: String = circuito.guasto.get("id", "")
	var tutti: Array = Circuito.dati().guasti.map(func(g: Dictionary) -> String: return g.id)
	tutti.erase(prima)
	circuito = Circuito.new(id if id != "" else tutti.pick_random())
	esercizio = true
	risolto = false
	soluzione = 0.0
	scelto = ""
	rosso = ""
	var g := circuito.guasto
	var dove: Dictionary = Circuito.dati().tavole[tavola_di(g.colpevole)]
	passi = [
		["Dammi un indizio", "indizio", 1.0, "IL CLIENTE DICE: %s\n\nAziona i comandi, misura, poi tocca il pezzo e premi 'È lui il guasto'." % g.sintomo],
		["Dimmi la soluzione", "soluzione", 1.0, "Guarda la tavola '%s'. Parti da metà ramo: se lì c'è tensione, il difetto è dopo, altrimenti è prima." % dove.nome],
		["Un altro guasto", "nuovo_guasto", 1.0, g.spiegazione],
	]
	if foglio:
		_aggiorna()


func accusa(i: String) -> bool:
	if i == "" or circuito.guasto.is_empty():
		return false
	scelto = i
	var giusto: bool = i == circuito.guasto.colpevole or i in circuito.guasto.effetto.get("cambia", [])
	if giusto:
		risolto = true
		_aggiorna()
		mostra_tavola(tavola_di(i))
		_nome.text = "TROVATO. " + circuito.guasto.spiegazione
	else:
		_nome.text = "%s è buono. Prima di cambiarlo: arriva tensione? C'è la massa?" % circuito.e[i].nome
	return giusto


func tavola_di(i: String) -> int:
	var tavole: Array = Circuito.dati().tavole
	for t in tavole.size():
		if i in tavole[t].get("segnali", []) or tavole[t].rami.any(func(r: String) -> bool: return i in r.split(" ")):
			return t
	return 0


func imposta(comando: String, valore: int) -> void:
	circuito.comanda({comando: valore})
	_aggiorna()


func mostra_tavola(i: int) -> void:
	_pagina = i
	tavola = i
	for k in _tavole.get_child_count():
		(_tavole.get_child(k) as Button).modulate = SCELTO if k == i else Color.WHITE
	_impagina()
	_aggiorna()


func _aggiorna() -> void:
	if foglio == null or _barra == null:
		return
	for b: Button in _barra.get_children():
		for c in Circuito.dati().comandi:
			if c.id == b.get_meta("comando"):
				var v := int(circuito.comandi[c.id])
				b.text = "%s: %s" % [c.nome, c.valori[v]]
				b.modulate = Color.WHITE if v == 0 else PIENO
	_colpevole.visible = esercizio and not risolto
	_fusibile.visible = not circuito.bruciati.is_empty()
	_leggi()
	foglio.queue_redraw()


func _leggi() -> void:
	_lettura.text = "Tocca un filo" if rosso == "" else "%s V   (%s - %s)" % [("%.2f" % _volt(rosso, nero)).replace(".", ","), rosso, nero]
	if scelto != "" and not (risolto and scelto == circuito.guasto.get("colpevole", "")):
		var d: Dictionary = circuito.e[scelto]
		var testo: String = d.nome
		if d.tipo == "fusibile":
			testo += ", %s A" % str(d.ampere).replace(".0", "").replace(".", ",")
			if circuito.bruciati.has(scelto):
				testo += ". Filo interrotto: BRUCIATO"
		if circuito.ampere.has(scelto) and d.tipo in ["carico", "filo", "batteria", "generatore"]:
			testo += ". Pinza amperometrica: %s A" % ("%.1f" % absf(circuito.ampere[scelto])).replace(".", ",")
		_nome.text = testo
	elif scelto == "":
		_nome.text = Circuito.dati().tavole[_pagina].testo


## Un tester vero mostra zero sui residui di calcolo.
func _volt(a: String, b: String) -> float:
	var x := circuito.v(a, b)
	return 0.0 if absf(x) < 0.005 else x


# --- Impaginazione ----------------------------------------------------------------------------------------------------
const ALTI := ["30", "15", "30P", "87"]
const BASSI := ["31", "31M", "31E"]


func _impagina() -> void:
	_nodi.clear()
	_fili.clear()
	_simboli.clear()
	if foglio == null or foglio.size.x < 50.0:
		return
	var colonne := []
	var tavola_ora: Dictionary = Circuito.dati().tavole[_pagina]
	for r: String in tavola_ora.rami + tavola_ora.get("richiami", []):    # i richiami si disegnano, ma il conto li ha gia' in un'altra tavola
		var p := Array(r.split(" "))
		if p[-1] in ALTI and not p[0] in ALTI:
			p.reverse()  # la batteria e l'alternatore si disegnano col piu' in alto
		# Un ramo che continua dalla fine di un altro resta nella stessa colonna.
		var unito := false
		for c in colonne:
			if c[-1] == p[0] and not p[0] in ALTI + BASSI:
				c.append_array(p.slice(1))
				unito = true
				break
		if not unito:
			colonne.append(p)
	# Livello di ogni nodo: la strada piu' lunga dall'alto.
	var livello := {}
	for c in colonne:
		for i in range(0, c.size(), 2):
			livello[c[i]] = 0
	for giro in 30:
		for c in colonne:
			for i in range(2, c.size(), 2):
				livello[c[i]] = maxi(livello[c[i]], livello[c[i - 2]] + 1)
	var fondo := 0
	for n in livello:
		fondo = maxi(fondo, livello[n])
	if livello.has("31"):
		livello["31"] = fondo
	var alto := 30.0
	var passo := (foglio.size.y - alto - 40.0) / maxf(fondo, 1.0)
	var y := {}
	var occupati := {}
	for n in ALTI + BASSI:
		if livello.has(n):
			var k: float = alto + livello[n] * passo
			while occupati.has(roundi(k)):
				k += 20.0 if n in ALTI else -20.0
			occupati[roundi(k)] = true
			y[n] = k
	for n in livello:
		if not y.has(n):
			y[n] = alto + livello[n] * passo
	# Due nodi alla stessa altezza che si allargano su piu' colonne si sovrapporrebbero: uno si sposta.
	var tese := {}
	for j in colonne.size():
		for i in range(0, colonne[j].size(), 2):
			var n: String = colonne[j][i]
			tese[n] = [mini(tese.get(n, [j, j])[0], j), maxi(tese.get(n, [j, j])[1], j)]
	var prese := []
	for n in tese:
		if n in ALTI + BASSI or tese[n][0] == tese[n][1]:
			continue
		var salto := 0
		while prese.any(func(q: Array) -> bool: return q[0] == livello[n] and q[1] == salto and q[2] <= tese[n][1] and tese[n][0] <= q[3]):
			salto += 1
		prese.append([livello[n], salto, tese[n][0], tese[n][1]])
		y[n] += 13.0 * salto - (6.0 if salto > 0 else 0.0)
	var largo := (foglio.size.x - 30.0) / colonne.size()
	for j in colonne.size():
		var c: Array = colonne[j]
		var x := 30.0 + largo * (j + 0.33)
		for i in range(0, c.size(), 2):
			var n: String = c[i]
			if not _nodi.has(n):
				_nodi[n] = [y[n], x, x]
			_nodi[n][1] = minf(_nodi[n][1], x)
			_nodi[n][2] = maxf(_nodi[n][2], x)
			if i > 0:
				var a := Vector2(x, y[c[i - 2]])
				var b := Vector2(x, y[n])
				# Il simbolo sta nell'ultimo tratto: sopra resta filo.
				var meta := clampf(b.y - passo * 0.5, a.y + 24.0, b.y - 20.0) if b.y - a.y > 44.0 else (a.y + b.y) / 2.0
				_simboli.append([c[i - 1], Rect2(x - 15.0, meta - 17.0, 30.0, 34.0)])
				_fili.append([c[i - 2], a, Vector2(x, meta - 17.0)])
				_fili.append([n, Vector2(x, meta + 17.0), b])
	for n in _nodi:
		if n in ALTI + BASSI:
			_nodi[n][1] = 24.0
			_nodi[n][2] = foglio.size.x - 8.0
		if _nodi[n][2] - _nodi[n][1] > 1.0:
			_fili.append([n, Vector2(_nodi[n][1], _nodi[n][0]), Vector2(_nodi[n][2], _nodi[n][0])])
	_altrove.clear()
	for c in colonne:
		var n: String = c[-1]
		if not n in ALTI + BASSI and colonne.count(c) == 1 and colonne.all(func(q: Array) -> bool: return q == c or not n in q):
			for t in Circuito.dati().tavole:
				if t != Circuito.dati().tavole[_pagina] and t.rami.any(func(r: String) -> bool: return n in r.split(" ")):
					_altrove[n] = t.breve
	var segnali: Array = Circuito.dati().tavole[_pagina].get("segnali", [])
	for k in segnali.size():
		_simboli.append([segnali[k], Rect2(foglio.size.x - 66.0 - 80.0 * k, alto + passo * 1.2, 30.0, 34.0)])


func _tocco(evento: InputEvent) -> void:
	if not (evento is InputEventMouseButton and evento.pressed and evento.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]):
		return
	var p: Vector2 = evento.position
	for s in _simboli:
		if (s[1] as Rect2).grow(3.0).has_point(p):
			scelto = s[0]
			_aggiorna()
			return
	var vicino := 14.0
	var nodo := ""
	for f in _fili:
		var d := Geometry2D.get_closest_point_to_segment(p, f[1], f[2]).distance_to(p)
		if d < vicino:
			vicino = d
			nodo = f[0]
	if nodo != "":
		tocca(nodo, _tocca_nero or evento.button_index == MOUSE_BUTTON_RIGHT)


func tocca(nodo: String, col_nero := false) -> void:
	if col_nero:
		nero = nodo
	else:
		rosso = nodo
	_aggiorna()


## Colore di un nodo secondo i volt verso la scocca. Con un guasto da trovare i colori non aiutano: serve il tester.
func _colore(n: String) -> Color:
	if esercizio and not risolto:
		return FILO.lightened(0.25)
	if n in BASSI or n == "0":
		return MASSA
	return FILO.lerp(PIENO, clampf(absf(circuito.v(n, "31")) / 9.0, 0.0, 1.0))


# --- Disegno ----------------------------------------------------------------------------------------------------------
func _disegna() -> void:
	var c := ThemeDB.fallback_font
	for f in _fili:
		foglio.draw_line(f[1], f[2], _colore(f[0]), 3.0 if f[0] in ALTI + BASSI else 2.0, true)
	for n in _nodi:
		if not n in ALTI + BASSI and _nodi[n][2] - _nodi[n][1] > 1.0:
			for f in _fili:
				if f[0] == n and is_equal_approx(f[1].x, f[2].x):
					foglio.draw_circle(Vector2(f[1].x, _nodi[n][0]), 3.5, _colore(n))
		if n in ALTI + BASSI:
			foglio.draw_string(c, Vector2(0, _nodi[n][0] + 4.0), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, _colore(n))
	for n in _altrove:
		foglio.draw_string(c, Vector2(_nodi[n][1] - 28.0, _nodi[n][0] + 14.0), "in %s" % _altrove[n], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color("9fb0c0"))
	for s in _simboli:
		_simbolo(s[0], s[1], c)
	for p in [[nero, Color.BLACK, Color.WHITE], [rosso, Color("e5383b"), Color.WHITE]]:
		if _nodi.has(p[0]):
			var q := _punto_del_nodo(p[0], p[0] == nero)
			foglio.draw_circle(q, 7.0, p[2])
			foglio.draw_circle(q, 5.5, p[1])


func _punto_del_nodo(n: String, a_destra: bool) -> Vector2:
	if _nodi[n][2] - _nodi[n][1] > 1.0:
		return Vector2(_nodi[n][2] if a_destra else (_nodi[n][1] + 14.0), _nodi[n][0])
	return Vector2(_nodi[n][1], _nodi[n][0])


func _simbolo(i: String, r: Rect2, c: Font) -> void:
	var d: Dictionary = circuito.e[i]
	var o := r.get_center()
	var vede := not esercizio or risolto
	var corre: bool = vede and absf(circuito.ampere.get(i, 0.0)) > 0.02
	var k := PIENO if corre else Color("c5ced8")
	if scelto == i:
		foglio.draw_rect(r.grow(4.0), Color(SCELTO, 0.25))
		foglio.draw_rect(r.grow(4.0), SCELTO, false, 1.5)
	var su := Vector2(o.x, r.position.y)
	var giu := Vector2(o.x, r.end.y)
	match d.tipo:
		"fusibile":
			var q := Rect2(o.x - 6.0, r.position.y + 5.0, 12.0, 24.0)
			foglio.draw_rect(q, FONDO)
			foglio.draw_rect(q, k, false, 1.5)
			if not (vede and circuito.bruciati.has(i)):
				foglio.draw_line(su, giu, k, 1.5)
			else:
				foglio.draw_line(q.position, q.end, Color("ff7b72"), 2.0)
			_tratti(su, giu, q, k)
		"interruttore", "pilotato", "rele":
			# Quello che si aziona a mano si vede sempre; rele' e comandi elettronici no, se c'e' un guasto da trovare.
			var chiuso: bool = circuito.chiusi.get(i, false) and (vede or d.tipo == "interruttore")
			var a := su + Vector2(0, 9)
			var b := giu - Vector2(0, 7)
			foglio.draw_line(su, a, k, 2.0)
			foglio.draw_line(b, giu, k, 2.0)
			foglio.draw_line(b, a if chiuso else a + Vector2(-10, 2), k, 2.0, true)
			foglio.draw_circle(a, 2.5, k)
			foglio.draw_circle(b, 2.5, k)
			if d.tipo == "pilotato":
				foglio.draw_rect(r.grow(-1.0), Color(k, 0.7), false, 1.0)
			elif d.tipo == "rele":
				foglio.draw_dashed_line(o + Vector2(-5, 0), o + Vector2(-19, 0), k, 1.0, 3.0)
		"batteria":
			foglio.draw_line(su, o + Vector2(0, -5), k, 2.0)
			foglio.draw_line(o + Vector2(-14, -5), o + Vector2(14, -5), k, 2.0)
			foglio.draw_line(o + Vector2(-7, 4), o + Vector2(7, 4), k, 4.0)
			foglio.draw_line(o + Vector2(0, 4), giu, k, 2.0)
			foglio.draw_string(c, o + Vector2(-26, -4), "+", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, k)
		"filo":
			foglio.draw_line(su, giu, k, 4.0)
			foglio.draw_arc(o, 6.0, 0.0, TAU, 20, k, 1.5, true)
		"carico" when d.get("lampada", false):
			var luce := clampf(circuito.luce(i), 0.0, 1.0)
			if luce > 0.005:  # che una lampada sia accesa si vede sempre, anche cercando un guasto
				foglio.draw_circle(o, 12.0 + 8.0 * luce, Color(1.0, 0.85, 0.4, 0.12 + 0.35 * luce))
			foglio.draw_circle(o, 11.0, FONDO.lerp(Color(1.0, 0.9, 0.55), sqrt(luce)))
			foglio.draw_arc(o, 11.0, 0.0, TAU, 32, k, 1.5, true)
			for v in [Vector2(7.8, 7.8), Vector2(-7.8, 7.8)]:
				foglio.draw_line(o - v, o + v, k, 1.5, true)
			foglio.draw_line(su, o - Vector2(0, 11), k, 2.0)
			foglio.draw_line(o + Vector2(0, 11), giu, k, 2.0)
		"generatore":
			foglio.draw_circle(o, 13.0, FONDO)
			foglio.draw_arc(o, 13.0, 0.0, TAU, 32, k, 1.5, true)
			foglio.draw_string(c, o + Vector2(-5, 5), "G", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, k)
			foglio.draw_line(su, o - Vector2(0, 13), k, 2.0)
			foglio.draw_line(o + Vector2(0, 13), giu, k, 2.0)
		_:
			var q := Rect2(o.x - 13.0, r.position.y + 5.0, 26.0, 24.0)
			foglio.draw_rect(q, FONDO)
			foglio.draw_rect(q, k, false, 1.5)
			if i in MOTORI:
				foglio.draw_string(c, o + Vector2(-5, 5), "M", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, k)
			elif i.ends_with("b") and circuito.e.has(i.trim_suffix("b")):
				foglio.draw_line(q.position + Vector2(0, 24), q.position + Vector2(26, 0), k, 1.2)
			_tratti(su, giu, q, k)
	foglio.draw_string(c, Vector2(r.end.x + 4.0, o.y + 4.0), i, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, SCELTO if scelto == i else Color("e8edf2"))
	if d.tipo == "fusibile":
		foglio.draw_string(c, Vector2(r.end.x - 6.0, o.y + 17.0), str(d.ampere).replace(".0", "").replace(".", ",") + " A", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color("9fb0c0"))


func _tratti(su: Vector2, giu: Vector2, q: Rect2, k: Color) -> void:
	foglio.draw_line(su, Vector2(su.x, q.position.y), k, 2.0)
	foglio.draw_line(Vector2(giu.x, q.end.y), giu, k, 2.0)
