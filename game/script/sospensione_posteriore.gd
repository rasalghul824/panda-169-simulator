class_name SospensionePosteriore
extends Montaggio
## Assale, molla, ammortizzatore e attacchi alla scocca, con freno e ruota montati.
## La scocca resta ferma e l'assale gira attorno alle boccole. Origine: come FrenoPosteriore, ad auto sollevata.
## Gli stessi conti, in Python, sono in tests/sospensione_post.py: cambiarli insieme.

const LINGUETTA := -198.08     ## Sotto-testa del bullone basso.
const LONGHERONE := -148.0     ## Faccia del longherone verso l'ammortizzatore.
const DADO_BASSO := -87.92
const FIANCO := -195.45        ## Faccia della scocca contro l'ammortizzatore.
const SOPRA_STAFFA := 41.0     ## Dal centro della boccola al sotto-testa delle viti.
const FORI := [Vector2(-52, -30), Vector2(52, -30), Vector2(0, 62)]
const DISCESA := 14.0          ## Gradi: l'assale abbassato libera la molla.
const PARTI_ALTE := ["parapolvere", "cromo", "gomma_alto", "canotto_alto"]
const RAGGIO_TERRA := 299.0    ## Dal centro ruota al centro della lastra.

var freno: FrenoPosteriore
var mobile: Node3D            ## Assale, freno e ruota.
var telaio: Node3D            ## Tutto cio' che cala insieme quando si toglie l'assale.
var centro := Vector3(-0.02, -0.2, -0.08)  ## Punto che la camera osserva.
var gradi_a_terra := 0.0
var _boccola: Vector3
var _molla: Vector3
var _cima: Vector3
var _basso: Vector3
var _alto: Vector3
var _filo: MeshInstance3D
var _terra: MeshInstance3D
var _q := {}

var a_terra := 0.0:
	set(v):
		a_terra = v
		_posa()
var bulloni_tolti := 0.0:
	set(v):
		bulloni_tolti = v
		freno.bulloni_tolti = v
var ruota_tolta := 0.0:
	set(v):
		ruota_tolta = v
		freno.ruota_tolta = v
var vite_alta_tolta := 0.0:
	set(v):
		vite_alta_tolta = v
		_svita("Vite alta", 85.0 * v, 28.0, 1.25)
		_nascondi("Vite alta", v)
## Prima il dado, che esce all'indietro; poi il bullone, verso il centro auto.
var bullone_basso_tolto := 0.0:
	set(v):
		bullone_basso_tolto = v
		var d := clampf(v * 2.0, 0.0, 1.0)
		var s: Transform3D = _sede[pezzi["Dado basso"]]
		pezzi["Dado basso"].transform = Transform3D(Basis(), Avantreno.lungo([Vector3.ZERO, Vector3(0, 0.016, 0), Vector3(0, 0.016, 0.08)], d)) * s * Transform3D(Basis(Vector3.UP, -mano * TAU * minf(32.0 * d, 15.0) / 1.25), Vector3.ZERO)
		_nascondi("Dado basso", d)
		_svita("Bullone basso", 140.0 * clampf(v * 2.0 - 1.0, 0.0, 1.0), 0.0, 1.25)
		_nascondi("Bullone basso", v)
var ammortizzatore_tolto := 0.0:
	set(v):
		ammortizzatore_tolto = v
		_posa()
var assale_abbassato := 0.0:
	set(v):
		assale_abbassato = v
		_posa()
var molla_tolta := 0.0:
	set(v):
		molla_tolta = v
		_posa()
var tampone_tolto := 0.0:
	set(v):
		tampone_tolto = v
		for n in ["Tampone", "Gomma molla"]:
			_sposta(n, Avantreno.lungo([Vector3.ZERO, Vector3(0.2, 0, 0), Vector3(0.2, 0, 0.16)], v))
			_nascondi(n, v)
var staffa_svitata := 0.0:
	set(v):
		staffa_svitata = v
		for i in 3:
			_svita("Vite staffa %d" % i, 60.0 * clampf(v * 2.0 - i * 0.5, 0.0, 1.0), 24.0, 1.25)
			_nascondi("Vite staffa %d" % i, v)
var assale_calato := 0.0:
	set(v):
		assale_calato = v
		telaio.position.x = 0.16 * v
var staffa_tolta := 0.0:
	set(v):
		staffa_tolta = v
		var d := clampf(v * 3.0, 0.0, 1.0)
		var s: Transform3D = _sede[pezzi["Dado boccola"]]
		pezzi["Dado boccola"].transform = s * Transform3D(Basis(Vector3.UP, -mano * TAU * minf(40.0 * d, 15.0) / 1.25), Vector3(0, -0.04 * d, 0))
		_nascondi("Dado boccola", d)
		_svita("Bullone boccola", 100.0 * clampf(v * 3.0 - 1.0, 0.0, 1.0), 0.0, 1.25)
		_nascondi("Bullone boccola", clampf(v * 3.0 - 1.0, 0.0, 1.0))
		_sposta("Staffa", Vector3(-0.09, 0, 0) * clampf(v * 3.0 - 2.0, 0.0, 1.0))


