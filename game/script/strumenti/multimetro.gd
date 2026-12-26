class_name Multimetro
extends HBoxContainer
## Il multimetro: manopola, puntali e display. Legge il circuito dello schema o la spina di un sensore; il giudizio resta a chi gioca.

const PORTATE := [4.0, 40.0, 400.0, 4000.0]
const FUSIBILE := 10.0       ## Ampere della boccola 10A.

var diagnosi: DiagnosiAuto
var circuito: Circuito
var modo := "OFF"
var sensore := ""            ## Punto di strumenti.json, se non si lavora sullo schema.
var batteria := true         ## Collegata.
var bruciato := false        ## Il fusibile dentro il multimetro.
var valore := NAN            ## NAN = niente da mostrare, INF = OL.
var unita := ""
var avviso := ""
var foglio := FoglioTester.new()
var apparecchio := Apparecchio.new("multimetro")
var segnali := Segnali.new()
var spina := SchemaSensore.new()  ## La spina del sensore, disegnata.
var filo_rosso := -1         ## Fili della spina coi puntali; valgono da quando si tocca il primo.
var filo_nero := -2
var messi := false
var _stato := "mar"
var _minimo := INF
var _massimo := -INF
var _fermo := false
var _minmax := false
var _luce := false
var _tavola := 0
var _su: HFlowContainer
var _sotto: HFlowContainer
var _dentro: PanelContainer
var _messaggio: Label
var _pagina_sensori: ScrollContainer
var _nera: Button


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 10)
	var colonna := VBoxContainer.new()
	colonna.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(colonna)
	_su = HFlowContainer.new()
	colonna.add_child(_su)
	_dentro = PanelContainer.new()
	_dentro.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_dentro.add_theme_stylebox_override("panel", DiagnosiAuto._stile(DiagnosiAuto.RIQUADRO, 8, 6))
	colonna.add_child(_dentro)
	_sotto = HFlowContainer.new()
	colonna.add_child(_sotto)
	_messaggio = DiagnosiAuto._testo("", 16)
	_messaggio.custom_minimum_size.y = 68
	colonna.add_child(_messaggio)
	var destra := VBoxContainer.new()
	destra.custom_minimum_size.x = 262
	add_child(destra)
	apparecchio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.gui_input.connect(_tocca_manopola)
	apparecchio.premuto.connect(_tasto)
	apparecchio.schermo.draw.connect(_display)
	apparecchio.schermo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	destra.add_child(apparecchio)
	destra.add_child(DiagnosiAuto._bottone("Segna sul quaderno", segna, 44))
	add_child(foglio)  # porta solo i conti: il disegno sta nel riquadro
	foglio.cambiato.connect(leggi)
	spina.toccato.connect(func(i: int) -> void: tocca_filo(i, foglio._tocca_nero))


## Un'altra auto sul ponte.
func nuovo() -> void:
	circuito = Circuito.new(diagnosi.paziente.guasto.get("circuito", ""))
	RiparaFilo.applica(circuito, diagnosi.riparati)
	foglio.ponte = []
	batteria = true
	bruciato = false
	modo = "OFF"
	sensore = ""
	_stato = "mar"
	if foglio.foglio == null:
		_dentro.add_child(foglio.apparecchia(circuito))
	foglio.circuito = circuito
	foglio.rosso = ""
	foglio.nero = "31"
	foglio.scelto = ""
	circuito.comanda({"chiave": 1})
	mostra_tavola(0)
	apparecchio.gira(modo)


func mostra_tavola(i: int) -> void:
	_tavola = i
	sensore = ""
	foglio.mostra_tavola(i)
	_scelte()
	leggi()


## I due fili su cui stanno i puntali. Finche' non li si sposta: segnale e batteria per i volt, i due capi del pezzo per gli ohm.
func puntali() -> Array:
	if messi:
		return [filo_rosso, filo_nero]
	var f: Array = Segnali.punto(sensore).get("fili", [])
	var compiti := f.map(func(x: Array) -> String: return x[3])
	if f.is_empty():
		return [-1, -2]
	if not modo in ["ohm", "bip"]:
		return [compiti.find("segnale"), -2]
	if "scalda" in compiti:
		return [compiti.find("dodici"), compiti.find("scalda")]
	return [0, f.size() - 1]


func tocca_filo(i: int, col_nero := false) -> void:
	var p := puntali()
	messi = true
	filo_rosso = p[0] if col_nero else i
	filo_nero = i if col_nero else p[1]
	leggi()


