class_name LibreriaMateriali
extends RefCounted
## Materiali fisici comuni a tutti i pezzi. Il GLB dice solo il nome del materiale: qui si sceglie che cos'e'
## davvero (ghisa, zincato, gomma...) e quanto e' vecchio. Le texture stanno una volta sola in res://materiali/texture.
## Per estendere un altro gruppo basta aggiungere i suoi pezzi a PEZZI e, per sporco e smussi, a strumenti/campi.py.

const TEXTURE := "res://materiali/texture/%s_%s.jpg"
const CAMPI := "res://materiali/campi/"

## Materiali puliti: texture, misura della grana in mm, colore, ruvidita'.
const BASI := {
	"ghisa": {"t": "ghisa", "passo_mm": 60.0, "tinta": Color(0.60, 0.60, 0.61), "rilievo": 0.7, "ruvido_min": 0.40, "ruvido_max": 0.80, "metallo": 1.0, "smusso": 0.95},
	"ghisa_zincata": {"t": "ghisa", "passo_mm": 60.0, "tinta": Color(0.80, 0.79, 0.75), "rilievo": 0.6, "ruvido_min": 0.36, "ruvido_max": 0.68, "metallo": 1.0, "smusso": 0.95},
	"tornito": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(0.96, 0.96, 0.96), "rilievo": 0.3, "ruvido_min": 0.24, "ruvido_max": 0.68, "metallo": 1.0, "tornitura": 0.9, "anisotropia": 0.55},
	"lavorato": {"t": "tornito", "passo_mm": 45.0, "tinta": Color(0.95, 0.95, 0.96), "rilievo": 0.7, "ruvido_min": 0.16, "ruvido_max": 0.60, "metallo": 1.0, "smusso": 0.6},
	"zincato": {"t": "zincato", "passo_mm": 55.0, "tinta": Color(0.92, 0.90, 0.83), "rilievo": 1.0, "ruvido_min": 0.18, "ruvido_max": 0.52, "metallo": 1.0, "smusso": 0.9},
	"acciaio": {"t": "alluminio", "passo_mm": 70.0, "tinta": Color(0.85, 0.85, 0.87), "rilievo": 0.5, "ruvido_min": 0.08, "ruvido_max": 0.45, "metallo": 1.0, "smusso": 0.6},
	"cromo": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(1.0, 1.0, 1.0), "rilievo": 0.1, "ruvido_min": 0.02, "ruvido_max": 0.18, "metallo": 1.0},
	"fosfatato": {"t": "ghisa", "passo_mm": 34.0, "tinta": Color(0.30, 0.30, 0.32), "rilievo": 0.25, "ruvido_min": 0.38, "ruvido_max": 0.62, "metallo": 0.7, "smusso": 0.9},
	"vernice": {"t": "vernice", "passo_mm": 120.0, "tinta": Color(0.030, 0.030, 0.032), "rilievo": 0.7, "ruvido_min": 0.17, "ruvido_max": 0.43, "metallo": 0.0, "smusso": 0.0},
	"gomma": {"t": "gomma", "passo_mm": 60.0, "tinta": Color(0.42, 0.42, 0.42), "rilievo": 0.55, "ruvido_min": 0.42, "ruvido_max": 0.95, "metallo": 0.0, "smusso": 0.8},
	"plastica": {"t": "plastica", "passo_mm": 60.0, "tinta": Color(0.045, 0.045, 0.047), "rilievo": 0.6, "ruvido_min": 0.25, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
	"attrito": {"t": "attrito", "passo_mm": 42.0, "tinta": Color(1.0, 0.97, 0.92), "rilievo": 0.8, "ruvido_min": 0.6, "ruvido_max": 1.0, "metallo": 0.0, "smusso": 0.5},
}

const POLVERE := Color(0.205, 0.180, 0.155)  ## Polvere dei freni con lo sporco della strada: grigio-bruna, non rossa.

