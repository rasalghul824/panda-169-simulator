extends Node3D
## Banco di prova: osserva i pezzi, cambia stato, misurali e montali insieme.

const COLORI := [Color("6fcf97"), Color("f2c94c"), Color("ff7b72")]
const DISTANZE := {"disco_freno_ant": 0.44, "pastiglia_freno_ant": 0.23, "montati": 0.42}
const ANGOLI := {"disco_freno_ant": Vector2(0.75, 0.5), "pastiglia_freno_ant": Vector2(0.45, 0.85), "montati": Vector2(2.55, 0.3)}

var vista := ""
var parte: Parte
var variante := ""
var contenuto: Node3D
var rotazione := Vector2.ZERO
var distanza := 0.44

@onready var perno: Node3D = $Perno
@onready var camera: Camera3D = $Perno/Camera
@onready var esito: Label = %Esito


func _ready() -> void:
	%VistaDisco.pressed.connect(apri.bind("disco_freno_ant"))
	%VistaPastiglia.pressed.connect(apri.bind("pastiglia_freno_ant"))
	%VistaMontati.pressed.connect(apri.bind("montati"))
	%Azione.pressed.connect(_azione)
	apri("disco_freno_ant")
	_foto_da_riga_di_comando()


func apri(nome: String) -> void:
	vista = nome
	distanza = DISTANZE[nome]
	rotazione = ANGOLI[nome]
	_aggiorna_camera()
	%VistaDisco.button_pressed = nome == "disco_freno_ant"
	%VistaPastiglia.button_pressed = nome == "pastiglia_freno_ant"
	%VistaMontati.button_pressed = nome == "montati"
	if nome == "montati":
		parte = null
		%Titolo.text = "Freno anteriore"
		%Info.text = "Disco e pastiglie a contatto, come in frenata.\n\nLe due pastiglie sono uguali: quella esterna è girata verso il disco.\n\nLa pinza che le tiene in sede arriverà con il prossimo componente."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	parte = Parte.carica(nome)
	%Titolo.text = parte.dati.nome
	var righe := ["%s" % parte.dati.veicolo, "Codice OEM %s" % parte.dati.codici.oem[0], ""]
	for r in parte.dati.mostra:
		righe.append("%s  %s mm" % [r[0], italiano("%.1f", parte.quota(r[1]))])
	righe += ["", "Quote da verificare: %d su %d" % [parte.da_verificare().size(), parte.dati.quote.size()]]
	%Info.text = "\n".join(righe)
	var etichette := {}
	for v in parte.dati.varianti:
		etichette[v] = parte.dati.varianti[v].etichetta
	_pulsanti(etichette)
	mostra(parte.dati.varianti.keys()[0])


func mostra(nome: String) -> void:
	variante = nome
	for b in %Varianti.get_children():
		b.button_pressed = b.get_meta("variante") == nome
	if contenuto:
		$Supporto.remove_child(contenuto)
		contenuto.queue_free()
	esito.modulate = Color.WHITE
	if vista == "montati":
		var freno := FrenoAnteriore.new()
		if nome == "nuovi":
			freno.monta("nuovo", "nuova")
		else:
			freno.monta("usurato", "usurata")
		contenuto = freno
		%Azione.text = "Scosta le pastiglie"
		esito.text = ""
	else:
		contenuto = parte.modello(nome)
		%Azione.text = "Misura con il %s" % parte.dati.controllo.strumento
		esito.text = parte.dati.controllo.invito
	$Supporto.add_child(contenuto)
	_centra()


func _azione() -> void:
	if vista == "montati":
		var apri_pastiglie: bool = contenuto.scostamento < 0.5
		%Azione.text = "Riaccosta le pastiglie" if apri_pastiglie else "Scosta le pastiglie"
		create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(contenuto, "scostamento", 1.0 if apri_pastiglie else 0.0, 0.6)
		return
	var r := parte.controlla(variante)
	esito.text = "%s: %s mm\n%s" % [parte.dati.controllo.cosa, italiano("%.2f", r.misura), r.testo]
	esito.modulate = COLORI[r.esito]


func _pulsanti(etichette: Dictionary) -> void:
	for b in %Varianti.get_children():
		%Varianti.remove_child(b)
		b.queue_free()
	for v in etichette:
		var b := Button.new()
		b.text = etichette[v]
		b.toggle_mode = true
		b.set_meta("variante", v)
		b.custom_minimum_size.y = 52
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 18)
		b.pressed.connect(mostra.bind(v))
		%Varianti.add_child(b)


## Numero con la virgola decimale.
func italiano(formato: String, valore: float) -> String:
	return (formato % valore).replace(".", ",")


## Mette il centro dell'ingombro nel punto osservato.
func _centra() -> void:
	var tutto := AABB()
	var primo := true
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		var a := contenuto.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		tutto = a if primo else tutto.merge(a)
		primo = false
	contenuto.position = -tutto.get_center()


func _unhandled_input(evento: InputEvent) -> void:
	if evento is InputEventMouseMotion and evento.button_mask & MOUSE_BUTTON_MASK_LEFT:
		rotazione += Vector2(-evento.relative.x, evento.relative.y) * 0.008
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_UP:
		distanza *= 0.92
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		distanza *= 1.08
	elif evento is InputEventMagnifyGesture:
		distanza /= evento.factor
	else:
		return
	_aggiorna_camera()


func _aggiorna_camera() -> void:
	rotazione.y = clampf(rotazione.y, -1.5, 1.5)
	distanza = clampf(distanza, 0.1, 1.2)
	perno.rotation = Vector3(-rotazione.y, rotazione.x, 0)
	camera.position = Vector3(0, 0, distanza)
	camera.h_offset = -distanza * 0.193  # lascia libero il pannello a sinistra


## Uso: godot --path game -- --foto=/tmp/a.png --vista=pastiglia_freno_ant --variante=usurata --azione
func _foto_da_riga_di_comando() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			file = a.trim_prefix("--foto=")
		elif a.begins_with("--vista="):
			apri(a.trim_prefix("--vista="))
		elif a.begins_with("--variante="):
			mostra(a.trim_prefix("--variante="))
		elif a == "--azione":
			_azione()
	if file:
		await get_tree().create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(file)
		get_tree().quit()
