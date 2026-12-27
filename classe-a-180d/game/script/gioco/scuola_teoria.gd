class_name ScuolaTeoria
extends CanvasLayer
## Impara, «Come funziona»: a sinistra si legge, a destra un disegno che si muove (DisegnoTeoria) coi suoi cursori.
## Una pagina puo' chiedere di portare un cursore da qualche parte, o fare una domanda: finche' non e' fatta non si va avanti.
## Pagine in res://dati/teoria.json. Guida: docs/IMPARA.md.

const FILE := "res://dati/teoria.json"
const GRUPPO := "Come funziona"
const LARGO := 396.0
const CORPO := 19

static var _dati := {}

var gioco: Gioco
var tema := {}
var passo := 0
var fatta := false           ## La richiesta o la domanda di questa pagina.
var sbagli := 0
var valori := {}             ## Dove stanno i cursori adesso.
var ricordo := Scuola.RICORDO
var disegno: DisegnoTeoria
var _fondo: PanelContainer
var _destra: PanelContainer
var _testa: Label
var _barra: ProgressBar
var _titolo: Label
var _corpo: VBoxContainer
var _scorri: ScrollContainer
var _piede: HBoxContainer
var _comandi: VBoxContainer
var _ferma: Button
var _piano: Button


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _dati


static func corso(id: String) -> Dictionary:
	for c: Dictionary in dati().lezioni:
		if c.id == id:
			return c
	return {}


func _carta() -> ConfigFile:
	var f := ConfigFile.new()
	f.load(ricordo)
	return f


func _scrivi_carta(sezione: String, id: String, cosa: Variant) -> void:
	var f := _carta()
	f.set_value(sezione, id, cosa)
	f.save(ricordo)


func fatto(id: String) -> int:
	var n: Variant = _carta().get_value("teoria", id, 0)
	return n if n is int else 0


func segnalibro(id: String) -> int:
	var n: Variant = _carta().get_value("teoria_qui", id, 0)
	return n if n is int and n > 0 and n < corso(id).pagine.size() else 0


func _ready() -> void:
	name = "ScuolaTeoria"
	layer = 4
	visible = false
	_fondo = PanelContainer.new()
	_fondo.add_theme_stylebox_override("panel", PagineGioco._stile(PagineGioco.FONDO, 14, 0))
	_fondo.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	add_child(_fondo)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 8)
	_fondo.add_child(colonna)
	var testa := HBoxContainer.new()
	testa.add_theme_constant_override("separation", 10)
	colonna.add_child(testa)
	var esci := PagineGioco._bottone("Esci", gioco.esci)
	esci.custom_minimum_size = Vector2(76, 44)
	esci.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	esci.add_theme_font_size_override("font_size", 17)
	testa.add_child(esci)
	_testa = PagineGioco._testo("", 16, PagineGioco.TENUE)
	_testa.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	testa.add_child(_testa)
	_barra = ProgressBar.new()
	_barra.show_percentage = false
	_barra.custom_minimum_size.y = 6
	_barra.add_theme_stylebox_override("fill", PagineGioco._stile(PagineGioco.ARANCIO, 0, 3))
	_barra.add_theme_stylebox_override("background", PagineGioco._stile(PagineGioco.RIQUADRO, 0, 3))
	colonna.add_child(_barra)
	_titolo = PagineGioco._testo("", 24)
	colonna.add_child(_titolo)
	_scorri = ScrollContainer.new()
	_scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonna.add_child(_scorri)
	_corpo = VBoxContainer.new()
	_corpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_corpo.add_theme_constant_override("separation", 10)
	_scorri.add_child(_corpo)
	_piede = HBoxContainer.new()
	_piede.add_theme_constant_override("separation", 8)
	colonna.add_child(_piede)
	_destra = PanelContainer.new()
	_destra.add_theme_stylebox_override("panel", PagineGioco._stile(DisegnoTeoria.FONDO, 12, 0))
	_destra.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_destra)
	var pila := VBoxContainer.new()
	pila.add_theme_constant_override("separation", 6)
	_destra.add_child(pila)
	disegno = DisegnoTeoria.new()
	disegno.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pila.add_child(disegno)
	_comandi = VBoxContainer.new()
	_comandi.add_theme_constant_override("separation", 4)
	pila.add_child(_comandi)


