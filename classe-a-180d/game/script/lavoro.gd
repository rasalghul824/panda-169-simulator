class_name Lavoro
extends Node3D
## Modalita' "Lavora": i passi dello smontaggio si fanno con gli attrezzi, una vite alla volta, invece che con un pulsante.
## Prende il passo dal Visore, trova le viti con Bulloneria, chiede le regole a Serraggio e disegna attrezzo, segni e cassetta.

signal finito_passo

const COLORI := {"fare": Color(1.0, 0.62, 0.12), "mezzo": Color(0.35, 0.65, 1.0), "fatto": Color(0.35, 0.85, 0.45), "male": Color(0.95, 0.25, 0.2)}
const VICINO := 0.42         ## m: viti piu' lontane di cosi' si guardano una zona alla volta.
const DITO := 40.0           ## px: quanto si puo' sbagliare toccando.
const LATO := 96
const RIGA := 16
const SCHEDE := [["Leve", ["leve", "mani"]], ["Bussole", ["bussole"]], ["Prolunghe", ["prolunghe"]], ["Inserti", ["inserti"]], ["Chiavi", ["chiavi"]], ["Speciali", ["speciali"]], ["Altra mano", []]]

var visore: Node
var attivo := false
var presa := Serraggio.presa_vuota()
var viti: Array[Dictionary] = []   ## Quelle del passo: {vite, nodi, sede, verso, fatta, centro, asse, punta}
var fase := ""                     ## "", "svita", "allenta", "monta" (prima di muovere), "avvita"
var occupato := false
var a_mano := false                ## Si tira la leva trascinando il dito.
var secondi := 0
var errori := 0
var aiuti := 0
var messaggio := ""
var _memoria := {}                 ## Percorso del nodo -> vite: resta finche' non si cambia vista.
var _p: Array = []
var _agganciata := -1
var _mirata := -1                 ## Ultima vite toccata: e' quella di cui si chiede.
var _angolo := 0.0
var _girato := 0.0                 ## Gradi fatti dalla vite agganciata, nella modalita' a mano.
var _attrezzo := Node3D.new()
var _modelli: Node3D
var _segni: Control
var _hud: CanvasLayer
var _barra: HBoxContainer
var _cassetta: PanelContainer
var _griglia: GridContainer
var _schede: HBoxContainer
var _attacchi: HBoxContainer
var _spiega: Label
var _in_mano: Button
var _nm: HBoxContainer
var _nm_testo: Label
var _bottoni := {}
var _scheda := 0
var _attacco := "3/8"
var _suoni := {}
var _voce: AudioStreamPlayer


static func num(x: float) -> String:
	return ("%.0f" % x if absf(x - roundf(x)) < 0.05 else "%.1f" % x).replace(".", ",")


static func icona(id: String) -> AtlasTexture:
	var i := Serraggio.attrezzi().keys().find(id)
	var t := AtlasTexture.new()
	t.atlas = load("res://icone/attrezzi.png")
	t.region = Rect2(i % RIGA * LATO, i / RIGA * LATO, LATO, LATO)
	return t


func _ready() -> void:
	name = "Lavoro"
	add_child(_attrezzo)
	_modelli = load("res://modelli/attrezzi.glb").instantiate()
	_modelli.visible = false  # solo da copiare
	add_child(_modelli)
	_voce = AudioStreamPlayer.new()
	_voce.volume_db = -8.0
	add_child(_voce)
	_hud = CanvasLayer.new()
	add_child(_hud)
	_segni = Control.new()
	_segni.set_anchors_preset(Control.PRESET_FULL_RECT)
	_segni.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_segni.draw.connect(_disegna_segni)
	_hud.add_child(_segni)
	_fai_barra()
	_fai_cassetta()
	_hud.visible = false


# --- pannelli -------------------------------------------------------------------------------------------------------

func _bottone(testo: String, fai: Callable, largo := 0.0) -> Button:
	var b := Button.new()
	b.text = testo
	b.custom_minimum_size = Vector2(largo, 46)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 14)
	b.pressed.connect(fai)
	return b


func _fai_barra() -> void:
	var fondo := PanelContainer.new()
	fondo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	fondo.offset_left = 420
	fondo.offset_right = -12
	fondo.offset_top = -72
	fondo.offset_bottom = -10
	_hud.add_child(fondo)
	_barra = HBoxContainer.new()
	_barra.add_theme_constant_override("separation", 6)
	fondo.add_child(_barra)
	_in_mano = _bottone("Cassetta", func() -> void: apri_cassetta(not _cassetta.visible), 250)
	_in_mano.expand_icon = true
	_in_mano.add_theme_constant_override("icon_max_width", 44)
	_in_mano.alignment = HORIZONTAL_ALIGNMENT_LEFT
	_in_mano.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_in_mano.clip_text = true
	_barra.add_child(_in_mano)
	_nm = HBoxContainer.new()
	_nm.add_theme_constant_override("separation", 2)
	_barra.add_child(_nm)
	for d in [-10, -1, 0, 1, 10]:
		if d == 0:
			_nm_testo = Label.new()
			_nm_testo.custom_minimum_size.x = 62
			_nm_testo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			_nm_testo.add_theme_font_size_override("font_size", 16)
			_nm.add_child(_nm_testo)
		else:
			_nm.add_child(_bottone("%+d" % d, regola.bind(float(d)), 40))
	for x in [["tutte", "Ripeti\nsulle altre", ripeti, 92], ["mano", "Un tocco", _cambia_modo, 82], ["chiave", "Che vite è?", indizio, 92], ["collaudo", "Collaudo", mostra_collaudo, 82]]:
		_bottoni[x[0]] = _bottone(x[1], x[2], x[3])
		(_bottoni[x[0]] as Button).add_theme_font_size_override("font_size", 13)
		_barra.add_child(_bottoni[x[0]])


func _fai_cassetta() -> void:
	_cassetta = PanelContainer.new()
	_cassetta.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	_cassetta.offset_left = -520
	_cassetta.offset_right = -12
	_cassetta.offset_top = 12
	_cassetta.offset_bottom = -80
	var stile := StyleBoxFlat.new()
	stile.bg_color = Color(0.11, 0.12, 0.14, 0.97)
	stile.set_corner_radius_all(6)
	stile.set_content_margin_all(10)
	_cassetta.add_theme_stylebox_override("panel", stile)
	_hud.add_child(_cassetta)
	var col := VBoxContainer.new()
	_cassetta.add_child(col)
	_schede = HBoxContainer.new()
	_schede.add_theme_constant_override("separation", 2)
	col.add_child(_schede)
	for i in SCHEDE.size():
		var b := _bottone(SCHEDE[i][0], _apri_scheda.bind(i))
		b.toggle_mode = true
		b.add_theme_font_size_override("font_size", 12)
		b.custom_minimum_size.y = 38
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_schede.add_child(b)
	_attacchi = HBoxContainer.new()
	col.add_child(_attacchi)
	for a in ["1/4", "3/8", "1/2"]:
		var b := _bottone("Quadro %s\"" % a, func() -> void:
			_attacco = a
			_apri_scheda(_scheda))
		b.set_meta("attacco", a)
		b.toggle_mode = true
		b.custom_minimum_size.y = 34
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_attacchi.add_child(b)
	var scorri := ScrollContainer.new()
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	col.add_child(scorri)
	_griglia = GridContainer.new()
	_griglia.columns = 4
	_griglia.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scorri.add_child(_griglia)
	_spiega = Label.new()
	_spiega.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_spiega.custom_minimum_size = Vector2(0, 84)
	_spiega.add_theme_font_size_override("font_size", 14)
	col.add_child(_spiega)
	_cassetta.visible = false


func apri_cassetta(aperta: bool) -> void:
	_cassetta.visible = aperta
	if aperta:
		_apri_scheda(_scheda)


