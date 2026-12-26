class_name SchemaSensore
extends Control
## La spina di un sensore disegnata filo per filo: pezzo a sinistra, centralina o fusibile a destra. Si tocca un filo per posarci un puntale.
## Piedini e colori in res://dati/strumenti.json (`fili`), dallo schema Fiat E5030.

signal toccato(quale: int)   ## Riga di `fili`, -2 = il meno della batteria.

const FONDO := Color("10151c")
const CORPO := Color("c5ced8")
const TENUE := Color("9fb0c0")
const ARANCIO := Color("ffb340")
const COMPITI := {"segnale": "segnale", "ritorno": "ritorno del segnale", "cinque": "5 volt dalla centralina", "dodici": "positivo", "massa": "massa dei sensori", "scalda": "massa del riscaldatore, a comando"}
const CORTI := {"segnale": "segnale", "ritorno": "ritorno", "cinque": "5 volt", "dodici": "positivo", "massa": "massa", "scalda": "massa"}
const MASSA := -2

var id := ""
var rosso := -3              ## Fili coi puntali; -3 = nessuno.
var nero := -3
var mostra_dove: Array = []  ## Fili da toccare adesso: li segna il tutorial.
var con_massa := true        ## Disegna anche il meno della batteria.


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	gui_input.connect(_tocco)
	resized.connect(queue_redraw)


func mostra(quale: String, r := -3, n := -3) -> void:
	id = quale
	rosso = r
	nero = n
	custom_minimum_size.y = 74.0 + _passo() * (_righe().size() + (1 if con_massa else 0))
	queue_redraw()


## "A69", "piedino 7" o "F17": come si chiama il filo guardando la centralina.
static func capo(f: Array) -> String:
	return f[2]


## "verde con riga nera (VN)".
static func colore_di(f: Array) -> String:
	if f[1] == "":
		return ""
	var c: Dictionary = Segnali.dati().colori
	return c[f[1][0]][0] + (" con riga %s" % _femminile(c[f[1][1]][0]) if f[1].length() > 1 else "") + " (%s)" % f[1]


static func _femminile(c: String) -> String:
	return {"rosso": "rossa", "bianco": "bianca", "nero": "nera", "azzurro": "azzurra", "grigio": "grigia", "giallo": "gialla", "arancio": "arancio"}.get(c, c)


func _righe() -> Array:
	return Segnali.punto(id).get("fili", []) if id else []


func _passo() -> float:
	return 46.0 if con_massa else 38.0


func y_del_filo(i: int) -> float:
	return 62.0 + _passo() * (_righe().size() if i == MASSA else i)


func _sinistra() -> float:
	return 62.0 if _stretto() else maxf(92.0, size.x * 0.2)


func _destra() -> float:
	return size.x - (52.0 if _stretto() else maxf(76.0, size.x * 0.17))


func _stretto() -> bool:
	return size.x < 420.0


func _tocco(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT):
		return
	var vicino := _passo() * 0.55
	var chi := -3
	for i: int in range(_righe().size()) + ([MASSA] if con_massa else []):
		var d := absf(e.position.y - y_del_filo(i))
		if d < vicino:
			vicino = d
			chi = i
	if chi != -3:
		toccato.emit(chi)