func avvia(id: String, da := 0) -> void:
	tema = corso(id)
	sbagli = 0
	gioco.aperto = {}
	gioco.pagine.chiudi()
	gioco.visore.get_node("UI").visible = false
	get_viewport().disable_3d = true
	gioco.modo = "teoria"
	var bordo := gioco.pagine._bordo()
	_fondo.offset_left = bordo.x
	_fondo.offset_right = bordo.x + LARGO
	_destra.offset_left = bordo.x + LARGO
	_destra.offset_right = -bordo.y
	disegno.va = true
	disegno.lento = 1.0
	visible = true
	vai(clampi(da, 0, tema.pagine.size() - 1))


func spegni() -> void:
	if not visible:
		return
	visible = false
	get_viewport().disable_3d = false
	disegno.mostra("", {})
	tema = {}
	gioco.visore.get_node("UI").visible = true


func chiudi() -> void:
	_scrivi_carta("teoria_qui", tema.id, passo)
	spegni()
	gioco.modo = "menu"
	gioco.pagine._gruppo = GRUPPO
	gioco.pagine.impara()


func _p() -> Dictionary:
	return tema.pagine[passo]


func vai(i: int) -> void:
	passo = i
	var x := _p()
	fatta = not x.has("vuole") and not x.has("domanda")
	valori = x.par.duplicate()
	disegno.mostra(tema.disegno, valori)
	_scrivi_carta("teoria_qui", tema.id, passo)
	_cursori()
	_scrivi()


func avanti() -> void:
	if passo < tema.pagine.size() - 1:
		vai(passo + 1)
		return
	var id: String = tema.id
	_scrivi_carta("teoria", id, fatto(id) + 1)
	_scrivi_carta("teoria_qui", id, 0)
	spegni()
	gioco.modo = "menu"
	gioco.pagine.fine_teoria(id, sbagli)


func indietro() -> void:
	if passo > 0:
		vai(passo - 1)


func rispondi(quale: int, b: Button) -> void:
	if quale == int(_p().giusta):
		fatta = true
		_scrivi()
	else:
		sbagli += 1
		b.disabled = true


## Il cursore `nome` va a `x`: lo sposta il dito, o la prova.
func muovi(nome: String, x: float) -> void:
	valori[nome] = x
	disegno.par[nome] = x
	disegno.queue_redraw()
	if not fatta and _p().has("vuole") and _arrivato():
		fatta = true
		_scrivi()


func _arrivato() -> bool:
	var w: Dictionary = _p().vuole
	return w.keys().all(func(k: String) -> bool: return valori[k] >= w[k][0] - 0.001 and valori[k] <= w[k][1] + 0.001)


func _cursori() -> void:
	for n in _comandi.get_children():
		_comandi.remove_child(n)
		n.queue_free()
	for c: Array in _p().cursori:
		var riga := HBoxContainer.new()
		riga.add_theme_constant_override("separation", 14)
		_comandi.add_child(riga)
		var nome := PagineGioco._testo(c[1], 19)
		nome.custom_minimum_size.x = 250
		nome.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		riga.add_child(nome)
		if c[2] == 0.0 and c[3] == 1.0 and c[4] == 1.0:  # si' o no
			var b := _pulsante("", func() -> void: pass)
			b.toggle_mode = true
			b.button_pressed = valori[c[0]] >= 0.5
			b.custom_minimum_size = Vector2(190, 48)
			b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			b.add_theme_stylebox_override("pressed", PagineGioco._stile(PagineGioco.VERDE.darkened(0.45), 12, 10))
			b.text = "Acceso" if b.button_pressed else "Spento"
			b.toggled.connect(func(su: bool) -> void:
				b.text = "Acceso" if su else "Spento"
				muovi(c[0], 1.0 if su else 0.0))
			riga.add_child(b)
			continue
		var s := HSlider.new()
		s.min_value = c[2]
		s.max_value = c[3]
		s.step = c[4]
		s.value = valori[c[0]]
		s.custom_minimum_size = Vector2(200, 48)
		s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		s.focus_mode = Control.FOCUS_NONE
		for n in ["grabber", "grabber_highlight"]:
			s.add_theme_icon_override(n, _pomello())
		riga.add_child(s)
		var quanto := PagineGioco._testo("", 20, PagineGioco.ARANCIO)
		quanto.custom_minimum_size.x = 120
		quanto.size_flags_horizontal = Control.SIZE_SHRINK_END
		riga.add_child(quanto)
		var dice := func(x: float) -> void:
			quanto.text = ("%d %%" % roundi(x * 100.0) if c[5] == "" and c[3] == 1.0 else "%s %s" % [Lavoro.num(x), c[5]])
		dice.call(s.value)
		s.value_changed.connect(func(x: float) -> void:
			dice.call(x)
			muovi(c[0], x))
	var sotto := HBoxContainer.new()
	sotto.add_theme_constant_override("separation", 10)
	_comandi.add_child(sotto)
	_ferma = _pulsante("", func() -> void:
		disegno.va = not disegno.va
		_scritte())
	_piano = _pulsante("", func() -> void:
		disegno.lento = 1.0 if disegno.lento < 1.0 else 0.25
		_scritte())
	for b in [_ferma, _piano]:
		b.custom_minimum_size = Vector2(150, 48)
		b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		sotto.add_child(b)
	_scritte()
	var nota := PagineGioco._testo("Schema. " + tema.numeri, 15, PagineGioco.TENUE)
	nota.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sotto.add_child(nota)