## Gli attrezzi di una scheda. "Altra mano": quello che tiene fermo l'altro capo, o il goniometro.
func _voci(i: int) -> Array:
	if i == SCHEDE.size() - 1:
		return [""] + Serraggio.attrezzi().keys().filter(func(k: String) -> bool: return Serraggio.attrezzo(k).famiglia == "chiavi" and k != "chiave_raccordi") + ["goniometro"]
	return Serraggio.attrezzi().keys().filter(func(k: String) -> bool:
		var a := Serraggio.attrezzo(k)
		return a.famiglia in SCHEDE[i][1] and (not i in [1, 2, 3] or a.attacco == _attacco) and k != "goniometro")


func _apri_scheda(i: int) -> void:
	_scheda = i
	for b in _schede.get_children():
		b.set_pressed_no_signal(b.get_index() == i)
	_attacchi.visible = i in [1, 2, 3]
	for b in _attacchi.get_children():
		b.set_pressed_no_signal(b.get_meta("attacco") == _attacco)
	for n in _griglia.get_children():
		_griglia.remove_child(n)
		n.queue_free()
	for id: String in _voci(i):
		var b := Button.new()
		b.set_meta("attrezzo", id)
		b.toggle_mode = true
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(116, 92)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.text = Serraggio.attrezzo(id).nome if id else "Libera"
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.add_theme_font_size_override("font_size", 12)
		if id and id != "mani":
			b.icon = icona(id)
			b.expand_icon = true
			b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
			b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
			b.add_theme_constant_override("icon_max_width", 50)
		b.pressed.connect(prendi.bind(id, i == SCHEDE.size() - 1))
		_griglia.add_child(b)
	_segna_presi()


func _segna_presi() -> void:
	for b in _griglia.get_children():
		var id: String = b.get_meta("attrezzo")
		b.set_pressed_no_signal(presa.altra == id if _scheda == SCHEDE.size() - 1 else id in [presa.leva, presa.bussola] or id in presa.prolunghe)


## Prende (o posa) un attrezzo. Bussole, prolunghe e leve si montano solo con lo stesso quadro: quello che non va si posa da solo.
func prendi(id: String, altra := false) -> void:
	if occupato:
		return
	_stacca()
	var a := Serraggio.attrezzo(id)
	if altra:
		presa.altra = id
	elif a.famiglia in ["leve", "mani", "chiavi", "speciali"]:
		presa.leva = "" if presa.leva == id else id
		if a.famiglia == "leve":
			_attacco = a.attacco
			presa.prolunghe = presa.prolunghe.filter(func(x: String) -> bool: return Serraggio.attrezzo(x).attacco == a.attacco)
			if presa.bussola and Serraggio.attrezzo(presa.bussola).attacco != a.attacco:
				presa.bussola = ""
			if a.has("dinamometrica"):
				presa.nm = clampf(presa.nm, a.dinamometrica[0], a.dinamometrica[1])
		else:
			presa.bussola = ""
			presa.prolunghe = []
	else:
		var l := Serraggio.attrezzo(presa.leva)
		if l.get("famiglia", "") != "leve" or l.attacco != a.attacco:
			presa.leva = {"1/4": "cricchetto_14", "3/8": "cricchetto_38", "1/2": "cricchetto_12"}[a.attacco]
			presa.prolunghe = []
			presa.bussola = ""
		if a.famiglia == "prolunghe":
			if id in presa.prolunghe:
				presa.prolunghe.erase(id)
			else:
				presa.prolunghe.append(id)
		else:
			presa.bussola = "" if presa.bussola == id else id
	if a:
		_spiega.text = "%s. %s%s" % [a.nome, a.testo, "\nTira fino a circa %d Nm." % a.coppia_max if a.has("coppia_max") and id != "mani" else ""]
	_segna_presi()
	_aggiorna()


func regola(d: float) -> void:
	var a := Serraggio.attrezzo(presa.leva)
	if a.has("dinamometrica"):
		presa.nm = clampf(presa.nm + d, a.dinamometrica[0], a.dinamometrica[1])
	_aggiorna()


func nome_presa() -> String:
	var l := Serraggio.attrezzo(presa.leva)
	if l.is_empty():
		return "Mani vuote. Tocca qui"
	var t: String = l.nome
	if l.famiglia == "leve":
		for x in presa.prolunghe:
			t += " + " + ("snodo" if Serraggio.attrezzo(x).get("snodo", false) else num(Serraggio.lunghezza(x)))
		t += "\n" + (Serraggio.attrezzo(presa.bussola).nome if presa.bussola else "senza bussola")
	if presa.altra:
		t += "\nAltra mano: " + Serraggio.attrezzo(presa.altra).nome
	return t


func _aggiorna() -> void:
	_in_mano.text = nome_presa()
	_in_mano.icon = icona(presa.leva) if presa.leva and presa.leva != "mani" else null
	_in_mano.add_theme_font_size_override("font_size", 12 if presa.altra else 14)
	var a := Serraggio.attrezzo(presa.leva)
	_nm.visible = a.has("dinamometrica")
	_nm_testo.text = num(presa.nm) + " Nm"
	_bottoni.mano.text = "A mano" if a_mano else "Un tocco"
	_bottoni.tutte.visible = not a_mano and _da_ripetere().size() > 0
	_bottoni.chiave.visible = fase in ["svita", "allenta", "avvita"]
	_segni.queue_redraw()


func _cambia_modo() -> void:
	_stacca()
	a_mano = not a_mano
	di("Tocca una vite per agganciare la chiave, poi trascina in tondo: avanti lavora, indietro il cricchetto torna a vuoto." if a_mano else "Tocca una vite: la chiave fa da sola tutti i giri.")
	_aggiorna()


func di(testo: String, errore := false) -> void:
	messaggio = testo
	visore.esito.text = testo
	visore.esito.modulate = Color(1.0, 0.72, 0.62) if errore else Color.WHITE


# --- il passo -------------------------------------------------------------------------------------------------------

func accendi(si: bool) -> void:
	_stacca()
	if not si:
		_mostra_viti(true)
	attivo = si
	_hud.visible = si
	fase = ""
	viti.clear()
	_cassetta.visible = false
	_aggiorna()


## La vista e' cambiata: tutto daccapo.
func nuova_vista() -> void:
	_stacca()
	viti.clear()
	_memoria.clear()
	Accesso.dimentica()
	_ultima = {}
	fase = ""
	secondi = 0
	errori = 0
	aiuti = 0


func _smonta(p: Array) -> bool:
	return p[2] == 0.0 if p[1] == "a_terra" else p[2] is float and p[2] == 1.0


func speciale(p: Array) -> String:
	var s: Array = Serraggio.lavori().speciali.get(visore.vista, {}).get(p[1], ["", ""])
	return s[0 if _smonta(p) else 1]


## Il Visore mostra un passo nuovo: si cercano le sue viti.
func prepara(p: Array) -> void:
	_stacca()
	_p = p
	_mirata = -1
	viti.clear()
	fase = ""
	if p[2] is float:
		var allenta := _del_lavoro(Serraggio.lavori().allenta.get(visore.vista, {}).get(p[1], []))
		if _smonta(p):
			if allenta:
				for q in allenta:
					_raccogli(q)
				fase = "allenta"
			else:
				_raccogli(p[1])
				fase = "svita"
		elif not _riprende().is_empty() or _ha_viti(p[1]):
			fase = "monta"
	if viti.is_empty() and fase in ["svita", "allenta"]:
		fase = ""
	for f in viti:
		f.fatta = f.vite.stato in [Serraggio.TOLTA, Serraggio.ALLENTATA] if fase == "allenta" else f.vite.stato == Serraggio.TOLTA
	if fase in ["svita", "allenta"]:
		_inquadra()
	_scrivi()
	_aggiorna()


func _ha_viti(proprieta: String) -> bool:
	return visore.contenuto.get(proprieta) is float and not _cerca(proprieta).is_empty()


func _riprende() -> Array:
	return _del_lavoro(Serraggio.lavori().riprendi.get(visore.vista, {}).get(_p[1], [])) if not _smonta(_p) else []


## Con un cliente si toccano solo le viti che servono: per le pastiglie il dado da 32 resta dov'e'.
func _del_lavoro(proprieta: Array) -> Array:
	return proprieta.filter(func(q: String) -> bool: return visore.gioco == null or visore.gioco.riguarda(q))


