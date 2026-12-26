class_name Ascolto
extends VBoxContainer
## Pagina «Ascolta» della Diagnosi: si accende, si cambia una cosa alla volta (giri, velocita', sterzo, freno, posto) e si sente che cosa segue che cosa.
## In alto l'onda di quello che esce dall'altoparlante: un colpo che manca si vede anche col telefono muto.

const SECONDI := 2.4
const PUNTI := 360

var d: DiagnosiAuto
var suoni := SuoniAuto.new()
var fatti := {}              ## avvia, pompa, marce, parti: gia' ascoltati su quest'auto.
var _onda := Control.new()
var _picchi := PackedFloat32Array()
var _qui := 0
var _presa: AudioEffectCapture
var _resto := Vector2(0, 0)
var _conta := 0
var _scelte: VBoxContainer
var _dice: Label
var _marcia := 0
var _fra := 0.0


func _init(diagnosi: DiagnosiAuto) -> void:
	d = diagnosi
	name = "Ascolto"
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 8)
	_picchi.resize(PUNTI)
	add_child(suoni)
	_onda.custom_minimum_size.y = 110
	_onda.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_onda.clip_contents = true
	_onda.draw.connect(_disegna)
	add_child(_onda)
	_dice = DiagnosiAuto._testo("", 17)
	add_child(_dice)
	_scelte = VBoxContainer.new()
	_scelte.add_theme_constant_override("separation", 8)
	add_child(_scelte)


func _ready() -> void:
	var b := AudioServer.get_bus_index(SuoniAuto.CANALE)
	for i in AudioServer.get_bus_effect_count(b):
		if AudioServer.get_bus_effect(b, i) is AudioEffectCapture:
			_presa = AudioServer.get_bus_effect(b, i)
	if _presa == null:
		_presa = AudioEffectCapture.new()
		_presa.buffer_length = 0.3
		AudioServer.add_bus_effect(b, _presa)


func nuovo() -> void:
	suoni.nuovo(d.paziente)
	fatti = {}
	_marcia = 0
	scrivi()


## Mette l'auto come vuole una prova: {dove, giri: 1 = al minimo, kmh, freddo...} oppure {fai}.
func prepara(x: Dictionary) -> void:
	if x.has("fai"):
		fai(x.fai)
		return
	suoni.stato = SuoniAuto.FERMO.duplicate()
	for k: String in x:
		if k != "giri":
			suoni.stato[k] = x[k] if k == "dove" else float(x[k]) if k == "kmh" else int(x[k])
	suoni.spegni()
	if x.has("giri"):
		suoni.accendi()
		if x.giri > 1 and suoni.parte:
			suoni.stato.giri = maxf(x.giri, suoni.minimo)
	d.spendi("ascolto", 5)
	scrivi()


func metti(cosa: String, valore: Variant) -> void:
	suoni.stato[cosa] = valore
	d.spendi("ascolto", 5)
	scrivi()


## Le cose che si fanno una volta: girare la chiave, partire, passare le marce.
func fai(che: String) -> void:
	d.spendi("ascolto", 5)
	fatti[che] = true
	match che:
		"avvia":
			suoni.avvia()
		"pompa":
			suoni.spegni()
			if d.paziente.prova("pompa").begins_with("Ronza"):
				suoni.colpo("pompa")
		"parti":
			if suoni.parte:
				suoni.spegni()
				suoni.colpo("parti_supporto" if d.paziente.guasto.get("id", "") == "supporto_motore" else "parti")
		"marce":
			suoni.spegni()
			suoni.stato.kmh = 0.0
			_marcia = 1
			_fra = 0.0
	scrivi()


func _process(t: float) -> void:
	if _marcia:
		_fra -= t
		if _fra <= 0.0:
			if _marcia > 5:
				_marcia = 0
			else:
				suoni.colpo("grattata" if _marcia in SuoniAuto.grattano(d.paziente) else "innesto")
				_dice.text = "Innesti la %d..." % _marcia
				_fra = 1.4
				_marcia += 1
	if suoni.sta_avviando > 0.0 and suoni.sta_avviando <= t * 1.5:
		scrivi.call_deferred()
	_leggi()


## Quello che esce adesso: per ogni quarantesimo di schermo il picco.
func _leggi() -> void:
	if _presa == null:
		return
	var n := _presa.get_frames_available()
	if n <= 0:
		return
	var per := maxi(1, int(AudioServer.get_mix_rate() * SECONDI / PUNTI))
	for v in _presa.get_buffer(n):
		_resto.x = maxf(_resto.x, absf(v.x))
		_conta += 1
		if _conta >= per:
			_picchi[_qui] = _resto.x
			_qui = (_qui + 1) % PUNTI
			_resto.x = 0.0
			_conta = 0
	_onda.queue_redraw()


