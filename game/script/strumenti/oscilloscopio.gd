class_name Oscilloscopio
extends BoxContainer
## Oscilloscopio a due canali: si sceglie dove mettere le sonde, si regolano volt e tempo, si cerca il difetto nella forma dell'onda.
## Le tracce sono calcolate da Segnali. "BUONA" sovrappone in grigio la stessa misura su un'auto sana: e' cosi' che si impara a leggere.

const COLORI := [Color("ffd23f"), Color("4cc9f0")]
const VOLT := [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0]
const TEMPI := [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0]
const QUADRI := Vector2(10, 8)
const COLONNE := 400
const OGNI := 0.18           ## Secondi tra due schermate.
const STATI := [["fermo", "Chiave via"], ["mar", "Quadro acceso"], ["avvio", "Avviamento"], ["minimo", "Al minimo"], ["alto", "3000 giri"]]

var diagnosi: DiagnosiAuto
var punti := ["giri", ""]
var vdiv := [5.0, 5.0]
var zero := [0.0, 0.0]       ## Quadri sopra il centro.
var tdiv := 10.0
var canale := 0              ## Quello su cui lavorano i tasti.
var stato := "mar"
var fermo := false
var buona := false
var cursori := false
var segnali := Segnali.new()
var sani := Segnali.new()
var tracce := [PackedVector2Array(), PackedVector2Array()]  ## Per colonna: minimo e massimo.
var confronto := [PackedVector2Array(), PackedVector2Array()]
var letture := ["", ""]
var apparecchio := Apparecchio.new("oscilloscopio")
var _cursore := [3.0, 7.0]   ## In quadri da sinistra.
var _adesso := 0.0
var _attesa := 0.0
var _agganciato := false
var _giu: HFlowContainer
var _lato: VBoxContainer
var _tira := -1
var _sana: Paziente


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	vertical = true
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 8)
	_giu = HFlowContainer.new()
	add_child(_giu)
	var corpo := HBoxContainer.new()
	corpo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	corpo.add_theme_constant_override("separation", 12)
	add_child(corpo)
	apparecchio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_stretch_ratio = 2.6
	apparecchio.premuto.connect(tasto)
	apparecchio.schermo.draw.connect(_disegna)
	apparecchio.schermo.gui_input.connect(_tocca)
	corpo.add_child(apparecchio)
	var scorri := ScrollContainer.new()
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scorri.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	corpo.add_child(scorri)
	_lato = VBoxContainer.new()
	_lato.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scorri.add_child(_lato)


func nuovo() -> void:
	stato = "mar"
	fermo = false
	buona = false
	cursori = false
	punti = ["", ""]
	collega(0, "giri", false)


## Mette la sonda di un canale su un punto, con le regolazioni di partenza. Spostarla costa minuti.
func collega(c: int, id: String, paga := true) -> void:
	punti[c] = id
	if id:
		var d := Segnali.punto(id)
		vdiv[c] = d.vdiv
		zero[c] = (0.0 if d.get("ac", false) else -3.0) if punti[1 - c] == "" else (1.0 if c == 0 else -3.5)
		if punti[1 - c] == "" or c == 0:
			tdiv = d.tdiv
		if punti[1 - c]:
			zero[1 - c] = 1.0 if c == 1 else -3.5
		if paga:
			diagnosi.spendi("sonda " + id, Segnali.dati().minuti.oscilloscopio)
	canale = c if id else 0
	_scelte()
	_ricomincia()


func accendi(s: String) -> void:
	stato = s
	_scelte()
	_ricomincia()


func _ricomincia() -> void:
	fermo = false
	segnali.gas_mosso = segnali.gas_mosso and stato in ["mar", "minimo", "alto"]
	segnali.scanner = "linea_k" in punti
	segnali.prepara(diagnosi.paziente, stato)
	if _sana == null:
		_sana = Paziente.new()
	sani.gas_mosso = segnali.gas_mosso
	sani.scanner = segnali.scanner
	sani.prepara(_sana, stato)
	cattura()


