class_name BancoCavi
extends VBoxContainer
## Pagina Cavi della Diagnosi: si sceglie un filo, si va a misurarne la caduta, lo si taglia e lo si giunta. In alto il filo vero, sotto una scelta alla volta.
## I conti sono di RiparaFilo. Quello che si fa qui cambia davvero gli ohm letti dal multimetro.

const TITOLI := {"batteria": "Prima di tagliare", "taglio": "Taglia fino al rame lucido", "filo": "Scegli il filo nuovo", "guaina": "La guaina", "spela": "Spela", "giunto": "Giunta", "tira": "Prova a tirare", "scalda": "Scalda la guaina", "fissa": "Rimettilo al suo posto", "collauda": "Collaudo"}
const AIUTI := {
	"batteria": "Il tronchese è di ferro: se tocca filo e scocca insieme fa un corto.",
	"taglio": "Il verde corre sotto la plastica, dove non si vede. Taglia poco, guarda il rame, e se non è lucido taglia ancora.",
	"filo": "Stessa sezione dell'originale, o più grossa. Mai più sottile: il fusibile protegge il filo di fabbrica, non il tuo.",
	"guaina": "Due pezzi di guaina termorestringente, uno per giunta. Dopo aver giuntato non si infilano più.",
	"spela": "Tacca uguale alla sezione del filo. Scopri tanto rame quanto ne entra nel giunto: da 7,5 a 10 millimetri.",
	"giunto": "Il colore dice la sezione: rosso da 0,5 a 1,5, blu da 1,5 a 2,5, giallo 4 e 6. La sede della pinza ha lo stesso colore.",
	"tira": "Una giunta buona non si sfila a mano.",
	"scalda": "Dal centro verso i lati, muovendo la pistola. Basta quando la colla spunta dai bordi.",
	"fissa": "Un filo libero sfrega, e tra un anno sei di nuovo qui.",
	"collauda": "Batteria attaccata, circuito in funzione, tester ai due capi del filo.",
}

var diagnosi: DiagnosiAuto
var cavo := ""
var r: RiparaFilo
var scena: ScenaCavo
var _detto := ""             ## Che cosa e' successo con l'ultima mossa.
var _mm := 15.0
var _spela := 8.0
var _tacca := 0.0
var _secondi := 10.0
var _come := ""


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 8)


func nuovo() -> void:
	cavo = ""
	r = null
	_scrivi()


func scegli(id: String) -> void:
	cavo = id
	r = null
	_scrivi()


## Comincia (o ricomincia) a lavorare sul filo scelto.
func apri() -> void:
	r = RiparaFilo.new(cavo, diagnosi.paziente)
	_come = ""
	_detto = ""
	_mm = 15.0
	_tacca = 0.0
	_scrivi()


func fase() -> String:
	return RiparaFilo.FASI[r.fase] if r else ""


## Quello fatto fin qui basta per dire "arrivato a questa fase"?
func arrivato(quale: String) -> bool:
	return r != null and (r.fase > RiparaFilo.FASI.find(quale) or fase() == quale and r.fatta(quale))


## Per le lezioni: fa bene tutto fino a una fase compresa.
func fai_bene(fino_a: String) -> void:
	if r == null:
		apri()
	while not arrivato(fino_a):
		r.fai_bene(fase())
		_registra()
		if fase() == fino_a:
			break
		r.fase += 1
	_detto = ""
	_scrivi()


func avanti() -> void:
	_detto = ""
	r.fase = mini(r.fase + 1, RiparaFilo.FASI.size() - 1)
	if fase() == "guaina" and r.guaina:
		r.fase += 1
	if fase() == "tira" and r.giunto == "attorcigliato":
		r.fase += 1  # si sa gia' com'e'
	if fase() == "scalda" and not r.guaina:
		r.fase += 1
	if fase() == "collauda":
		r.batteria = true
		diagnosi.minuti += r.minuti()
		_registra()
	_scrivi()


## Si torna a tagliare: la giunta fatta si butta.
func rifai() -> void:
	r.fase = 1
	r.batteria = false
	r.giunto = ""
	r.sede = ""
	r.guaina = false
	r.scaldato = 0.0
	r.fissato = ""
	r.spela = 0.0
	r.sezione = 0.0
	r.tagliato = r.tolto > 0.0
	_mm = minf(r.tolto + 5.0, 40.0)
	_detto = "Taglia via la giunta e ricomincia."
	_come = ""
	_registra()
	_scrivi()


