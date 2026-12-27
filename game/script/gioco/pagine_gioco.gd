class_name PagineGioco
extends CanvasLayer
## Le pagine dell'officina: menu, clienti, lavoro, conto, guida, opzioni. Testi e pulsanti grandi, da dito e da telefono. I conti li fa Carriera.

const FONDO := Color("10151c")
const RIQUADRO := Color("1c2530")
const TESTO := Color("eef2f6")
const TENUE := Color("a9b8c6")
const ARANCIO := Color("ffb340")
const VERDE := Color("6fcf97")
const ROSSO := Color("ff8a80")
const CORPO := 22          ## Testo normale. Sotto 20 sul telefono si fatica.
const ALTO := 64           ## Pulsanti: circa 6 mm su un telefono da 6,5 pollici.
const OPZIONI := "user://opzioni.cfg"

var gioco: Gioco
var pagina := ""           ## Nome della pagina aperta.
var _fondo: PanelContainer
var _colonna: VBoxContainer
var _corpo: VBoxContainer
var _piede: HBoxContainer
var _titolo: Label
var _stato: Label
var _indietro := Callable()
var _guida := 0


static func guida() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/guida.json"))


func _ready() -> void:
	layer = 5
	_applica_testo(testo_grande())
	_applica_suoni(suoni_accesi())


func chiudi() -> void:
	visible = false
	pagina = ""
	get_viewport().disable_3d = false


func indietro() -> bool:
	if not _indietro.is_valid():
		return false
	_indietro.call()
	return true


# --- ossatura -------------------------------------------------------------------------------------------------------

## Una pagina nuova: titolo in alto, corpo che scorre, pulsanti sempre in basso. `larga` = tutto lo schermo; se no lascia vedere il pezzo a destra.
func _apri(nome: String, titolo: String, torna := Callable(), larga := true) -> void:
	pagina = nome
	visible = true
	_indietro = torna
	gioco.visore.get_node("UI").visible = false
	get_viewport().disable_3d = larga
	if _fondo:
		remove_child(_fondo)
		_fondo.queue_free()
	_fondo = PanelContainer.new()
	var s := _stile(FONDO, 0, 0)
	var bordo := _bordo()
	s.content_margin_left = 28 + bordo.x
	s.content_margin_right = 28 + (bordo.y if larga else 0.0)
	s.content_margin_top = 18
	s.content_margin_bottom = 18
	_fondo.add_theme_stylebox_override("panel", s)
	_fondo.set_anchors_preset(Control.PRESET_FULL_RECT if larga else Control.PRESET_LEFT_WIDE)
	if not larga:
		_fondo.offset_right = 600 + bordo.x
	add_child(_fondo)
	_colonna = VBoxContainer.new()
	_colonna.add_theme_constant_override("separation", 14)
	_fondo.add_child(_colonna)
	var testa := HBoxContainer.new()
	testa.add_theme_constant_override("separation", 18)
	_colonna.add_child(testa)
	_titolo = _testo(titolo, 32)
	testa.add_child(_titolo)
	_stato = _testo("", CORPO, TENUE)
	_stato.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_stato.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_stato.size_flags_vertical = Control.SIZE_FILL
	_stato.visible = false
	testa.add_child(_stato)
	var scorri := ScrollContainer.new()
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_colonna.add_child(scorri)
	_corpo = VBoxContainer.new()
	_corpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_corpo.add_theme_constant_override("separation", 12)
	scorri.add_child(_corpo)
	_piede = HBoxContainer.new()
	_piede.add_theme_constant_override("separation", 12)
	_colonna.add_child(_piede)
	if gioco.avviso.strip_edges():
		_riquadro(_corpo, ARANCIO).add_child(_testo(gioco.avviso.strip_edges(), CORPO, ARANCIO))
		gioco.avviso = ""


## Spazio per la fotocamera nello schermo: sinistra e destra, nelle unita' della pagina.
func _bordo() -> Vector2:
	if not OS.has_feature("mobile"):
		return Vector2.ZERO
	var sicura := DisplayServer.get_display_safe_area()
	var schermo := DisplayServer.screen_get_size()
	var k := get_viewport().get_visible_rect().size.x / maxf(1.0, schermo.x)
	return Vector2(sicura.position.x, maxi(0, schermo.x - sicura.end.x)) * k


func _soldi() -> void:
	var c := gioco.carriera
	_stato.visible = true
	_stato.text = "%s   |   Reputazione %d   |   Giorno %d, %s" % [Listino.euro(c.soldi, false), c.reputazione, c.giorno, c.ora()]
	_stato.add_theme_color_override("font_color", ROSSO if c.soldi < 0.0 else TENUE)


## La prima volta su una pagina: una riga che dice che cosa fare.
func _consiglio(dove: String) -> void:
	if gioco.carriera.visto.get(dove, false):
		return
	gioco.carriera.visto[dove] = true
	var r := _riquadro(_corpo, VERDE)
	r.add_child(_testo(guida().consigli[dove], CORPO, VERDE))