func _quota(id: String, nome: String) -> float:
	if not _q.has(id):
		_q[id] = Parte.carica(id)
	return _q[id].quota(nome)


func monta(usato: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	_boccola = Vector3(-_quota("assale_post", "alto_boccola"), -_quota("assale_post", "dentro_boccola"), -_quota("assale_post", "avanti_boccola"))
	_molla = Vector3(_quota("assale_post", "basso_piatto"), -_quota("assale_post", "dentro_piatto"), 5.0)
	_cima = Vector3(-_quota("scocca_post", "alto_appoggio_molla") + _quota("piattello_molla_post", "spessore"), _molla.y, _molla.z)
	_basso = Vector3(_quota("assale_post", "basso_ammortizzatore"), LONGHERONE - _quota("assale_post", "luce_ammortizzatore") / 2.0, _quota("assale_post", "indietro_ammortizzatore"))
	var pende := deg_to_rad(_quota("scocca_post", "inclinazione_ammortizzatore"))
	var esteso := _quota("ammortizzatore_post", "lunghezza_estesa")
	var canotto := _quota("ammortizzatore_post", "lunghezza_canotto_alto")
	_alto = Vector3(_basso.x - esteso * cos(pende), FIANCO + canotto / 2.0, _basso.z - esteso * sin(pende))
	telaio = Node3D.new()
	telaio.name = "Telaio"
	add_child(telaio)
	mobile = Node3D.new()
	mobile.name = "Mobile"
	telaio.add_child(mobile)
	freno = FrenoPosteriore.new()
	freno.name = "Freno"
	freno.monta(usato, sinistra)
	mobile.add_child(freno)
	var giu := Basis(Vector3.RIGHT, PI)
	var su := Basis(Vector3.BACK, PI / 2.0)  # +Y del pezzo verso l'alto
	_aggiungi("Bullone basso", "bullone_ammortizzatore_post", usato, Transform3D(giu, Vector3(_basso.x, LINGUETTA, _basso.z)), mobile)
	_aggiungi("Dado basso", "dado_assale_post", usato, Transform3D(giu, Vector3(_basso.x, DADO_BASSO, _basso.z)), mobile)
	var asse := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(_quota("assale_post", "inclinazione_boccola"))), _boccola)
	var parti := Parte.separa(Parte.carica("boccola_assale_post").modello(_stato("boccola_assale_post", usato)))
	for n in parti:  # l'anello e' piantato nell'assale e gira con lui: in mezzo la gomma si torce
		_metti("Boccola " + n, parti[n], asse, mobile if n == "anello" else telaio)
	_aggiungi("Bullone boccola", "bullone_boccola_post", usato, asse.translated_local(Vector3(0, 30.08, 0)), telaio)
	_aggiungi("Dado boccola", "dado_assale_post", usato, asse.translated_local(Vector3(0, -30.08, 0)), telaio)
	_aggiungi("Staffa", "staffa_assale_post", usato, Transform3D(), telaio)
	_aggiungi("Scocca", "scocca_post", usato)
	for i in 3:
		var p: Vector3 = asse * Vector3(0, FORI[i].x, -FORI[i].y)
		_aggiungi("Vite staffa %d" % i, "vite_staffa_assale_post", usato, Transform3D(Basis(Vector3.BACK, -PI / 2.0), Vector3(_boccola.x - SOPRA_STAFFA, p.y, p.z)))
	_aggiungi("Gomma molla", "piattello_molla_post", usato, Transform3D(su, _cima - Vector3(_quota("piattello_molla_post", "spessore"), 0, 0)))
	_aggiungi("Tampone", "tampone_post", usato, Transform3D(su, Vector3(-_quota("scocca_post", "alto_appoggio_molla") + _quota("scocca_post", "lunghezza_perno_tampone"), _molla.y, _molla.z)))
	_aggiungi("Molla", "molla_post", usato)
	_filo = _mesh(pezzi.Molla)
	parti = Parte.separa(Parte.carica("ammortizzatore_post").modello(_stato("ammortizzatore_post", usato)))
	for n in parti:
		_metti("Ammortizzatore " + n, parti[n], Transform3D())
	_aggiungi("Vite alta", "vite_ammortizzatore_post", usato, Transform3D(Basis(), Vector3(_alto.x, FIANCO + canotto, _alto.z)))
	_terra = MeshInstance3D.new()
	_terra.name = "Terra"
	var lastra := BoxMesh.new()
	lastra.size = Vector3(0.02, 0.42, 0.7)
	var grigio := StandardMaterial3D.new()
	grigio.albedo_color = Color(0.32, 0.33, 0.35)
	lastra.material = grigio
	_terra.mesh = lastra
	add_child(_terra)
	var basso := 0.0
	var alto := 20.0
	for i in 40:
		var m := (basso + alto) / 2.0
		if _luce(m) > _quota("molla_post", "lunghezza_a_terra"):
			basso = m
		else:
			alto = m
	gradi_a_terra = (basso + alto) / 2.0
	_posa()


