class_name DiagnosiAuto
extends Node3D
## Diagnosi su tutta l'auto: il cliente racconta, tu scegli le prove, leggi lo strumento e cambi il pezzo. I conti li fa Paziente.
## Le prove mostrano quello che si legge e quello che si dovrebbe leggere: il giudizio resta a chi gioca.

signal guarda_pezzo(pezzo: String, variante: String)

const FONDO := Color("10151c")
const RIQUADRO := Color("1a222c")
const TENUE := Color("9fb0c0")
const PIENO := Color("ffb340")
const BUONO := Color("6fcf97")
const ROSSO := Color("ff7b72")
const PAGINE := ["Auto", "Strumento", "Prove", "Quaderno", "Sostituisci"]
const TUTTI := "Tutta l'auto"
const COLLEGA := 5         ## Minuti per collegare lo strumento.
const SPIE := {"batteria": ROSSO, "motore": PIENO, "olio": ROSSO, "temperatura": ROSSO, "chiave": PIENO, "ABS": PIENO, "servosterzo": ROSSO, "avaria luci": PIENO, "airbag": ROSSO, "freni": ROSSO}
const PASSI := [
	["Avvia e ascolta", "fai_prova", "avviamento", "Quest'auto è sana: serve a imparare come si comporta. Una diagnosi comincia SEMPRE da qui: sentire il cliente, poi provare di persona."],
	["Collega lo strumento", "pagina", 1.0, "La prima domanda è una sola: gira? parte? Se il motorino non gira si cerca in batteria, morsetti, masse. Se gira e non parte: pompa, scintilla, benzina."],
	["Avvia, leggi al minimo", "motore_a", "minimo", "Presa sotto la plancia a sinistra, sulla scatola dei fusibili. A chiave in MAR lo strumento legge già batteria, temperatura e pressione dell'aria."],
	["Porta a 3000 giri", "motore_a", "alto", "Guarda la correzione: vicino a zero. Positiva = la centralina aggiunge benzina, qualcosa smagrisce. Negativa = ne toglie."],
	["Guarda a motore freddo", "freddo", 1.0, "Un difetto che c'è solo al minimo ha di solito a che fare con l'aria. Uno che cresce coi giri, con la benzina o lo scarico."],
	["Passa alle prove", "pagina", 2.0, "A freddo la sonda è ferma e la centralina non corregge: è normale. Per giudicare la miscela il motore dev'essere caldo."],
	["Fai la compressione", "fai_prova", "compressione", "Ogni prova costa minuti. Prima quelle gratis: occhi, orecchie, mani. Poi lo strumento. Smontare viene per ultimo."],
	["Guarda il quaderno", "pagina", 3.0, "Qui conta il confronto: quattro cilindri vicini tra loro valgono più del numero esatto. Uno basso, due vicini bassi, tutti bassi: tre malattie diverse."],
	["Torna all'inizio", "pagina", 0.0, "Il quaderno tiene i risultati con accanto il valore buono. Un codice di errore dice DOVE guardare, non quale pezzo comprare.\n\nOra premi 'Trova il guasto'."],
]
const SGUARDI := {}

var centro := Vector3.ZERO
var paziente: Paziente
var passi := PASSI
var esercizio := false
var risolto := false
var minuti := 0
var sbagliati := []          ## Pezzi buoni cambiati per niente.
var quaderno := {}           ## prova -> risultato, nell'ordine in cui si fanno.
var collegato := false
var cancellati := false      ## Errori cancellati: tornano dopo un giro di prova.
var letti := false
var scelta := ""             ## Prova o pezzo selezionato.
var area_prove := ""
var area_pezzi := ""
var dove := TUTTI            ## Gruppo da cui pescare i guasti.
var _stato := "mar"
var _caldo := true
var _codici := []
var _altre := []
var _spie := []
var _conto: Label
var _schede: HBoxContainer
var _corpo: VBoxContainer
var _messaggio := ""

var pagina := 0.0:
	set(v):
		pagina = roundf(v)
		if _corpo and is_equal_approx(v, roundf(v)):
			mostra_pagina(int(v))
var freddo := 0.0:
	set(v):
		freddo = v
		if _corpo and _caldo == (v >= 1.0):
			accendi(_stato, v < 1.0)