func _scelte() -> void:
	for f: Container in [_giu, _lato]:
		for n in f.get_children():
			f.remove_child(n)
			n.queue_free()
	for c in 2:
		var o := OptionButton.new()
		o.custom_minimum_size = Vector2(212, 40)
		o.add_theme_color_override("font_color", COLORI[c])
		o.add_item("CH%d: nessuna sonda" % (c + 1))
		for d: Dictionary in Segnali.dati().punti:
			o.add_item("CH%d: %s" % [c + 1, d.nome])
			if d.id == punti[c]:
				o.selected = o.item_count - 1
		o.item_selected.connect(func(i: int) -> void: collega(c, Segnali.dati().punti[i - 1].id if i else ""))
		_giu.add_child(o)
	for s: Array in STATI:
		var b := DiagnosiAuto._bottone(s[1], accendi.bind(s[0]), 40)
		b.modulate = DiagnosiAuto.BUONO if s[0] == stato else Color.WHITE
		_giu.add_child(b)
	if "farfalla" in punti:
		var b := DiagnosiAuto._bottone("Muovi il gas", func() -> void:
			segnali.gas_mosso = not segnali.gas_mosso
			_scelte()
			_ricomincia(), 40)
		b.modulate = DiagnosiAuto.BUONO if segnali.gas_mosso else Color.WHITE
		_giu.add_child(b)
	for c in 2:
		if punti[c]:
			var d := Segnali.punto(punti[c])
			_lato.add_child(DiagnosiAuto._testo("CH%d  %s" % [c + 1, d.nome], 17, COLORI[c]))
			if d.has("fili"):
				var s := SchemaSensore.new()
				s.con_massa = false
				s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				var compiti: Array = d.fili.map(func(f: Array) -> String: return f[3])
				s.mostra(d.id, compiti.find("segnale"))
				_lato.add_child(s)
			for x: Array in [["Dove", d.dove], ["Che cosa guardare", d.cerca], ["Buono", d.buono]]:
				_lato.add_child(DiagnosiAuto._testo(x[0], 13, DiagnosiAuto.TENUE))
				_lato.add_child(DiagnosiAuto._testo(x[1], 15))
			_lato.add_child(DiagnosiAuto._testo(d.stato, 12, DiagnosiAuto.TENUE))
			_lato.add_child(HSeparator.new())
	_tasti()


func _tasti() -> void:
	apparecchio.accendi_tasto("ch1", canale == 0)
	apparecchio.accendi_tasto("ch2", canale == 1)
	apparecchio.accendi_tasto("ferma", fermo)
	apparecchio.accendi_tasto("buona", buona)
	apparecchio.accendi_tasto("cursori", cursori)


func tasto(t: String) -> void:
	match t:
		"ch1":
			canale = 0
		"ch2":
			canale = 1 if punti[1] else canale
		"v_piu", "v_meno":
			vdiv[canale] = _scatto(VOLT, vdiv[canale], 1 if t == "v_piu" else -1)
		"t_piu":
			tdiv = _scatto(TEMPI, tdiv, 1)
		"t_meno":
			tdiv = _scatto(TEMPI, tdiv, -1)
		"su":
			zero[canale] = minf(zero[canale] + 0.5, 4.0)
		"giu":
			zero[canale] = maxf(zero[canale] - 0.5, -4.0)
		"auto":
			_automatico()
		"buona":
			buona = not buona
		"cursori":
			cursori = not cursori
		"foto":
			segna()
		"ferma":
			fermo = not fermo
	_tasti()
	cattura()



static func _scatto(scala: Array, ora: float, passo: int) -> float:
	var i := 0
	for k in scala.size():
		if absf(log(scala[k] / ora)) < absf(log(scala[i] / ora)):
			i = k
	return scala[clampi(i + passo, 0, scala.size() - 1)]