## Altezza della faccia di sopra del pavimento (m, verso il basso).
func suolo() -> float:
	return _terra.position.x - 0.01


## Dove la gomma tocca terra (m).
func impronta() -> Vector3:
	return _terra.position - Vector3(0.01, 0, 0)


## Rotazione dell'assale attorno alle boccole, in mm. Positiva = la ruota sale.
func _giro(gradi: float) -> Transform3D:
	var b := Basis(Vector3.UP, -deg_to_rad(gradi))
	return Transform3D(b, _boccola - b * _boccola)


## Spazio per la molla, in mm.
func _luce(gradi: float) -> float:
	return (_giro(gradi) * _molla).distance_to(_cima)


func gradi() -> float:
	return gradi_a_terra * a_terra - DISCESA * assale_abbassato


func lunghezza_molla() -> float:
	return minf(_luce(gradi()), _quota("molla_post", "lunghezza_libera"))


## Spinta della molla in N, dalla formula delle molle elicoidali sulle spire attive.
func spinta() -> float:
	var d := _quota("molla_post", "diametro_filo")
	var medio := _quota("molla_post", "diametro_esterno") - d
	var attive := _quota("molla_post", "spire") - 2.0 * _quota("molla_post", "spire_appoggio")
	return _quota("molla_post", "modulo_taglio") * pow(d, 4) / (8.0 * pow(medio, 3) * attive) * (_quota("molla_post", "lunghezza_libera") - lunghezza_molla())


## Distanza attuale tra i due occhi, in mm.
func lunghezza_ammortizzatore() -> float:
	return (_giro(gradi()) * _basso).distance_to(_alto) if ammortizzatore_tolto == 0.0 else _quota("ammortizzatore_post", "lunghezza_estesa")


## Base con +Y lungo y e +Z il piu' possibile verso z.
static func _verso(y: Vector3, z: Vector3) -> Basis:
	var x := y.cross(z).normalized()
	return Basis(x, y, x.cross(y))


func _posa() -> void:
	if _terra == null:
		return
	var t := _giro(gradi())
	mobile.transform = Transform3D(t.basis, t.origin / 1000.0)
	# Molla: segue il piatto dell'assale e la cima guarda l'appoggio della scocca.
	var piede := t * _molla
	var libera := _quota("molla_post", "lunghezza_libera")
	var via := Avantreno.lungo([Vector3.ZERO, Vector3(0, 0, 0.16), Vector3(0.05, 0, 0.42)], molla_tolta)
	var piega := Basis(Vector3.UP, -0.5 * clampf(molla_tolta * 2.0, 0.0, 1.0))
	pezzi.Molla.transform = Transform3D(piega * _verso((_cima - piede).normalized(), Vector3.BACK) * Basis.from_scale(Vector3(1, 1, mano)), piede / 1000.0 + via)
	pezzi.Molla.visible = molla_tolta < 1.0
	_filo.set_blend_shape_value(0, (libera - lunghezza_molla()) / (libera - _quota("molla_post", "lunghezza_banco")))
	# Ammortizzatore: le parti alte restano sulla scocca, le basse seguono l'assale. Smontato resta esteso.
	var esteso := _quota("ammortizzatore_post", "lunghezza_estesa")
	var occhio := _giro(gradi_a_terra * a_terra) * _basso
	var y := (_alto - occhio).normalized()
	var giro := _verso(y, Vector3.UP)
	var fuori := Avantreno.lungo([Vector3.ZERO, Vector3(0, 0, 0.09), Vector3(0, 0.25, 0.14)], ammortizzatore_tolto)
	for n in pezzi:
		if n.begins_with("Ammortizzatore "):
			var alta: bool = n.trim_prefix("Ammortizzatore ") in PARTI_ALTE
			pezzi[n].transform = Transform3D(giro, (_alto - y * esteso if alta else occhio) / 1000.0 + fuori)
			pezzi[n].visible = ammortizzatore_tolto < 1.0
	var suolo := _giro(gradi_a_terra) * Vector3(0, -27.0, 0)
	_terra.position = Vector3(suolo.x + RAGGIO_TERRA + 100.0 * (1.0 - a_terra), suolo.y, suolo.z) / 1000.0
	_terra.visible = a_terra > 0.0


func _mesh(n: Node3D) -> MeshInstance3D:
	return n if n is MeshInstance3D else n.find_children("*", "MeshInstance3D", true, false)[0]