func scegli_sensore(id: String) -> void:
	sensore = id
	messi = false
	_scelte()
	leggi()


# --- comandi attorno ------------------------------------------------------------------------------------------------

func _pulsante(dove: Container, t: String, quando: Callable, acceso := false) -> Button:
	var b := DiagnosiAuto._bottone(t, quando, 40)
	if acceso:
		b.modulate = DiagnosiAuto.BUONO
	dove.add_child(b)
	return b


func _scelte() -> void:
	for f: Container in [_su, _sotto]:
		for n in f.get_children():
			f.remove_child(n)
			n.queue_free()
	var tavole: Array = Circuito.dati().tavole
	var lista := OptionButton.new()
	lista.custom_minimum_size = Vector2(230, 40)
	for t: Dictionary in tavole:
		lista.add_item(t.nome)
	lista.selected = _tavola if sensore == "" else -1
	if sensore != "":
		lista.text = "Circuiti"
	lista.item_selected.connect(mostra_tavola)
	_su.add_child(lista)
	var spine := OptionButton.new()
	spine.custom_minimum_size = Vector2(210, 40)
	var punti: Array = Segnali.dati().punti.filter(func(p: Dictionary) -> bool: return p.unita == "V" and not p.id in ["ondulazione", "batteria"])
	for p: Dictionary in punti:
		spine.add_item(p.nome)
	spine.selected = punti.find_custom(func(p: Dictionary) -> bool: return p.id == sensore)
	if sensore == "":
		spine.text = "Spine dei sensori"
	spine.item_selected.connect(func(i: int) -> void: scegli_sensore(punti[i].id))
	_su.add_child(spine)
	if _pagina_sensori:
		if spina.get_parent():
			spina.get_parent().remove_child(spina)
		_dentro.remove_child(_pagina_sensori)
		_pagina_sensori.queue_free()
		_pagina_sensori = null
	foglio.foglio.visible = sensore == ""
	if sensore == "" or Segnali.punto(sensore).has("fili"):
		_nera = _pulsante(_su, "Puntale: nero" if foglio._tocca_nero else "Puntale: rosso", func() -> void:
			foglio._tocca_nero = not foglio._tocca_nero
			_nera.text = "Puntale: nero" if foglio._tocca_nero else "Puntale: rosso")
	if sensore == "":
		for c: Dictionary in foglio.comandi():
			var v := int(circuito.comandi[c.id])
			_pulsante(_sotto, "%s: %s" % [c.nome, c.valori[v]], func() -> void:
				circuito.comanda({c.id: (v + 1) % c.valori.size()})
				if circuito.acceso and not diagnosi.paziente._puo():
					circuito.acceso = false
					circuito.calcola()
				_scelte()
				leggi(), v != 0)
		_pulsante(_sotto, "Batteria collegata" if batteria else "Batteria staccata", func() -> void:
			batteria = not batteria
			_scelte()
			leggi(), not batteria)
		_pulsante(_sotto, "Togli il ponte" if foglio.ponte else "Ponte 10 A", ponte, foglio.ponte != [])
	else:
		_foglio_sensore()
		for s: Array in [["mar", "Quadro acceso"], ["avvio", "Motorino"], ["minimo", "Al minimo"], ["alto", "3000 giri"]]:
			_pulsante(_sotto, s[1], func() -> void:
				_stato = s[0]
				_scelte()
				leggi(), _stato == s[0])


## Un filo volante col suo fusibile tra i due puntali: prova se un pezzo lavora scavalcando un comando o un filo rotto.
func ponte() -> void:
	if foglio.ponte:
		_togli_ponte()
		avviso = ""
	elif foglio.rosso == "" or foglio.rosso == foglio.nero:
		_messaggio.text = "Ponte: metti i due puntali sui due punti da unire, poi ripremi."
		return
	elif _airbag(foglio.rosso) or _airbag(foglio.nero):
		_messaggio.text = "FERMO. Mai un ponte sull'airbag: lo fai scoppiare."
		return
	else:
		foglio.ponte = [foglio.rosso, foglio.nero]
		circuito.e["ponte"] = {"nome": "Ponte volante", "tipo": "fusibile", "ampere": 10.0}
		circuito.rami.append(["ponte", foglio.rosso, foglio.nero])
		circuito.calcola()
	_scelte()
	foglio.foglio.queue_redraw()
	leggi()
	if circuito.bruciati.has("ponte"):
		_togli_ponte()
		_scelte()
		foglio.foglio.queue_redraw()
		_messaggio.text = "PAF: è saltato il fusibile del ponte, 10 ampere. Hai unito un positivo a una massa, o un pezzo in corto. Senza fusibile bruciava il filo."
	elif foglio.ponte:
		_messaggio.text = "Ponte messo, ci passano %s A. Se adesso il pezzo lavora, il guasto sta tra questi due punti. È una prova: non si lascia lì." % Paziente.virgola(absf(circuito.ampere.ponte), 1)


