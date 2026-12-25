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
	"tornito": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(0.96, 0.96, 0.96), "rilievo": 0.3, "ruvido_min": 0.40, "ruvido_max": 0.52, "metallo": 1.0, "tornitura": 0.9, "anisotropia": 0.55},
	"lavorato": {"t": "tornito", "passo_mm": 45.0, "tinta": Color(0.95, 0.95, 0.96), "rilievo": 0.7, "ruvido_min": 0.16, "ruvido_max": 0.60, "metallo": 1.0, "smusso": 0.6},
	"zincato": {"t": "zincato", "passo_mm": 55.0, "tinta": Color(0.92, 0.90, 0.83), "rilievo": 1.0, "ruvido_min": 0.18, "ruvido_max": 0.52, "metallo": 1.0, "smusso": 0.9},
	"acciaio": {"t": "alluminio", "passo_mm": 70.0, "tinta": Color(0.85, 0.85, 0.87), "rilievo": 0.5, "ruvido_min": 0.08, "ruvido_max": 0.45, "metallo": 1.0, "smusso": 0.6},
	"cromo": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(1.0, 1.0, 1.0), "rilievo": 0.1, "ruvido_min": 0.02, "ruvido_max": 0.18, "metallo": 1.0},
	"fosfatato": {"t": "ghisa", "passo_mm": 34.0, "tinta": Color(0.30, 0.30, 0.32), "rilievo": 0.25, "ruvido_min": 0.38, "ruvido_max": 0.62, "metallo": 0.7, "smusso": 0.9},
	"vernice": {"t": "vernice", "passo_mm": 120.0, "tinta": Color(0.030, 0.030, 0.032), "rilievo": 0.7, "ruvido_min": 0.17, "ruvido_max": 0.43, "metallo": 0.0, "smusso": 0.0},
	"gomma": {"t": "gomma", "passo_mm": 60.0, "tinta": Color(0.42, 0.42, 0.42), "rilievo": 0.55, "ruvido_min": 0.42, "ruvido_max": 0.95, "metallo": 0.0, "smusso": 0.8},
	"plastica": {"t": "plastica", "passo_mm": 60.0, "tinta": Color(0.045, 0.045, 0.047), "rilievo": 0.6, "ruvido_min": 0.25, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
	"attrito": {"t": "attrito", "passo_mm": 42.0, "tinta": Color(1.0, 0.97, 0.92), "rilievo": 0.8, "ruvido_min": 0.6, "ruvido_max": 1.0, "metallo": 0.0, "smusso": 0.5},
	"alluminio": {"t": "ghisa", "passo_mm": 48.0, "tinta": Color(0.60, 0.60, 0.61), "rilievo": 0.45, "ruvido_min": 0.38, "ruvido_max": 0.68, "metallo": 1.0, "smusso": 0.95},
	"schiuma": {"t": "gomma", "passo_mm": 26.0, "tinta": Color(2.6, 2.2, 1.35), "rilievo": 0.9, "ruvido_min": 0.8, "ruvido_max": 1.0, "metallo": 0.0, "smusso": 0.6},
	"fondo_grigio": {"t": "vernice", "passo_mm": 120.0, "tinta": Color(0.30, 0.31, 0.32), "rilievo": 0.6, "ruvido_min": 0.34, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
}

const POLVERE := Color(0.205, 0.180, 0.155)  ## Polvere dei freni con lo sporco della strada: grigio-bruna, non rossa.

## Invecchiamenti comuni, per non ripeterli a ogni pezzo.
const V_ZINCO := {"ruggine": 0.60, "ruggine_viva": 0.42, "polvere": 0.50, "sporco_angoli": 0.65}
const V_GOMMA := {"polvere": 0.62, "sporco_angoli": 0.75, "tinta": Color(0.50, 0.49, 0.47)}
const V_FUSIONE := {"tinta": Color(0.42, 0.40, 0.38), "ruggine": 0.64, "ruggine_viva": 0.30, "polvere": 0.78, "sporco_angoli": 0.85}
const V_VERNICE := {"ruvido_min": 0.32, "ruvido_max": 0.80, "ruggine": 0.30, "ruggine_angoli": 0.25, "ruggine_spigoli": 0.22, "ruggine_viva": 0.38, "polvere": 0.70, "sporco_angoli": 0.80}
const V_ACCIAIO := {"ruggine": 0.55, "ruggine_viva": 0.40, "polvere": 0.45, "sporco_angoli": 0.6}
const V_PLASTICA := {"polvere": 0.60, "sporco_angoli": 0.7}
const SATINATA := {"ruvido_min": 0.30, "ruvido_max": 0.60}  ## Vernice a polvere: meno lucida di quella dei cerchi.
const SCOCCA := {"vernice_scocca": ["fondo_grigio", {}, {"polvere": 0.72, "sporco_angoli": 0.8, "ruggine": 0.20, "ruggine_spigoli": 0.5, "ruggine_viva": 0.4}]}
const ZINCO := {"zinco": ["zincato", {}, V_ZINCO]}

## id -> materiale del GLB -> [base, ritocchi da nuovo, ritocchi da usato, {variante: altri ritocchi}]
const PEZZI := {
	"disco_freno_ant": {
		"ghisa_tornita": ["tornito", {}, {}],
		"ghisa_ossidata": ["ghisa", {}, {"ruggine": 0.80, "ruggine_viva": 0.24, "polvere": 0.86, "sporco_angoli": 0.70, "smusso": 0.0}],
		"pista_frenante": ["tornito", {"tinta": Color(1.0, 0.985, 0.96), "tornitura": 0.45, "solchi": 0.05, "fasce": 0.06, "anisotropia": 0.6, "ruvido_min": 0.48, "ruvido_max": 0.58},
			{"tinta": Color(1.0, 0.975, 0.94), "tornitura": 0.35, "solchi": 0.42, "fasce": 0.60, "anisotropia": 0.75, "ruvido_min": 0.30, "ruvido_max": 0.42, "polvere": 0.06}]},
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
	# --- Gruppo 1: avantreno
	"anello_cuscinetto_ant": {"acciaio_molle": ["fosfatato", {}, V_ACCIAIO]},
	"montante_ant": {"fusione": ["ghisa", {}, V_FUSIONE], "lavorato": ["lavorato", {}, {"ruggine": 0.68, "ruggine_viva": 0.42, "polvere": 0.40, "sporco_angoli": 0.7}]},
	"bullone_montante_ant": ZINCO, "dado_montante_ant": ZINCO,
	"ammortizzatore_ant": {
		"vernice": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"grasso": 0.72, "ruggine": 0.25}, "scarico": {"grasso": 0.35}}],
		"zinco": ["zincato", {}, V_ZINCO],
		"cromo": ["cromo", {}, {"ruvido_max": 0.32, "polvere": 0.20, "grasso": 0.25}]},
	"molla_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"piattello_superiore_ant": ZINCO,
	"cuscinetto_ammortizzatore_ant": {"acciaio": ["acciaio", {}, V_ACCIAIO], "sfere": ["cromo", {}, {"ruggine": 0.55, "ruggine_viva": 0.5, "grasso": 0.4}]},
	"supporto_ammortizzatore_ant": {"gomma": ["gomma", {}, V_GOMMA], "acciaio": ["zincato", {}, V_ZINCO]},
	"tampone_ant": {"poliuretano": ["schiuma", {}, {"tinta": Color(1.5, 1.15, 0.65), "polvere": 0.45, "sporco_angoli": 0.6}], "plastica": ["plastica", {}, V_PLASTICA]},
	"cuffia_ammortizzatore_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"dado_stelo_ant": ZINCO, "dado_duomo_ant": ZINCO,
	"scodellino_duomo_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"duomo_ant": SCOCCA, "culla_ant": SCOCCA,
	"braccio_ant": {
		"ghisa": ["ghisa", {"tinta": Color(0.34, 0.34, 0.35)}, V_FUSIONE],
		"canotti": ["zincato", {}, V_ZINCO],
		"gomma": ["gomma", {}, V_GOMMA],
		"perno": ["lavorato", {}, V_ACCIAIO],
		"cuffia": ["gomma", {}, V_GOMMA, {"usurato": {"grasso": 0.6}}]},
	"bullone_sfera_ant": ZINCO, "dado_sfera_ant": ZINCO, "bullone_braccio_ant": ZINCO, "bullone_braccio_ant_post": ZINCO,
	"bielletta_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA], "perno_alto": ["zincato", {}, V_ZINCO], "perno_basso": ["zincato", {}, V_ZINCO]},
	"dado_bielletta_ant": ZINCO,
	"barra_stabilizzatrice_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"testina_sterzo_ant": {"fusione": ["ghisa", {"tinta": Color(0.40, 0.40, 0.42)}, V_FUSIONE], "perno": ["lavorato", {}, V_ACCIAIO], "cuffia": ["gomma", {}, V_GOMMA, {"usurata": {"grasso": 0.6}}]},
	"dado_testina_ant": ZINCO,
	"tirante_sterzo_ant": {"asta": ["acciaio", {}, V_ACCIAIO], "snodo": ["lavorato", {}, V_ACCIAIO], "zinco": ["zincato", {}, V_ZINCO]},
	"cuffia_sterzo_ant": {"soffietto": ["gomma", {}, V_GOMMA], "fascetta_scatola": ["zincato", {}, V_ZINCO], "fascetta_tirante": ["zincato", {}, V_ZINCO]},
	"scatola_sterzo_ant": {
		"alluminio": ["alluminio", {}, {"polvere": 0.72, "sporco_angoli": 0.85, "ruvido_max": 0.8, "grasso": 0.2}],
		"cremagliera": ["lavorato", {}, {"grasso": 0.55, "polvere": 0.2}],
		"pignone": ["lavorato", {}, V_ACCIAIO],
		"tappo": ["plastica", {}, V_PLASTICA]},
	"vite_scatola_sterzo": ZINCO,
	"traversa_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"semiasse_ant": {
		"giunto": ["lavorato", {"tinta": Color(0.72, 0.72, 0.74)}, {"ruggine": 0.66, "ruggine_viva": 0.38, "polvere": 0.45, "sporco_angoli": 0.7}, {"strappata": {"grasso": 0.4}}],
		"albero": ["vernice", SATINATA, V_VERNICE],
		"interno": ["lavorato", {"tinta": Color(0.72, 0.72, 0.74)}, {"ruggine": 0.60, "ruggine_viva": 0.35, "polvere": 0.45, "sporco_angoli": 0.7}],
		"gomma": ["gomma", {}, V_GOMMA, {"strappata": {"grasso": 0.62}}],
		"gomma_cambio": ["gomma", {}, V_GOMMA]},
	"dado_semiasse_ant": ZINCO,
	"sensore_abs_ant": {"plastica": ["plastica", {}, V_PLASTICA], "cavo": ["gomma", {}, V_GOMMA], "connettore": ["plastica", {}, V_PLASTICA], "limatura": ["ghisa", {}, {"ruggine": 0.3}]},
	"vite_sensore_ant": ZINCO,
	"tubo_freno_ant": {"gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"raccordo_tubo_freno_ant": {"zinco": ["zincato", {}, V_ZINCO], "tubo_rigido": ["fosfatato", {}, V_ZINCO]},
	"bullone_ruota": {"zinco": ["zincato", {}, {"ruggine": 0.62, "ruggine_viva": 0.42, "polvere": 0.50, "sporco_angoli": 0.65}]},
}
## Inizio delle varianti che NON contano come pezzo vecchio. Il cerchio storto ha solo un difetto di forma.
const FRESCHE := ["nuov", "buon", "san", "storto", "destro", "sinistro", "carica"]
## Viste con piu' pezzi rifatte per intero: usano l'officina. "usurati" li' invecchia tutto.
const VISTE := ["montati", "banco"]