## Lo stato del filo entra nel circuito che legge il multimetro.
func _registra() -> void:
	if r.tagliato:
		diagnosi.riparati[cavo] = r.ohm()
		if fase() == "collauda" and buono():
			RiparaFilo.guarisci(cavo, diagnosi.paziente)
		if diagnosi.multimetro and diagnosi.multimetro.circuito and not diagnosi._nuova.get(5, false):
			RiparaFilo.applica(diagnosi.multimetro.circuito, diagnosi.riparati)


func caduta() -> float:
	return r.caduta(diagnosi.paziente.guasto.get("circuito", ""), diagnosi.riparati)


func buono() -> bool:
	return r.difetti().is_empty() and caduta() <= RiparaFilo.dati().limiti.filo


# --- la pagina ------------------------------------------------------------------------------------------------------

func _scrivi() -> void:
	for n in get_children():
		remove_child(n)
		if n != scena:
			n.queue_free()
	if r == null:
		_elenco()
	else:
		_banco()


func _riquadro(dove: Container) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", DiagnosiAuto._stile(DiagnosiAuto.RIQUADRO, 12, 6))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	dove.add_child(p)
	return v


func _bottone(dove: Container, t: String, fai: Callable, forte := false) -> Button:
	var b := DiagnosiAuto._bottone(t, fai, 48)
	b.add_theme_font_size_override("font_size", 17)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	if forte:
		b.modulate = DiagnosiAuto.PIENO
	dove.add_child(b)
	return b