func _disegna() -> void:
	var s := _onda.size
	_onda.draw_rect(Rect2(Vector2.ZERO, s), DiagnosiAuto.RIQUADRO)
	var passo := s.x / PUNTI
	for i in PUNTI:
		var h := minf(_picchi[(_qui + i) % PUNTI] * 1.3, 1.0) * s.y * 0.48 + 0.5
		_onda.draw_rect(Rect2(i * passo, s.y / 2.0 - h, maxf(passo - 0.5, 1.0), h * 2.0), DiagnosiAuto.PIENO)


# --- comandi --------------------------------------------------------------------------------------------------------

func _fila() -> HBoxContainer:
	var f := HBoxContainer.new()
	f.add_theme_constant_override("separation", 8)
	_scelte.add_child(f)
	return f


func _tasto(dove: Container, t: String, quando: Callable, scelto := false) -> Button:
	var b := DiagnosiAuto._bottone(t, quando, 44)
	b.add_theme_font_size_override("font_size", 17)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	if scelto:
		b.add_theme_stylebox_override("normal", DiagnosiAuto._stile(DiagnosiAuto.BUONO.darkened(0.5), 6, 6))
	dove.add_child(b)
	return b


func _cursore(nome: String, chiave: String, da: float, a: float, passo: float, unita: String) -> void:
	var f := _fila()
	var l := DiagnosiAuto._testo(nome, 17)
	l.custom_minimum_size.x = 170
	l.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	f.add_child(l)
	var s := HSlider.new()
	s.min_value = da
	s.max_value = a
	s.step = passo
	s.set_value_no_signal(suoni.stato[chiave])
	s.custom_minimum_size = Vector2(200, 44)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.focus_mode = Control.FOCUS_NONE
	for n in ["grabber", "grabber_highlight"]:
		s.add_theme_icon_override(n, ScuolaTeoria._pomello())
	f.add_child(s)
	var q := DiagnosiAuto._testo("%d %s" % [roundi(suoni.stato[chiave]), unita], 18, DiagnosiAuto.PIENO)
	q.custom_minimum_size.x = 110
	q.size_flags_horizontal = Control.SIZE_SHRINK_END
	f.add_child(q)
	s.value_changed.connect(func(x: float) -> void:
		var prima: float = suoni.stato[chiave]
		suoni.stato[chiave] = x
		q.text = "%d %s" % [roundi(x), unita]
		d.spendi("ascolto", 5)
		if chiave == "kmh" and (prima > 0.0) != (x > 0.0):
			_racconta())


func scrivi() -> void:
	for n in _scelte.get_children():
		_scelte.remove_child(n)
		n.queue_free()
	var s := suoni.stato
	var f := _fila()
	_tasto(f, "Spegni" if s.motore else "Avvia", func() -> void:
		if s.motore:
			suoni.spegni()
			scrivi()
		else:
			fai("avvia"), s.motore)
	_tasto(f, "Pompa in MAR", fai.bind("pompa"))
	_tasto(f, "Parti da fermo", fai.bind("parti"))
	_tasto(f, "Passa le marce", fai.bind("marce"))
	f = _fila()
	for k: String in SuoniAuto.dati().posti:
		_tasto(f, SuoniAuto.dati().posti[k], metti.bind("dove", k), s.dove == k)
	if s.motore:
		_cursore("Giri del motore", "giri", floorf(suoni.minimo / 10.0) * 10.0, 4000.0, 10.0, "giri")
	_cursore("Velocità", "kmh", 0.0, 110.0, 1.0, "km/h")
	f = _fila()
	for x: Array in [[-1, "Sterza a sinistra"], [0, "Dritto"], [1, "Sterza a destra"]]:
		_tasto(f, x[1], metti.bind("sterzo", x[0]), int(s.sterzo) == x[0])
	f = _fila()
	for x: Array in [["frizione", "Frizione giù"], ["freno", "Frena"], ["buche", "Strada rotta"], ["freddo", "Motore freddo"]]:
		_tasto(f, x[1], metti.bind(x[0], 0 if s[x[0]] else 1), s[x[0]] == 1)
	_racconta()


func _racconta() -> void:
	var s := suoni.stato
	var t := ""
	if AudioServer.is_bus_mute(0):
		t = "I suoni sono spenti: accendili in Opzioni. "
	if not suoni.parte and fatti.has("avvia"):
		t += "Il motore non parte. "
	if s.dove != "abitacolo":
		t += "Auto sul ponte: giri le ruote e avvicini l'orecchio. Niente strada, niente buche."
	elif s.kmh > 0.0 and s.motore:
		t += "Strada chiusa, in folle: giri e velocità li cambi separati, così capisci chi segue il rumore."
	elif s.kmh > 0.0:
		t += "In discesa, motore spento: resta solo quello che fanno le ruote."
	else:
		t += "Cambia UNA cosa alla volta e ascolta che cosa cambia. Suoni ricostruiti: il ritmo è vero, il timbro è una somiglianza."
	_dice.text = t
