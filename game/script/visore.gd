extends Node3D
## Banco di prova: osserva i pezzi, cambia stato, misurali e montali insieme.

const COLORI := [Color("6fcf97"), Color("f2c94c"), Color("ff7b72")]
const PEZZI := {
	"disco_freno_ant": ["Disco", 0.44, Vector2(0.75, 0.5)],
	"pastiglia_freno_ant": ["Pastiglia", 0.23, Vector2(0.45, 0.85)],
	"pinza_freno_ant": ["Pinza", 0.32, Vector2(0.5, 0.7)],
	"pistoncino_freno_ant": ["Pistoncino", 0.15, Vector2(0.6, 0.5)],
	"perno_guida_pinza_ant": ["Perno guida", 0.19, Vector2(0.6, 0.35)],
	"supporto_pinza_ant": ["Supporto", 0.33, Vector2(0.45, 0.8)],
	"vite_supporto_ant": ["Vite", 0.1, Vector2(0.6, -0.4)],
	"perno_inferiore_pinza_ant": ["Perno inf.", 0.12, Vector2(0.6, 0.35)],
	"coppiglia_pinza_ant": ["Coppiglia", 0.1, Vector2(0.3, 1.1)],
	"tubo_freno_ant": ["Tubo", 0.68, Vector2(1.1, 0.25)],
	"raccordo_tubo_freno_ant": ["Raccordo", 0.15, Vector2(0.6, 0.35)],
	"mozzo_ant": ["Mozzo", 0.23, Vector2(0.6, 0.6)],
	"cuscinetto_ruota_ant": ["Cuscinetto", 0.15, Vector2(0.6, 0.6)],
	"vite_spina_disco_ant": ["Vite spina", 0.1, Vector2(0.6, 0.35)],
	"vite_disco_ant": ["Vite disco", 0.07, Vector2(0.6, 0.35)],
	"cerchio_ant": ["Cerchio", 0.62, Vector2(0.4, 0.8)],
	"pneumatico_ant": ["Gomma", 0.95, Vector2(0.55, 0.55)],
	"bullone_ruota": ["Bullone", 0.13, Vector2(0.6, 0.35)],
	"montante_ant": ["Montante", 0.48, Vector2(2.6, 0.6)],
	"anello_cuscinetto_ant": ["Anello", 0.15, Vector2(0.6, 0.8)],
	"ammortizzatore_ant": ["Ammortizz.", 0.85, Vector2(0.7, 0.3)],
	"bullone_montante_ant": ["Bull. mont.", 0.13, Vector2(0.6, 0.35)],
	"dado_montante_ant": ["Dado mont.", 0.06, Vector2(0.6, 0.6)],
	"montati": ["Montati", 0.76, Vector2(0.55, 0.2)],
}
## Sequenza di smontaggio: testo del pulsante, proprieta' animata, valore finale, spiegazione.
const PASSI := [
	["Svita i bulloni", "bulloni_tolti", 1.0, "Ruota montata. Allenta di un giro con la ruota ancora a terra, poi alza l'auto sui cavalletti. Chiave 17, in croce."],
	["Togli la ruota", "ruota_tolta", 1.0, "Tieni la ruota mentre togli l'ultimo bullone: la spina la guida, ma non la regge."],
	["Togli la coppiglia", "coppiglia_tolta", 1.0, "Ruota via. Sporgenza pistoncino: %s mm. Per la coppiglia serve una pinza a becchi tondi."],
	["Sfila il perno", "perno_tolto", 1.0, "Coppiglia tolta: conservala. Ora il perno esce verso l'interno, con cacciaspine e martello."],
	["Apri la pinza", "apertura", 1.0, "Niente la blocca più: ruota verso l'alto sul perno di guida."],
	["Estrai le pastiglie", "scostamento", 1.0, "Da ora non premere il pedale: il pistoncino può uscire."],
	["Svita il supporto", "viti_tolte", 1.0, "Per le sole pastiglie basta così. Per il disco si toglie anche il supporto: due viti, chiave 18."],
	["Sgancia il tubo", "tubo_sganciato", 1.0, "Sfila il gommino dalla staffa dell'ammortizzatore: se resta lì, spostando la pinza il tubo tira."],
	["Togli il supporto", "supporto_tolto", 1.0, "Il tubo resta collegato: lega la pinza con un filo, non deve pendere dal tubo."],
	["Svita il disco", "viti_disco_tolte", 1.0, "Pinza legata, tubo senza tensione. Ora le due viti del disco: chiave 12, e una ha la spina che guida il cerchio."],
	["Sfila il disco", "disco_tolto", 1.0, "Se è incollato dalla ruggine, colpi di mazzuolo di gomma sulla campana."],
	["Svita il montante", "bulloni_montante_tolti", 1.0, "Spazzola e sbloccante, poi due bulloni: 15 sulla testa, 17 sul dado. Il disco poteva anche restare."],
	["Togli l'ammortizz.", "ammortizzatore_tolto", 1.0, "Mai il dado centrale in alto: la molla è compressa! Si svita quello che fissa il supporto alla scocca. Lega il montante."],
	["Rimonta l'ammortizz.", "ammortizzatore_tolto", 0.0, "La linguetta del montante va tra le due ali della staffa. Si cambiano sempre in coppia, destro e sinistro."],
	["Avvita il montante", "bulloni_montante_tolti", 0.0, "Infila i bulloni a mano, poi dinamometrica: 75 Nm, da confermare. Alla fine controlla la convergenza."],
	["Rimonta il disco", "disco_tolto", 0.0, "Mozzo scoperto. Spazzola la faccia: con la ruggine il disco appoggia storto e il pedale vibra."],
	["Avvita il disco", "viti_disco_tolte", 0.0, "Poca coppia: le fonti danno da 8 a 12 Nm, da confermare sul manuale."],
	["Rimonta il supporto", "supporto_tolto", 0.0, "Disco sgrassato con pulitore freni. Pulisci anche le guide del supporto."],
	["Aggancia il tubo", "tubo_sganciato", 0.0, "Gommino ben dentro la staffa e tubo senza torsioni: non deve toccare la gomma."],
	["Avvita il supporto", "viti_tolte", 0.0, "Imbocca le viti a mano, poi dinamometrica: 55 Nm, da confermare sul manuale."],
	["Rimetti le pastiglie", "scostamento", 0.0, "Se monti pastiglie nuove, prima fai rientrare il pistoncino."],
	["Chiudi la pinza", "apertura", 0.0, "Pastiglie in sede, con la guarnizione verso il disco."],
	["Infila il perno", "perno_tolto", 0.0, "La linguetta della pinza va tra le due orecchie del supporto."],
	["Rimetti la coppiglia", "coppiglia_tolta", 0.0, "Senza coppiglia il perno può sfilarsi: è un pezzo di sicurezza."],
	["Monta la ruota", "ruota_tolta", 0.0, "Freno completo. Infila il cerchio sulla spina: i fori si allineano da soli."],
	["Avvita i bulloni", "bulloni_tolti", 0.0, "Primo bullone vicino alla valvola, filetti senza grasso. A terra, in croce: 98 Nm, da confermare."],
]