func _cerca(proprieta: String) -> Dictionary:
	var via: Array = Serraggio.lavori().escludi.get(visore.vista, {}).get(proprieta, [])
	var t := Bulloneria.del_passo(visore.contenuto, proprieta, 0.0, 1.0)
	for k in t.keys():
		if t[k].id in via:
			t.erase(k)
	return t


func _raccogli(proprieta: String) -> void:
	var c: Node3D = visore.contenuto
	var t := _cerca(proprieta)
	for k in t:
		var f: Dictionary = t[k]
		var chiave := str(c.get_path_to(f.nodi[0]))
		if not _memoria.has(chiave):
			_memoria[chiave] = Serraggio.vite(f.id, "%s.%s" % [visore.vista, proprieta], visore.variante == "usurati")
		f.vite = _memoria[chiave]
		f.proprieta = proprieta
		f.fatta = false
		_misura(f)
		viti.append(f)


## Asse, punta e centro della vite nel mondo, in metri.
func _misura(f: Dictionary) -> void:
	var g: Transform3D = visore.contenuto.global_transform * f.sede
	f.asse = (g.basis.y * f.verso).normalized()
	f.punta = 0.004
	for n: Node3D in f.nodi:
		for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
			var b := m.get_aabb()
			var t := g * n.global_transform.affine_inverse() * m.global_transform
			for i in 8:
				f.punta = maxf(f.punta, (t * b.get_endpoint(i) - g.origin).dot(f.asse))
	f.centro = g.origin


## Pulsante del passo. Vero se il Visore puo' fare il movimento.
func premi() -> bool:
	if occupato:
		return false
	_stacca()
	match fase:
		"svita", "allenta":
			var mancano := viti.filter(func(f: Dictionary) -> bool: return not f.fatta).size()
			if mancano:
				di("%s. Tocca quelle col cerchio arancione." % ("Manca una vite" if mancano == 1 else "Mancano %d viti" % mancano))
				return false
		"avvita":
			var fuori := viti.filter(func(f: Dictionary) -> bool: return f.vite.stato == Serraggio.FUORI or f.vite.spezzata).size()
			if fuori:
				di("%s ancora fuori: prima le dita, poi la chiave." % ("Una vite è" if fuori == 1 else "%d viti sono" % fuori))
				return false
			var lente := viti.filter(func(f: Dictionary) -> bool: return not f.fatta).size()
			_mostra_viti(true)
			fase = ""
			viti.clear()
			finito_passo.emit()
			if lente:
				visore.esito.text = "Hai lasciato %d viti non a coppia: il collaudo se le ricorda.\n\n%s" % [lente, visore.esito.text]
			return false
	var s := speciale(_p)
	if s and presa.leva != s:
		di("Qui serve un altro attrezzo: %s. Cercalo nella cassetta%s." % [Serraggio.attrezzo(s).nome.to_lower(), ", tra gli speciali" if Serraggio.attrezzo(s).famiglia == "speciali" else ""])
		return false
	if s:
		secondi += 120
	if fase == "svita":
		_mostra_viti(false)
	elif fase == "monta" and _riprende().is_empty():
		_raccogli(_p[1])
		_mostra_viti(false)
	return true


## Il Visore ha cominciato il movimento: se si rimonta, alla fine tocca alle viti. Vero se il passo resta aperto.
func in_sospeso() -> bool:
	return fase == "monta" or fase == "avvita"


func dopo_il_movimento() -> void:
	if fase != "monta":
		return
	fase = "avvita"
	_mirata = -1
	var riprende := _riprende()
	if riprende:
		viti.clear()
		for q in riprende:
			_raccogli(q)
	var accosta := _solo_accosta()
	for f in viti:
		_misura(f)
		if riprende:
			if f.vite.stato == Serraggio.STRETTA and not f.vite.toccata:
				f.vite.stato = Serraggio.ACCOSTATA
				f.vite.coppia = f.vite.nm * Serraggio.APPENA
			elif f.vite.stato == Serraggio.ALLENTATA:
				f.vite.stato = Serraggio.ACCOSTATA
				f.vite.coppia = f.vite.nm * Serraggio.APPENA
		elif f.vite.stato in [Serraggio.TOLTA, Serraggio.STRETTA]:
			f.vite = Serraggio.vite(f.id, "%s.%s" % [visore.vista, f.proprieta]) if f.vite.spezzata or f.vite.danno >= 0.4 or f.id in Serraggio.lavori().da_buttare else f.vite
			_memoria[str(visore.contenuto.get_path_to(f.nodi[0]))] = f.vite
			f.vite.stato = Serraggio.FUORI
			f.vite.coppia = 0.0
			f.vite.toccata = true
			_posa(f, 0.0, 0.045)
		f.fatta = _finita(f.vite, accosta)
	_mostra_viti(true)
	_inquadra()
	_scrivi()
	_aggiorna()


func _solo_accosta() -> bool:
	return _p[1] in Serraggio.lavori().accosta.get(visore.vista, [])


func _finita(v: Dictionary, accosta: bool) -> bool:
	return not v.spezzata and (v.stato == Serraggio.ACCOSTATA if accosta else v.stato == Serraggio.ACCOSTATA and Serraggio.giusta(v))


func _scrivi() -> void:
	var b: Button = visore.get_node("%Azione")
	var n := viti.filter(func(f: Dictionary) -> bool: return not f.fatta).size()
	var s := speciale(_p) if fase != "avvita" else ""
	match fase:
		"svita", "allenta":
			b.text = "%s: %d da %s" % [_p[0], n, "svitare" if fase == "svita" else "allentare"] if n else _p[0]
		"avvita":
			b.text = "Avanti: %d da %s" % [n, "accostare" if _solo_accosta() else "stringere"] if n else "Fatto: avanti"
		_:
			b.text = _p[0]
	if s and n == 0:
		b.text += "  (attrezzo)"


func _mostra_viti(si: bool) -> void:
	for f in viti:
		for n: Node3D in f.nodi:
			for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
				if si and m.has_meta("strati"):
					m.layers = m.get_meta("strati")
					m.remove_meta("strati")
				elif not si and not m.has_meta("strati"):
					m.set_meta("strati", m.layers)
					m.layers = 0


## Mette la vite: gradi di svitatura e quanto e' uscita (m). Positivo = svita, visto da chi guarda la testa e' antiorario.
func _posa(f: Dictionary, gradi: float, fuori: float) -> void:
	var g: Transform3D = visore.contenuto.global_transform * f.sede
	var t := Transform3D(Basis(f.asse, deg_to_rad(gradi)), f.asse * fuori)
	var prima: Transform3D = f.nodi[0].global_transform
	var dopo := Transform3D(t.basis * g.basis, g.origin + t.origin)
	for n: Node3D in f.nodi:
		n.global_transform = dopo * prima.affine_inverse() * n.global_transform if n != f.nodi[0] else dopo
		n.visible = true
	f.centro = g.origin
	_segni.queue_redraw()


# --- la camera ------------------------------------------------------------------------------------------------------