## Comandi dei passi guidati: accettano un nome, non un numero.
var fai_prova := "":
	set(v):
		if _corpo and v != "":
			prova(v)
var motore_a := "":
	set(v):
		if _corpo and v != "":
			mostra_pagina(1)
			accendi(v, true)
var indizio := 0.0
var soluzione := 0.0:
	set(v):
		soluzione = v
		if v >= 1.0 and not risolto:
			accusa(paziente.guasto.colpevole)
var nuovo_guasto := 0.0:
	set(v):
		nuovo_guasto = v
		if v >= 1.0:
			nuovo_guasto = 0.0
			scegli_guasto()


func monta(guasto: bool) -> void:
	esercizio = guasto
	paziente = Paziente.new()
	var strato := CanvasLayer.new()
	add_child(strato)
	var fondo := PanelContainer.new()
	fondo.add_theme_stylebox_override("panel", _stile(FONDO, 14, 0))
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondo.offset_left = 418
	strato.add_child(fondo)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 10)
	fondo.add_child(colonna)
	_schede = HBoxContainer.new()
	colonna.add_child(_schede)
	for i in PAGINE.size():
		var b := _bottone(PAGINE[i], func() -> void: mostra_pagina(i), 36)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_schede.add_child(b)
	_conto = _testo("", 14, TENUE)
	colonna.add_child(_conto)
	_corpo = VBoxContainer.new()
	_corpo.add_theme_constant_override("separation", 8)
	_corpo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	colonna.add_child(_corpo)
	if esercizio:
		scegli_guasto()
	else:
		_visita()
		mostra_pagina(0)


## Un guasto preciso, o uno a caso diverso dall'ultimo, nel gruppo scelto.
func scegli_guasto(id := "") -> void:
	if id == "":
		var tutti: Array = Paziente.dati().guasti.filter(func(g: Dictionary) -> bool: return g.id != paziente.guasto.get("id", "") and (dove == TUTTI or area_di(g.colpevole) == dove))
		id = tutti.pick_random().id
	paziente = Paziente.new(id)
	esercizio = true
	risolto = false
	soluzione = 0.0
	_visita()
	var g := paziente.guasto
	var nomi: Array = g.chiave.map(func(i: String) -> String: return Paziente.scheda_prova(i).nome)
	passi = [
		["Dammi un indizio", "indizio", 1.0, "IL CLIENTE DICE: %s\n\nFai le prove che servono, poi 'Sostituisci'. Meno minuti e meno pezzi buttati, meglio è." % sintomo()],
		["Dimmi la soluzione", "soluzione", 1.0, "Prova con: %s." % " e ".join(nomi)],
		["Un altro guasto", "nuovo_guasto", 1.0, spiegazione()],
	]
	mostra_pagina(0)


func _visita() -> void:
	minuti = 0
	sbagliati = []
	quaderno = {}
	collegato = false
	cancellati = false
	letti = false
	scelta = ""
	_messaggio = ""
	_stato = "mar"
	_caldo = true
	freddo = 0.0
	_codici = paziente.codici()
	_altre = paziente.altre_centraline()
	_spie = paziente.spie()


func _elettrico() -> Dictionary:
	for g in Circuito.dati().guasti:
		if g.id == paziente.guasto.get("circuito", ""):
			return g
	return {}


func sintomo() -> String:
	return paziente.guasto.get("sintomo", _elettrico().get("sintomo", ""))


func spiegazione() -> String:
	return paziente.guasto.get("spiegazione", _elettrico().get("spiegazione", ""))


static func area_di(sospetto: String) -> String:
	return Paziente.dati().sospetti[sospetto].area


static func nome_di(sospetto: String) -> String:
	var s: Dictionary = Paziente.dati().sospetti[sospetto]
	return s.nome if s.has("nome") else Parte.carica(s.pezzo).dati.nome


# --- Azioni -----------------------------------------------------------------------------------------------------------
func prova(i: String) -> String:
	var d := Paziente.scheda_prova(i)
	scelta = i
	area_prove = d.area
	if not quaderno.has(i):
		quaderno[i] = paziente.prova(i)
		if not quaderno[i].begins_with("Non si può"):
			minuti += int(d.minuti)
	if i == "strada" and cancellati:
		cancellati = false
	mostra_pagina(2)
	return quaderno[i]


