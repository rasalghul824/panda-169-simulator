class_name Avantreno
extends Node3D
## Semiasse, braccio, sterzo, barra stabilizzatrice e sensore ABS attorno al montante.
## Stesso sistema di FrenoAnteriore: +Y = lato ruota, -X = alto, -Z = avanti. I conti sono in mm, i nodi in metri.
## La ruota resta ferma e si muove la scocca. Gli stessi conti, in Python, sono in tests/avantreno.py: cambiarli insieme.

const SPALLAMENTO := 15.0       ## La semiasse preme sul cuscinetto a questa distanza dalla faccia interna del disco.
const FACCIA_DADO := 26.0       ## Faccia del mozzo su cui stringe il dado da 32.
const PRESA_TIRANTE := 20.0
const SALITA_BRACCIO := 49.0    ## Di quanto le boccole stanno sopra la sfera, a ruota sollevata.
const SALITA_TIRANTE := 46.0
const SALITA_CAMBIO := 32.0
const CENTRO_CAMBIO := 111.0    ## Dalla punta interna della semiasse al centro del giunto lato cambio.
const PUNTA_CODOLO := 61.0
const DORSO_BIELLETTA := 12.0
const Z_SENSORE := -20.5
const FACCIA_SENSORE := 57.0    ## Dall'asse ruota alla faccia lavorata del montante.
const ANGOLO_SENSORE := 60.0
const PASSACAVO := Vector3(-345, -210, 105)  ## Provvisorio, come la staffa del tubo freno.
const VERSO_CAVO := Vector3(-0.3, -0.95, 0)
const FERMAGLIO_LIBERO := Vector3(-203, -128, 108)
const PASSO := 0.00125
## Montante che si toglie: su, fuori dal perno della sfera; poi verso la ruota, fuori dallo scanalato (m).
const USCITA := [Vector3.ZERO, Vector3(-0.036, 0, 0), Vector3(-0.036, 0.1, 0), Vector3(-0.036, 0.24, 0)]

var mano := 1.0
var scocca := Transform3D()      ## Dalla posizione a ruota sollevata a quella attuale, in mm.
var inclinazione := 0.0          ## Gradi: quanto si inclina la scocca rispetto alla ruota. E' il cambio di campanatura.
var bielletta_reale := 0.0       ## Distanza tra i due snodi, mm: deve restare quella di catalogo.
var plunge := 0.0                ## Scorrimento del giunto lato cambio, mm.
var nodi := {}
var cavo: TuboFlessibile
var cuffia: Soffietto
var _mezzeria := 0.0
var _centrali := Transform3D()  ## La scatola non e' speculare: a sinistra torna diritta.
var _q := {}
var _gamba: Transform3D  ## Gamba, in mm.
var _cima: Vector3
var _sfera: Vector3
var _testina: Vector3
var _giunto: Vector3
var _linguetta: Vector3
var _boccola: Vector3
var _snodo: Vector3
var _cambio: Vector3
var _asse_barra: Vector3
var _uscita_sensore: Vector3

var corsa := 0.0:
	set(v):
		corsa = v
		aggiorna()
var dado_allentato := 0.0:
	set(v):
		dado_allentato = v
		aggiorna()
var dado_tolto := 0.0:
	set(v):
		dado_tolto = v
		aggiorna()
var sensore_tolto := 0.0:
	set(v):
		sensore_tolto = v
		aggiorna()
var bielletta_tolta := 0.0:
	set(v):
		bielletta_tolta = v
		aggiorna()
var testina_tolta := 0.0:
	set(v):
		testina_tolta = v
		aggiorna()
var bullone_sfera_tolto := 0.0:
	set(v):
		bullone_sfera_tolto = v
		aggiorna()
## 1 = i due bulloni delle boccole tolti, uno in avanti e uno all'indietro.
var bulloni_braccio_tolti := 0.0:
	set(v):
		bulloni_braccio_tolti = v
		aggiorna()
var braccio_tolto := 0.0:
	set(v):
		braccio_tolto = v
		aggiorna()
var montante_tolto := 0.0:
	set(v):
		montante_tolto = v
		aggiorna()


func _quota(id: String, nome: String) -> float:
	if not _q.has(id):
		_q[id] = Parte.carica(id)
	return _q[id].quota(nome)


