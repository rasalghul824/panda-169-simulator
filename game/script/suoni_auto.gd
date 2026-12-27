class_name SuoniAuto
extends Node
## Fa sentire l'auto: quali suoni, quanto forti e quanto veloci secondo giri, velocita', guasto e posto da cui si ascolta.
## Le regole sono in res://dati/suoni.json, i file li calcola strumenti/suoni.py. `livelli` non ha bisogno di altoparlanti: e' quello che si prova.

const FILE := "res://dati/suoni.json"
const FERMO := {"motore": 0, "giri": 0.0, "kmh": 0.0, "freddo": 0, "frizione": 0, "freno": 0, "sterzo": 0, "buche": 0, "dove": "abitacolo"}
const MOTORE := {"abitacolo": 0.42, "cofano": 0.9, "sotto": 0.65, "ruota_dx": 0.32, "ruota_sx": 0.3, "dietro": 0.6}
const CANALE := "Auto"

static var _dati := {}
static var _file := {}

var paziente: Paziente
var stato := FERMO.duplicate()
var parte := false          ## Il motore si avvia davvero, con questo guasto?
var minimo := 820.0         ## I giri a cui sta da solo.
var sta_avviando := 0.0     ## Secondi che mancano perche' il motore parta.
var _voci := {}             ## file -> AudioStreamPlayer
var _colpo: AudioStreamPlayer
var _tempo := 0.0


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _dati


static func suono(nome: String, gira := false) -> AudioStreamOggVorbis:
	var k := nome + ("*" if gira else "")
	if not _file.has(k):
		var s: AudioStreamOggVorbis = load("res://suoni/%s.ogg" % nome)
		if gira:
			s = s.duplicate()
			s.loop = true
		_file[k] = s
	return _file[k]


func _init() -> void:
	name = "Suoni"


func _ready() -> void:
	if AudioServer.get_bus_index(CANALE) < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, CANALE)
	_colpo = AudioStreamPlayer.new()
	_colpo.bus = CANALE
	add_child(_colpo)


## Un'altra auto sul ponte: motore spento, tutto fermo.
func nuovo(p: Paziente) -> void:
	paziente = p
	stato = FERMO.duplicate()
	sta_avviando = 0.0
	p.metti("minimo")
	parte = p.acceso
	minimo = p.motore().giri if parte else 0.0
	p.metti("fermo")
	taci()


func taci() -> void:
	for n: AudioStreamPlayer in _voci.values():
		n.stop()
	if _colpo:
		_colpo.stop()


# --- che cosa si sente ----------------------------------------------------------------------------------------------

## I giri veri: con l'aria falsa o il motore ruvido il minimo non sta fermo. `t` in secondi.
static func giri_ora(p: Paziente, giri: float, t: float) -> float:
	if giri > 1500.0:
		return giri
	var balla: float = 0.09 if p.p.aria > 8.0 else 0.03 if p.p.aria > 0.0 or p.p.denti else 0.0
	return giri * (1.0 + balla * sin(t * 2.6) + balla * 0.4 * sin(t * 7.1))


