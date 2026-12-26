class_name Officina
extends Node3D
## Ambiente realistico: officina fotografata (HDRI), pavimento di cemento, luci da lavoro con ombre morbide.
## Serve le viste e i pezzi in LibreriaMateriali: gli altri tengono l'ambiente grigio finche' il loro gruppo non e' rifatto.
## Grafica alta e leggera si scelgono dal pannello; la scelta resta in user://grafica.cfg.

const FOTO := "res://materiali/ambiente/officina.hdr"
const SCELTE := "user://grafica.cfg"
const CUPOLA := 11.0     ## m: raggio dell'officina.
const OCCHIO := 1.6      ## m: altezza a cui e' stata scattata la foto.
const GIRO := 0.30       ## Quanto e' girata la foto, in giri.
const ENERGIA := 1.7
const SFONDO := 0.36

var leggera := false
var ambiente: Environment
var pavimento: MeshInstance3D
var pareti: MeshInstance3D  ## La foto proiettata su una cupola: i muri stanno in piedi al loro posto.
var sonda: ReflectionProbe
var luci: Array[Light3D] = []
var banco := Banco.new()
var fuoco := CameraAttributesPractical.new()  ## Sfocatura da macchina fotografica: nitido il pezzo, morbido lo sfondo.
var _cielo: ShaderMaterial
var _scala := 1.0
var _raccolta := false
var _contatto := Vector3.INF


## Vero se il motore non puo' fare gli effetti di Forward+ (telefono, browser, scheda vecchia).
static func motore_semplice() -> bool:
	return RenderingServer.get_current_rendering_method() != "forward_plus"


static func scelta_salvata() -> bool:
	var f := ConfigFile.new()
	if f.load(SCELTE) == OK:
		return f.get_value("grafica", "leggera", false)
	return motore_semplice()