## Le viti ancora da fare piu' vicine alla prima, viste da dove se ne vedono di piu'.
func _inquadra(quali := viti) -> void:
	var resto := quali.filter(func(f: Dictionary) -> bool: return not f.fatta)
	if resto.is_empty() or DisplayServer.get_name() == "headless" and not visore.is_inside_tree():
		return
	var prima: Dictionary = resto[0]
	var zona := resto.filter(func(f: Dictionary) -> bool: return f.centro.distance_to(prima.centro) < VICINO and f.asse.dot(prima.asse) > 0.5)
	var mezzo := Vector3.ZERO
	for f in zona:
		mezzo += f.centro / zona.size()
	var largo := 0.05
	for f in zona:
		largo = maxf(largo, f.centro.distance_to(mezzo))
	var lontano := clampf(largo * 3.4 + 0.22, 0.34, 1.7)
	var asse: Vector3 = prima.asse
	var acc := Accesso.new(visore.contenuto, mezzo, prima.nodi)
	var u := asse.cross(Vector3.UP if absf(asse.y) < 0.9 else Vector3.RIGHT).normalized()
	var migliore := asse
	var voto := -INF
	for inclina: float in [30.0, 50.0, 10.0, 70.0, 88.0]:
		if inclina == 10.0 and voto > 0.6:
			break  # qualcosa si vede: gli angoli scomodi servono solo quando e' tutto coperto
		for i in 12:
			var d := asse.rotated(u.rotated(asse, TAU * i / 12.0), deg_to_rad(inclina))
			if absf(d.y) > 0.97:
				continue
			var viste := 0.0
			for f in zona:
				var testa: Vector3 = f.centro + f.asse * (f.punta + 0.004)
				if not acc.tocca(testa + d * 0.003, testa + d * minf(lontano * 1.25, 0.7)):
					viste += 1.0
				elif not acc.tocca(testa + d * 0.06, testa + d * minf(lontano * 1.25, 0.7)):
					viste += 0.5  # la vite sta in una nicchia, ma davanti alla camera non c'e' altro
			viste += d.y * 0.25 - inclina * 0.002  # a parita' si guarda dall'alto e di fronte
			if viste > voto:
				voto = viste
				migliore = d
	visore.vai_a(mezzo, lontano, Vector2(atan2(migliore.x, migliore.z), asin(clampf(migliore.y, -1.0, 1.0))))


func _disegna_segni() -> void:
	if not attivo or viti.is_empty() or not fase in ["svita", "allenta", "avvita"]:
		return
	for i in viti.size():
		var f := viti[i]
		if fase != "avvita" and f.fatta and f.vite.stato == Serraggio.TOLTA:
			continue
		var p := _schermo(f)
		if p.x < -999.0:
			continue
		var c: Color = COLORI.fatto if f.fatta else COLORI.male if f.vite.spezzata or f.vite.danno >= 1.0 else COLORI.mezzo if fase == "avvita" and f.vite.stato != Serraggio.FUORI else COLORI.fare
		_segni.draw_arc(p, 15.0 if i != _agganciata else 21.0, 0.0, TAU, 32, c, 3.0, true)
		if f.fatta:
			_segni.draw_polyline([p + Vector2(-6, 0), p + Vector2(-1, 5), p + Vector2(7, -6)], c, 3.0, true)


func _schermo(f: Dictionary) -> Vector2:
	var testa: Vector3 = f.centro + f.asse * (f.punta + (0.045 if fase == "avvita" and f.vite.stato == Serraggio.FUORI else 0.0))
	return Vector2(-9999, 0) if visore.camera.is_position_behind(testa) else visore.camera.unproject_position(testa)


func _process(_d: float) -> void:
	if attivo and not viti.is_empty():
		_segni.queue_redraw()


# --- la mano --------------------------------------------------------------------------------------------------------

## Tocco sullo schermo: la vite piu' vicina al dito.
func tocca(punto: Vector2) -> bool:
	if not attivo or occupato or not fase in ["svita", "allenta", "avvita"]:
		return false
	var chi := -1
	var meglio := DITO
	for i in viti.size():
		if fase != "avvita" and viti[i].fatta:
			continue
		var d := _schermo(viti[i]).distance_to(punto)
		if d < meglio:
			meglio = d
			chi = i
	if chi < 0:
		return false
	_mirata = chi
	if a_mano and presa.leva and presa.leva != "mani":
		_aggancia(chi)
	else:
		lavora(chi)
	return true


## Ci arriva? [testo se no, direzione del manico, gradi liberi]
func accesso(f: Dictionary) -> Array:
	if presa.leva in ["", "mani"] or Serraggio.attrezzo(presa.leva).famiglia == "speciali":
		return ["", Vector3.ZERO, 360.0]
	var a := Accesso.new(visore.contenuto, f.centro, f.nodi)
	var c: Basis = visore.camera.global_basis
	a.preferito = c.x + c.y * 0.35  # di traverso sullo schermo: il manico non copre la vite
	var punta: Vector3 = f.centro + f.asse * f.punta
	var chiave: bool = Serraggio.attrezzo(presa.leva).famiglia == "chiavi"
	var lungo := Serraggio.lunghezza(presa.leva) / 1000.0
	if chiave:
		var g := a.giro_libero(punta, f.asse, -0.006, 0.0, lungo * 0.9, 0.009)
		return [_senza_posto(a, punta, f, "La chiave non ha spazio per girare."), g[1], 60.0] if g[0] < 30.0 else ["", g[1], g[0]]
	var alto := _altezza(f)
	var raggio: float = Serraggio.attrezzo(presa.bussola).quote.bocca.valore / 2000.0 + 0.0005 if presa.bussola else 0.01
	if not a.asse_libero(punta, f.asse, -0.001, alto + 0.02, raggio):
		return [_senza_posto(a, punta, f, "Non entra dritto: qualcosa sta davanti alla vite. %s" % ("Togli la prolunga, o prova la chiave combinata." if presa.prolunghe else "Prova una bussola più piccola di attacco, o la chiave combinata.")), Vector3.ZERO, 360.0]
	if Serraggio.attrezzo(presa.leva).get("impulsi", false):
		return ["", a.giro_libero(punta, f.asse, alto + 0.10, alto + 0.12, 0.15, 0.015)[1], 360.0] if a.asse_libero(punta, f.asse, alto, alto + 0.19, 0.030) else [_senza_posto(a, punta, f, "L'avvitatore è grosso e qui non ci sta. Con una prolunga, forse."), Vector3.ZERO, 360.0]
	if presa.leva == "giravite_14":
		return ["", Vector3.ZERO, 360.0] if a.asse_libero(punta, f.asse, alto, alto + 0.15, 0.014) else [_senza_posto(a, punta, f, "Il manico del giravite non ci sta."), Vector3.ZERO, 360.0]
	var g := a.giro_libero(punta, f.asse, alto + 0.003, alto + 0.022, lungo * 0.9, 0.010)
	if g[0] < 20.0 or presa.leva == "snodato_12" and g[0] < 40.0:
		return [_senza_posto(a, punta, f, "La leva tocca intorno e non gira. Alzala con una prolunga%s." % (" più lunga" if presa.prolunghe else "")), g[1], 60.0]
	return ["", g[1], g[0]]


## Una dinamometrica adatta a questa vite riesce a girare, con una prolunga o senza?
func _arriva_dinamo(f: Dictionary) -> bool:
	if f.id in Serraggio.lavori().raccordi:
		return false
	var mia := presa
	var si := false
	for d: String in ["dinamo_25", "dinamo_50", "dinamo_100", "dinamo_200", "dinamo_340"]:
		var a := Serraggio.attrezzo(d)
		if si or f.vite.nm < a.dinamometrica[0] or f.vite.nm > a.dinamometrica[1]:
			continue
		var bussole := Serraggio.attrezzi().keys().filter(func(k: String) -> bool:
			var b := Serraggio.attrezzo(k)
			return b.famiglia in ["bussole", "inserti"] and b.attacco == a.attacco and not b.has("impatto") and b.impronta == Bulloneria.impronta(f.id))
		var lunghe := Serraggio.attrezzi().keys().filter(func(k: String) -> bool: return Serraggio.attrezzo(k).famiglia == "prolunghe" and Serraggio.attrezzo(k).attacco == a.attacco and not Serraggio.attrezzo(k).has("snodo"))
		for b in bussole:
			for x in [[]] + lunghe.map(func(k: String) -> Array: return [k]):
				if not si:
					presa = {"leva": d, "bussola": b, "prolunghe": x, "altra": mia.altra, "nm": f.vite.nm}
					si = accesso(f)[0] == ""
	presa = mia
	return si