## {suono: [volume, passo]}. Il passo e' quanto piu' veloce del file.
static func livelli(p: Paziente, s: Dictionary, t := 0.0) -> Dictionary:
	var out := {}
	var giri: float = giri_ora(p, s.giri, t) if s.motore else 0.0
	var kmh: float = s.kmh
	var dentro: bool = s.dove == "abitacolo"
	if giri > 100.0:
		var morti := p.mancano().size()
		var coda := "" if morti == 0 else "_tre" if morti == 1 else "_due"
		var alto := smoothstep(1300.0, 2100.0, giri)
		var v: float = MOTORE[s.dove]
		var basso: String = "minimo" + (coda if coda else "_ruvido" if p.p.denti or p.p.attuatore_bloccato else "")
		if alto < 1.0:
			out[basso] = [v * (1.0 - alto), giri / 820.0]
		if alto > 0.0:
			out["alto" + coda] = [v * alto * (0.55 + 0.45 * minf(giri / 3000.0, 1.3)), giri / 3000.0]
	if dentro and kmh > 1.0:
		out["rotolamento"] = [0.75 * pow(kmh / 60.0, 0.8), clampf(0.7 + kmh / 200.0, 0.7, 1.4)]
		if kmh > 50.0:
			out["vento"] = [0.9 * pow((kmh - 50.0) / 60.0, 1.3), 0.9 + kmh / 700.0]
		if s.buche and kmh > 4.0:
			out["strada_rotta"] = [0.7, clampf(0.75 + kmh / 120.0, 0.8, 1.3)]
	for r: Dictionary in dati().regole:
		if not r.guasti.any(p.ha):
			continue
		var ora := {"giri": giri, "kmh": kmh, "freddo": s.freddo, "frizione": s.frizione, "freno": s.freno, "sterzo": s.sterzo, "buche": s.buche}
		var c: Dictionary = r.get("con", {})
		if c.keys().any(func(k: String) -> bool: return ora[k] < c[k][0] or ora[k] > c[k][1]):
			continue
		var v: float = r.volume * r.dove.get(s.dove, 0.0) * r.get("sterzo", {}).get(str(int(s.sterzo)), 1.0)
		var passo := 1.0
		if r.has("segue"):
			passo = clampf(ora[r.segue] / r.base, 0.25, 4.0)
			v *= clampf(pow(passo, r.get("cresce", 0.35)), 0.3, 1.8)
		elif c.has("buche"):
			passo = clampf(0.75 + kmh / 120.0, 0.8, 1.3)  # va con la strada rotta: e' lei che batte
		if v > 0.01:
			out[r.suono] = [minf(v, 1.6), passo]
	return out


## Che cosa succede girando la chiave: [suono, il motore resta acceso].
static func avviamento(p: Paziente) -> Array:
	var dice := p.prova("avviamento")
	if "velocissimo" in dice:
		return ["gira_a_vuoto", false]
	if "non parte" in dice.to_lower():
		return ["non_parte", false]
	if "non ce la fa" in dice:
		return ["non_ce_la_fa", false]
	return ["avvia" if dice == "Parte subito" else "avvia_lungo", true]


## Le marce che grattano con questo guasto.
static func grattano(p: Paziente) -> Array:
	var out := []
	for k: String in dati().marce:
		if p.ha(k):
			out.append_array(dati().marce[k].map(func(x: float) -> int: return int(x)))
	return out


# --- suonare --------------------------------------------------------------------------------------------------------

func colpo(nome: String) -> float:
	_colpo.stream = suono(nome)
	_colpo.play()
	return _colpo.stream.get_length()


## Gira la chiave. Restituisce quanto dura il rumore.
func avvia() -> float:
	spegni()
	var a := avviamento(paziente)
	var dura := colpo(a[0])
	if a[1] and parte:
		sta_avviando = dura - 0.45
	return dura


func spegni() -> void:
	stato.motore = 0
	stato.giri = 0.0
	sta_avviando = 0.0


func accendi() -> void:
	sta_avviando = 0.0
	if parte:
		stato.motore = 1
		stato.giri = maxf(stato.giri, minimo)


func _process(d: float) -> void:
	if paziente == null:
		return
	_tempo += d
	if sta_avviando > 0.0:
		sta_avviando -= d
		if sta_avviando <= 0.0:
			accendi()
	var ora := livelli(paziente, stato, _tempo)
	for k: String in ora:
		if not _voci.has(k):
			var n := AudioStreamPlayer.new()
			n.stream = suono(k, true)
			n.bus = CANALE
			n.volume_db = -60.0
			add_child(n)
			_voci[k] = n
	for k: String in _voci:
		var n: AudioStreamPlayer = _voci[k]
		var v: float = ora[k][0] if ora.has(k) else 0.0
		var era := db_to_linear(n.volume_db)
		var va := move_toward(era, v, d * 5.0)  # mai di scatto: farebbe un clic
		if va < 0.003:
			if n.playing:
				n.stop()
			n.volume_db = -60.0
			continue
		n.volume_db = linear_to_db(va)
		if ora.has(k):
			n.pitch_scale = clampf(ora[k][1], 0.2, 4.0)
		if not n.playing:
			n.play()