## gamba = posizione dell'ammortizzatore (m), spallamento = sua quota (m).
func monta(usato: bool, sinistra: bool, gamba: Transform3D, spallamento: float) -> void:
	mano = -1.0 if sinistra else 1.0
	_gamba = Transform3D(gamba.basis, gamba.origin * 1000.0)
	_punti(sinistra, spallamento * 1000.0)
	for p in [["braccio", "braccio_ant", "usurato" if usato else "nuovo"], ["testina", "testina_sterzo_ant", "usurata" if usato else "nuova"], ["tirante", "tirante_sterzo_ant", "nuovo"],
			["bielletta", "bielletta_ant", "usurata" if usato else "nuova"], ["barra", "barra_stabilizzatrice_ant", "nuova"], ["semiasse", "semiasse_ant", "strappata" if usato else "nuova"]]:
		var parti := Parte.separa(Parte.carica(p[1]).modello(p[2], sinistra))
		for n in parti:
			var chiave: String = p[0] + " " + n
			nodi[chiave] = _cuffia(parti[n], n) if p[0] == "semiasse" and n.begins_with("gomma") else parti[n]
			nodi[chiave].name = chiave
	for p in [["dado semiasse", "dado_semiasse_ant", "ribadito" if usato else "nuovo"], ["bullone sfera", "bullone_sfera_ant", "nuovo"], ["dado sfera", "dado_sfera_ant", "nuovo"], ["dado testina", "dado_testina_ant", "nuovo"],
			["dado bielletta alto", "dado_bielletta_ant", "nuovo"], ["dado bielletta basso", "dado_bielletta_ant", "nuovo"], ["bullone anteriore", "bullone_braccio_ant", "nuovo"], ["bullone posteriore", "bullone_braccio_ant_post", "nuovo"],
			["vite sensore", "vite_sensore_ant", "nuova"], ["culla", "culla_ant", "nuova"]]:
		nodi[p[0]] = Parte.carica(p[1]).modello(p[2])
		nodi[p[0]].name = p[0]
	_mezzeria = Punti.numero("mezzeria")
	_centrali = Montaggio.specchio(_mezzeria) if sinistra else Transform3D()
	var scatola := Parte.separa(Parte.carica("scatola_sterzo_ant").modello("usurata" if usato else "nuova"))
	for n in scatola:
		nodi["scatola " + n] = scatola[n]
	nodi["traversa"] = Parte.carica("traversa_ant").modello("nuova")
	for i in 2:
		nodi["vite scatola %d" % i] = Parte.carica("vite_scatola_sterzo").modello("nuova")
	for n in nodi.values():
		add_child(n)
	cuffia = Soffietto.new()
	cuffia.name = "Cuffia sterzo"
	cuffia.prepara("strappata" if usato else "nuova")
	add_child(cuffia)
	cavo = TuboFlessibile.new()
	cavo.name = "Cavo ABS"
	cavo.prepara(Parte.carica("sensore_abs_ant"), "sporco" if usato else "nuovo", 15.0)
	add_child(cavo)
	aggiorna()


## Punti dei pezzi a ruota sollevata, ricavati dalle schede.
func _punti(sinistra: bool, spallamento: float) -> void:
	_cima = _gamba * Vector3(0, spallamento, 0)
	_sfera = Vector3(_quota("montante_ant", "distanza_testa_sferica") + 40.0, -28.0, 0)
	var braccio := _quota("montante_ant", "braccio_sterzo")
	_testina = Vector3(-braccio * sin(deg_to_rad(7.0)) - 10.6 - _quota("testina_sterzo_ant", "altezza_sfera"), -_quota("montante_ant", "rientro_testina"), braccio * cos(deg_to_rad(7.0)))
	_giunto = Vector3(0, -SPALLAMENTO - _quota("semiasse_ant", "centro_giunto_ruota"), 0)
	var fondo := _quota("ammortizzatore_ant", "lunghezza_corpo") - 84.0
	_linguetta = _gamba * Vector3(-36.0, fondo - _quota("ammortizzatore_ant", "distanza_attacco_barra"), -22.5)
	var lb := _quota("braccio_ant", "lunghezza")
	_boccola = _sfera + Vector3(-SALITA_BRACCIO, -sqrt(lb * lb - SALITA_BRACCIO * SALITA_BRACCIO), 0)
	var lt := _tirante()
	_snodo = _testina + Vector3(-SALITA_TIRANTE, -sqrt(lt * lt - SALITA_TIRANTE * SALITA_TIRANTE), 0)
	var ls := _quota("semiasse_ant", "lunghezza_sinistra" if sinistra else "lunghezza")
	_cambio = _giunto + Vector3(-SALITA_CAMBIO, -(ls - PUNTA_CODOLO - _quota("semiasse_ant", "centro_giunto_ruota") - CENTRO_CAMBIO), 0)
	_asse_barra = _linguetta + Vector3(_quota("bielletta_ant", "lunghezza") - 20.0, -30.0, -27.0 - _quota("barra_stabilizzatrice_ant", "braccio"))
	var a := deg_to_rad(ANGOLO_SENSORE)
	_uscita_sensore = Vector3(-sin(a), 0, cos(a))