## id -> materiale del GLB -> [base, ritocchi da nuovo, ritocchi da usato]
const PEZZI := {
	"disco_freno_ant": {
		"ghisa_tornita": ["tornito", {}, {}],
		"ghisa_ossidata": ["ghisa", {}, {"ruggine": 0.80, "ruggine_viva": 0.24, "polvere": 0.86, "sporco_angoli": 0.70, "smusso": 0.0}],
		"pista_frenante": ["tornito", {"tinta": Color(1.0, 0.985, 0.96), "tornitura": 0.45, "solchi": 0.05, "fasce": 0.06, "anisotropia": 0.6, "ruvido_min": 0.34, "ruvido_max": 0.72},
			{"tinta": Color(1.0, 0.975, 0.94), "tornitura": 0.35, "solchi": 0.42, "fasce": 0.60, "anisotropia": 0.75, "ruvido_min": 0.14, "ruvido_max": 0.58, "polvere": 0.06}]},
	"mozzo_ant": {
		"tornito": ["tornito", {}, {"ruggine": 0.72, "ruggine_viva": 0.62, "polvere": 0.40, "sporco_angoli": 0.6}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.55, "ruggine_viva": 0.5, "grasso": 0.3, "sporco_angoli": 0.5}]},
	"pinza_freno_ant": {
		"fusione": ["ghisa_zincata", {"sporco_angoli": 0.0}, {"tinta": Color(0.42, 0.41, 0.39), "ruggine": 0.50, "ruggine_angoli": 0.22, "ruggine_viva": 0.22, "polvere": 0.88, "sporco_angoli": 0.85, "grasso": 0.24}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.45, "ruggine_viva": 0.35, "polvere": 0.6, "sporco_angoli": 0.8}],
		"gomma": ["gomma", {}, {"polvere": 0.6, "sporco_angoli": 0.7}],
		"zinco": ["zincato", {}, {"ruggine": 0.45, "ruggine_viva": 0.5, "polvere": 0.4, "sporco_angoli": 0.7}]},
	"supporto_pinza_ant": {
		"fusione": ["ghisa", {}, {"tinta": Color(0.42, 0.40, 0.38), "ruggine": 0.62, "ruggine_viva": 0.30, "polvere": 0.80, "sporco_angoli": 0.85}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.70, "ruggine_viva": 0.45, "polvere": 0.45, "sporco_angoli": 0.8}]},
	"pastiglia_freno_ant": {
		"vernice_nera": ["vernice", {"ruvido_min": 0.3, "ruvido_max": 0.7}, {"ruggine": 0.40, "ruggine_spigoli": 0.45, "ruggine_viva": 0.4, "polvere": 0.75, "sporco_angoli": 0.8}],
		"attrito": ["attrito", {}, {"tinta": Color(0.8, 0.76, 0.7), "polvere": 0.5}],
		"lamierino": ["fosfatato", {}, {"polvere": 0.7, "ruggine": 0.3, "sporco_angoli": 0.7}]},
	"pistoncino_freno_ant": {"cromo": ["cromo", {}, {"ruvido_max": 0.4, "ruggine": 0.22, "ruggine_viva": 0.4, "polvere": 0.35}]},
	"perno_guida_pinza_ant": {"zinco": ["zincato", {}, {"ruggine": 0.55, "ruggine_viva": 0.4, "polvere": 0.4, "grasso": 0.35, "sporco_angoli": 0.6}]},
	"perno_inferiore_pinza_ant": {"zinco": ["zincato", {}, {"ruggine": 0.72, "ruggine_viva": 0.45, "polvere": 0.4, "sporco_angoli": 0.6}]},
	"vite_supporto_ant": {"zinco": ["zincato", {"tinta": Color(0.86, 0.78, 0.56)}, {"ruggine": 0.6, "ruggine_viva": 0.45, "polvere": 0.45, "sporco_angoli": 0.6}]},
	"coppiglia_pinza_ant": {"acciaio": ["acciaio", {}, {"ruggine": 0.5, "ruggine_viva": 0.5, "polvere": 0.35}]},
	"cuscinetto_ruota_ant": {
		"acciaio": ["acciaio", {}, {"ruggine": 0.45, "ruggine_viva": 0.5, "grasso": 0.4, "polvere": 0.2}],
		"sfere": ["cromo", {}, {"grasso": 0.35}],
		"gomma": ["gomma", {}, {"polvere": 0.5}],
		"anello_magnetico": ["plastica", {"tinta": Color(0.10, 0.045, 0.03)}, {"polvere": 0.5}]},
	"vite_spina_disco_ant": {"fosfatato": ["fosfatato", {}, {"ruggine": 0.62, "ruggine_viva": 0.4, "polvere": 0.5, "sporco_angoli": 0.7}]},
	"vite_disco_ant": {"fosfatato": ["fosfatato", {}, {"ruggine": 0.62, "ruggine_viva": 0.4, "polvere": 0.5, "sporco_angoli": 0.7}]},
	"cerchio_ant": {
		"vernice": ["vernice", {}, {"ruvido_min": 0.30, "ruvido_max": 0.80, "ruggine": 0.17, "ruggine_angoli": 0.22, "ruggine_spigoli": 0.22, "ruggine_viva": 0.40, "polvere": 0.62, "sporco_angoli": 0.75, "spigoli_lucidi": 0.0}],
		"gomma": ["gomma", {}, {"polvere": 0.5}],
		"tappo": ["plastica", {}, {"polvere": 0.4}]},
	"pneumatico_ant": {
		"battistrada": ["gomma", {"smusso": 0.0}, {"smusso": 0.0, "polvere": 0.45, "sporco_angoli": 0.8, "tinta": Color(0.55, 0.54, 0.52)}],
		"fianco": ["gomma", {"fianco": true, "smusso": 0.0, "ruvido_min": 0.30, "ruvido_max": 0.85, "rilievo": 0.22}, {"fianco": true, "smusso": 0.0, "rilievo": 0.35, "polvere": 0.48, "polvere_colore": Color(0.17, 0.155, 0.135), "tinta": Color(0.60, 0.585, 0.56)}]},
	"bullone_ruota": {"zinco": ["zincato", {}, {"ruggine": 0.62, "ruggine_viva": 0.42, "polvere": 0.50, "sporco_angoli": 0.65}]},
}
## Varianti che contano come pezzo vecchio. Le altre (per esempio il cerchio storto) hanno solo un difetto di forma.
const VECCHIE := ["usurato", "usurata", "usata", "arrugginito", "bloccato", "grippato", "corroso", "consumato", "bordi", "centro", "al_limite", "spaccato"]

