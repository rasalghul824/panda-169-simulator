class_name Prestazioni
extends Node
## Tiene il gioco fluido e fresco sul telefono. Misura quanto ci mette la scheda grafica e regola la finezza del 3D (i testi restano nitidi),
## usa le forme semplificate dei pezzi lontani, non ridisegna quando niente si muove, butta i materiali delle viste chiuse.
## Sul PC con la grafica completa non tocca nulla.

const LENTO := 24.0        ## ms: piu' di cosi' si scende.
const VELOCE := 13.0       ## ms: meno di cosi' si risale.
const MINIMO := 0.5
const RIGHE := 900.0       ## Righe da cui si parte: su uno schermo piu' fitto non si vede la differenza.
const FORME := 2.5         ## px di errore ammesso nelle forme semplificate.
const SVEGLIO := 3.0       ## s: dopo un tocco o una vista nuova si ridisegna sempre, cosi' luci e riflessi finiscono di arrivare. Poi solo se cambia qualcosa.
const TEXTURE := 400       ## MB: oltre, si dimenticano i materiali delle altre viste.

var attive := false
var finezza := 1.0
var visore: Node3D
var _sveglio := SVEGLIO
var _vista := 0
var _somma := 0.0
var _conto := 0
var _buoni := 0


static func servono() -> bool:
	return OS.has_feature("mobile") or Officina.motore_semplice()


func _ready() -> void:
	attive = servono()
	set_process(attive)
	set_process_input(attive)
	if not attive:
		return
	OS.low_processor_usage_mode_sleep_usec = 4000
	Engine.max_fps = 60
	var v := get_viewport()
	v.mesh_lod_threshold = FORME
	RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
	finezza = clampf(snappedf(RIGHE / maxf(get_window().size.y, 1.0), 0.05), MINIMO, 1.0)


func _input(_evento: InputEvent) -> void:
	_sveglio = SVEGLIO


func _process(delta: float) -> void:
	var v := get_viewport()
	var ora: int = visore.contenuto.get_instance_id() if visore and is_instance_valid(visore.contenuto) else 0
	_sveglio = SVEGLIO if ora != _vista else maxf(0.0, _sveglio - delta)
	_vista = ora
	OS.low_processor_usage_mode = _sveglio <= 0.0
	if not is_equal_approx(v.scaling_3d_scale, finezza):  # il Visore la rimette a 1 a ogni vista
		v.scaling_3d_scale = finezza
	if v.disable_3d or _sveglio <= 0.0:
		return
	var ms := RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid())
	if ms <= 0.0:
		ms = delta * 1000.0  # questa scheda non si lascia misurare
	if ms < 150.0:  # il caricamento di una vista non conta
		misura(ms)


## Media su mezzo secondo di fotogrammi. Scende subito, risale solo se va bene per un po': niente altalena.
func misura(ms: float) -> void:
	_somma += ms
	_conto += 1
	if _conto < 30:
		return
	var media := _somma / _conto
	_somma = 0.0
	_conto = 0
	if media > LENTO:
		finezza = maxf(MINIMO, snappedf(finezza - (0.2 if media > LENTO * 1.8 else 0.1), 0.05))
		_buoni = 0
	elif media < VELOCE and finezza < 1.0:
		_buoni += 1
		if _buoni >= 8:
			_buoni = 0
			finezza = minf(1.0, snappedf(finezza + 0.05, 0.05))
	else:
		_buoni = 0


## Prima di aprire una vista pesante.
func alleggerisci() -> void:
	if attive and RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20 > TEXTURE:
		LibreriaMateriali._pronti.clear()  # si rifanno da soli quando servono