## Dal centro della testina a quello dello snodo interno.
func _tirante() -> float:
	return _quota("testina_sterzo_ant", "lunghezza") - PRESA_TIRANTE + _quota("tirante_sterzo_ant", "lunghezza")


## La cima scorre lungo lo stelo e il braccio non cambia lunghezza: la scocca deve inclinarsi un poco.
func _posa_scocca() -> void:
	var lungo := _quota("braccio_ant", "lunghezza")
	var giu := -_gamba.basis.y * corsa
	var basso := -0.2
	var alto := 0.2
	var prova := func(a: float) -> Transform3D:
		var g := Basis(Vector3.BACK, a)
		return Transform3D(g, _cima + giu - g * _cima)
	var cresce: bool = (prova.call(alto) * _boccola).distance_to(_sfera) > lungo
	for i in 40:
		var m := (basso + alto) / 2.0
		if ((prova.call(m) * _boccola).distance_to(_sfera) > lungo) == cresce:
			alto = m
		else:
			basso = m
	inclinazione = rad_to_deg((basso + alto) / 2.0)
	scocca = prova.call((basso + alto) / 2.0)


## Angolo attorno all'asse longitudinale che porta il lato interno del pezzo da `da` verso `a`.
static func _verso(da: Vector3, a: Vector3) -> float:
	return atan2(a.x - da.x, da.y - a.y)


func _metti(nome: String, dove: Vector3, giro := Basis()) -> void:
	(nodi[nome] as Node3D).transform = Transform3D(giro, dove / 1000.0)


func aggiorna() -> void:
	if nodi.is_empty() or cavo == null:
		return
	_posa_scocca()
	_braccio_e_sterzo()
	_semiasse()
	_barra()
	_sensore()


