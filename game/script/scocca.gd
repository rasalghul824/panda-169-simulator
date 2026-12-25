class_name Scocca
extends Montaggio
## Scocca anteriore e pianale con quello che reggono: batteria, vaschetta, radiatore, scarico, serbatoio.
## Posizioni da res://dati/scocca.json (blender/scocca.py); i pezzi appesi da raffreddamento, elettrico, alimentazione e scarico.json. Coordinate dell'auto come Sterzo, mm.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
## Pezzi di altri gruppi: file -> id.
const APPESI := {
	"raffreddamento": ["radiatore", "elettroventola", "vite_ventola", "vite_spurgo_radiatore", "gommino_radiatore", "vaschetta_acqua", "tappo_vaschetta"],
	"elettrico": ["batteria", "vaschetta_batteria", "centralina_vano_motore"],
	"alimentazione": ["serbatoio_benzina", "vite_serbatoio", "pompa_benzina", "guarnizione_pompa", "ghiera_pompa"],
	"scarico": ["tubo_scarico_centrale", "silenziatore_post", "gommino_scarico", "gancio_scarico"],
}
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a].
const MOSSE := {
	"fascia_tolta": [["vite_scocca_m8 batteria", "vite", 0.0, 0.4], ["staffa_batteria", SU * 160, 0.4, 1.0]],
	"batteria_tolta": [["batteria", SU * 420, 0.0, 0.8], ["vaschetta_batteria", SU * 420, 0.3, 1.0]],
	"supporto_tolto": [["vite_scocca_m8 supporto", "vite", 0.0, 0.4], ["supporto_batteria", SU * 260, 0.4, 1.0]],
	"vaschetta_tolta": [["vite_scocca_m6 vaschetta", "vite", 0.0, 0.4], ["vaschetta_acqua", SU * 260, 0.4, 1.0], ["tappo_vaschetta", SU * 260, 0.4, 1.0]],
	"staffa_vaschetta_tolta": [["vite_scocca_m6 piede", "vite", 0.0, 0.4], ["staffa_vaschetta", SU * 260, 0.4, 1.0]],
	"staffe_tolte": [["vite_scocca_m6 radiatore", "vite", 0.0, 0.4], ["staffa_radiatore", SU * 160, 0.4, 1.0], ["gommino_radiatore 0", SU * 160, 0.4, 1.0], ["gommino_radiatore 1", SU * 160, 0.4, 1.0]],
	"traversa_tolta": [["vite_scocca_m8 traversa", "vite", 0.0, 0.4], ["traversa_superiore_ant", SU * 220, 0.4, 1.0]],
	"radiatore_tolto": [["radiatore", SU * 480, 0.0, 1.0], ["elettroventola", SU * 480, 0.0, 1.0], ["vite_ventola", SU * 480, 0.0, 1.0], ["vite_spurgo_radiatore", SU * 480, 0.0, 1.0]],
	"rinforzo_tolto": [["gommino_radiatore 2", SU * 60, 0.0, 0.3], ["gommino_radiatore 3", SU * 60, 0.0, 0.3], ["vite_scocca_m10", "vite", 0.2, 0.6], ["traversa_rinforzo_ant", -DIETRO * 320, 0.6, 1.0]],
	"scarico_tolto": [["gommino_scarico", (DIETRO - SU) * 70, 0.0, 0.4], ["tubo_scarico_centrale", -SU * 330, 0.4, 1.0], ["silenziatore_post", -SU * 330, 0.4, 1.0]],
	"serbatoio_tolto": [["vite_serbatoio", "vite", 0.0, 0.4], ["serbatoio_benzina", -SU * 380, 0.4, 1.0], ["pompa_benzina", -SU * 380, 0.4, 1.0], ["guarnizione_pompa", -SU * 380, 0.4, 1.0], ["ghiera_pompa", -SU * 380, 0.4, 1.0]],
}
const PASSI := [
	["Guarda attraverso", "spaccato", 1.0, "Arancione la scocca saldata, nero ciò che si svita. Col pianale in trasparenza vedi che cosa ci sta appeso sotto: serbatoio e scarico."],
	["Richiudi", "spaccato", 0.0, "Le sagome sono ipotesi, ricavate dai pezzi che devono reggere. Viti della traversa e ordine dei lavori vengono dal manuale Fiat."],
	["Togli la fascia della batteria", "fascia_tolta", 1.0, "Prima i morsetti: meno, poi più (vista 'Elettrico'). Poi una vite sola, chiave 13: la fascia è agganciata dietro, sotto il supporto."],
	["Togli la batteria", "batteria_tolta", 1.0, "Dritta, con guanti e occhiali: contiene acido e pesa una dozzina di chili. I fusibili le stanno davanti, visto sulla tua auto."],
	["Togli il supporto", "supporto_tolto", 1.0, "Due viti sul longherone. Sotto c'è il cambio: è il momento buono per guardare la leva della frizione."],
	["Togli la vaschetta", "vaschetta_tolta", 1.0, "Motore FREDDO e impianto scolato (vista 'Raffredd.'). Due viti nelle orecchie. Se la tua vaschetta è attaccata al radiatore, questo passo non c'è."],
	["Togli la sua staffa", "staffa_vaschetta_tolta", 1.0, "Due viti sul puntone sinistro."],
	["Togli le staffe del radiatore", "staffe_tolte", 1.0, "Due, dietro la traversa. I gommini restano infilati nella lamiera: segna destra e sinistra."],
	["Togli la traversa superiore", "traversa_tolta", 1.0, "Sull'auto prima via griglia, serratura, passaruota e paraurti (vista 'Carrozz.'), poi i fari. Quattro viti M8."],
	["Togli radiatore e ventola", "radiatore_tolto", 1.0, "Ora la strada verso l'alto è libera. Il manuale Fiat toglie invece tutto insieme: traversa, radiatore e ventola."],
	["Togli la traversa di rinforzo", "rinforzo_tolto", 1.0, "Quattro viti M10 sui puntoni. Se una non viene: sbloccante e pazienza, il dado saldato dentro il puntone non si raggiunge."],
	["Cala lo scarico", "scarico_tolto", 1.0, "Auto sui cavalletti, scarico freddo e sostenuto. Quattro gommini, quattro ganci saldati al pianale. I passi veri sono nella vista 'Scarico'."],
	["Cala il serbatoio", "serbatoio_tolto", 1.0, "PERICOLO: all'aperto, serbatoio quasi vuoto, niente scintille. Quattro viti da sotto, nei dadi saldati al pianale. Il resto nella vista 'Benzina'."],
	["Rimetti il serbatoio", "serbatoio_tolto", 0.0, "Pianale pulito e senza ruggine, prima di coprirlo. Viti a mano, poi 35 Nm da confermare."],
	["Appendi lo scarico", "scarico_tolto", 0.0, "Gommini bagnati con acqua e sapone. Ganci storti = scarico che batte: si raddrizzano prima."],
	["Rimetti la traversa di rinforzo", "rinforzo_tolto", 0.0, "Quattro M10 a 40 Nm, dal manuale Fiat. Poi i gommini bassi nella loro mensola."],
	["Appoggia il radiatore", "radiatore_tolto", 0.0, "I pioli bassi entrano nei gommini. Deve appoggiare da solo: non forzare la plastica."],
	["Rimetti la traversa superiore", "traversa_tolta", 0.0, "M8 a 24 Nm. Il manuale dà anche 40 in un'altra pagina: da confermare. Prima di stringere controlla la luce del cofano."],
	["Rimetti le staffe", "staffe_tolte", 0.0, "La lamiera va nella gola del gommino. Il radiatore deve muoversi appena."],
	["Rimetti la staffa della vaschetta", "staffa_vaschetta_tolta", 0.0, "Piede sul puntone, linguette in alto."],
	["Rimetti la vaschetta", "vaschetta_tolta", 0.0, "Poca coppia: le orecchie sono di plastica. Tubi e antigelo nella vista 'Raffredd.'."],
	["Rimetti il supporto", "supporto_tolto", 0.0, "Vernice dove l'acido l'ha mangiata, e lasciala asciugare."],
	["Rimetti la batteria", "batteria_tolta", 0.0, "Vaschetta asciutta. Lato dei poli da controllare sulla tua auto: qui guardano avanti, il più a sinistra."],
	["Stringi la fascia", "fascia_tolta", 0.0, "Aggancia dietro, poi la vite davanti. Prova a muovere la batteria con le mani: ferma. Per ultimi i morsetti, prima il più."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const BATTERIA := [Vector3(-0.36, -0.92, -0.06), 1.0, Vector2(2.55, 0.5)]
const ACQUA := [Vector3(-0.33, -1.04, -0.36), 1.0, Vector2(2.6, 0.4)]
const MUSO := [Vector3(-0.2, -0.68, -0.5), 1.9, Vector2(2.6, 0.35)]
const SGUARDI := {
	"spaccato": [Vector3(-0.05, -0.68, 1.3), 3.4, Vector2(0.75, 0.5)],
	"fascia_tolta": BATTERIA, "batteria_tolta": BATTERIA, "supporto_tolto": BATTERIA,
	"vaschetta_tolta": ACQUA, "staffa_vaschetta_tolta": ACQUA,
	"staffe_tolte": [Vector3(-0.35, -0.63, -0.53), 1.1, Vector2(0.35, 0.6)],
	"traversa_tolta": MUSO, "radiatore_tolto": MUSO, "rinforzo_tolto": MUSO,
	"scarico_tolto": [Vector3(0.05, -0.65, 1.5), 3.0, Vector2(0.9, -0.35)],
	"serbatoio_tolto": [Vector3(0.0, -0.68, 1.8), 2.2, Vector2(0.8, -0.35)],
}

var centro := Vector3(-0.1, -0.68, 0.75)
var voci: Array[Dictionary] = []
var _stato_passi := {}
var _velo := ShaderMaterial.new()
## 1 = pianale in trasparenza.
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool) -> void:
	_velo.shader = load("res://materiali/shader/velo.gdshader")
	_velo.set_shader_parameter("tinta", Color(0.95, 0.55, 0.25))
	_velo.set_shader_parameter("lucido", 0.1)
	_velo.set_shader_parameter("fondo", 0.10)
	for s in _sedi("scocca"):
		_voce(s, usato)
	for file in APPESI:
		for s in _sedi(file):
			if s.id in APPESI[file]:
				_voce(s, usato)
	# Solo contorno: culla, traversa dello sterzo e assale.
	var specchia := Montaggio.specchio(Punti.numero("mezzeria"))
	specchia.origin *= 1000.0
	var ruota := Transform3D(Basis(), Punti.punto("posteriore"))
	_aggiungi("Traversa", "traversa_ant", false)
	for x in [["Assale", "assale_post"], ["Longherone dietro", "scocca_post"]]:
		_aggiungi(x[0] + " destro", x[1], false, ruota)
		_aggiungi(x[0] + " sinistro", x[1], false, specchia * ruota)
	_posa()


func _sedi(file: String) -> Array:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % file)).sedi


func _voce(s: Dictionary, usato: bool) -> void:
	var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]))
	if s.has("base"):
		dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
	var sinistra: bool = s.get("specchio", false)
	if sinistra:
		dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0)) * dove
	var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato), sinistra))
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if nome.begins_with(x[0]):
					mosse.append([passo] + x)
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse})


func _posa() -> void:
	for v in voci:
		var t: Transform3D = v.sede
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			if k == 0.0:
				continue
			if m[2] is Vector3:
				t.origin += m[2] * k
			else:
				t = t * Transform3D(Basis(Vector3.UP, TAU * 12.0 * k), Vector3(0, 70.0 * k, 0))
			visibile = visibile and k < 1.0
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile


func _vela() -> void:
	_velo.set_shader_parameter("quanto", spaccato)
	for v in voci:
		if v.id == "pianale":
			v.nodo.material_override = _velo if spaccato > 0.0 else null
			v.nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if spaccato > 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