static var _indice := {}
static var _pronti := {}


static func conosce(id: String) -> bool:
	return PEZZI.has(id)


## Veste i pezzi conosciuti sotto `radice`; gli altri restano com'erano. `vecchio` invecchia anche i pezzi che hanno un solo modello.
static func vesti(radice: Node3D, leggera := false, vecchio := false) -> int:
	var quanti := 0
	for n: Node in [radice] + radice.find_children("*", "Node3D", true, false):
		if not n.has_meta("pezzo") or not PEZZI.has(n.get_meta("pezzo")[0]):
			continue
		var p: Array = n.get_meta("pezzo")
		for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var nome := m.mesh.surface_get_material(i).resource_name
				if PEZZI[p[0]].has(nome):
					m.set_surface_override_material(i, materiale(p[0], nome, p[2], vecchio or p[1] in VECCHIE, leggera, quanti % 4))
		quanti += 1
	return quanti


## Uno per pezzo, materiale e stato. `copia` sposta le macchie: quattro bulloni uguali non devono avere la stessa ruggine.
static func materiale(id: String, nome: String, modello: String, vecchio: bool, leggera: bool, copia := 0) -> ShaderMaterial:
	var chiave := "%s|%s|%s|%s|%s|%d" % [id, nome, modello, vecchio, leggera, copia]
	if _pronti.has(chiave):
		return _pronti[chiave]
	var ricetta: Array = PEZZI[id][nome]
	var v: Dictionary = BASI[ricetta[0]].duplicate()
	v.merge(ricetta[2 if vecchio else 1], true)
	var m := ShaderMaterial.new()
	m.resource_name = nome
	m.shader = load("res://materiali/shader/superficie%s.gdshader" % ("_leggera" if leggera else ""))
	for t in ["colore", "orm", "normale"]:
		m.set_shader_parameter("t_" + t, load(TEXTURE % [v.t, t]))
	m.set_shader_parameter("t_tornito_normale", load(TEXTURE % ["tornito", "normale"]))
	m.set_shader_parameter("t_tornito_orm", load(TEXTURE % ["tornito", "orm"]))
	m.set_shader_parameter("t_ruggine_colore", load(TEXTURE % ["ruggine", "colore"]))
	m.set_shader_parameter("t_ruggine_normale", load(TEXTURE % ["ruggine", "normale"]))
	m.set_shader_parameter("t_macchie", load(TEXTURE % ["macchie", "dati"]))
	if v.get("solchi", 0.0) + v.get("fasce", 0.0) > 0.0:
		m.set_shader_parameter("t_righe", load("res://materiali/texture/righe_dati.png"))
	if v.get("fianco", false):
		m.set_shader_parameter("t_fianco", load(TEXTURE % ["fianco", "dati"]))
	if not v.has("polvere_colore"):
		v.polvere_colore = POLVERE
	v.erase("t")
	for k in v:
		m.set_shader_parameter(k, v[k])
	m.set_shader_parameter("seme", Vector3(37.0, 11.0, 23.0) * copia + Vector3(id.hash() % 200, 0, id.hash() % 170))
	_metti_campo(m, modello)
	_pronti[chiave] = m
	return m


static func _metti_campo(m: ShaderMaterial, modello: String) -> void:
	if _indice.is_empty():
		_indice = JSON.parse_string(FileAccess.get_file_as_string(CAMPI + "indice.json"))
	if not _indice.has(modello):
		return
	var c: Dictionary = _indice[modello]
	m.set_shader_parameter("ha_campo", true)
	m.set_shader_parameter("t_campo", load(CAMPI + c.file + ".png"))
	m.set_shader_parameter("campo_min", Vector3(c.min_mm[0], c.min_mm[1], c.min_mm[2]))
	m.set_shader_parameter("campo_lati", Vector3(c.lati_mm[0], c.lati_mm[1], c.lati_mm[2]))
	m.set_shader_parameter("campo_raggio", c.raggio_mm)