func _braccio_e_sterzo() -> void:
	var giro := Basis(Vector3.BACK, _verso(_sfera, scocca * _boccola))
	var fuori := Avantreno.lungo([Vector3.ZERO, Vector3(0, 90, 0), Vector3(120, 330, 0)], braccio_tolto)
	for n in ["ghisa", "gomma", "canotti"]:
		_metti("braccio " + n, _sfera + fuori, giro)
	_metti("braccio perno", _sfera + fuori)
	_metti("braccio cuffia", _sfera + fuori)
	for n in ["ghisa", "gomma", "canotti", "perno", "cuffia"]:
		nodi["braccio " + n].visible = braccio_tolto < 1.0
	_metti("culla", scocca * _boccola, scocca.basis)
	var m := _quota("culla_ant", "luce") / 2.0 + _quota("culla_ant", "spessore")
	var via := [95.0 * clampf(bulloni_braccio_tolti * 2.0, 0.0, 1.0), 95.0 * clampf(bulloni_braccio_tolti * 2.0 - 1.0, 0.0, 1.0)]
	var giri := via.map(func(d: float) -> Basis: return Basis(Vector3.UP, mano * TAU * minf(d, 22.0) / PASSO / 1000.0))
	_metti("bullone anteriore", scocca * (_boccola + Vector3(0, 0, -m - via[0])), scocca.basis * Basis(Vector3.RIGHT, -PI / 2.0) * giri[0])
	_metti("bullone posteriore", scocca * (_boccola + Vector3(0, 0, _quota("braccio_ant", "interasse_boccole") + m + via[1])), scocca.basis * Basis(Vector3.RIGHT, PI / 2.0) * giri[1])
	nodi["bullone anteriore"].visible = via[0] < 95.0
	nodi["bullone posteriore"].visible = via[1] < 95.0
	# Bullone del morsetto: testa davanti, dado dietro.
	var morsetto := Vector3(_sfera.x - 40.0, -42.0, 0)
	var avanti := Basis(Vector3.RIGHT, -PI / 2.0)
	var dado := clampf(bullone_sfera_tolto * 2.0, 0.0, 1.0)
	var vite := clampf(bullone_sfera_tolto * 2.0 - 1.0, 0.0, 1.0)
	_metti("bullone sfera", morsetto + Vector3(0, 0, -14.2 - 65.0 * vite), avanti)
	_metti("dado sfera", morsetto + Vector3(0, 0, 14.2 + 45.0 * dado), avanti * Basis(Vector3.UP, -mano * TAU * minf(0.045 * dado, 0.0136) / PASSO))
	# Testina: prima il dado, poi il cono sale fuori dal montante e il tirante si alza con lei.
	var svita := clampf(testina_tolta * 2.0, 0.0, 1.0)
	var centro := _testina + Vector3(-42.0 * clampf(testina_tolta * 2.0 - 1.0, 0.0, 1.0), 0, 0)
	var a := Basis(Vector3.BACK, _verso(centro, scocca * _snodo))
	_metti("testina fusione", centro, a)
	_metti("testina perno", centro)
	_metti("testina cuffia", centro)
	var punta := centro + a * Vector3(0, -_quota("testina_sterzo_ant", "lunghezza") + PRESA_TIRANTE, 0)
	_metti("tirante asta", punta, a)
	_metti("tirante zinco", punta, a)
	# La cremagliera scorre di quel poco che serve: la lunghezza del tirante e' fissa.
	var fermo := centro + a * Vector3(0, -_tirante(), 0)
	_metti("tirante snodo", fermo + Vector3(0, _quota("tirante_sterzo_ant", "lunghezza"), 0))
	_scatola(fermo, a)
	var su := Basis(Vector3.BACK, PI / 2.0)
	_metti("dado testina", _testina + Vector3(_quota("testina_sterzo_ant", "altezza_sfera") + 21.2 + 40.0 * svita, 0, 0), su * Basis(Vector3.UP, -mano * TAU * minf(0.04 * svita, 0.012) / PASSO))
	nodi["dado testina"].visible = testina_tolta < 1.0
	nodi["dado sfera"].visible = bullone_sfera_tolto < 1.0
	nodi["bullone sfera"].visible = bullone_sfera_tolto < 1.0


## Scatola e traversa stanno sulla scocca; la cuffia va dalla scatola alla gola del tirante.
func _scatola(fermo: Vector3, a: Basis) -> void:
	var s := Transform3D(scocca.basis, scocca.origin / 1000.0)
	for n in nodi:
		if n.begins_with("scatola "):
			nodi[n].transform = s * _centrali
	var c := Punti.punto("cremagliera")
	nodi["scatola cremagliera"].transform = Transform3D(Basis(), Vector3(0, (fermo.y - (scocca * _snodo).y) / 1000.0, 0)) * nodi["scatola cremagliera"].transform
	nodi["traversa"].transform = s
	for i in 2:
		var lato := 1.0 if i == 0 else -1.0
		var testa := Vector3(c.x + 14.0 - _quota("scatola_sterzo_ant", "altezza_orecchie") / 2.0 - 0.05, _mezzeria + lato * _quota("scatola_sterzo_ant", "distanza_fori") / 2.0, c.z + _quota("scatola_sterzo_ant", "indietro_fori"))
		_metti("vite scatola %d" % i, scocca * testa, scocca.basis * Basis(Vector3.BACK, PI / 2.0))
	if cuffia:
		var capo := scocca * Vector3(c.x, _mezzeria + _quota("scatola_sterzo_ant", "lunghezza_corpo") / 2.0 - Sterzo.COLLARE, c.z)
		var coda := fermo + a * Vector3(0, _quota("tirante_sterzo_ant", "posizione_gola") + Sterzo.BORDO_CUFFIA, 0)
		cuffia.piega(Transform3D(scocca.basis, capo), Transform3D(a, coda))


