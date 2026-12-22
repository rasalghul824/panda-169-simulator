extends Node3D
## Banco di prova: osserva un pezzo, cambia variante e misuralo.

const COLORI := [Color("6fcf97"), Color("f2c94c"), Color("ff7b72")]
const ID := "disco_freno_ant"

var parte: Parte
var variante := "nuovo"
var pezzo: Node3D
var rotazione := Vector2(0.75, 0.5)
var distanza := 0.44

@onready var perno: Node3D = $Perno
@onready var camera: Camera3D = $Perno/Camera
@onready var esito: Label = %Esito


func _ready() -> void:
	parte = Parte.carica(ID)
	%Titolo.text = parte.dati.nome
	%Info.text = "%s\nCodice OEM %s\n\nDiametro  %.0f mm\nSpessore nuovo  %s mm\nSpessore minimo  %s mm\nAltezza  %.0f mm\nFori  4 x %.0f mm\nMateriale  %s\n\nQuote da verificare: %d su %d" % [
		parte.dati.veicolo, parte.dati.codici.oem[0], parte.quota("diametro_esterno"),
		italiano("%.1f", parte.quota("spessore_nuovo")), italiano("%.1f", parte.quota("spessore_minimo")), parte.quota("altezza_totale"),
		parte.quota("interasse_fori"), parte.dati.materiale.nome,
		parte.da_verificare().size(), parte.dati.quote.size()]
	%Nuovo.pressed.connect(mostra.bind("nuovo"))
	%Usurato.pressed.connect(mostra.bind("usurato"))
	%Misura.pressed.connect(misura)
	mostra(variante)
	_aggiorna_camera()
	_foto_da_riga_di_comando()


func mostra(nome: String) -> void:
	variante = nome
	if pezzo:
		pezzo.queue_free()
	pezzo = parte.modello(nome)
	pezzo.position.y = -parte.quota("altezza_totale") * 0.0005
	$Supporto.add_child(pezzo)
	esito.text = "Misura lo spessore della pista con il micrometro."
	esito.modulate = Color.WHITE


func misura() -> void:
	var mm: float = parte.dati.varianti[variante].spessore
	var d := DiagnosiFreni.spessore_disco(mm, parte.quota("spessore_nuovo"), parte.quota("spessore_minimo"))
	esito.text = "Micrometro: %s mm\n%s" % [italiano("%.2f", mm), d.testo]
	esito.modulate = COLORI[d.esito]


## Numero con la virgola decimale.
func italiano(formato: String, valore: float) -> String:
	return (formato % valore).replace(".", ",")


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
	distanza = clampf(distanza, 0.16, 1.2)
	perno.rotation = Vector3(-rotazione.y, rotazione.x, 0)
	camera.position = Vector3(0, 0, distanza)


## Uso: godot --path game -- --foto=/tmp/a.png --variante=usurato --misura
func _foto_da_riga_di_comando() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			file = a.trim_prefix("--foto=")
		elif a.begins_with("--variante="):
			mostra(a.trim_prefix("--variante="))
		elif a == "--misura":
			misura()
	if file:
		for i in 12:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(file)
		get_tree().quit()