## Regola da solo: volt perche' l'onda riempia lo schermo, tempo com'era consigliato.
func _automatico() -> void:
	tdiv = Segnali.punto(punti[0] if punti[0] else punti[1]).tdiv
	cattura()
	for c in 2:
		if punti[c] == "":
			continue
		var x := _estremi(tracce[c])
		var alto := maxf(x[1], 0.0) - minf(x[0], 0.0)
		var spazio := 3.5 if punti[0] and punti[1] else 7.0
		for v: float in VOLT:
			vdiv[c] = v
			if alto / v <= spazio:
				break
		var base := 0.2 if punti[1] and c == 0 else -3.8
		zero[c] = base - minf(x[0], 0.0) / vdiv[c]


# --- le tracce ------------------------------------------------------------------------------------------------------

func _process(dt: float) -> void:
	if not is_visible_in_tree() or fermo:
		return
	_attesa -= dt
	if _attesa <= 0.0:
		_attesa = OGNI
		_adesso += maxf(tdiv * 0.37, 137.0)
		cattura()


## Una schermata. Il trigger aspetta che il primo canale attraversi la sua soglia, altrimenti l'onda scorrerebbe.
func cattura() -> void:
	var primo := 0 if punti[0] else 1
	if punti[primo] == "":
		tracce = [PackedVector2Array(), PackedVector2Array()]
		apparecchio.schermo.queue_redraw()
		return
	var largo := tdiv * QUADRI.x
	if not fermo:
		_inizio = _aggancia(segnali, largo)
		_agganciato = _preso
	for c in 2:
		tracce[c] = _traccia(segnali, punti[c], _inizio) if punti[c] else PackedVector2Array()
		letture[c] = _misure(c) if punti[c] else ""
		confronto[c] = PackedVector2Array()
	if buona:
		var da := _aggancia(sani, largo)
		for c in 2:
			if punti[c]:
				confronto[c] = _traccia(sani, punti[c], da)
	apparecchio.schermo.queue_redraw()


var _inizio := 0.0
var _preso := false


## Da dove comincia la schermata. Se il primo canale e' muto si aggancia al secondo.
func _aggancia(s: Segnali, largo: float) -> float:
	for c in 2:
		if punti[c]:
			var d := Segnali.punto(punti[c])
			var t := _trigger(s, punti[c], d.get("soglia", 0.0), d.get("discesa", false), _adesso, largo)
			if t >= 0.0:
				_preso = true
				return t - largo * 0.2
	_preso = false
	return _adesso


func _trigger(s: Segnali, id: String, soglia: float, discesa: bool, da: float, largo: float) -> float:
	if tdiv >= 200.0:
		return -1.0  # base dei tempi lenta: la traccia scorre
	# Il buco dei denti e l'impulso di fase si ripetono ogni uno o due giri: si aggancia li', non a un dente qualunque.
	if id in ["giri", "fase"] and s.giri > 0.0 and not (id == "giri" and s._muto_giri or id == "fase" and s.p.fase_muta):
		var giro := (720.0 if id == "fase" else 360.0) / (s.giri * 6.0 / 1000.0)
		var dente := Segnali.BUCO / (s.giri * 6.0 / 1000.0) if id == "giri" else 30.0 / (s.giri * 6.0 / 1000.0)
		return ceilf((da - dente) / giro) * giro + dente
	var finestra := maxf(largo * 2.0, 300.0 if s.giri > 0.0 else largo)
	var passo := minf(largo / COLONNE, 0.4 if id != "can_h" and id != "can_l" else Segnali.BIT)
	var n := mini(int(finestra / passo), 6000)
	var prima := s.valore(id, da, passo)
	var stacco := maxf(absf(soglia) * 0.15, 0.02)
	var armato := prima > soglia + stacco if discesa else prima < soglia - stacco
	for i in n:
		var t := da + i * passo
		var x := s.valore(id, t, passo)
		if discesa:
			armato = armato or x > soglia + stacco
			if armato and x <= soglia:
				return t
		else:
			armato = armato or x < soglia - stacco
			if armato and x >= soglia:
				return t
	return -1.0