## Punto di una spezzata, un tratto alla volta.
static func lungo(tappe: Array, v: float) -> Vector3:
	var t := clampf(v, 0.0, 1.0) * (tappe.size() - 1)
	var i := mini(int(t), tappe.size() - 2)
	return tappe[i].lerp(tappe[i + 1], t - i)


func _semiasse() -> void:
	# Tolto il montante la semiasse resta appesa e scende un poco: va legata.
	var j := _giunto + Avantreno.lungo([Vector3.ZERO, Vector3(-36, 0, 0), Vector3(-36, 0, 0), Vector3(14, 0, 0)], montante_tolto)
	var c := scocca * _cambio
	var a := _verso(j, c)
	var centro := Vector3(0, -_quota("semiasse_ant", "centro_giunto_ruota"), 0)
	var giro := Basis(Vector3.BACK, a)
	# Finche' lo scanalato e' nel mozzo il codolo resta dritto; poi pende con l'albero.
	var pende := Basis(Vector3.BACK, a * clampf(montante_tolto * 3.0 - 2.0, 0.0, 1.0))
	_metti("semiasse giunto", j - pende * centro, pende)
	_metti("semiasse albero", j - giro * centro, giro)
	_piega("semiasse gomma", Transform3D(pende, j - pende * centro), Transform3D(giro, j - giro * centro))
	var fuori := j - giro * centro + giro * (centro + Vector3(0, _cambio.y - _giunto.y, 0))  # centro del tripode, sull'albero
	plunge = fuori.distance_to(c)
	var interno := Transform3D(scocca.basis, c - scocca.basis * (centro + Vector3(0, _cambio.y - _giunto.y, 0)))
	_metti("semiasse interno", interno.origin, interno.basis)
	_piega("semiasse gomma_cambio", interno, Transform3D(giro, j - giro * centro))
	var v := dado_tolto
	_metti("dado semiasse", Vector3(0, FACCIA_DADO + 70.0 * v, 0), Basis(Vector3.UP, mano * (TAU * 0.5 * dado_allentato + TAU * minf(70.0 * v, 20.0) / 1.5)))
	nodi["dado semiasse"].visible = v < 1.0


func _barra() -> void:
	var filetto := _quota("bielletta_ant", "ingombro_perno") - DORSO_BIELLETTA - _quota("bielletta_ant", "lunghezza_filetto")
	var dado := clampf(bielletta_tolta * 2.0, 0.0, 1.0)
	var alto := _linguetta + Vector3(0, 0, -filetto - 36.0 * clampf(bielletta_tolta * 2.0 - 1.0, 0.0, 1.0))
	var asse := scocca * _asse_barra
	var l := _quota("bielletta_ant", "lunghezza")
	var b := _quota("barra_stabilizzatrice_ant", "braccio")
	var spessore := _quota("barra_stabilizzatrice_ant", "spessore_occhio") / 2.0
	var snodo := func(g: float) -> Vector3: return asse + Vector3(b * sin(g), filetto + spessore, b * cos(g))
	# La barra gira nei suoi gommini finche' i due snodi distano quanto e' lunga la bielletta.
	var meno := -0.9
	var piu := 0.9
	for i in 40:
		var g := (meno + piu) / 2.0
		if snodo.call(g).distance_to(alto) < l:
			meno = g
		else:
			piu = g
	var angolo := (meno + piu) / 2.0
	var basso: Vector3 = snodo.call(angolo)
	bielletta_reale = basso.distance_to(alto)
	_metti("barra vernice", asse, Basis(Vector3.UP, angolo))
	_metti("barra gomma", asse, scocca.basis)
	_metti("barra zinco", asse, scocca.basis)
	var y := (alto - basso).normalized()
	var z := (Vector3.BACK - y * Vector3.BACK.dot(y)).normalized()
	var asta := Basis(y.cross(z), y, z)
	var dritto := Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK)
	_metti("bielletta vernice", alto, asta)
	_metti("bielletta gomma", alto, asta)
	_metti("bielletta perno_alto", alto, dritto)
	_metti("bielletta perno_basso", basso + dritto * Vector3(0, l, 0), dritto)
	var avanti := Basis(Vector3.RIGHT, -PI / 2.0)
	_metti("dado bielletta alto", _linguetta + Vector3(0, 0, 3.5 + 32.0 * dado), avanti * Basis(Vector3.UP, -mano * TAU * minf(0.032 * dado, 0.0215) / PASSO))
	nodi["dado bielletta alto"].visible = bielletta_tolta < 1.0
	_metti("dado bielletta basso", basso - Vector3(0, filetto + spessore * 2.0, 0))