static func _stile(colore: Color, margine: int, raggio: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = colore
	s.set_content_margin_all(margine)
	s.set_corner_radius_all(raggio)
	return s


static func _riquadro(dove: Container, orlo := Color.TRANSPARENT) -> VBoxContainer:
	var p := PanelContainer.new()
	var s := _stile(RIQUADRO, 16, 10)
	if orlo.a > 0.0:
		s.border_color = orlo
		s.border_width_left = 5
	p.add_theme_stylebox_override("panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_PASS  # il dito fa scorrere anche da qui
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	dove.add_child(p)
	return v


static func _testo(t: String, corpo := CORPO, colore := TESTO) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", corpo)
	l.add_theme_color_override("font_color", colore)
	return l


static func _bottone(t: String, quando: Callable, forte := false) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(120, ALTO)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.focus_mode = Control.FOCUS_NONE
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.add_theme_font_size_override("font_size", 22)
	for stato in [["normal", 0.0], ["hover", 0.06], ["pressed", -0.08]]:
		var c := ARANCIO if forte else Color("2c3a49")
		b.add_theme_stylebox_override(stato[0], _stile(c.lightened(stato[1]) if stato[1] >= 0.0 else c.darkened(-stato[1]), 12, 10))
	b.add_theme_stylebox_override("disabled", _stile(Color("1c2530"), 12, 10))
	for nome in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(nome, Color("1a1206") if forte else TESTO)
	b.pressed.connect(quando)
	return b


## Aprire una vista grande sul telefono prende qualche secondo: prima si dice, poi si fa.
func _con_attesa(fai: Callable) -> Callable:
	return func() -> void:
		var velo := ColorRect.new()
		velo.color = Color(FONDO, 0.92)
		velo.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(velo)
		var t := _testo("Un momento...", 32)
		t.set_anchors_preset(Control.PRESET_FULL_RECT)
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		velo.add_child(t)
		for i in 2:
			await get_tree().process_frame
		fai.call()
		velo.queue_free()


func _due_colonne() -> Array:
	var riga := HBoxContainer.new()
	riga.add_theme_constant_override("separation", 16)
	_corpo.add_child(riga)
	var due := []
	for i in 2:
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 12)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.size_flags_stretch_ratio = 1.0
		riga.add_child(v)
		due.append(v)
	return due


# --- menu -----------------------------------------------------------------------------------------------------------

func inizio() -> void:
	var c_e := gioco.leggi()
	_apri("inizio", "Officina Panda 169", Callable(), false)
	_corpo.add_child(_testo("Impara a riparare la Fiat Panda 1.2, vite per vite.", CORPO, TENUE))
	if c_e:
		var c := gioco.carriera
		_corpo.add_child(_bottone("Continua: giorno %d, %s" % [c.giorno, Listino.euro(c.soldi, false)], gioco.apri_officina, true))
		if c.libero.get("vista", "") in gioco.visore.PEZZI:
			_corpo.add_child(_bottone("Riprendi l'officina libera: %s, passo %d" % [gioco.visore.PEZZI[c.libero.vista][0], int(c.libero.passo) + 1], _con_attesa(gioco.officina_libera.bind(true))))
	_corpo.add_child(_bottone("Nuova partita", _chiedi_nuova if c_e else gioco.nuova_partita, not c_e))
	_corpo.add_child(_bottone("Impara: le procedure passo per passo", impara))
	_corpo.add_child(_bottone("Officina libera: guarda e smonta", _con_attesa(gioco.officina_libera)))
	_corpo.add_child(_bottone("Guida per chi comincia", mostra_guida.bind(0)))
	_corpo.add_child(_bottone("Opzioni", opzioni))
	if not OS.has_feature("web"):
		_corpo.add_child(_bottone("Esci", func() -> void:
			gioco.salva()
			get_tree().quit()))


# --- impara ---------------------------------------------------------------------------------------------------------

var _gruppo := ""


static func _stelle(n: int) -> String:
	return ["", "Facile", "Media", "Difficile"][n]


## Elenco delle lezioni: a sinistra il tipo di lavoro, a destra le procedure.
func impara() -> void:
	gioco.scuola.spegni()
	gioco.elettrica.spegni()
	gioco.teoria.spegni()
	gioco.modo = "menu"
	_apri("impara", "Impara", inizio)
	var tutte: Array = Scuola.dati().corsi
	_stato.visible = true
	var schemi: Array = ScuolaElettrica.dati().lezioni
	var temi: Array = ScuolaTeoria.dati().lezioni
	_stato.text = "Finite %d su %d" % [temi.filter(func(c: Dictionary) -> bool: return gioco.teoria.fatto(c.id) > 0).size() + tutte.filter(func(c: Dictionary) -> bool: return gioco.scuola.fatto(c.id, "") > 0).size() + schemi.filter(func(c: Dictionary) -> bool: return gioco.elettrica.fatto(c.id) > 0).size(), temi.size() + tutte.size() + schemi.size()]
	var gruppi: Array = [ScuolaTeoria.GRUPPO] + Scuola.dati().gruppi + [ScuolaElettrica.MECCANICA, ScuolaElettrica.GRUPPO]
	if not _gruppo in gruppi:
		_gruppo = gruppi[0]
	var due := _due_colonne()
	due[0].size_flags_stretch_ratio = 0.42
	due[0].add_theme_constant_override("separation", 5)
	for g: String in gruppi:
		var b := _bottone(g, func() -> void:
			_gruppo = g
			impara(), g == _gruppo)
		_basso(b)
		due[0].add_child(b)
	var fatto: bool = Esame.risultato().get("promosso", false)
	var e := _bottone("Esame finale" + (": riprendi" if Esame.a_meta() else ": superato" if fatto else ""), esame)
	_basso(e)
	e.add_theme_color_override("font_color", VERDE if fatto else ARANCIO)
	due[0].add_child(e)
	for c: Dictionary in tutte.filter(func(x: Dictionary) -> bool: return x.gruppo == _gruppo):
		var fatte: int = gioco.scuola.fatto(c.id, "")
		var b := _bottone("%s\n%s, %s%s" % [c.titolo, _stelle(c.livello), c.tempo, ["", ". Fatta in 1 modo su 3", ". Fatta in 2 modi su 3", ". Finita in tutti e 3 i modi"][fatte]], corso.bind(c.id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		due[1].add_child(b)
	if _gruppo == ScuolaTeoria.GRUPPO:
		due[1].add_child(_testo("Prima capire, poi toccare: disegni che si muovono, coi cursori da spostare e qualche domanda. Cinque minuti l'uno.", 20, TENUE))
		for i in temi.size():
			var c: Dictionary = temi[i]
			var qui: int = gioco.teoria.segnalibro(c.id)
			var b := _bottone("%d. %s\n%s%s" % [i + 1, c.titolo, c.breve, " Sei a pagina %d." % (qui + 1) if qui else " Fatta." if gioco.teoria.fatto(c.id) else ""], _con_attesa(gioco.teoria.avvia.bind(c.id, qui)))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			due[1].add_child(b)
	elif _gruppo in [ScuolaElettrica.GRUPPO, ScuolaElettrica.MECCANICA]:
		due[1].add_child(_testo("Orecchie, mani e manometro: prima l'auto sana, poi quelle malate. Ogni prova dice qualcosa e toglie di mezzo il resto." if _gruppo == ScuolaElettrica.MECCANICA else "Un componente alla volta: lo schema dice dove misurare, multimetro e oscilloscopio dicono che cosa succede. Vai in ordine.", 20, TENUE))
		schemi = ScuolaElettrica.del_gruppo(_gruppo)
		if _gruppo == ScuolaElettrica.MECCANICA:
			var o := _bottone("Allena l'orecchio\nDieci rumori a caso: indovina chi è.%s" % (" Il tuo massimo: %d su 10." % Orecchio.massimo() if Orecchio.massimo() else ""), orecchio)
			o.alignment = HORIZONTAL_ALIGNMENT_LEFT
			due[1].add_child(o)
		for i in schemi.size():
			var c: Dictionary = schemi[i]
			var b := _bottone("%d. %s\n%s%s" % [i + 1, c.titolo, c.breve, ["", ". Fatta", ". Fatta, anche da solo"][gioco.elettrica.fatto(c.id)]], corso_elettrico.bind(c.id))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			due[1].add_child(b)


func corso_elettrico(id: String) -> void:
	gioco.elettrica.spegni()
	var c := ScuolaElettrica.corso(id)
	_gruppo = c.gruppo
	_apri("corso_elettrico", c.titolo, impara)
	var due := _due_colonne()
	due[0].add_child(_testo(c.breve, CORPO, TENUE))
	var come := _riquadro(due[0])
	come.add_child(_testo("Come funziona", CORPO, TENUE))
	come.add_child(_testo(c.capire, 20))
	var auto := _riquadro(due[0], ROSSO)
	auto.add_child(_testo("Sull'auto vera", CORPO, ROSSO))
	auto.add_child(_testo(c.sicurezza, 20))
	var r := _riquadro(due[1])
	r.add_child(_testo("I %d passi" % c.passi.size(), CORPO, TENUE))
	for i in c.passi.size():
		r.add_child(_testo("%d. %s" % [i + 1, c.passi[i].titolo], 20))
	var qui := gioco.elettrica.segnalibro(id)
	if qui:
		_piede.add_child(_bottone("Riprendi dal passo %d" % (qui + 1), _con_attesa(gioco.elettrica.avvia.bind(id, false, qui)), true))
	_piede.add_child(_bottone("Lezione guidata" + ("  (fatta)" if gioco.elettrica.fatto(id, "guidata") else ""), _con_attesa(gioco.elettrica.avvia.bind(id)), not qui))
	_piede.add_child(_bottone("Ora da solo" + ("  (fatto)" if gioco.elettrica.fatto(id, "solo") else ""), _con_attesa(gioco.elettrica.avvia.bind(id, true))))


func fine_elettrica(id: String, solo: bool, testo: String) -> void:
	var tutte := ScuolaElettrica.del_gruppo(ScuolaElettrica.corso(id).gruppo)
	var i := tutte.find_custom(func(c: Dictionary) -> bool: return c.id == id)
	_apri("fine_elettrica", "Guasto trovato" if solo else "Lezione finita", corso_elettrico.bind(id))
	var r := _riquadro(_corpo, VERDE)
	r.add_child(_testo(tutte[i].titolo, 26))
	r.add_child(_testo(testo))
	var s := _riquadro(_corpo, ROSSO)
	s.add_child(_testo("Sull'auto vera", CORPO, ROSSO))
	s.add_child(_testo(tutte[i].sicurezza))
	_piede.add_child(_bottone("Altre lezioni", impara))
	if i < tutte.size() - 1:
		_piede.add_child(_bottone("Prossima: %s" % tutte[i + 1].titolo, corso_elettrico.bind(tutte[i + 1].id), solo))
	_piede.add_child(_bottone("Un altro guasto" if solo else "Ora da solo", _con_attesa(gioco.elettrica.avvia.bind(id, true)), not solo))


## Pulsante basso: dieci gruppi e l'esame devono starci tutti senza scorrere.
static func _basso(b: Button) -> void:
	b.custom_minimum_size.y = 46
	for n in ["normal", "hover", "pressed", "focus"]:
		var s := b.get_theme_stylebox(n).duplicate() as StyleBox
		s.content_margin_top = 4
		s.content_margin_bottom = 4
		b.add_theme_stylebox_override(n, s)


## L'esame finale, da capo o da dove si era.
func esame() -> Esame:
	_apri("esame", "Esame finale", impara)
	var e := Esame.new(self)
	_corpo.add_child(e)
	return e


func apri_gruppo(g: String) -> void:
	_gruppo = g
	impara()


## Dieci rumori da riconoscere.
func orecchio() -> void:
	_gruppo = ScuolaElettrica.MECCANICA
	_apri("orecchio", "Allena l'orecchio", impara)
	_corpo.add_child(Orecchio.new(self))


## Finita una teoria: quello che resta in testa, e dove metterlo in pratica.
func fine_teoria(id: String, sbagli: int) -> void:
	var tutte: Array = ScuolaTeoria.dati().lezioni
	var c := ScuolaTeoria.corso(id)
	_gruppo = ScuolaTeoria.GRUPPO
	_apri("fine_teoria", "Da ricordare", impara)
	_stato.visible = true
	_stato.text = "Tutte giuste al primo colpo" if sbagli == 0 else "Risposte sbagliate: %d" % sbagli
	var due := _due_colonne()
	var r := _riquadro(due[0], VERDE)
	r.add_child(_testo(c.titolo, 26))
	for x: String in c.ricorda:
		r.add_child(_testo("- " + x))
	var p := _riquadro(due[1])
	p.add_child(_testo("Adesso usalo", CORPO, TENUE))
	for x: Array in c.poi:
		var pratica: bool = x[0] == "pratica"
		p.add_child(_bottone("%s: %s" % ["Con le mani" if pratica else "Trova il guasto", (Scuola.corso(x[1]) if pratica else ScuolaElettrica.corso(x[1])).titolo], (corso if pratica else corso_elettrico).bind(x[1])))
	var i := tutte.find(c)
	_piede.add_child(_bottone("Altre lezioni", impara))
	_piede.add_child(_bottone("Rileggi", _con_attesa(gioco.teoria.avvia.bind(id))))
	if i < tutte.size() - 1:
		_piede.add_child(_bottone("Prossima: %s" % tutte[i + 1].titolo, _con_attesa(gioco.teoria.avvia.bind(tutte[i + 1].id)), true))


## La copertina di una lezione: quando serve, che cosa serve, i pericoli e l'elenco dei passi.
func corso(id: String, torna := Callable()) -> void:
	gioco.scuola.spegni()
	var c := Scuola.corso(id)
	_gruppo = c.gruppo
	_apri("corso", c.titolo, torna if torna.is_valid() else impara)
	_stato.visible = true
	_stato.text = "%s, %s (stimato)" % [_stelle(c.livello), c.tempo]
	var due := _due_colonne()
	var elenco := func(titolo: String, voci: Array, orlo: Color) -> void:
		var r := _riquadro(due[0], orlo)
		r.add_child(_testo(titolo, CORPO, orlo if orlo.a > 0.0 else TENUE))
		for v: String in voci:
			r.add_child(_testo("- " + v, 20))
	elenco.call("Quando si fa", c.quando, Color.TRANSPARENT)
	elenco.call("Prima la sicurezza", c.sicurezza, ROSSO)
	elenco.call("Da comprare e preparare", c.serve, Color.TRANSPARENT)
	elenco.call("Attrezzi", Scuola.attrezzi(c), Color.TRANSPARENT)
	for k in ["nota", "senza"]:
		if c.has(k):
			due[0].add_child(_testo(c[k], 20, TENUE))
	var passi := gioco.scuola.passi_di(c)
	var r := _riquadro(due[1])
	r.add_child(_testo("I %d passi" % passi.size(), CORPO, TENUE))
	for i in passi.size():
		r.add_child(_testo("%d. %s" % [i + 1, passi[i].p[0]], 20))
	var qui := gioco.scuola.segnalibro(id)
	if qui:
		_piede.add_child(_bottone("Riprendi dal passo %d" % (int(qui.passo) + 1), _con_attesa(gioco.scuola.avvia.bind(id, qui.modo, qui)), true))
	for m: Array in [["guarda", "Guarda come si fa"], ["fallo", "Fallo tu con gli attrezzi"], ["prova", "Mettiti alla prova"]]:
		_piede.add_child(_bottone(m[1] + ("  (fatto)" if gioco.scuola.fatto(id, m[0]) else ""), _con_attesa(gioco.scuola.avvia.bind(id, m[0])), m[0] == "guarda" and not qui))


func fine_corso(id: String, modo: String, testo: String, bene: bool) -> void:
	var c := Scuola.corso(id)
	_apri("fine_corso", "Lezione finita" if bene else "Da ripassare", corso.bind(id))
	var r := _riquadro(_corpo, VERDE if bene else ARANCIO)
	r.add_child(_testo(c.titolo, 26))
	r.add_child(_testo(testo))
	var s := _riquadro(_corpo, ROSSO)
	s.add_child(_testo("Sull'auto vera", CORPO, ROSSO))
	s.add_child(_testo("Questa è una palestra. Prima di provarci davvero rileggi la sicurezza, controlla coppie e capacità sul manuale della tua auto e, la prima volta, fatti affiancare da chi l'ha già fatto."))
	var poi: Array = {"guarda": ["fallo", "Ora fallo tu con gli attrezzi"], "fallo": ["prova", "Mettiti alla prova"], "prova": ["prova", "Rifai la prova"]}[modo]
	_piede.add_child(_bottone("Altre lezioni", impara))
	_piede.add_child(_bottone("Rivedi la lezione", corso.bind(id)))
	_piede.add_child(_bottone(poi[1], _con_attesa(gioco.scuola.avvia.bind(id, poi[0])), true))


func _chiedi_nuova() -> void:
	_apri("nuova", "Ricominciare?", inizio)
	_corpo.add_child(_testo("La partita di adesso, giorno %d con %s e %d lavori fatti, va persa." % [gioco.carriera.giorno, Listino.euro(gioco.carriera.soldi, false), gioco.carriera.fatti]))
	_piede.add_child(_bottone("No, torna indietro", inizio, true))
	_piede.add_child(_bottone("Sì, ricomincia", gioco.nuova_partita))


func mostra_guida(i: int) -> void:
	_guida = i
	var pagine: Array = guida().pagine
	var torna := gioco.apri_officina if gioco.modo == "officina" else inizio
	_apri("guida", pagine[i][0], torna)
	_stato.visible = true
	_stato.text = "%d di %d" % [i + 1, pagine.size()]
	_corpo.add_child(_testo(pagine[i][1], 25))
	_piede.add_child(_bottone("Indietro" if i > 0 else "Chiudi", mostra_guida.bind(i - 1) if i > 0 else torna))
	_piede.add_child(_bottone("Avanti" if i < pagine.size() - 1 else "Ho capito", mostra_guida.bind(i + 1) if i < pagine.size() - 1 else torna, true))


func opzioni() -> void:
	_apri("opzioni", "Opzioni", inizio)
	var leggera: bool = gioco.visore.officina.leggera
	_corpo.add_child(_bottone("Grafica: %s" % ("leggera, più fluida" if leggera else "alta, più bella"), func() -> void:
		gioco.visore.grafica.button_pressed = not leggera
		opzioni()))
	_corpo.add_child(_bottone("Testi: %s" % ("grandi" if testo_grande() else "normali"), func() -> void:
		_applica_testo(not testo_grande(), true)
		opzioni()))
	_corpo.add_child(_bottone("Suoni: %s" % ("accesi" if suoni_accesi() else "spenti"), func() -> void:
		_applica_suoni(not suoni_accesi(), true)
		opzioni()))
	_corpo.add_child(_testo("Testi grandi ingrandisce tutto il gioco: adatto ai telefoni.", CORPO, TENUE))
	_piede.add_child(_bottone("Fatto", inizio, true))


static func suoni_accesi() -> bool:
	var f := ConfigFile.new()
	return f.get_value("suoni", "accesi", true) if f.load(OPZIONI) == OK else true


func _applica_suoni(accesi: bool, ricorda := false) -> void:
	AudioServer.set_bus_mute(0, not accesi)
	if ricorda:
		var f := ConfigFile.new()
		f.load(OPZIONI)
		f.set_value("suoni", "accesi", accesi)
		f.save(OPZIONI)


## Sul telefono parte coi testi grandi.
static func testo_grande() -> bool:
	var f := ConfigFile.new()
	return f.get_value("testo", "grande", OS.has_feature("mobile")) if f.load(OPZIONI) == OK else OS.has_feature("mobile")


func _applica_testo(grande: bool, ricorda := false) -> void:
	get_window().content_scale_factor = 1.2 if grande else 1.0
	if ricorda:
		var f := ConfigFile.new()
		f.load(OPZIONI)
		f.set_value("testo", "grande", grande)
		f.save(OPZIONI)


# --- officina -------------------------------------------------------------------------------------------------------

func officina() -> void:
	var c := gioco.carriera
	_apri("officina", "La tua officina", func() -> void:
		gioco.salva()
		gioco.apri_menu())
	_soldi()
	_consiglio("officina")
	var due := _due_colonne()
	due[0].add_child(_testo("Auto in officina", CORPO, TENUE))
	if c.lavori.is_empty():
		due[0].add_child(_testo("Nessuna. Prendi un cliente dalla fila."))
	for l in c.lavori:
		var r := _riquadro(due[0], ARANCIO)
		r.add_child(_testo("%s: %s" % [l.nome, _dove_siamo(l)]))
		r.add_child(_testo(_scadenza(l), 20, ROSSO if c.ritardo(l) else TENUE))
		r.add_child(_bottone("Vai al lavoro", gioco.apri_lavoro.bind(l), true))
	due[1].add_child(_testo("Clienti alla porta", CORPO, TENUE))
	if c.clienti.is_empty():
		due[1].add_child(_testo("Nessuno. Domani ne arrivano altri."))
	for l in c.clienti:
		var r := _riquadro(due[1])
		r.add_child(_testo("%s, Panda %s del %d" % [l.nome, l.auto.colore, l.auto.anno], 20, TENUE))
		if l.torna:
			r.add_child(_testo("Torna indietro: il lavoro non era finito. Reputazione -8.", 20, ROSSO))
		r.add_child(_testo("\"%s\"" % Carriera.sintomo(l)))
		var riga := HBoxContainer.new()
		r.add_child(riga)
		riga.add_child(_testo("Lunghezza " + "★".repeat(Carriera.stelle(l)) + "☆".repeat(5 - Carriera.stelle(l)), 20, ARANCIO))
		var b := _bottone("Accetta", func() -> void:
			c.accetta(l.id)
			gioco.salva()
			gioco.apri_lavoro(c.lavoro(l.id)))
		b.disabled = c.lavori.size() >= Carriera.APERTI
		riga.add_child(b)
	_piede.add_child(_bottone("Chiudi la giornata", func() -> void:
		c.domani()
		gioco.salva()
		officina()))
	_piede.add_child(_bottone("Cassa", cassa))
	_piede.add_child(_bottone("Guida", mostra_guida.bind(0)))
	_piede.add_child(_bottone("Menu", indietro))


func cassa() -> void:
	var c := gioco.carriera
	_apri("cassa", "Cassa", officina)
	_soldi()
	_corpo.add_child(_testo("Lavori consegnati: %d. Guadagno sui lavori: %s. Oggi chiedi %s l'ora." % [c.fatti, Listino.euro(c.guadagno), Listino.euro(snappedf(c.tariffa(), 0.01))]))
	_corpo.add_child(_testo("Spese fisse: %s al giorno (stimate)." % Listino.euro(Listino.stimato("spese_giorno")), 20, TENUE))
	var righe := c.movimenti.duplicate()
	righe.reverse()
	var r := _riquadro(_corpo)
	if righe.is_empty():
		r.add_child(_testo("Ancora nessun movimento."))
	for m in righe:
		_riga(r, "Giorno %d. %s" % [m[0], m[1]], m[2])
	_piede.add_child(_bottone("Torna in officina", officina, true))


func _riga(dove: Container, voce: String, euro: float, forte := false) -> void:
	var h := HBoxContainer.new()
	dove.add_child(h)
	h.add_child(_testo(voce, 24 if forte else CORPO))
	var x := _testo(Listino.euro(euro), 24 if forte else CORPO, ROSSO if euro < 0.0 else VERDE)
	x.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	x.size_flags_stretch_ratio = 0.35
	h.add_child(x)


func _scadenza(l: Dictionary) -> String:
	var g: int = l.entro - gioco.carriera.giorno
	return "In ritardo di %d %s" % [-g, "giorno" if g == -1 else "giorni"] if g < 0 else "Da consegnare oggi" if g == 0 else "Da consegnare domani" if g == 1 else "Da consegnare entro il giorno %d" % l.entro


func _dove_siamo(l: Dictionary) -> String:
	if l.collaudato:
		return "pronta da consegnare"
	if l.montato and l.officina.is_empty():
		return "da collaudare"
	if l.officina:
		return "smontata, passo %d" % (int(l.officina.passo) + 1)
	if l.ordine:
		return "pezzo arrivato" if gioco.carriera.arrivato(l) else "aspetta il pezzo"
	return "diagnosi cominciata" if l.minuti else "da guardare"


# --- un lavoro ------------------------------------------------------------------------------------------------------

func lavoro(l: Dictionary) -> void:
	var c := gioco.carriera
	_apri("lavoro", "L'auto di %s" % l.nome, gioco.apri_officina)
	_soldi()
	var su := _riquadro(_corpo)
	su.add_child(_testo("\"%s\"" % Carriera.sintomo(l), 24))
	su.add_child(_testo("%s. %s" % ["%s, %d, %s km" % [String(l.auto.colore).capitalize(), l.auto.anno, Gioco._migliaia(l.auto.km)], _scadenza(l)], 20, ROSSO if c.ritardo(l) else TENUE))
	if l.torna:
		su.add_child(_testo("È già stata qui: metà manodopera la paghi tu." + (" E gli rendi i soldi di %s." % Carriera.nome_pezzo(l.rimborso) if l.rimborso else ""), 20, ROSSO))
	if Carriera.per_niente(l):
		su.add_child(_testo("Cambiati per niente: " + ", ".join(Carriera.per_niente(l).map(Carriera.nome_pezzo)), 20, ROSSO))
	if l.collaudato:
		_da_consegnare(l)
	elif l.montato and l.officina.is_empty():
		_da_collaudare(l)
	elif l.ordine or l.officina:
		_da_riparare(l)
	else:
		var r := _riquadro(_corpo, ARANCIO)
		r.add_child(_testo("Trova il guasto", 24))
		r.add_child(_testo("%d minuti e %d prove fino a qui." % [l.minuti, l.prove.size()] if l.minuti else "Fai le prove, leggi lo strumento, poi ordina il pezzo.", CORPO, TENUE))
		_consiglio("diagnosi")
		_piede.add_child(_bottone("Diagnosi", _con_attesa(gioco.inizia_diagnosi.bind(l)), true))
	_piede.add_child(_bottone("Officina", gioco.apri_officina))
	if not l.collaudato and not l.montato:
		var via := _bottone("Rinuncia", _chiedi_rinuncia.bind(l))
		via.size_flags_stretch_ratio = 0.5
		_piede.add_child(via)


func _da_riparare(l: Dictionary) -> void:
	var c := gioco.carriera
	var pezzo := gioco.pezzo_in_mano(l)
	var r := _riquadro(_corpo, ARANCIO)
	r.add_child(_testo(Carriera.nome_pezzo(pezzo), 24))
	var strada := gioco.strada(l)
	if l.ordine and not c.arrivato(l):
		r.add_child(_testo("Pagato %s. Arriva %s alle %d:%02d." % [Listino.euro(l.ordine.euro), "oggi" if int(l.ordine.giorno) == c.giorno else "domani", l.ordine.minuto / 60, int(l.ordine.minuto) % 60]))
	else:
		r.add_child(_testo("È sul banco.", CORPO, VERDE))
	if strada.is_empty():
		r.add_child(_testo("Questo pezzo non ha ancora il suo smontaggio nel gioco: qui conta solo il tempo, %d minuti stimati." % Carriera.DIRETTA, 20, TENUE))
		var b := _bottone("Smonta e monta il nuovo", gioco.ripara_diretta.bind(l), true)
		b.disabled = not c.arrivato(l)
		_piede.add_child(b)
	else:
		var lezione := Scuola.per_pezzo(Paziente.dati().sospetti[pezzo].pezzo)
		if lezione:
			r.add_child(_bottone("Non l'hai mai fatto? Guarda la lezione: %s" % lezione.titolo, corso.bind(lezione.id, gioco.apri_lavoro.bind(l))))
		r.add_child(_testo("%d passi, %d viti da togliere e rimettere, circa %d minuti (stimati).%s" % [strada.passi.size() + 1, strada.viti, strada.minuti, " Sei al passo %d." % (int(l.officina.passo) + 1) if l.officina.get("passo", 0) else ""], 20, TENUE))
		if Carriera.gas(pezzo):
			r.add_child(_testo("Il circuito va aperto: poi un'ora di stazione per vuoto, tenuta e ricarica.", 20, TENUE))
		_consiglio("ripara")
		_piede.add_child(_bottone("Riprendi" if l.officina.get("passo", 0) else "Lavora", _con_attesa(gioco.inizia_riparazione.bind(l)), true))
	if l.ordine and not c.arrivato(l):
		_piede.add_child(_bottone("Aspetta il pezzo", func() -> void:
			c.aspetta(l)
			gioco.salva()
			lavoro(l)))
	if l.ordine and not l.officina.get("passo", 0):
		_piede.add_child(_bottone("Rendi il pezzo (%s)" % Listino.euro(l.ordine.euro * Listino.stimato("reso")), func() -> void:
			c.rendi(l)
			l.officina = {}
			gioco.salva()
			lavoro(l)))


func _da_collaudare(l: Dictionary) -> void:
	var r := _riquadro(_corpo, ARANCIO)
	r.add_child(_testo("Gas rifatto a peso" if l.montato == "carica_gas" else "Filo rifatto" if Carriera._coi_giunti(l, l.montato) else "Tutto rimontato", 24))
	r.add_child(_testo("Ora si prova. Il giro corto dice se il difetto è ancora lì. La prova completa rifà tutto quello che ha descritto il cliente: a caldo, sulle buche, sotto sforzo.", CORPO, TENUE))
	_consiglio("collaudo")
	_piede.add_child(_bottone("Giro corto (%d min)" % Carriera.COLLAUDO, _collauda.bind(l, false), true))
	_piede.add_child(_bottone("Prova completa (%d min)" % Carriera.COMPLETA, _collauda.bind(l, true)))


func _collauda(l: Dictionary, completo: bool) -> void:
	var montato: String = l.montato
	match gioco.carriera.collauda(l, completo):
		"resta":
			gioco.avviso = "Il difetto c'è ancora. %s era buono: l'hai pagato tu. Torna alle prove: quale diceva che era lui?" % Carriera.nome_pezzo(montato)
		"meta":
			gioco.avviso = "%s: andava cambiato davvero, ma il guasto non era solo lì. %s" % [Carriera.nome_pezzo(montato), Carriera.sintomo(l)]
	gioco.salva()
	lavoro(l)


func _da_consegnare(l: Dictionary) -> void:
	var c := gioco.carriera
	var r := _riquadro(_corpo, VERDE)
	r.add_child(_testo("Il difetto è sparito" if l.completo else "Nel giro corto non si sente più", 24, VERDE))
	if not l.completo:
		r.add_child(_testo("Un difetto che va e viene, o un secondo guasto, in un giro corto può nascondersi. Se resta, il cliente torna.", 20, TENUE))
		_piede.add_child(_bottone("Prova completa (altri %d min)" % (Carriera.COMPLETA - Carriera.COLLAUDO), _collauda.bind(l, true)))
	if l.viti_male:
		var conto := {}
		for v: Array in l.viti_male:
			var t := "%s: %s" % [v[0], v[1]]
			conto[t] = conto.get(t, 0) + 1
		var m := _riquadro(_corpo, ROSSO)
		m.add_child(_testo("Viti non a posto: %d" % l.viti_male.size(), 24, ROSSO))
		for t: String in conto.keys().slice(0, 5):
			m.add_child(_testo("- %s%s" % [t, " (x%d)" % conto[t] if conto[t] > 1 else ""], 20))
		_piede.add_child(_bottone("Rifai le viti (%d min)" % (4 * l.viti_male.size()), func() -> void:
			c.rifai_viti(l)
			gioco.salva()
			lavoro(l), true))
	_conto(c.conto(l), l.costi)
	_piede.add_child(_bottone("Consegna" if l.viti_male.is_empty() else "Consegna così", func() -> void:
		var fine := c.consegna(l)
		gioco.salva()
		consegnata(l, fine), l.viti_male.is_empty()))


func _conto(righe: Array, costi: float) -> void:
	var r := _riquadro(_corpo)
	r.add_child(_testo("Il conto", CORPO, TENUE))
	var somma := 0.0
	for x: Array in righe:
		_riga(r, x[0], x[1])
		somma += x[1]
	_riga(r, "Il cliente paga", somma, true)
	_riga(r, "Pezzi che hai pagato", -costi)
	_riga(r, "Ti resta", somma - costi, true)


func consegnata(l: Dictionary, fine: Dictionary) -> void:
	_apri("consegnata", "%s se ne va col sorriso" % l.nome if fine.reputazione > 0 else "%s riparte" % l.nome, gioco.apri_officina)
	_soldi()
	_corpo.add_child(_testo("Incassati %s, ti restano %s. Reputazione %+d." % [Listino.euro(fine.incasso), Listino.euro(fine.utile), fine.reputazione], 24, VERDE if fine.utile > 0.0 else ROSSO))
	var caso := DiagnosiAuto.scheda_caso(l.caso) if l.caso else {}
	var r := _riquadro(_corpo)
	if not l.guarito:  # non e' finita, ma qui ancora non si sa
		r.add_child(_testo("Hai cambiato: " + ", ".join((l.pezzi if l.pezzi else [l.montato]).map(Carriera.nome_pezzo)), 24))
		r.add_child(_testo("Consegnata dopo il solo giro corto.", CORPO, TENUE))
	else:
		var guasti: Array = caso.get("guasti", [l.guasto])
		r.add_child(_testo("Che cos'era: " + " e ".join(guasti.map(func(i: String) -> String: return Carriera.nome_pezzo(Carriera.guasto(i).colpevole))), 24))
		r.add_child(_testo(caso.spiegazione if caso else _spiegazione(Carriera.guasto(l.guasto))))
		var v := _riquadro(_corpo)
		v.add_child(_testo("Le prove che lo dicono", CORPO, TENUE))
		if caso.has("quando"):
			v.add_child(_testo("%s: %s" % [DiagnosiAuto.prova_per(caso.quando).nome, caso.compare], 20, TESTO if l.provate.has(caso.quando) else TENUE))
		for g: String in guasti:
			var p := Paziente.new(g)
			for i in p.guasto.chiave:
				v.add_child(_testo("%s: %s" % [Paziente.scheda_prova(i).nome, p.prova(i)], 20, TESTO if i in l.prove else TENUE))
		v.add_child(_testo("La tua diagnosi: %d minuti." % l.minuti, 20, TENUE))
	_piede.add_child(_bottone("Torna in officina", gioco.apri_officina, true))


static func _spiegazione(g: Dictionary) -> String:
	if g.has("spiegazione"):
		return g.spiegazione
	for e in Circuito.dati().guasti:
		if e.id == g.get("circuito", ""):
			return e.spiegazione
	return ""


func _chiedi_rinuncia(l: Dictionary) -> void:
	_apri("rinuncia", "Rinunciare al lavoro?", lavoro.bind(l))
	_corpo.add_child(_testo("%s riporta via l'auto senza pagare e la reputazione scende di 8.%s" % [l.nome, " Il pezzo ordinato si rende." if l.ordine else ""]))
	_piede.add_child(_bottone("No, continuo", lavoro.bind(l), true))
	_piede.add_child(_bottone("Rinuncia", func() -> void:
		gioco.carriera.rinuncia(l)
		gioco.salva()
		gioco.apri_officina()))