## Se nel modello non passa NESSUN attrezzo la colpa e' delle forme stimate: si lavora lo stesso.
func _senza_posto(a: Accesso, punta: Vector3, f: Dictionary, testo: String) -> String:
	var stringe: bool = fase == "avvita" and f.vite.stato == Serraggio.ACCOSTATA
	var serve: float = Serraggio.sblocco(f.vite) if fase != "avvita" else f.vite.nm if stringe else f.vite.nm * Serraggio.APPENA
	var i := Bulloneria.impronta(f.id)
	for k: String in Serraggio.attrezzi():  # una chiave che basta?
		var c := Serraggio.attrezzo(k)
		if presa.altra != "goniometro" and not f.id in Serraggio.lavori().candele and c.famiglia == "chiavi" and c.impronta[0] == i[0] and absf(c.impronta[1] - i[1]) < 0.1 and (stringe or c.coppia_max >= serve) and a.giro_libero(punta, f.asse, -0.006, 0.0, Serraggio.lunghezza(k) * 0.0009, 0.009)[0] >= 30.0:
			return testo
	if stringe and Serraggio.attrezzo(presa.leva).famiglia == "chiavi":
		return testo if _arriva_dinamo(f) else ""
	var lungo := 0.54 if serve > 130.0 else 0.25 if serve > 60.0 else 0.16
	if stringe and presa.altra != "goniometro":  # la dinamometrica piu' corta che arriva a questa coppia
		lungo = 0.57
		for d: String in ["dinamo_200", "dinamo_100", "dinamo_50", "dinamo_25"]:
			var c: Array = Serraggio.attrezzo(d).dinamometrica
			if f.vite.nm >= c[0] and f.vite.nm <= c[1] and (d == "dinamo_50" or not f.id in Serraggio.lavori().candele):
				lungo = Serraggio.lunghezza(d) * 0.0009
	for alto: float in [0.03, 0.105, 0.165, 0.29]:
		if a.asse_libero(punta, f.asse, -0.001, alto + 0.02, 0.0072 * i[1] / 10.0 if i[0] in ["esagono", "torx_esterno"] else 0.007) and a.giro_libero(punta, f.asse, alto + 0.003, alto + 0.022, lungo, 0.010)[0] >= 20.0:
			return testo
	return ""


## Dalla punta della vite alla spalla della leva (m).
func _altezza(f: Dictionary) -> float:
	var h := 0.0
	if presa.bussola:
		h = Serraggio.lunghezza(presa.bussola) - _calzata(f)
	for x in presa.prolunghe:
		h += Serraggio.lunghezza(x)
	return h / 1000.0


## Quanto entra la testa nella bussola (mm): una bussola lunga non scende sotto il collare del bullone.
func _calzata(f: Dictionary) -> float:
	var testa: Dictionary = Parte.carica(f.id).dati.quote.get("altezza_esagono", {"valore": INF})
	return minf(Serraggio.attrezzo(presa.bussola).quote.profondita.valore, testa.valore)


## Un tocco: l'attrezzo fa il lavoro intero su una vite.
func lavora(i: int) -> void:
	var f := viti[i]
	if _agganciata != i:
		_stacca()
	if presa.leva == "sbloccante":
		f.vite.spruzzata = true
		secondi += 60
		_suona("spray")
		di("Spruzzata. Sull'auto vera aspetta almeno dieci minuti, meglio una notte.")
		return
	var dove := accesso(f) if presa.leva and (presa.bussola or Serraggio.attrezzo(presa.leva).famiglia == "chiavi") else ["", Vector3.ZERO, 360.0]
	var va := Serraggio.adatta(f.vite, presa) if fase != "avvita" or f.vite.stato != Serraggio.FUORI else {"testo": ""}
	if dove[0] and not va.testo:
		di(dove[0])
		return
	if fase == "avvita":
		_avvisa_ordine(f)
		f.vite.senza_dinamo = f.vite.stato == Serraggio.ACCOSTATA and Serraggio.attrezzo(presa.leva).get("famiglia", "") == "chiavi" and not _arriva_dinamo(f)
	var da: int = f.vite.stato
	var r := Serraggio.avvita(f.vite, presa, _solo_accosta()) if fase == "avvita" else Serraggio.svita(f.vite, presa)
	if r.errore:
		errori += 1
	secondi += r.get("secondi", 0)
	if not r.ok:
		_suona("no")
		di(r.testo, r.errore)
		_aggiorna()
		return
	var rovinata: bool = f.vite.spezzata or f.vite.danno >= 1.0
	occupato = true
	if fase == "avvita":
		await _anima_avvita(f, da, dove)
		f.fatta = _finita(f.vite, _solo_accosta())
	else:
		await _anima_svita(f, dove)
		if rovinata:
			f.vite.spezzata = true  # si ricorda che va cambiata
		f.vite.toccata = true
		f.vite.coppia = 0.0
		f.vite.stato = Serraggio.ALLENTATA if fase == "allenta" else Serraggio.TOLTA
		f.fatta = true
	occupato = false
	if not attivo or not i < viti.size():
		return
	di(r.testo + (_ordine_sbagliato if fase == "avvita" else ""), r.errore)
	_ordine_sbagliato = ""
	_dopo(f)


var _ordine_sbagliato := ""
var _ultima := {}


## Ruote e volano in croce, testata dal centro verso fuori: vale quando si da' la coppia.
func _avvisa_ordine(f: Dictionary) -> void:
	_ordine_sbagliato = ""
	var come: String = Serraggio.lavori().ordine.get(f.id, "")
	if come == "" or f.vite.stato != Serraggio.ACCOSTATA or _solo_accosta() or f.fatta or f.vite.coppia > f.vite.nm * (0.95 if Serraggio.lavori().primo_giro.has(f.id) else 0.5):
		return
	var simili := viti.filter(func(x: Dictionary) -> bool: return x.id == f.id and x.proprieta == f.proprieta)
	if simili.size() < 4:
		return
	var mezzo := Vector3.ZERO
	for x in simili:
		mezzo += x.centro / simili.size()
	# Nel primo dei due giri quelle gia' passate non contano piu'.
	var manca := func(x: Dictionary) -> bool: return not x.fatta and (not Serraggio.attrezzo(presa.leva).has("dinamometrica") or x.vite.coppia < presa.nm * 0.95)
	if come == "croce" and _ultima.get("vite", null) != null and _ultima.vite in simili:
		var angolo: float = (_ultima.vite.centro - mezzo).angle_to(f.centro - mezzo)
		if angolo < deg_to_rad(100.0) and simili.any(func(x: Dictionary) -> bool: return x != f and manca.call(x) and (_ultima.vite.centro - mezzo).angle_to(x.centro - mezzo) > angolo + 0.3):
			_ordine_sbagliato = "\nMa andava stretta quella OPPOSTA: in croce il pezzo appoggia piano, in tondo si storce."
			errori += 1
	elif come == "centro":
		var qui: float = f.centro.distance_to(mezzo)
		if simili.any(func(x: Dictionary) -> bool: return x != f and x.vite.coppia < x.vite.nm * 0.5 and x.centro.distance_to(mezzo) < qui - 0.02):
			_ordine_sbagliato = "\nMa si parte dal CENTRO verso fuori: così la lamiera e la guarnizione si distendono."
			errori += 1
	_ultima = {"vite": f}


func _dopo(f: Dictionary) -> void:
	_scrivi()
	_aggiorna()
	var resto := viti.filter(func(x: Dictionary) -> bool: return not x.fatta)
	if resto.is_empty():
		di(messaggio + ("\n\nTutte fatte: premi il pulsante." if viti.size() > 1 else "\n\nPremi il pulsante."), visore.esito.modulate != Color.WHITE)
	elif not resto.any(func(x: Dictionary) -> bool: return x.centro.distance_to(f.centro) < VICINO and x.asse.dot(f.asse) > 0.5):
		_inquadra()  # questa zona e' finita


# --- ripetere -------------------------------------------------------------------------------------------------------