func _sensore() -> void:
	var u := _uscita_sensore
	var via := Avantreno.lungo([Vector3.ZERO, u * 45.0, u * 45.0 + Vector3(-15, -40, 60)], sensore_tolto)
	var testa := u * (FACCIA_SENSORE + 13.0) + Vector3(0, Z_SENSORE, 0) + via
	var fermo := _gamba * Vector3(0, _quota("ammortizzatore_ant", "fermaglio_y"), _quota("ammortizzatore_ant", "fermaglio_indietro"))
	var libero := clampf(sensore_tolto * 2.0 - 1.0, 0.0, 1.0)
	var lungo_cavo := _quota("sensore_abs_ant", "lunghezza") - _quota("sensore_abs_ant", "fine_guaina")
	var verso := (scocca.basis * VERSO_CAVO).normalized()
	cavo.piega(testa, Vector3.DOWN, fermo.lerp(FERMAGLIO_LIBERO, libero), _gamba.basis.y, scocca * PASSACAVO + verso * lungo_cavo, verso, -u)
	var lato := (-u).cross(Vector3.DOWN)
	var vite := clampf(sensore_tolto * 2.0, 0.0, 1.0)
	_metti("vite sensore", u * (FACCIA_SENSORE + 6.0 + 40.0 * vite) - lato * _quota("sensore_abs_ant", "distanza_vite") + Vector3(0, Z_SENSORE, 0),
			Basis(Vector3.DOWN, u, Vector3.DOWN.cross(u)) * Basis(Vector3.UP, mano * TAU * minf(40.0 * vite, 14.0)))
	nodi["vite sensore"].visible = sensore_tolto < 1.0


## Cuffia con due ossa: un capo segue il giunto, l'altro l'albero, le pieghe stanno in mezzo.
func _cuffia(parte: MeshInstance3D, nome: String) -> Node3D:
	var y := parte.mesh.get_aabb()
	var ruota := nome == "gomma"  # quella interna ha il giunto dal lato opposto
	var capo := (y.end.y - 0.006) if ruota else (y.position.y + 0.006)
	var coda := (y.position.y + 0.006) if ruota else (y.end.y - 0.006)
	var s := Skeleton3D.new()
	for n in ["giunto", "albero"]:
		s.add_bone(n)
	var dati: Array = (parte.mesh as ArrayMesh).surface_get_arrays(0)
	var ossa := PackedInt32Array()
	var pesi := PackedFloat32Array()
	for v: Vector3 in dati[Mesh.ARRAY_VERTEX]:
		var p := clampf((v.y - capo) / (coda - capo), 0.0, 1.0)
		ossa.append_array([0, 1, 0, 0])
		pesi.append_array([1.0 - p, p, 0.0, 0.0])
	dati[Mesh.ARRAY_BONES] = ossa
	dati[Mesh.ARRAY_WEIGHTS] = pesi
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dati)
	m.surface_set_material(0, parte.mesh.surface_get_material(0))
	parte.mesh = m
	parte.custom_aabb = y.grow(0.08)
	s.add_child(parte)
	parte.skin = s.create_skin_from_rest_transforms()
	parte.skeleton = NodePath("..")
	return s


func _piega(nome: String, capo: Transform3D, coda: Transform3D) -> void:
	var s := nodi[nome] as Skeleton3D
	s.set_bone_pose(0, Transform3D(capo.basis, capo.origin / 1000.0))
	s.set_bone_pose(1, Transform3D(coda.basis, coda.origin / 1000.0))