func _togli_ponte() -> void:
	foglio.ponte = []
	circuito.rami = circuito.rami.filter(func(r: Array) -> bool: return r[0] != "ponte")
	circuito.e.erase("ponte")
	circuito.bruciati.erase("ponte")
	circuito.calcola()


func _foglio_sensore() -> void:
	var d := Segnali.punto(sensore)
	_pagina_sensori = ScrollContainer.new()
	_pagina_sensori.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 10)
	_pagina_sensori.add_child(v)
	_dentro.add_child(_pagina_sensori)
	v.add_child(DiagnosiAuto._testo(d.nome, 23))
	if d.has("fili"):
		v.add_child(spina)
	for x: Array in [["Dove si mettono i puntali", d.dove], ["Da dove vengono i numeri", d.stato]]:
		v.add_child(DiagnosiAuto._testo(x[0], 14, DiagnosiAuto.TENUE))
		v.add_child(DiagnosiAuto._testo(x[1], 17))
	v.add_child(DiagnosiAuto._testo("In volt lasci la spina attaccata e tocchi i fili da dietro. In ohm la stacchi, a quadro spento.\n\nUn multimetro mostra una media: se il segnale balla veloce, guardalo con l'oscilloscopio.", 16, DiagnosiAuto.TENUE))


func _tocca_manopola(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var p := apparecchio.posizione_a(e.position)
		if p:
			gira(p)


func gira(p: String) -> void:
	modo = p
	_minimo = INF
	_massimo = -INF
	_fermo = false
	apparecchio.gira(p)
	leggi()


func _tasto(t: String) -> void:
	match t:
		"hold":
			_fermo = not _fermo
		"minmax":
			_minmax = not _minmax
			_minimo = INF
			_massimo = -INF
		"luce":
			_luce = not _luce
	apparecchio.accendi_tasto("hold", _fermo)
	apparecchio.accendi_tasto("minmax", _minmax)
	leggi()


# --- la misura ------------------------------------------------------------------------------------------------------

func leggi() -> void:
	if sensore:
		var p := puntali()
		spina.mostra(sensore, p[0], p[1])
	if modo == "OFF":
		valore = NAN
		avviso = "Gira la manopola. V⎓ per batteria e fusibili, Ω per fili e bobine staccati, V~ e Hz per i segnali che ballano."
	elif not _fermo:
		avviso = ""
		valore = NAN
		if modo == "A":
			_ampere()
		elif sensore != "":
			_da_sensore()
		else:
			_da_circuito()
		if not is_nan(valore):
			diagnosi.spendi("tester %s %s" % [modo, _dove()], Segnali.dati().minuti.multimetro)
			if is_finite(valore):
				_minimo = minf(_minimo, valore)
				_massimo = maxf(_massimo, valore)
	_messaggio.text = avviso if avviso else "%s: %s" % [_dove(), scritto()]
	_messaggio.add_theme_color_override("font_color", DiagnosiAuto.PIENO if avviso and modo != "OFF" else Color("e8edf2"))
	apparecchio.schermo.queue_redraw()


func _dove() -> String:
	if sensore != "":
		return "%s%s, %s" % [Segnali.punto(sensore).nome, _tra(), {"mar": "quadro acceso", "avvio": "in avviamento", "minimo": "al minimo", "alto": "a 3000 giri"}[_stato] if not modo in ["ohm", "bip"] else "spina staccata"]
	if modo == "A":
		return circuito.e[foglio.scelto].nome if foglio.scelto else ""
	return "Tra %s e %s" % [foglio.rosso, foglio.nero]


## ", tra A69 e A54": solo se i puntali li ha messi chi gioca.
func _tra() -> String:
	if not messi:
		return ""
	return ", tra %s e %s" % puntali().map(func(i: int) -> String: return "batteria −" if i == -2 else SchemaSensore.capo(Segnali.punto(sensore).fili[i]))


func _da_circuito() -> void:
	if foglio.rosso == "":
		avviso = "Tocca un filo dello schema: lì va il puntale rosso. Il nero sta sulla scocca (31), finché non lo sposti."
		return
	match modo:
		"V":
			valore = circuito.v(foglio.rosso, foglio.nero) if batteria else 0.0
		"V~":
			valore = 0.0
			if batteria and circuito.acceso and not circuito.e.A10.get("spento", false) and absf(circuito.v(foglio.rosso, foglio.nero)) > 5.0:
				valore = diagnosi.paziente.p.ondulazione
		"Hz":
			valore = 0.0
		"ohm", "bip":
			if _airbag(foglio.rosso) or _airbag(foglio.nero):
				avviso = "FERMO. Mai l'ohmmetro su un airbag: la sua piccola corrente può farlo scoppiare. Qui si usa solo lo scanner."
				return
			if batteria and absf(circuito.v(foglio.rosso, foglio.nero)) > 0.02:
				avviso = "C'è tensione tra i puntali: gli ohm sarebbero falsi. Prima chiave via e batteria staccata."
				return
			if batteria:
				avviso = "Stacca la batteria prima di misurare gli ohm: altri rami in tensione falsano la lettura."
				return
			valore = circuito.ohm(foglio.rosso, foglio.nero, Segnali.dati().ohm_veri)


func _airbag(n: String) -> bool:
	return n.begins_with("ag") or n == "ab" or n == "31F"


func _da_sensore() -> void:
	if modo in ["ohm", "bip"]:
		segnali.prepara(diagnosi.paziente, "fermo")
		var o := segnali.ohm_tra(sensore, puntali()[0], puntali()[1]) if messi else segnali.ohm(sensore)
		if o < 0.0:
			avviso = "Due avvolgimenti: gli ohm di fabbrica non li abbiamo trovati. Guardalo con l'oscilloscopio." if sensore == "minimo" else "Questo non si misura in ohm: dentro ha dell'elettronica. Volt o oscilloscopio."
			return
		valore = o
		return
	segnali.prepara(diagnosi.paziente, _stato)
	if _stato in ["minimo", "alto"] and not segnali.acceso:
		avviso = "Il motore non parte. Prova con «Motorino»."
		return
	var x := segnali.misura(sensore, 0.0, puntali()[0], puntali()[1])
	valore = {"V": x[0], "V~": x[1], "Hz": x[2]}[modo]


func _ampere() -> void:
	if sensore != "":
		avviso = "Ampere: si apre il circuito e si mette il tester in serie. Fallo sullo schema."
		return
	if foglio.scelto == "" or not circuito.ampere.has(foglio.scelto):
		avviso = "Ampere IN SERIE: tocca il simbolo di un pezzo e il multimetro prende il suo posto lungo il filo. Fino a 10 A."
		return
	if bruciato:
		avviso = "Il fusibile dentro il multimetro è bruciato. Ne prendi un altro: cinque minuti."
		diagnosi.spendi("fusibile tester %d" % Time.get_ticks_usec(), 5)
		bruciato = false
		return
	var x: float = absf(circuito.ampere[foglio.scelto]) if batteria else 0.0
	if x > FUSIBILE:
		bruciato = true
		avviso = "PAF. Qui passano %d ampere e la boccola ne regge 10: è saltato il fusibile del multimetro. Sopra i 10 A si usa la pinza." % roundi(x)
		return
	valore = x


# --- il display -----------------------------------------------------------------------------------------------------

## Quattro cifre, come un multimetro da 4000 punti.
static func cifre(x: float) -> Array:
	if is_inf(x):
		return ["OL", ""]
	var a := absf(x)
	var k := ""
	for s: Array in [[1e6, "M"], [1e3, "k"]]:
		if a >= s[0] * 0.99995 and a >= 4000.0:
			a /= s[0]
			k = s[1]
			break
	var dopo := 3 if a < 3.9995 else 2 if a < 39.995 else 1 if a < 399.95 else 0
	var t := ("%." + str(dopo) + "f") % a
	return [("-" if x < 0.0 and t.trim_prefix("0").replace("0", "").replace(".", "") else "") + t, k]


## Come lo si scrive sul quaderno.
func scritto() -> String:
	if is_nan(valore):
		return "-"
	if is_inf(valore):
		return "OL (interrotto)"
	var u: String = {"V": "V", "V~": "V alternati", "Hz": "Hz", "ohm": "ohm", "bip": "ohm", "A": "A"}[modo]
	var c := cifre(valore)
	return "%s %s%s" % [c[0].replace(".", ","), c[1], u] + (", suona" if modo == "bip" and valore < 30.0 else "")


func segna() -> void:
	if not is_nan(valore):
		diagnosi.annota("Multimetro. " + _dove(), scritto())
		_messaggio.text = "Segnato: %s, %s" % [_dove(), scritto()]


func _display() -> void:
	var s: Control = apparecchio.schermo
	var q := s.size
	s.draw_rect(Rect2(Vector2.ZERO, q), Color("b9d8c4") if _luce else Color("9aa593"))
	s.draw_rect(Rect2(Vector2.ZERO, Vector2(q.x, q.y * 0.05)), Color(0, 0, 0, 0.18))
	if modo == "OFF":
		return
	var nero := Color("141a14")
	var f := ThemeDB.fallback_font
	var piccolo := int(q.y * 0.17)
	var u: String = {"V": "V", "V~": "V~", "Hz": "Hz", "ohm": "Ω", "bip": "Ω", "A": "A"}[modo]
	var c := cifre(valore) if not is_nan(valore) else ["----", ""]
	s.draw_string(f, Vector2(q.x * 0.80, q.y * 0.62), c[1] + u, HORIZONTAL_ALIGNMENT_LEFT, -1, int(q.y * 0.24), nero)
	var segni := ["AUTO"] + (["HOLD"] if _fermo else []) + (["•))"] if modo == "bip" else []) + (["DC"] if modo in ["V", "A"] else [])
	s.draw_string(f, Vector2(q.x * 0.04, q.y * 0.19), "  ".join(segni), HORIZONTAL_ALIGNMENT_LEFT, -1, piccolo, nero)
	var t: String = c[0]
	var largo := q.x * 0.165
	var alto := q.y * 0.46
	var x := q.x * 0.77
	var virgola := false
	for i in range(t.length() - 1, -1, -1):
		if t[i] == ".":
			virgola = true
			continue
		x -= largo * 1.08
		if virgola:
			s.draw_rect(Rect2(x + largo * 1.0, q.y * 0.26 + alto - largo * 0.12, largo * 0.13, largo * 0.13), nero)
			virgola = false
		_cifra(s, t[i], Rect2(x, q.y * 0.26, largo * 0.86, alto), nero)
	# Barra a segmenti: quanto si e' vicini al fondo della portata.
	var a := absf(valore) if is_finite(valore) else 0.0
	var fondo := 4.0
	for p: float in PORTATE:
		fondo = p
		if a <= p:
			break
	for i in 41:
		var qui := Vector2(q.x * (0.05 + 0.021 * i), q.y * 0.88)
		var h := q.y * (0.05 if i % 10 else 0.08)
		s.draw_line(qui, qui - Vector2(0, h), Color(nero, 0.35), 1.0)
		if i <= a / fondo * 40.0 and a > 0.0:
			s.draw_line(qui, qui - Vector2(0, h), nero, q.x * 0.012)
	if _minmax and is_finite(_minimo):
		s.draw_string(f, Vector2(q.x * 0.42, q.y * 0.19), "min %s  max %s" % [cifre(_minimo)[0], cifre(_massimo)[0]], HORIZONTAL_ALIGNMENT_RIGHT, q.x * 0.55, int(q.y * 0.13), nero)


## Sette segmenti: alto, su sinistra, su destra, mezzo, giu' sinistra, giu' destra, basso.
static func _cifra(s: Control, c: String, r: Rect2, colore: Color) -> void:
	var b: int = {"0": 119, "1": 36, "2": 93, "3": 109, "4": 46, "5": 107, "6": 123, "7": 37, "8": 127, "9": 111, "-": 8, "L": 82, "O": 119}.get(c, 0)
	var g := r.size.x * 0.17
	var x0 := r.position.x
	var x1 := r.end.x
	var y0 := r.position.y
	var ym := r.get_center().y
	var y1 := r.end.y
	var a := g * 0.6
	var tratti := [[Vector2(x0 + a, y0), Vector2(x1 - a, y0)], [Vector2(x0, y0 + a), Vector2(x0, ym - a)], [Vector2(x1, y0 + a), Vector2(x1, ym - a)], [Vector2(x0 + a, ym), Vector2(x1 - a, ym)], [Vector2(x0, ym + a), Vector2(x0, y1 - a)], [Vector2(x1, ym + a), Vector2(x1, y1 - a)], [Vector2(x0 + a, y1), Vector2(x1 - a, y1)]]
	for i in 7:
		var pieno := b & (1 << i) != 0
		s.draw_line(tratti[i][0], tratti[i][1], colore if pieno else Color(colore, 0.045), g, true)