## Le altre viti uguali a cui manca lo stesso lavoro di quella appena fatta.
func _da_ripetere() -> Array:
	if not fase in ["svita", "allenta", "avvita"] or presa.leva == "" or Serraggio.attrezzo(presa.leva).famiglia == "speciali":
		return []
	var out := []
	for id in viti.map(func(f: Dictionary) -> String: return f.id):
		var simili := viti.filter(func(f: Dictionary) -> bool: return f.id == id)
		var avanti: Array = simili.map(func(f: Dictionary) -> Array: return [1.0 if f.fatta and fase != "avvita" else 0.0, f.vite.stato, f.vite.angoli, f.vite.coppia] if not f.vite.spezzata else [0.0, 0, 0, 0.0])
		var primo: Array = avanti.max()
		for i in simili.size():
			if avanti[i] < primo and not simili[i] in out and not simili[i].vite.spezzata:
				out.append(simili[i])
	return out


## Rifa' sulle altre quello che hai gia' fatto su una, nell'ordine giusto. Si ferma al primo intoppo.
func ripeti() -> void:
	if occupato:
		return
	var resto := _da_ripetere()
	var mezzo := Vector3.ZERO
	for f in viti:
		mezzo += f.centro / viti.size()
	while resto and attivo:
		var f: Dictionary = _prossima(resto, mezzo)
		var prima := [f.fatta, f.vite.stato, f.vite.angoli, f.vite.coppia]
		var sbagli := errori
		await lavora(viti.find(f))
		if not attivo or prima == [f.fatta, f.vite.stato, f.vite.angoli, f.vite.coppia] or errori > sbagli or f.vite.spezzata:
			return
		resto = _da_ripetere()


func _prossima(resto: Array, mezzo: Vector3) -> Dictionary:
	var come: String = Serraggio.lavori().ordine.get(resto[0].id, "")
	var c: Dictionary = resto[0]
	for f: Dictionary in resto:
		if come == "centro" and f.centro.distance_to(mezzo) < c.centro.distance_to(mezzo) - 0.001:
			c = f
		elif come == "croce" and _ultima.get("vite", null) != null and (_ultima.vite.centro - mezzo).angle_to(f.centro - mezzo) > (_ultima.vite.centro - mezzo).angle_to(c.centro - mezzo) + 0.01:
			c = f
	return c


# --- attrezzo in scena ----------------------------------------------------------------------------------------------

func _monta_attrezzo(f: Dictionary, direzione: Vector3) -> void:
	for n in _attrezzo.get_children():
		_attrezzo.remove_child(n)
		n.queue_free()
	var l := Serraggio.attrezzo(presa.leva)
	if l.is_empty() or presa.leva == "mani":
		return
	var y := 0.0
	var inizio := 0.0
	if l.famiglia == "chiavi":
		inizio = f.punta - (0.008 if l.impronta[0] == "esagono" else 0.004)
		if f.id in Serraggio.lavori().raccordi:
			inizio = 0.002
		_pezzo(presa.leva, 0.0)
	elif l.famiglia == "leve":
		if presa.bussola:
			inizio = f.punta - minf(_calzata(f) / 1000.0, f.punta - 0.0005)
			_pezzo(presa.bussola, 0.0)
			y += Serraggio.lunghezza(presa.bussola) / 1000.0
		for x in presa.prolunghe:
			_pezzo(x, y)
			y += Serraggio.lunghezza(x) / 1000.0
		_pezzo(presa.leva, y)
	else:
		inizio = f.punta
		_pezzo(presa.leva, 0.0)
	var lungo: Vector3 = direzione if direzione.length() > 0.5 else f.asse.cross(Vector3.UP if absf(f.asse.y) < 0.9 else Vector3.RIGHT).normalized()
	_attrezzo.set_meta("base", Transform3D(Basis(lungo, f.asse, lungo.cross(f.asse)), f.centro + f.asse * inizio))
	_gira_attrezzo(0.0, 0.0)


func _pezzo(id: String, y: float) -> void:
	var n: Node3D = _modelli.get_node(NodePath(id)).duplicate()
	n.position = Vector3(0, y, 0)
	n.set_meta("id", id)
	if visore.officina.visible:
		for m: MeshInstance3D in Montaggio.mesh_di(n):
			LibreriaMateriali.vesti_attrezzo(m, id, visore.officina.leggera, true)
	_attrezzo.add_child(n)


func _gira_attrezzo(gradi: float, fuori: float) -> void:
	if _attrezzo.has_meta("base"):
		var b: Transform3D = _attrezzo.get_meta("base")
		_attrezzo.global_transform = Transform3D(Basis(b.basis.y, deg_to_rad(gradi)) * b.basis, b.origin + b.basis.y * fuori)


func _togli_attrezzo() -> void:
	for n in _attrezzo.get_children():
		_attrezzo.remove_child(n)
		n.queue_free()


func _passo(f: Dictionary) -> float:
	return Parte.carica(f.id).dati.quote.get("passo_filetto", {"valore": 1.0}).valore / 1000.0


func _veloce() -> bool:
	return DisplayServer.get_name() == "headless"


func _corsa(durata: float, fai: Callable) -> void:
	if _veloce():
		fai.call(1.0)
		return
	var t := create_tween()
	t.tween_method(fai, 0.0, 1.0, durata)
	await t.finished


func _anima_svita(f: Dictionary, dove: Array) -> void:
	var passo := _passo(f)
	_monta_attrezzo(f, dove[1])
	var corsa := minf(dove[2], 70.0) * 0.5
	var fatti := [0.0]
	var gira := func(g: float) -> void: _posa(f, g, g / 360.0 * passo)
	var impulsi: bool = Serraggio.attrezzo(presa.leva).get("impulsi", false)
	if impulsi:
		_suona("impulsi")
		await _corsa(0.55, func(t: float) -> void: gira.call(t * t * 1440.0))
		fatti[0] = 1440.0
	elif presa.leva != "mani":
		_suona("sblocca")
		await _corsa(0.45, func(t: float) -> void:  # prima resiste, poi cede
			var g := corsa * (0.12 * minf(t / 0.6, 1.0) + 0.88 * smoothstep(0.6, 1.0, t))
			_gira_attrezzo(g - corsa * 0.5, 0.0)
			gira.call(g))
		fatti[0] = corsa
		for i in 0 if fase == "allenta" else 3:
			_suona("cricchetto")
			await _corsa(0.13, func(t: float) -> void: _gira_attrezzo(corsa * (0.5 - t), 0.0))
			var da: float = fatti[0]
			await _corsa(0.13, func(t: float) -> void:
				_gira_attrezzo(corsa * (t - 0.5), 0.0)
				gira.call(da + corsa * t))
			fatti[0] += corsa
	_togli_attrezzo()
	if fase == "allenta":
		return
	var inizio: float = fatti[0]
	await _corsa(0.35, func(t: float) -> void: _posa(f, inizio + 1080.0 * t, inizio / 360.0 * passo + t * 0.045))
	_nascondi(f)


func _nascondi(f: Dictionary) -> void:
	var tutte := viti
	viti = [f]
	_mostra_viti(false)
	viti = tutte


func _anima_avvita(f: Dictionary, da: int, dove: Array) -> void:
	var passo := _passo(f)
	var tre := 3.0 * passo
	if da == Serraggio.FUORI:
		await _corsa(0.55, func(t: float) -> void: _posa(f, 1080.0 * (1.0 - t), lerpf(0.045, 0.006 + tre, t)))
		return
	_monta_attrezzo(f, dove[1])
	var corsa := minf(dove[2], 70.0) * 0.5
	var l := Serraggio.attrezzo(presa.leva)
	if da == Serraggio.IMBOCCATA:
		_suona("impulsi" if l.get("impulsi", false) else "cricchetto")
		await _corsa(0.7 if not l.get("impulsi", false) else 0.4, func(t: float) -> void:
			_posa(f, 720.0 * (1.0 - t), (0.006 + tre) * (1.0 - t))
			_gira_attrezzo(corsa * (0.5 - fposmod(t * 4.0, 1.0)), (0.006 + tre) * (1.0 - t)))
	else:
		if l.get("impulsi", false):
			_suona("impulsi")
		var quanto := minf(90.0, corsa * 2.0) if presa.altra == "goniometro" else corsa * 0.6
		await _corsa(0.6, func(t: float) -> void: _gira_attrezzo(quanto * (0.5 - smoothstep(0.0, 1.0, t)), 0.0))
		if l.has("dinamometrica"):
			_suona("clic")
			if not _veloce():
				await get_tree().create_timer(0.25).timeout
	_posa(f, 0.0, 0.0)
	if f.vite.spezzata:
		_suona("spezza")
	_togli_attrezzo()