var vista := ""
var parte: Parte
var variante := ""
var contenuto: Node3D
var rotazione := Vector2.ZERO
var distanza := 0.44
var passo := 0

@onready var perno: Node3D = $Perno
@onready var camera: Camera3D = $Perno/Camera
@onready var esito: Label = %Esito


func _ready() -> void:
	for id in PEZZI:
		var b := _pulsante(PEZZI[id][0])
		b.set_meta("vista", id)
		b.pressed.connect(apri.bind(id))
		%Viste.add_child(b)
	%Azione.pressed.connect(_azione)
	apri("disco_freno_ant")
	_foto_da_riga_di_comando()


func apri(nome: String) -> void:
	vista = nome
	distanza = PEZZI[nome][1]
	rotazione = PEZZI[nome][2]
	_aggiorna_camera()
	for b in %Viste.get_children():
		b.button_pressed = b.get_meta("vista") == nome
	if nome == "montati":
		parte = null
		%Titolo.text = "Ruota, freno e montante"
		%Info.text = "Lato destro: la pinza sta davanti all'asse.\n\nIl montante porta cuscinetto, mozzo e pinza. Due bulloni lo fissano all'ammortizzatore, che lo tiene dritto.\n\nMancano molla, supporto superiore e semiasse."
		_pulsanti({"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	parte = Parte.carica(nome)
	%Titolo.text = parte.dati.nome
	var righe := ["%s" % parte.dati.veicolo]
	if not parte.dati.codici.oem.is_empty():
		righe.append("Codice OEM %s" % parte.dati.codici.oem[0])
	righe.append("")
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
		distanza = PEZZI[vista][1] * 1.75  # parte con la ruota montata
		_aggiorna_camera()
		var freno := FrenoAnteriore.new()
		if nome == "nuovi":
			freno.monta("nuovo", "nuova")
		else:
			freno.monta("usurato", "usurata", "usata")
		freno.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT)  # in piedi come sull'auto: alto = +Y, ruota verso chi guarda
		contenuto = freno
		passo = 0
	else:
		contenuto = parte.modello(nome)
		var prova: Dictionary = parte.dati.get("ispezione", parte.dati.get("controllo"))
		%Azione.text = prova.get("azione", "Misura con il %s" % prova.get("strumento", ""))
		esito.text = prova.invito
	$Supporto.add_child(contenuto)
	_centra()
	if vista == "montati":
		_mostra_passo()


func _mostra_passo() -> void:
	%Azione.text = PASSI[passo][0]
	var testo: String = PASSI[passo][3]
	esito.text = testo % italiano("%.1f", contenuto.sporgenza) if "%s" in testo else testo


func _azione() -> void:
	if vista == "montati":
		var p: Array = PASSI[passo]
		create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(contenuto, p[1], p[2], 0.9)
		if p[1] == "ruota_tolta":
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza / 1.75 if p[2] == 1.0 else distanza * 1.75, 0.9)
		if p[1] == "ammortizzatore_tolto":
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (1.5 if p[2] == 1.0 else 1 / 1.5), 0.9)
		if p[1] == "supporto_tolto":  # arretra per tenere tutto nell'inquadratura
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(_allontana, distanza, distanza * (1.25 if p[2] == 1.0 else 1 / 1.25), 0.9)
		passo = (passo + 1) % PASSI.size()
		_mostra_passo()
		return
	var r := parte.controlla(variante)
	esito.text = r.testo
	if r.has("misura"):
		esito.text = "%s: %s mm\n%s" % [parte.dati.controllo.cosa, italiano("%.2f", r.misura), r.testo]
	esito.modulate = COLORI[r.esito]