func _init() -> void:
	name = "Officina"
	var foto: Texture2D = load(FOTO)
	_cielo = ShaderMaterial.new()
	_cielo.shader = load("res://materiali/shader/cielo.gdshader")
	var cielo := Sky.new()
	cielo.sky_material = _cielo
	cielo.radiance_size = Sky.RADIANCE_SIZE_512
	ambiente = Environment.new()
	ambiente.background_mode = Environment.BG_SKY
	ambiente.sky = cielo
	ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	ambiente.ambient_light_energy = 0.75
	ambiente.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	ambiente.tonemap_mode = Environment.TONE_MAPPER_AGX
	ambiente.tonemap_exposure = 1.0
	ambiente.adjustment_enabled = true
	ambiente.adjustment_contrast = 1.16
	ambiente.adjustment_saturation = 1.08
	# I pezzi sono di pochi centimetri: i raggi degli effetti vanno misurati su di loro, non su una stanza.
	ambiente.ssao_radius = 0.045
	ambiente.ssao_intensity = 2.2
	ambiente.ssao_power = 1.4
	ambiente.ssao_detail = 0.7
	ambiente.ssao_light_affect = 0.15
	ambiente.ssil_radius = 0.18
	ambiente.ssil_intensity = 1.0
	ambiente.ssr_max_steps = 48
	ambiente.ssr_depth_tolerance = 0.02
	ambiente.glow_intensity = 0.35
	ambiente.glow_hdr_threshold = 1.6

	pavimento = MeshInstance3D.new()
	pavimento.name = "Pavimento"
	var piano := PlaneMesh.new()
	piano.size = Vector2(CUPOLA, CUPOLA) * 2.0
	pavimento.mesh = piano
	var cemento := ShaderMaterial.new()
	cemento.shader = load("res://materiali/shader/pavimento.gdshader")
	for t in ["colore", "orm", "normale"]:
		cemento.set_shader_parameter("t_" + t, load(LibreriaMateriali.TEXTURE % ["cemento", t]))
	cemento.set_shader_parameter("t_macchie", load(LibreriaMateriali.TEXTURE % ["macchie", "dati"]))
	piano.material = cemento
	for m: ShaderMaterial in [cemento, _cielo]:
		m.set_shader_parameter("foto", foto)
		m.set_shader_parameter("giro", GIRO)
		m.set_shader_parameter("energia", ENERGIA * (SFONDO if m == cemento else 1.0))
	_cielo.set_shader_parameter("sfondo", SFONDO)
	add_child(pavimento)
	pareti = MeshInstance3D.new()
	pareti.name = "Pareti"
	var sfera := SphereMesh.new()
	sfera.radius = CUPOLA
	sfera.height = CUPOLA * 2.0
	sfera.radial_segments = 96
	sfera.rings = 48
	var muro := ShaderMaterial.new()
	muro.shader = load("res://materiali/shader/pareti.gdshader")
	muro.set_shader_parameter("foto", foto)
	muro.set_shader_parameter("giro", GIRO)
	muro.set_shader_parameter("energia", ENERGIA * SFONDO)
	sfera.material = muro
	pareti.mesh = sfera
	pareti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pareti.position.y = OCCHIO
	pavimento.add_child(pareti)

	# Tre luci: neon sopra a sinistra, lampada da lavoro calda a destra, controluce che stacca il pezzo dal fondo.
	_luce(Vector3(-0.9, 1.35, 1.15), Color(0.94, 0.97, 1.0), 3.8, 58.0, 0.26)
	_luce(Vector3(1.35, 0.55, 1.0), Color(1.0, 0.86, 0.68), 1.6, 55.0, 0.12)
	_luce(Vector3(0.55, 0.95, -1.25), Color(0.90, 0.95, 1.0), 1.5, 58.0, 0.25)
	luci[2].light_specular = 0.45

	banco.visible = false
	add_child(banco)

	sonda = ReflectionProbe.new()
	sonda.size = Vector3(8, 4, 8)
	sonda.box_projection = false
	sonda.update_mode = ReflectionProbe.UPDATE_ONCE
	sonda.intensity = 1.0
	sonda.cull_mask = 1 << 1  # solo il pavimento: il pezzo non deve riflettere se stesso fermo
	sonda.max_distance = 30.0
	pavimento.layers = 1 | 1 << 1
	add_child(sonda)


func _luce(dove: Vector3, colore: Color, energia: float, gradi: float, grande: float) -> void:
	var l := SpotLight3D.new()
	l.look_at_from_position(dove, Vector3.ZERO)
	l.light_color = colore
	l.light_energy = energia
	l.light_size = grande
	l.spot_range = 5.0
	l.spot_angle = gradi
	l.spot_angle_attenuation = 0.6
	l.shadow_enabled = true
	l.shadow_bias = 0.012
	l.shadow_normal_bias = 0.6
	l.shadow_blur = 1.0
	luci.append(l)
	add_child(l)


## Pezzo singolo posato sul banco: `y` e' il suo punto piu' basso, `raggio` il mezzo ingombro in pianta. Senza pezzo il banco sparisce.
func sul_banco(y: float, raggio: float) -> void:
	banco.visible = raggio > 0.0
	_da_banco(banco.visible and not leggera and not motore_semplice())
	if banco.visible:
		banco.prepara(raggio, leggera or motore_semplice())
		banco.position.y = y
		posa(y - Banco.ALTO)


## Luce da banco: meno luce diffusa dal cielo e lampada piu' forte e raccolta. Cosi' il pezzo fa ombra dove appoggia.
func _da_banco(si: bool) -> void:
	if si == _raccolta:
		return
	_raccolta = si
	ambiente.ambient_light_color = Color.BLACK
	ambiente.ambient_light_sky_contribution = 0.34 if si else 1.0
	for i in luci.size():
		var k: float = [1.75, 1.35, 1.5][i]
		luci[i].light_energy *= k if si else 1.0 / k
		luci[i].light_size *= 0.45 if si else 1.0 / 0.45