# --- a mano: la leva segue il dito ----------------------------------------------------------------------------------

func _aggancia(i: int) -> void:
	_stacca()
	var f := viti[i]
	var va := Serraggio.adatta(f.vite, presa)
	if va.testo:
		f.vite.danno += va.danno
		errori += 1 if va.errore else 0
		di(va.testo, va.errore)
		return
	if fase == "avvita" and f.vite.stato == Serraggio.FUORI:
		di("Prima si IMBOCCA con le dita.")
		return
	var dove := accesso(f)
	if dove[0]:
		di(dove[0])
		return
	_agganciata = i
	_angolo = 0.0
	_girato = 0.0
	f.arco = dove[2]
	_monta_attrezzo(f, dove[1])
	di("Agganciata. Trascina in tondo attorno alla vite: %s." % ("in senso ANTIORARIO per svitare" if fase != "avvita" else "in senso ORARIO per stringere"))


func _stacca() -> void:
	if _agganciata >= 0 and _agganciata < viti.size():
		var f := viti[_agganciata]
		if fase == "avvita" and f.vite.stato == Serraggio.ACCOSTATA:
			_posa(f, 0.0, 0.0)
	_agganciata = -1
	_togli_attrezzo()


func agganciata() -> bool:
	return _agganciata >= 0


## A mano, vicino alla vite si tira la leva; piu' in la' si gira la camera.
func vicino_alla_leva(punto: Vector2) -> bool:
	return _agganciata >= 0 and _schermo(viti[_agganciata]).distance_to(punto) < 260.0


## Trascinamento da un punto all'altro dello schermo. Vero se lo usa la leva (e non la camera).
func trascina(da: Vector2, a: Vector2) -> bool:
	if _agganciata < 0 or occupato:
		return false
	var f := viti[_agganciata]
	var c := _schermo(f)
	if da.distance_to(c) < 12.0 or a.distance_to(c) < 12.0:
		return true
	# Sullo schermo la y va in giu': antiorario per chi guarda = angolo negativo. Se l'asse guarda via da noi si rovescia.
	var gradi := -rad_to_deg((da - c).angle_to(a - c))
	if f.asse.dot(visore.camera.global_position - f.centro) < 0.0:
		gradi = -gradi
	tira(gradi)
	return true


## Gradi della leva: positivi verso "svita". Solo il verso scelto lavora, nell'altro il cricchetto torna a vuoto.
func tira(gradi: float) -> void:
	var f := viti[_agganciata]
	var v: Dictionary = f.vite
	var mezzo := minf(f.arco, 200.0) * 0.5
	var nuovo := clampf(_angolo + gradi, -mezzo, mezzo) if f.arco < 359.0 else _angolo + gradi
	var mosso := nuovo - _angolo
	var svita := fase != "avvita"
	if mosso == 0.0:
		return
	if (mosso > 0.0) != svita:
		_angolo = nuovo
		_gira_attrezzo(_angolo, _fuori_ora(f))
		if int(absf(nuovo) / 10.0) != int(absf(nuovo - mosso) / 10.0):
			_suona("dente")
		return
	var l := Serraggio.attrezzo(presa.leva)
	if svita:
		if _girato == 0.0:
			var r := Serraggio.svita(v, presa)
			if not r.ok:
				errori += 1 if r.errore else 0
				di(r.testo, r.errore)
				return
			secondi += r.secondi
			_suona("sblocca")
			di(r.testo)
		_angolo = nuovo
		_girato += mosso
		_posa(f, _girato, _girato / 360.0 * _passo(f))
		_gira_attrezzo(_angolo, _girato / 360.0 * _passo(f))
		if _girato > (170.0 if fase == "allenta" else 540.0):
			v.toccata = true
			v.coppia = 0.0
			v.stato = Serraggio.ALLENTATA if fase == "allenta" else Serraggio.TOLTA
			f.fatta = true
			if fase == "svita":
				_nascondi(f)
			di("Il resto viene con le dita." if fase == "svita" else "Allentata: basta mezzo giro.")
			_agganciata = -1
			_togli_attrezzo()
			_dopo(f)
		return
	_angolo = nuovo
	_girato -= mosso
	if v.stato == Serraggio.IMBOCCATA:
		if l.has("dinamometrica"):
			di("La dinamometrica solo per la stretta finale.")
			return
		var fuori := maxf((0.006 + 3.0 * _passo(f)) * (1.0 - _girato / 540.0), 0.0)
		_posa(f, maxf(720.0 - _girato * 4.0 / 3.0, 0.0), fuori)
		_gira_attrezzo(_angolo, fuori)
		if _girato >= 540.0:
			v.stato = Serraggio.ACCOSTATA
			v.coppia = v.nm * Serraggio.APPENA if v.nm >= Serraggio.A_SENTIRE else v.nm
			_girato = 0.0
			di("Accostata: ora si sente dura." + (" Fermati: la coppia si dà a terra." if _solo_accosta() else ""))
	else:
		if _solo_accosta():
			di("Basta così: la coppia si dà alla fine, con l'auto a terra.")
			return
		if presa.altra == "goniometro" and Serraggio.lavori().angoli.has(f.id):
			_gira_attrezzo(_angolo, 0.0)
			if _girato >= 90.0:
				_girato = 0.0
				var r := Serraggio.avvita(v, presa)
				di(r.testo, r.errore)
		else:
			var tetto: float = l.coppia_max
			if v.coppia == v.nm * Serraggio.APPENA:
				_avvisa_ordine(f)
			var prima: float = v.coppia
			v.coppia = minf(v.coppia + v.nm * absf(mosso) / 70.0, tetto)
			_gira_attrezzo(_angolo, 0.0)
			if l.has("dinamometrica"):
				if prima < presa.nm and v.coppia >= presa.nm:
					_suona("clic")
					di("CLIC a %s Nm. Fermati e stacca: se tiri ancora la superi.%s" % [num(presa.nm), _ordine_sbagliato])
				elif prima >= presa.nm:
					di("Hai tirato oltre il clic: adesso è troppo stretta.", true)
			else:
				di("Tiri a occhio: quanti Nm siano non lo sai.")
			if v.coppia > v.nm * Serraggio.SPEZZA:
				v.spezzata = true
				errori += 1
				_suona("spezza")
				di("SPEZZATA. Serve l'estrattore per viti.", true)
	var era: bool = f.fatta
	f.fatta = _finita(v, _solo_accosta())
	_scrivi()
	_aggiorna()
	if f.fatta and not era and _solo_accosta():
		_agganciata = -1
		_togli_attrezzo()
		_dopo(f)


func _fuori_ora(f: Dictionary) -> float:
	if fase != "avvita":
		return _girato / 360.0 * _passo(f)
	return maxf((0.006 + 3.0 * _passo(f)) * (1.0 - _girato / 540.0), 0.0) if f.vite.stato == Serraggio.IMBOCCATA else 0.0


# --- indizio e collaudo ---------------------------------------------------------------------------------------------

func indizio() -> void:
	var resto := viti.filter(func(f: Dictionary) -> bool: return not f.fatta)
	if resto.is_empty():
		return
	aiuti += 1
	var f: Dictionary = resto[0]
	if _mirata >= 0 and _mirata < viti.size():
		f = viti[_mirata]
	var d := Parte.carica(f.id).dati
	var q: Dictionary = d.quote
	var t := "%s: %s" % [d.nome, Serraggio.vuole(f.id)]
	if q.has("diametro_filetto"):
		t += ", filetto M%s" % num(q.diametro_filetto.valore)
	t += ".\nCoppia %s Nm, %s." % [num(f.vite.nm), {"manuale": "da fonte ufficiale o catalogo", "da confermare": "da confermare sul manuale", "usuale": "valore usuale: nessuna fonte per quest'auto"}[f.vite.fonte]]
	var a: Array = Serraggio.lavori().angoli.get(f.id, [])
	if a:
		t += " Poi %s." % " e ".join(a.map(func(g: float) -> String: return "%d gradi" % g))
	if f.id in Serraggio.lavori().da_buttare:
		t += "\nSi monta sempre nuovo."
	if fase == "avvita" and _solo_accosta():
		t += "\nQui solo accostata: la coppia si dà a terra."
	di(t)