func _traccia(s: Segnali, id: String, t0: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	out.resize(COLONNE)
	var passo := tdiv * QUADRI.x / COLONNE
	var fitto := 3 if tdiv >= 2.0 else 2
	for i in COLONNE:
		var a := INF
		var b := -INF
		for k in fitto:
			var x := s.valore(id, t0 + (i + float(k) / fitto) * passo, passo / fitto)
			a = minf(a, x)
			b = maxf(b, x)
		out[i] = Vector2(a, b)
	return out


static func _estremi(tr: PackedVector2Array) -> Array:
	var a := INF
	var b := -INF
	for x in tr:
		a = minf(a, x.x)
		b = maxf(b, x.y)
	return [a, b] if tr else [0.0, 0.0]


func _misure(c: int) -> String:
	var x := _estremi(tracce[c])
	var u: String = Segnali.punto(punti[c]).unita
	var meta: float = (x[0] + x[1]) / 2.0
	var isteresi: float = (x[1] - x[0]) * 0.2
	var salite := 0
	var prima := 0.0
	var ultima := 0.0
	var su: bool = tracce[c][0].y > meta
	var passo := tdiv * QUADRI.x / COLONNE
	for i in COLONNE:
		if su and tracce[c][i].x < meta - isteresi:
			su = false
		elif not su and tracce[c][i].y > meta + isteresi:
			su = true
			salite += 1
			ultima = i * passo
			if salite == 1:
				prima = ultima
	var hz := ""
	if salite > 1 and x[1] - x[0] > vdiv[c] * 0.3 and not punti[c] in ["can_h", "can_l", "linea_k"]:
		var f := 1000.0 * (salite - 1) / (ultima - prima)
		hz = "   %s Hz" % (Paziente.virgola(f, 1) if f < 100.0 else str(roundi(f)))
	return "max %s   min %s   pp %s %s%s" % [_num(x[1]), _num(x[0]), _num(x[1] - x[0]), u, hz]


static func _num(x: float) -> String:
	return Paziente.virgola(x, 0 if absf(x) >= 100.0 else 1 if absf(x) >= 10.0 else 2)


# --- lo schermo -----------------------------------------------------------------------------------------------------

func _tocca(e: InputEvent) -> void:
	if not cursori:
		return
	var q := apparecchio.schermo.size.x / QUADRI.x
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		var x: float = e.position.x / q
		_tira = (0 if absf(_cursore[0] - x) < absf(_cursore[1] - x) else 1) if e.pressed else -1
	if _tira >= 0 and (e is InputEventMouseMotion or e is InputEventMouseButton):
		_cursore[_tira] = clampf(e.position.x / q, 0.0, QUADRI.x)
		apparecchio.schermo.queue_redraw()


func _y(c: int, v: float, alto: float) -> float:
	return clampf(alto / 2.0 - (v / vdiv[c] + zero[c]) * alto / QUADRI.y, -3.0, alto + 3.0)


func _scritta(s: Control, y: float, t: String, a_destra: bool, corpo: int, colore: Color) -> void:
	var f := ThemeDB.fallback_font
	var largo := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, corpo).x
	var x := s.size.x - largo - 10.0 if a_destra else 14.0
	s.draw_rect(Rect2(x - 4.0, y - corpo, largo + 8.0, corpo * 1.28), Color(0.02, 0.03, 0.045, 0.82))
	s.draw_string(f, Vector2(x, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, corpo, colore)


func _disegna() -> void:
	var s: Control = apparecchio.schermo
	var q := s.size
	s.draw_rect(Rect2(Vector2.ZERO, q), Color("05080b"))
	var griglia := Color(0.45, 0.55, 0.62, 0.25)
	for i in range(1, int(QUADRI.x)):
		s.draw_line(Vector2(q.x * i / QUADRI.x, 0), Vector2(q.x * i / QUADRI.x, q.y), griglia, 1.0)
	for i in range(1, int(QUADRI.y)):
		s.draw_line(Vector2(0, q.y * i / QUADRI.y), Vector2(q.x, q.y * i / QUADRI.y), griglia, 1.0)
	for i in range(1, 50):
		s.draw_line(Vector2(q.x * i / 50.0, q.y / 2.0 - 3.0), Vector2(q.x * i / 50.0, q.y / 2.0 + 3.0), griglia, 1.0)
	var f := ThemeDB.fallback_font
	var corpo := clampi(int(q.y / 26.0), 11, 18)
	for c in 2:
		if tracce[c].is_empty():
			continue
		if confronto[c]:
			_linea(s, c, confronto[c], Color(0.75, 0.78, 0.82, 0.45), 1.5)
		_linea(s, c, tracce[c], COLORI[c], 2.0)
		var y0 := _y(c, 0.0, q.y)
		s.draw_colored_polygon(PackedVector2Array([Vector2(0, y0 - 6), Vector2(9, y0), Vector2(0, y0 + 6)]), COLORI[c])
	for c in 2:  # le scritte sopra le tracce
		if tracce[c]:
			_scritta(s, corpo * 1.3 * (c + 1), "CH%d  %s %s/quadro" % [c + 1, Lavoro.num(vdiv[c]), Segnali.punto(punti[c]).unita], false, corpo, COLORI[c])
			_scritta(s, q.y - corpo * (0.5 + 1.3 * (1 - c)), letture[c], false, corpo, COLORI[c])
	var tempo := "%s ms/quadro" % Lavoro.num(tdiv) if tdiv >= 1.0 else "%s µs/quadro" % Lavoro.num(tdiv * 1000.0)
	_scritta(s, corpo * 1.3, tempo + ("   FERMO" if fermo else "   agganciato" if _agganciato else "   libero"), true, corpo, Color("e8edf2"))
	if buona:
		_scritta(s, corpo * 2.6, "grigio = auto sana", true, corpo, Color(0.75, 0.78, 0.82))
	if stato in ["minimo", "alto"] and not segnali.acceso:
		s.draw_string(f, Vector2(0, q.y / 2.0), "Il motore non parte: prova con «Avviamento»", HORIZONTAL_ALIGNMENT_CENTER, q.x, corpo + 4, DiagnosiAuto.PIENO)
	if cursori:
		_disegna_cursori(s, q, corpo)


func _disegna_cursori(s: Control, q: Vector2, corpo: int) -> void:
	var righe := ["Δt %s ms" % _num(absf(_cursore[1] - _cursore[0]) * tdiv)]
	for c in 2:
		if tracce[c].is_empty():
			continue
		var v := []
		for k in 2:
			var i := clampi(int(_cursore[k] / QUADRI.x * COLONNE), 0, COLONNE - 1)
			v.append((tracce[c][i].x + tracce[c][i].y) / 2.0)
		righe.append("CH%d  %s | %s   Δ %s" % [c + 1, _num(v[0]), _num(v[1]), _num(v[1] - v[0])])
	for k in 2:
		var x: float = _cursore[k] / QUADRI.x * q.x
		s.draw_dashed_line(Vector2(x, 0), Vector2(x, q.y), Color("ff7b72"), 1.5, 6.0)
	for i in righe.size():
		_scritta(s, corpo * (4.0 + 1.3 * i), righe[i], true, corpo, Color("ff7b72"))


func _linea(s: Control, c: int, tr: PackedVector2Array, colore: Color, spesso: float) -> void:
	var punti_ := PackedVector2Array()
	var q := s.size
	for i in tr.size():
		var x := q.x * i / float(COLONNE - 1)
		var a := _y(c, tr[i].x, q.y)
		var b := _y(c, tr[i].y, q.y)
		if absf(a - b) < 1.0:
			punti_.append(Vector2(x, a))
		elif i > 0 and absf(punti_[-1].y - b) < absf(punti_[-1].y - a):
			punti_.append(Vector2(x, b))
			punti_.append(Vector2(x, a))
		else:
			punti_.append(Vector2(x, a))
			punti_.append(Vector2(x, b))
	s.draw_polyline(punti_, colore, spesso, true)


func segna() -> void:
	for c in 2:
		if punti[c]:
			diagnosi.annota("Oscilloscopio. %s, %s" % [Segnali.punto(punti[c]).nome, STATI.filter(func(x: Array) -> bool: return x[0] == stato)[0][1].to_lower()], letture[c])