static var _tondo: ImageTexture


## Un pomello da dito: quello di serie sul telefono non si vede.
static func _pomello() -> ImageTexture:
	if _tondo == null:
		var i := Image.create_empty(34, 34, false, Image.FORMAT_RGBA8)
		for y in 34:
			for x in 34:
				var r := Vector2(x - 16.5, y - 16.5).length()
				i.set_pixel(x, y, Color(PagineGioco.ARANCIO, clampf(16.5 - r, 0.0, 1.0)))
		_tondo = ImageTexture.create_from_image(i)
	return _tondo


func _scritte() -> void:
	_ferma.text = "Ferma" if disegno.va else "Riparti"
	_piano.text = "Al rallentatore" if disegno.lento == 1.0 else "Velocità normale"


func _pulsante(t: String, fai: Callable, forte := false) -> Button:
	var b := PagineGioco._bottone(t, fai, forte)
	b.custom_minimum_size = Vector2(80, 54)
	b.add_theme_font_size_override("font_size", 18)
	return b


func _sezione(titolo: String, testo: String, colore: Color, orlo := Color.TRANSPARENT) -> void:
	var r := PagineGioco._riquadro(_corpo, orlo)
	if titolo:
		r.add_child(PagineGioco._testo(titolo, 14, colore))
	r.add_child(PagineGioco._testo(testo, CORPO))


func _scrivi() -> void:
	for n in _corpo.get_children() + _piede.get_children():
		n.get_parent().remove_child(n)
		n.queue_free()
	_scorri.scroll_vertical = 0
	var x := _p()
	_testa.text = "%s\nPagina %d di %d" % [tema.titolo, passo + 1, tema.pagine.size()]
	_barra.max_value = tema.pagine.size()
	_barra.value = passo + 1
	_titolo.text = x.titolo
	if x.has("testo"):
		_sezione("", x.testo, PagineGioco.TENUE)
	if x.has("vuole"):
		_sezione("FATTO" if fatta else "PROVA TU, COL CURSORE", x.fai, PagineGioco.VERDE if fatta else PagineGioco.ARANCIO, PagineGioco.VERDE if fatta else PagineGioco.ARANCIO)
		if fatta:
			_sezione("CHE COSA SUCCEDE", x.dopo, PagineGioco.VERDE, PagineGioco.VERDE)
	elif x.has("domanda"):
		if fatta:
			_sezione("GIUSTO", x.risposte[x.giusta], PagineGioco.VERDE, PagineGioco.VERDE)
			_sezione("PERCHÉ", x.dopo, PagineGioco.VERDE)
		else:
			_sezione("DOMANDA", x.domanda, PagineGioco.ARANCIO, PagineGioco.ARANCIO)
			var ordine := range(x.risposte.size())
			ordine.shuffle()
			for i: int in ordine:
				var b := _pulsante(x.risposte[i], func() -> void: pass)
				b.pressed.connect(func() -> void: rispondi(i, b))
				_corpo.add_child(b)
	if passo > 0:
		_piede.add_child(_pulsante("Indietro", indietro))
	var via := _pulsante("Fine" if passo == tema.pagine.size() - 1 else "Avanti", avanti, true)
	via.disabled = not fatta
	_piede.add_child(via)