static var _indice := {}
static var _pronti := {}


static func conosce(id: String) -> bool:
	return PEZZI.has(id) or id in VISTE


static func e_vecchia(variante: String) -> bool:
	return not FRESCHE.any(func(f: String) -> bool: return variante.begins_with(f))


## Copia della mesh che ricorda dov'era ogni punto prima di piegarsi: senza, texture e ruggine scivolano su cuffie, tubi e molle.
static func a_riposo(mesh: Mesh) -> ArrayMesh:
	if mesh.has_meta("riposo"):
		return mesh
	var out := ArrayMesh.new()
	for i in mesh.get_blend_shape_count():
		out.add_blend_shape((mesh as ArrayMesh).get_blend_shape_name(i))
	out.blend_shape_mode = (mesh as ArrayMesh).blend_shape_mode
	var formato := (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		a[Mesh.ARRAY_CUSTOM0] = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).to_byte_array().to_float32_array()
		a[Mesh.ARRAY_CUSTOM1] = (a[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array().to_float32_array()
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, mesh.surface_get_blend_shape_arrays(s), {}, formato)
		out.surface_set_material(s, mesh.surface_get_material(s))
	out.set_meta("riposo", true)
	return out


## Veste i pezzi conosciuti sotto `radice`; gli altri restano com'erano. `vecchio` invecchia anche i pezzi che hanno un solo modello.
static func vesti(radice: Node3D, leggera := false, vecchio := false) -> int:
	var quanti := 0
	for n: Node in [radice] + radice.find_children("*", "Node3D", true, false):
		if not n.has_meta("pezzo") or not PEZZI.has(n.get_meta("pezzo")[0]):
			continue
		var p: Array = n.get_meta("pezzo")
		for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
			var molle: bool = m.skin != null or m.mesh.get_blend_shape_count() > 0
			if molle:
				m.mesh = a_riposo(m.mesh)
			for i in m.mesh.get_surface_count():
				var nome := m.mesh.surface_get_material(i).resource_name
				if PEZZI[p[0]].has(nome):
					m.set_surface_override_material(i, materiale(p[0], nome, p[2], vecchio or e_vecchia(p[1]), leggera, quanti % 4, molle))
		quanti += 1
	return quanti


## Uno per pezzo, materiale e stato. `copia` sposta le macchie: quattro bulloni uguali non devono avere la stessa ruggine.
static func materiale(id: String, nome: String, modello: String, vecchio: bool, leggera: bool, copia := 0, molle := false) -> ShaderMaterial:
	var chiave := "%s|%s|%s|%s|%s|%d|%s" % [id, nome, modello, vecchio, leggera, copia, molle]
	if _pronti.has(chiave):
		return _pronti[chiave]
	var ricetta: Array = PEZZI[id][nome]
	var v: Dictionary = BASI[ricetta[0]].duplicate()
	v.merge(ricetta[2 if vecchio else 1], true)
	if ricetta.size() > 3:
		v.merge(ricetta[3].get(modello.trim_prefix(id + "_").trim_suffix("_sx"), {}), true)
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
	m.set_shader_parameter("riposo", molle)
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