func accendi(stato: String, a_caldo: bool) -> void:
	_stato = stato
	_caldo = a_caldo
	mostra_pagina(1)


func accusa(sospetto: String) -> bool:
	if not esercizio or risolto or sospetto == "":
		return false
	if sospetto == paziente.guasto.colpevole:
		risolto = true
		mostra_pagina(0)
		return true
	if not sospetto in sbagliati:
		sbagliati.append(sospetto)
	_messaggio = "%s: montato nuovo, il difetto resta uguale. Quale prova diceva che era lui?" % nome_di(sospetto)
	mostra_pagina(4)
	return false


# --- Pagine -----------------------------------------------------------------------------------------------------------
func mostra_pagina(i: int) -> void:
	if int(pagina) != i:
		pagina = i  # torna qui dal setter
		return
	for k in _schede.get_child_count():
		(_schede.get_child(k) as Button).modulate = BUONO if k == i else Color.WHITE
	for n in _corpo.get_children():
		_corpo.remove_child(n)
		n.queue_free()
	(_schede.get_child(4) as Button).disabled = not esercizio or risolto
	[_pagina_auto, _pagina_strumento, _pagina_prove, _pagina_quaderno, _pagina_pezzi][i].call()
	_conto.text = "Officina: %d minuti   |   prove fatte: %d   |   pezzi cambiati per niente: %d" % [minuti, quaderno.size(), sbagliati.size()] if esercizio else "Auto sana, per confronto   |   %d minuti" % minuti


func _pagina_auto() -> void:
	if risolto:
		_soluzione()
		return
	var r := _riquadro()
	r.add_child(_testo("Il cliente dice" if esercizio else "Auto senza difetti", 14, TENUE))
	r.add_child(_testo(sintomo() if esercizio else "Prova tutto: questi sono i valori buoni da ricordare.", 22))
	var q := _riquadro()
	q.add_child(_testo("Quadro, dopo aver girato la chiave", 14, TENUE))
	if "motore spenta anche in MAR" in _spie:
		q.add_child(_testo("La spia motore non si accende nemmeno in MAR", 18, PIENO))
	elif _spie.is_empty():
		q.add_child(_testo("Nessuna spia resta accesa", 18))
	else:
		var riga := HFlowContainer.new()
		q.add_child(riga)
		for s: String in _spie:
			var spia := _testo(s.to_upper(), 18, SPIE.get(s.split(",")[0], PIENO))
			spia.autowrap_mode = TextServer.AUTOWRAP_OFF
			var c := PanelContainer.new()
			c.add_theme_stylebox_override("panel", _stile(Color(SPIE.get(s.split(",")[0], PIENO), 0.16), 8, 6))
			c.add_child(spia)
			riga.add_child(c)
	if esercizio:
		var g := _riquadro()
		g.add_child(_testo("Allenati su", 14, TENUE))
		var f := HFlowContainer.new()
		g.add_child(f)
		for a in [TUTTI] + _aree(Paziente.dati().sospetti.values()):
			var b := _bottone(a, func() -> void:
				dove = a
				scegli_guasto())
			b.modulate = BUONO if a == dove else Color.WHITE
			f.add_child(b)
	var ordine := _riquadro()
	ordine.add_child(_testo("In che ordine", 14, TENUE))
	ordine.add_child(_testo("1. Ascolta e riproduci il difetto.   2. Guarda e tocca: è gratis.   3. Strumento: errori e valori.   4. Una prova che divide il problema a metà.   5. Solo adesso il pezzo.", 15))


func _soluzione() -> void:
	var s: Dictionary = Paziente.dati().sospetti[paziente.guasto.colpevole]
	var r := _riquadro()
	r.add_child(_testo("TROVATO", 14, BUONO))
	r.add_child(_testo(nome_di(paziente.guasto.colpevole), 24))
	r.add_child(_testo(spiegazione(), 17))
	var v := _riquadro()
	v.add_child(_testo("Le prove che lo dicono", 14, TENUE))
	var minimi := 0
	for i in paziente.guasto.chiave + paziente.guasto.esclude:
		var d := Paziente.scheda_prova(i)
		minimi += int(d.minuti)
		v.add_child(_testo("%s: %s%s" % [d.nome, paziente.prova(i), "   (lo esclude dagli altri)" if i in paziente.guasto.esclude else ""], 16, Color.WHITE if quaderno.has(i) else TENUE))
	if not _codici.is_empty():
		v.add_child(_testo("Strumento: " + ", ".join(_codici), 16, Color.WHITE if letti else TENUE))
	v.add_child(_testo("Tu: %d minuti e %d pezzi cambiati per niente. Con queste sole prove: %d minuti." % [minuti, sbagliati.size(), minimi], 15, TENUE))
	_corpo.add_child(_bottone("Guarda il pezzo rovinato", func() -> void: guarda_pezzo.emit(s.pezzo, s.variante), 44))