## Fuoco sul punto osservato: nitido per tutto l'ingombro `raggio`, poi sfuma. In grafica leggera niente.
func metti_a_fuoco(camera: Camera3D, distanza: float, raggio: float) -> void:
	var si := visible and raggio > 0.0 and not leggera and not motore_semplice()
	camera.attributes = fuoco if si else null
	if si:
		fuoco.dof_blur_far_enabled = true
		fuoco.dof_blur_far_distance = distanza + raggio * 1.35
		fuoco.dof_blur_far_transition = maxf(distanza * 1.6, 0.25)
		fuoco.dof_blur_amount = 0.075


## Altezza del pavimento, in metri dal punto osservato.
func posa(y: float) -> void:
	if not is_equal_approx(pavimento.position.y, y):
		pavimento.position.y = y


## Luci piu' lontane e piu' forti per i gruppi grandi: k = 1 per una ruota, 2-3 per mezza auto.
func allarga(k: float) -> void:
	if is_equal_approx(k, _scala):
		return
	for l: SpotLight3D in luci:
		l.position *= k / _scala
		l.light_energy *= pow(k / _scala, 1.8)
		l.light_size *= k / _scala
		l.spot_range *= k / _scala
		l.spot_angle = 57.0 + 8.0 * clampf(k - 1.0, 0.0, 1.5)  # il cerchio di luce non si deve vedere
	_scala = k


## Quanto le lampade si specchiano nei pezzi: sulla vernice lucida di una fiancata il loro riflesso abbaglia: al suo posto i neon lunghi del cielo.
func specchia(quanto: float) -> void:
	for i in luci.size():
		luci[i].light_specular = [0.5, 0.5, 0.45][i] * quanto
	_cielo.set_shader_parameter("pannelli", 1.0 - quanto)
	sonda.visible = sonda.visible and quanto > 0.5  # la sonda copre il riflesso del cielo nel trasparente della vernice


## Ombra di contatto sotto la gomma: punto in metri, forza da 0 (ruota alzata o tolta) a 1.
func appoggia(dove: Vector3, forza: float) -> void:
	var nuovo := Vector3(dove.x, dove.z, forza)
	if nuovo == _contatto:
		return  # niente di nuovo: non ridisegnare per questo
	_contatto = nuovo
	(pavimento.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("contatto", Vector3(dove.x, dove.z, forza))


func applica(schermo: Viewport, vuole_leggera: bool) -> void:
	leggera = vuole_leggera
	var ricca := not leggera and not motore_semplice()
	ambiente.ssao_enabled = ricca
	ambiente.ssil_enabled = ricca
	ambiente.ssr_enabled = ricca
	ambiente.glow_enabled = ricca
	schermo.use_taa = ricca
	schermo.msaa_3d = Viewport.MSAA_4X if ricca else Viewport.MSAA_2X
	schermo.positional_shadow_atlas_size = 8192 if ricca else 2048
	schermo.scaling_3d_scale = 0.77 if leggera and not motore_semplice() else 1.0
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH if ricca else RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW)
	for i in luci.size():
		luci[i].shadow_enabled = ricca or i == 0
	sonda.visible = ricca
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":  # qui luci e contrasto rendono di piu'
		ambiente.adjustment_contrast = 1.0
		ambiente.ambient_light_energy = 1.0
		for m: MeshInstance3D in [pavimento, pareti]:
			(m.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("energia", ENERGIA * SFONDO * 1.8)
		for i in luci.size():
			luci[i].light_energy = [2.0, 0.9, 0.8][i] * pow(_scala, 1.8)


## Ambiente grigio delle viste non ancora rifatte: come prima, solo antialiasing 4x.
func spegni(schermo: Viewport) -> void:
	schermo.use_taa = false
	schermo.msaa_3d = Viewport.MSAA_4X
	schermo.scaling_3d_scale = 1.0


## Ricorda la scelta per la prossima volta.
func salva() -> void:
	var f := ConfigFile.new()
	f.set_value("grafica", "leggera", leggera)
	f.save(SCELTE)