## Gli attrezzi che vanno bene per la vite `f` adesso, dal piu' semplice. Provati uno per uno da Serraggio e Accesso.
func attrezzi_per(f: Dictionary) -> Array:
	var tutti := Serraggio.attrezzi()
	var c: Array = Serraggio.lavori().contrasto.get(f.id, [])
	var altra := "" if c.is_empty() else ("chiave_%d" if c[0] == "esagono" else "brugola_%d") % c[1]
	var fai := func(leva: String, bussola := "", prolunghe := [], mano := "", nm := 20.0) -> Dictionary: return {"leva": leva, "bussola": bussola, "prolunghe": prolunghe, "altra": mano, "nm": nm}
	if fase == "avvita" and f.vite.stato == Serraggio.FUORI:
		return [fai.call("mani")]
	var stringe: bool = fase == "avvita" and f.vite.stato == Serraggio.ACCOSTATA
	var gradi: bool = stringe and f.vite.coppia >= f.vite.nm * 0.9
	var serve: float = Serraggio.sblocco(f.vite) if fase != "avvita" else f.vite.nm * Serraggio.APPENA
	var i := Bulloneria.impronta(f.id)
	var giusto := func(a: Dictionary) -> bool: return a.impronta[0] == i[0] and absf(a.impronta[1] - i[1]) < 0.1
	var out := []
	for leva: String in tutti:
		var a: Dictionary = tutti[leva]
		if a.famiglia != "leve" or a.get("impulsi", false) or a.has("dinamometrica") != (stringe and not gradi) or gradi and not leva in ["snodato_12", "cricchetto_12"]:
			continue
		if a.has("dinamometrica") and (f.vite.nm < a.dinamometrica[0] or f.vite.nm > a.dinamometrica[1]) or a.coppia_max < serve:
			continue
		for b: String in tutti:
			if not tutti[b].famiglia in ["bussole", "inserti"] or tutti[b].attacco != a.attacco or tutti[b].get("impatto", false) or not giusto.call(tutti[b]):
				continue
			out.append(fai.call(leva, b, [], "goniometro" if gradi else altra, f.vite.nm))
			for x: String in tutti:
				if tutti[x].famiglia == "prolunghe" and tutti[x].attacco == a.attacco and not tutti[x].has("snodo"):
					out.append(fai.call(leva, b, [x], "goniometro" if gradi else altra, f.vite.nm))
	for k: String in tutti:
		if tutti[k].famiglia == "chiavi" and giusto.call(tutti[k]) and tutti[k].coppia_max >= serve:
			out.append(fai.call(k, "", [], altra))
	return out


## Mette in mano l'attrezzo giusto per la prossima vite, o quello speciale del passo. Vero se c'e'.
func dammi_attrezzo() -> bool:
	if occupato:
		return false
	_stacca()
	var resto := viti.filter(func(f: Dictionary) -> bool: return not f.fatta)
	var trovato := {}
	if resto.is_empty():
		var s := speciale(_p) if fase != "avvita" else ""
		if s:
			trovato = {"leva": s, "bussola": "", "prolunghe": [], "altra": "", "nm": 20.0}
	else:
		var f: Dictionary = viti[_mirata] if _mirata >= 0 and _mirata < viti.size() and not viti[_mirata].fatta else resto[0]
		var prima := presa
		for p: Dictionary in attrezzi_per(f):
			if f.vite.stato != Serraggio.FUORI and Serraggio.adatta(f.vite, p).testo:
				continue
			presa = p
			if accesso(f)[0] == "":
				trovato = p
				break
		presa = prima
	if trovato.is_empty():
		di("Qui bastano le mani: premi il pulsante del passo." if resto.is_empty() else "Non trovo un attrezzo adatto: prova con lo sbloccante.")
		return false
	aiuti += 1
	presa = trovato
	var l := Serraggio.attrezzo(presa.leva)
	if l.famiglia == "leve":
		_attacco = l.attacco
	_segna_presi()
	_aggiorna()
	di("In mano: %s.\n%s" % [nome_presa().replace("\n", ", ").to_lower(), "Tocca la vite col cerchio." if resto else "Ora premi il pulsante del passo."])
	return true


func collaudo() -> Array:
	var out := []
	for k in _memoria:
		var v: Dictionary = _memoria[k]
		if v.toccata and v.stato != Serraggio.TOLTA:
			out.append([v, Serraggio.giudizio(v)])
	return out


func mostra_collaudo() -> void:
	var tutte := collaudo()
	var smontate := _memoria.values().filter(func(v: Dictionary) -> bool: return v.stato == Serraggio.TOLTA).size()
	var bene := tutte.filter(func(x: Array) -> bool: return x[1] == "a posto").size()
	var t := "COLLAUDO. Officina: %d minuti, errori %d, aiuti %d.\n" % [ceili(secondi / 60.0), errori, aiuti]
	if smontate:
		t += "%d viti ancora smontate.\n" % smontate
	if tutte.is_empty():
		t += "Nessuna vite rimontata, finora."
	else:
		t += "Viti rimontate: %d, a posto %d." % [tutte.size(), bene]
		var viste := {}
		for x in tutte:
			if x[1] != "a posto":
				var r := "%s: %s" % [Parte.carica(x[0].id).dati.nome, x[1]]
				viste[r] = viste.get(r, 0) + 1
		var righe := viste.keys()
		for r in righe.slice(0, 4):
			t += "\n- %s%s" % [r, " (x%d)" % viste[r] if viste[r] > 1 else ""]
		if righe.size() > 4:
			t += "\n- e altre %d" % (righe.size() - 4)
		if bene == tutte.size() and smontate == 0:
			t += "\n%s" % ("Lavoro da maestro." if errori == 0 and aiuti == 0 else "Si può consegnare.")
	di(t)


# --- suoni: fatti al momento, senza file ----------------------------------------------------------------------------

func _suona(quale: String) -> void:
	if _veloce():
		return
	if not _suoni.has(quale):
		_suoni[quale] = _sintetizza(quale)
	_voce.stream = _suoni[quale]
	_voce.play()


static func _sintetizza(quale: String) -> AudioStreamWAV:
	var f := 22050
	# [durata, colpi, tono, smorzamento, rumore]
	var r: Array = {"clic": [0.12, [0.0, 0.03], 2400.0, 90.0, 0.35], "dente": [0.03, [0.0], 3200.0, 220.0, 0.5], "cricchetto": [0.14, [0.0, 0.022, 0.044, 0.066, 0.088, 0.11], 3000.0, 260.0, 0.6],
		"sblocca": [0.30, [0.18], 240.0, 26.0, 0.8], "impulsi": [0.55, range(16).map(func(i: int) -> float: return i * 0.034), 420.0, 70.0, 0.8], "spezza": [0.35, [0.0], 900.0, 22.0, 0.9], "no": [0.10, [0.0], 160.0, 40.0, 0.3], "spray": [0.5, [0.0], 40.0, 5.0, 1.0]}[quale]
	var n := int(r[0] * f)
	var b := PackedByteArray()
	b.resize(n * 2)
	var caso := RandomNumberGenerator.new()
	caso.seed = 7
	for i in n:
		var t := float(i) / f
		var x := 0.0
		for c: float in r[1]:
			if t >= c:
				x += exp(-(t - c) * r[3]) * (sin(TAU * r[2] * (t - c)) * (1.0 - r[4]) + caso.randf_range(-1.0, 1.0) * r[4])
		b.encode_s16(i * 2, int(clampf(x * 0.6, -1.0, 1.0) * 32000.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = f
	s.data = b
	return s