func _scrivi(x: float, y: float, t: String, corpo: int, colore: Color, largo := -1.0, dove := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(ThemeDB.fallback_font, Vector2(x, y), t, dove, largo, corpo, colore)


func _draw() -> void:
	var righe := _righe()
	if righe.is_empty():
		return
	var d := Segnali.punto(id)
	var x0 := _sinistra()
	var x1 := _destra()
	var fondo := y_del_filo(righe.size() - 1) + 18.0
	var stretto := _stretto()
	# il pezzo
	var pezzo := Rect2(10.0, 40.0, x0 - 10.0, fondo - 40.0)
	draw_rect(pezzo, FONDO)
	draw_rect(pezzo, CORPO, false, 2.0)
	_scrivi(10.0, 30.0, d.sigla, 15, CORPO)
	_simbolo(d.simbolo, pezzo, righe.size())
	# a destra: la centralina, e un fusibile per ogni positivo
	var dentro := range(righe.size()).filter(func(i: int) -> bool: return not righe[i][2].begins_with("F"))
	if dentro:
		var su := y_del_filo(dentro[0]) - 18.0
		var giu := y_del_filo(dentro[-1]) + 18.0
		for i in righe.size():
			if not i in dentro and i > dentro[0] and i < dentro[-1]:
				giu = maxf(giu, su)
		draw_rect(Rect2(x1, su, size.x - x1 - 8.0, giu - su), FONDO)
		draw_rect(Rect2(x1, su, size.x - x1 - 8.0, giu - su), CORPO, false, 2.0)
	_scrivi(x1 - 40.0, 30.0, ("M50" if stretto else "ABS M50") if d.id.begins_with("abs") else "M10" if stretto else "Centralina M10", 15, CORPO, size.x - x1 + 34.0, HORIZONTAL_ALIGNMENT_RIGHT)
	for i in righe.size():
		var f: Array = righe[i]
		var y := y_del_filo(i)
		if i in mostra_dove:
			draw_rect(Rect2(x0, y - 11.0, x1 - x0, 22.0), Color(ARANCIO, 0.22))
			draw_rect(Rect2(x0, y - 11.0, x1 - x0, 22.0), ARANCIO, false, 2.0)
		_filo(f, y, x0, x1)
		_scrivi(x0 - 20.0, y + 5.0, f[0], 14, CORPO)
		var t: String = CORTI[f[3]] if stretto else COMPITI[f[3]] + (" da " + f[2] if f[2].begins_with("F") else "")
		_scrivi(x0 + 8.0, y - (8.0 if stretto else 13.0), t if stretto or f[1] == "" else "%s, %s" % [t, colore_di(f)], 12 if stretto else 13, TENUE, x1 - x0 - 12.0)
		if f[2].begins_with("F"):  # il fusibile
			var lungo := 14.0 if stretto else 30.0
			var q := Rect2(x1 + 6.0, y - (4.0 if stretto else 8.0), lungo, 8.0 if stretto else 16.0)
			draw_rect(Rect2(x1 - 2.0, y - 14.0, size.x - x1 - 4.0, 28.0), FONDO)
			draw_line(Vector2(x1, y), Vector2(x1 + lungo + 12.0, y), CORPO, 1.5)
			draw_rect(q, CORPO, false, 1.5)
			_scrivi(x1 + lungo + 13.0, y + 5.0, f[2], 13, ARANCIO)
		else:
			_scrivi(x1 + 8.0, y + 5.0, f[2], 14, CORPO)
	if con_massa:
		var y := y_del_filo(MASSA)
		if MASSA in mostra_dove:
			draw_rect(Rect2(10.0, y - 13.0, x1 - 10.0, 26.0), Color(ARANCIO, 0.22))
			draw_rect(Rect2(10.0, y - 13.0, x1 - 10.0, 26.0), ARANCIO, false, 2.0)
		draw_line(Vector2(16.0, y), Vector2(x1, y), Color("4fa3ff"), 3.0)
		_scrivi(18.0, y - 7.0, "meno della batteria", 13, Color("4fa3ff"))
	for p: Array in [[nero, Color.BLACK, 0.72], [rosso, Color("e5383b"), 0.86]]:
		if p[0] == MASSA and con_massa or p[0] >= 0 and p[0] < righe.size():
			var qui := Vector2(lerpf(x0, x1, p[2]), y_del_filo(p[0]))
			draw_line(qui, qui + Vector2(14.0, 20.0), p[1].lightened(0.12), 6.0, true)
			draw_circle(qui, 9.0, Color.WHITE)
			draw_circle(qui, 7.0, p[1])


func _filo(f: Array, y: float, x0: float, x1: float) -> void:
	var c: Dictionary = Segnali.dati().colori
	var base := Color(c[f[1][0]][1]) if f[1] else Color("6b7785")
	draw_line(Vector2(x0, y), Vector2(x1, y), Color("55606c"), 8.0)  # un orlo chiaro: il filo nero si deve vedere
	draw_line(Vector2(x0, y), Vector2(x1, y), base, 6.0)
	if f[1].length() > 1:
		draw_line(Vector2(x0, y), Vector2(x1, y), Color(c[f[1][1]][1]), 2.0)


## Che cosa c'e' dentro il pezzo, disegnato tra i suoi piedini.
func _simbolo(che: String, r: Rect2, quanti: int) -> void:
	var x := r.position.x + r.size.x * 0.38
	var y0 := y_del_filo(0)
	var y1 := y_del_filo(quanti - 1)
	var bordo := r.end.x - 24.0
	match che:
		"bobina", "passi", "ntc", "piezo", "potenziometro":
			for y: float in [y0, y1]:
				draw_line(Vector2(x, y), Vector2(bordo, y), CORPO, 1.5)
			var a := lerpf(y0, y1, 0.18)
			var b := lerpf(y0, y1, 0.82)
			draw_line(Vector2(x, y0), Vector2(x, a), CORPO, 1.5)
			draw_line(Vector2(x, b), Vector2(x, y1), CORPO, 1.5)
			if che in ["bobina", "passi"]:
				for i in 4:
					draw_arc(Vector2(x, lerpf(a, b, (i + 0.5) / 4.0)), (b - a) / 8.0, -PI / 2.0, PI / 2.0, 12, CORPO, 1.8, true)
			elif che == "piezo":
				draw_rect(Rect2(x - 11.0, (a + b) / 2.0 - 5.0, 22.0, 10.0), CORPO, false, 1.5)
				draw_line(Vector2(x - 11.0, a), Vector2(x + 11.0, a), CORPO, 2.0)
				draw_line(Vector2(x - 11.0, b), Vector2(x + 11.0, b), CORPO, 2.0)
			else:
				draw_rect(Rect2(x - 6.0, a, 12.0, b - a), CORPO, false, 1.5)
				if che == "ntc":
					draw_line(Vector2(x - 14.0, b + 2.0), Vector2(x + 14.0, a - 2.0), CORPO, 1.5)
				else:
					var y := y_del_filo(1)
					draw_line(Vector2(x + 7.0, y), Vector2(bordo, y), CORPO, 1.5)
					draw_colored_polygon(PackedVector2Array([Vector2(x + 7.0, y), Vector2(x + 16.0, y - 5.0), Vector2(x + 16.0, y + 5.0)]), CORPO)
		"sonda":
			draw_arc(Vector2(x, (y0 + y_del_filo(1)) / 2.0), 11.0, 0.0, TAU, 24, CORPO, 1.5, true)
			_scrivi(x - 5.0, (y0 + y_del_filo(1)) / 2.0 + 5.0, "λ", 14, CORPO)
			for i in 4:
				draw_arc(Vector2(x, lerpf(y_del_filo(2), y1, (i + 0.5) / 4.0)), (y1 - y_del_filo(2)) / 8.0, -PI / 2.0, PI / 2.0, 12, ARANCIO, 1.8, true)
		_:  # dentro c'e' dell'elettronica
			var m := r.get_center() - Vector2(12.0, 0.0)
			draw_rect(Rect2(m - Vector2(13.0, 13.0), Vector2(26.0, 26.0)), CORPO, false, 1.5)
			_scrivi(m.x - 9.0, m.y + 5.0, {"hall": "H", "hall2": "H", "pressione": "P", "rete": "≈"}.get(che, "?"), 15, CORPO, 18.0, HORIZONTAL_ALIGNMENT_CENTER)