func _pulsanti(etichette: Dictionary) -> void:
	for b in %Varianti.get_children():
		%Varianti.remove_child(b)
		b.queue_free()
	for v in etichette:
		var b := _pulsante(etichette[v])
		b.set_meta("variante", v)
		b.pressed.connect(mostra.bind(v))
		%Varianti.add_child(b)


func _pulsante(testo: String) -> Button:
	var b := Button.new()
	b.text = testo
	b.toggle_mode = true
	b.custom_minimum_size.y = 32
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 14)
	return b


## Numero con la virgola decimale.
func italiano(formato: String, valore: float) -> String:
	return (formato % valore).replace(".", ",")


## Mette il centro dell'ingombro nel punto osservato.
func _centra() -> void:
	var tutto := AABB()
	var primo := true
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.get_parent() is Skeleton3D or "ruota" in contenuto and (contenuto.ruota.is_ancestor_of(m) or contenuto.gamba.is_ancestor_of(m) or contenuto.gamba == m):
			continue  # tubo, ruota e ammortizzatore non devono spostare il centro: conta il freno
		var a := contenuto.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		tutto = a if primo else tutto.merge(a)
		primo = false
	contenuto.position = -(contenuto.basis * tutto.get_center())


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


func _allontana(d: float) -> void:
	distanza = d
	_aggiorna_camera()


func _aggiorna_camera() -> void:
	rotazione.y = clampf(rotazione.y, -1.5, 1.5)
	distanza = clampf(distanza, 0.07, 2.5)
	perno.rotation = Vector3(-rotazione.y, rotazione.x, 0)
	camera.position = Vector3(0, 0, distanza)
	camera.h_offset = -distanza * 0.193  # lascia libero il pannello a sinistra


## Uso: godot --path game -- --foto=/tmp/a.png --vista=pastiglia_freno_ant --variante=usurata --azione
## Nella vista montati --azione si puo' ripetere: ogni volta avanza di un passo.
func _foto_da_riga_di_comando() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			file = a.trim_prefix("--foto=")
		elif a.begins_with("--vista="):
			apri(a.trim_prefix("--vista="))
		elif a.begins_with("--variante="):
			mostra(a.trim_prefix("--variante="))
		elif a.begins_with("--angolo="):  # giro,inclinazione in radianti
			var g := a.trim_prefix("--angolo=").split_floats(",")
			rotazione = Vector2(g[0], g[1])
			_aggiorna_camera()
		elif a == "--azione":
			_azione()
			if vista == "montati":
				await get_tree().create_timer(1.1).timeout
	if file:
		await get_tree().create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(file)
		get_tree().quit()