func _pagina_strumento() -> void:
	if not collegato:
		collegato = true
		minuti += COLLEGA
	var barra := HFlowContainer.new()
	_corpo.add_child(barra)
	for x in [["mar", "Chiave in MAR"], ["minimo", "Motore al minimo"], ["alto", "3000 giri"]]:
		var b := _bottone(x[1], func() -> void: accendi(x[0], _caldo))
		b.modulate = BUONO if x[0] == _stato else Color.WHITE
		barra.add_child(b)
	barra.add_child(_bottone("Motore caldo" if _caldo else "Motore freddo", func() -> void: accendi(_stato, not _caldo)))
	paziente.metti(_stato, _caldo)
	if not paziente.strumento():
		_riquadro().add_child(_testo("Lo strumento non si accende. Prende corrente dalla presa: pin 16 positivo, 4 e 5 masse.", 18, PIENO))
		paziente.metti("fermo")
		return
	var valori := paziente.parametri()
	var fermo: bool = _stato != "mar" and not paziente.acceso
	paziente.metti("fermo")
	var r := _riquadro()
	if valori.is_empty():
		r.add_child(_testo("La centralina motore non risponde.", 18, PIENO))
	else:
		if fermo:
			r.add_child(_testo("Il motore non parte: questi sono i valori a chiave in MAR.", 14, PIENO))
		var g := GridContainer.new()
		g.columns = 3
		g.add_theme_constant_override("h_separation", 24)
		g.add_theme_constant_override("v_separation", 1)
		r.add_child(g)
		for t in ["Parametro", "Adesso", "Buono"]:
			g.add_child(_cella(t, 13, TENUE))
		for d in Paziente.dati().parametri:
			g.add_child(_cella(d.nome, 15))
			g.add_child(_cella(("%s %s" % [valori[d.id], d.unita]).strip_edges() if valori[d.id] != "-" else "-", 15, PIENO if valori[d.id] != "-" else TENUE))
			g.add_child(_cella(d.buono, 13, TENUE))
	var e := _riquadro()
	var su := HBoxContainer.new()
	e.add_child(su)
	su.add_child(_bottone("Leggi gli errori", func() -> void:
		letti = true
		mostra_pagina(1)))
	if letti and not _codici.is_empty() and not cancellati:
		su.add_child(_bottone("Cancella", func() -> void:
			cancellati = true
			mostra_pagina(1)))
	if letti:
		var righe: Array = [] if cancellati else _codici.map(func(k: String) -> String: return "%s  %s" % [k, Paziente.dati().codici[k]])
		righe += _altre
		if cancellati:
			righe.append("Cancellati. Se il difetto c'è ancora, tornano dopo un giro di prova: rifallo e rileggi.")
		elif righe.is_empty():
			righe.append("Nessun errore in memoria. Non vuol dire che l'auto è sana." if not valori.is_empty() else "Nessuna risposta.")
		e.add_child(_testo("\n".join(righe), 15))
	if cancellati:
		su.add_child(_bottone("Giro di prova", func() -> void:
			cancellati = false
			minuti += int(Paziente.scheda_prova("strada").minuti)
			mostra_pagina(1)))