func _elenco() -> void:
	var scorri := ScrollContainer.new()
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scorri)
	var riga := HBoxContainer.new()
	riga.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	riga.add_theme_constant_override("separation", 10)
	scorri.add_child(riga)
	var sinistra := VBoxContainer.new()
	sinistra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	riga.add_child(sinistra)
	for c: Dictionary in RiparaFilo.dati().cavi:
		var b := _bottone(sinistra, c.nome + ("   (rifatto)" if diagnosi.riparati.get(c.id, INF) < 1e6 else ""), scegli.bind(c.id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.modulate = DiagnosiAuto.BUONO if c.id == cavo else Color.WHITE
	var destra := VBoxContainer.new()
	destra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	destra.add_theme_constant_override("separation", 10)
	riga.add_child(destra)
	if cavo == "":
		var q := _riquadro(destra)
		q.add_child(DiagnosiAuto._testo("Prima si misura, poi si taglia", 22))
		q.add_child(DiagnosiAuto._testo("Scegli un filo. Un filo può avere 12 volt a circuito fermo ed essere marcio: si prova mentre lavora, coi puntali ai due capi. Quello che leggi è quanto si mangia.", 17))
		q.add_child(DiagnosiAuto._testo("Massimi indicativi: 0,2 volt lungo un filo, 0,3 su un interruttore o un relè, 0,1 su una massa, niente su una spina.", 17, DiagnosiAuto.PIENO))
		return
	var c := RiparaFilo.scheda(cavo)
	var q := _riquadro(destra)
	q.add_child(DiagnosiAuto._testo(c.nome, 22))
	q.add_child(DiagnosiAuto._testo(c.dove, 17))
	q.add_child(DiagnosiAuto._testo("%s mm², circa %s metri, %s." % [RiparaFilo.mmq(c.sezione), Lavoro.num(c.lunghezza), SchemaSensore.colore_di(["", "".join(c.colore), "", ""])], 17))
	q.add_child(DiagnosiAuto._testo("Buono fa %s ohm: troppo pochi per l'ohmmetro. Per questo si misura la caduta." % Paziente.virgola(c.lunghezza * RiparaFilo.mohm(c.sezione) / 1000.0, 3), 17, DiagnosiAuto.TENUE))
	q.add_child(DiagnosiAuto._testo("Lunghezza dal modello 3D. Sezione %s stimati." % ("stimata, colore dallo schema Fiat; metri" if c.has("stato_colore") else "e colore"), 14, DiagnosiAuto.TENUE))
	_bottone(destra, "Misura la caduta col multimetro", misura, true)
	_bottone(destra, "Taglia e ripara questo filo", apri)


## Apre il multimetro sul circuito giusto e segna i due capi del filo. Accendere e mettere i puntali tocca a chi gioca.
func misura() -> void:
	var c := RiparaFilo.scheda(cavo)
	diagnosi.mostra_pagina(5)
	var m := diagnosi.multimetro
	if c.tavola == "":
		m.scegli_sensore("acqua")
		m.spina.mostra_dove = [1, -2]
		m.spina.queue_redraw()
		return
	m.mostra_tavola(Circuito.dati().tavole.find_custom(func(t: Dictionary) -> bool: return t.id == c.tavola))
	m.foglio.mostra_dove = c.nodi.duplicate()
	m.foglio.foglio.queue_redraw()


func _banco() -> void:
	if scena == null:
		scena = ScenaCavo.new()
		scena.size_flags_vertical = Control.SIZE_EXPAND_FILL
		scena.custom_minimum_size.y = 200
	add_child(scena)
	scena._mossa = 0.0
	scena.mostra(r)
	var q := _riquadro(self)
	var testa := HBoxContainer.new()
	q.add_child(testa)
	testa.add_child(DiagnosiAuto._testo("%d. %s" % [r.fase + 1, TITOLI[fase()]], 21))
	var nome := DiagnosiAuto._testo(r.cavo.nome, 14, DiagnosiAuto.TENUE)
	nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	testa.add_child(nome)
	if _detto:
		q.add_child(DiagnosiAuto._testo(_detto, 18, DiagnosiAuto.PIENO))
	else:
		q.add_child(DiagnosiAuto._testo(AIUTI[fase()], 16, DiagnosiAuto.TENUE))
	call("_fase_" + fase(), q)


func _riga(dove: Container) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	dove.add_child(h)
	return h


func _fai(t: String, con_attrezzo := true) -> void:
	_detto = t
	_registra()
	_scrivi()
	if con_attrezzo:
		scena.lavora(r)


func _slitta(dove: Container, da: float, a: float, passo: float, ora: float, scrivi: Callable) -> void:
	var h := _riga(dove)
	var l := DiagnosiAuto._testo(scrivi.call(ora), 18)
	l.custom_minimum_size.x = 270
	l.size_flags_horizontal = Control.SIZE_FILL
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = da
	s.max_value = a
	s.step = passo
	s.value = ora
	s.custom_minimum_size.y = 44
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(s)
	s.value_changed.connect(func(v: float) -> void: l.text = scrivi.call(v))


func _fase_batteria(q: Container) -> void:
	var h := _riga(q)
	if r.batteria:
		_bottone(h, "Taglia subito", func() -> void:
			diagnosi.minuti += 10
			_fai(r.taglia(10.0), false))
		_bottone(h, "Stacca la batteria", func() -> void:
			r.batteria = false
			avanti(), true)
	else:
		_bottone(h, "Avanti", avanti, true)


func _fase_taglio(q: Container) -> void:
	_slitta(q, 5.0, 40.0, 1.0, _mm, func(v: float) -> String:
		_mm = v
		return "Taglio a %d mm per parte" % v)
	var h := _riga(q)
	if r.tagliato:
		_bottone(h, "Taglia ancora", func() -> void: _fai(r.taglia(_mm)))
		_bottone(h, "Va bene così", avanti, r.rame_lucido())
	else:
		_bottone(h, "Lascia stare, non taglio", func() -> void:
			r = null
			_scrivi())
		_bottone(h, "Taglia", func() -> void: _fai(r.taglia(_mm)), true)


func _fase_filo(q: Container) -> void:
	var h := _riga(q)
	for s: String in RiparaFilo.dati().mohm_m:
		var v := float(s)
		_bottone(h, RiparaFilo.mmq(v), func() -> void:
			r.scegli(v)
			_fai("%s mm²: %s" % [RiparaFilo.mmq(v), "come l'originale." if v == r.cavo.sezione else "più grosso dell'originale, va bene." if v > r.cavo.sezione else "più sottile dell'originale, che è %s." % RiparaFilo.mmq(r.cavo.sezione)], false), v == r.sezione)
	var g := _riga(q)
	_bottone(g, "Solo un tratto" if not r.intero else "Tutto nuovo, da capo a capo", func() -> void:
		r.intero = not r.intero
		_fai("Filo nuovo per %s metri: più lungo da stendere, ma del vecchio non resta niente." % Lavoro.num(r.cavo.lunghezza) if r.intero else "Sostituisci solo il tratto tagliato: due giunte.", false))
	_bottone(g, "Avanti", avanti, true).disabled = r.sezione == 0.0


func _fase_guaina(q: Container) -> void:
	var h := _riga(q)
	_bottone(h, "Vai a spelare", avanti)
	_bottone(h, "Infila la guaina", func() -> void:
		r.guaina = true
		avanti())


func _fase_spela(q: Container) -> void:
	_slitta(q, 3.0, 15.0, 0.5, _spela, func(v: float) -> String:
		_spela = v
		return "Scopri %s mm" % Lavoro.num(v))
	var h := _riga(q)
	h.add_child(DiagnosiAuto._cella("Tacca", 18))
	for s: String in RiparaFilo.dati().mohm_m:
		var v := float(s)
		_bottone(h, RiparaFilo.mmq(v), func() -> void:
			_tacca = v
			_fai(r.spellato(_spela, v)), v == r.tacca and r.spela > 0.0)
	_bottone(q, "Avanti", avanti, true).disabled = r.spela == 0.0


func _fase_giunto(q: Container) -> void:
	var h := _riga(q)
	for x: Array in [["rosso", "Giunto rosso"], ["blu", "Giunto blu"], ["giallo", "Giunto giallo"], ["stagno", "Saldatura a stagno"], ["attorcigliato", "Attorciglia e nastro"]]:
		_bottone(h, x[1], func() -> void:
			_come = x[0]
			if _come in ["stagno", "attorcigliato"]:
				_fai(r.unisci(_come))
			else:
				r.giunto = ""
				r.sede = ""
				_fai("Rame dentro da tutte e due le parti. Quale sede della pinza?", false), _come == x[0])
	if _come in ["rosso", "blu", "giallo"]:
		var s := _riga(q)
		s.add_child(DiagnosiAuto._cella("Sede", 18))
		for x: String in ["rosso", "blu", "giallo"]:
			_bottone(s, x.replace("rosso", "rossa").replace("giallo", "gialla"), func() -> void: _fai(r.unisci(_come, x)), r.giunto != "" and r.sede == x)
	_bottone(q, "Avanti", func() -> void:
		_come = ""
		avanti(), true).disabled = r.giunto == ""


func _fase_tira(q: Container) -> void:
	var h := _riga(q)
	if r.tirato and not r._tiene():
		_bottone(h, "Rifai la giunta", rifai, true)
		return
	_bottone(h, "Tira il filo", func() -> void: _fai(r.tira(), false), not r.tirato)
	_bottone(h, "Avanti", avanti, r.tirato)


func _fase_scalda(q: Container) -> void:
	_slitta(q, 2.0, 25.0, 1.0, _secondi, func(v: float) -> String:
		_secondi = v
		return "Aria calda per %d secondi" % v)
	var h := _riga(q)
	_bottone(h, "Scalda", func() -> void: _fai(r.scalda(_secondi)), r.scaldato == 0.0)
	_bottone(h, "Avanti", avanti, r.scaldato > 0.0).disabled = r.scaldato == 0.0


func _fase_fissa(q: Container) -> void:
	var h := _riga(q)
	for x: Array in [["libero", "Lascialo dov'è"], ["fascette", "Fascette, lontano da caldo e spigoli"]]:
		_bottone(h, x[1], func() -> void:
			r.fissato = x[0]
			avanti())


func _fase_collauda(q: Container) -> void:
	var v := caduta()
	var brutti := r.difetti()
	q.add_child(DiagnosiAuto._testo("Caduta lungo il filo: %s volt" % Paziente.virgola(v, 2), 22, DiagnosiAuto.BUONO if v <= RiparaFilo.dati().limiti.filo else DiagnosiAuto.ROSSO))
	for d: String in brutti:
		q.add_child(DiagnosiAuto._testo("- " + d, 17, DiagnosiAuto.ROSSO))
	if brutti.is_empty() and v > RiparaFilo.dati().limiti.filo:
		q.add_child(DiagnosiAuto._testo("Troppo: il massimo indicativo è 0,2.", 17, DiagnosiAuto.ROSSO))
	var h := _riga(q)
	if not buono():
		_bottone(h, "Taglia e rifai", rifai, true)
		return
	q.add_child(DiagnosiAuto._testo("Lavoro da officina: %d minuti e circa %s euro di materiale (stimati)." % [r.minuti(), Lavoro.num(r.euro())], 16, DiagnosiAuto.TENUE))
	q.move_child(h, -1)
	_bottone(h, "Controlla col multimetro", misura)
	_bottone(h, "Finito", finito, true)


func finito() -> void:
	var c := RiparaFilo.scheda(cavo)
	var malato := RiparaFilo.malato(cavo, diagnosi.paziente) != ""
	var euro := r.euro()
	r = null
	diagnosi.filo_rifatto(c, malato, euro)