func _pagina_prove() -> void:
	var prove: Array = Paziente.dati().prove
	if area_prove == "":
		area_prove = prove[0].area
	_corpo.add_child(_scelta_area(_aree(prove), area_prove, func(a: String) -> void:
		area_prove = a
		scelta = ""
		mostra_pagina(2)))
	var g := _griglia()
	for d in prove:
		if d.area == area_prove:
			var b := _bottone("%s   %d'" % [d.nome, d.minuti], func() -> void:
				scelta = d.id
				mostra_pagina(2), 34)
			b.modulate = BUONO if scelta == d.id else TENUE if quaderno.has(d.id) else Color.WHITE
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			g.add_child(b)
	var d := Paziente.scheda_prova(scelta)
	if d.is_empty():
		_corpo.add_child(_testo("Scegli una prova: vedi come si fa, poi la fai. Il numero sono i minuti, stimati.", 15, TENUE))
		return
	var r := _riquadro()
	r.add_child(_testo(d.nome, 19))
	r.add_child(_testo(d.come, 15))
	if quaderno.has(d.id):
		r.add_child(_testo(quaderno[d.id], 20, PIENO))
		r.add_child(_testo("Buono: " + buono(d), 14, TENUE))
	else:
		r.add_child(_bottone("Fai la prova (%d minuti)" % d.minuti, func() -> void: prova(d.id), 40))


static func buono(d: Dictionary) -> String:
	return d.buono if d.has("buono") else d.sano


func _pagina_quaderno() -> void:
	if quaderno.is_empty():
		_corpo.add_child(_testo("Ancora vuoto: qui restano i risultati delle prove.", 16, TENUE))
		return
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_corpo.add_child(s)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(v)
	for i in quaderno:
		var d := Paziente.scheda_prova(i)
		v.add_child(_testo(d.nome, 13, TENUE))
		v.add_child(_testo(quaderno[i], 17, PIENO))
		v.add_child(_testo("Buono: " + buono(d), 13, TENUE))
		v.add_child(HSeparator.new())
	if not sbagliati.is_empty():
		v.add_child(_testo("Cambiati per niente: " + ", ".join(sbagliati.map(nome_di)), 15, ROSSO))


func _pagina_pezzi() -> void:
	if not esercizio:
		return
	var sospetti: Dictionary = Paziente.dati().sospetti
	if area_pezzi == "":
		area_pezzi = "Elettrico"
	_corpo.add_child(_scelta_area(_aree(sospetti.values()), area_pezzi, func(a: String) -> void:
		area_pezzi = a
		scelta = ""
		_messaggio = ""
		mostra_pagina(4)))
	var g := _griglia()
	for i in sospetti:
		if sospetti[i].area == area_pezzi:
			var b := _bottone(nome_di(i), func() -> void:
				scelta = i
				_messaggio = ""
				mostra_pagina(4), 32)
			b.modulate = BUONO if scelta == i else ROSSO if i in sbagliati else Color.WHITE
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			g.add_child(b)
	if sospetti.has(scelta) and not scelta in sbagliati:
		_corpo.add_child(_bottone("Cambia: " + nome_di(scelta), func() -> void: accusa(scelta), 44))
	if _messaggio != "":
		_corpo.add_child(_testo(_messaggio, 17, PIENO))


# --- Mattoni della pagina ---------------------------------------------------------------------------------------------
static func _aree(cose: Array) -> Array:
	var out := []
	for c in cose:
		if not c.area in out:
			out.append(c.area)
	return out


func _scelta_area(aree: Array, attuale: String, quando: Callable) -> Control:
	var f := HFlowContainer.new()
	for a in aree:
		var b := _bottone(a, quando.bind(a))
		b.modulate = BUONO if a == attuale else Color.WHITE
		f.add_child(b)
	return f


func _griglia() -> GridContainer:
	var g := GridContainer.new()
	g.columns = 2
	_corpo.add_child(g)
	return g


func _riquadro() -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _stile(RIQUADRO, 12, 6))
	var v := VBoxContainer.new()
	p.add_child(v)
	_corpo.add_child(p)
	return v


static func _stile(colore: Color, margine: int, raggio: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = colore
	s.set_content_margin_all(margine)
	s.set_corner_radius_all(raggio)
	return s


static func _testo(t: String, corpo: int, colore := Color("e8edf2")) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", corpo)
	l.add_theme_color_override("font_color", colore)
	return l


static func _cella(t: String, corpo: int, colore := Color("e8edf2")) -> Label:
	var l := _testo(t, corpo, colore)
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.size_flags_horizontal = Control.SIZE_FILL
	return l


static func _bottone(t: String, quando: Callable, alto := 32) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size.y = alto
	b.clip_text = false
	b.add_theme_font_size_override("font_size", 14)
	b.pressed.connect(quando)
	return b
