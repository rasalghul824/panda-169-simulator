class_name ImpiantoFreni
extends Montaggio
## Impianto frenante di tutta l'auto: pedale, servofreno, pompa, ABS, tubi, quattro freni e freno a mano.
## Coordinate come Sterzo: origine sulla ruota anteriore destra, auto sollevata. Posizioni uguali a tests/freni.py.

const FLANGIA_POMPA := 106.0   ## Dalla paratia.
const FACCIA_DADO_SERVO := 6.05
const FACCIA_DADO_POMPA := 10.05
const LUCE_PISTONI := 14.0     ## Tra il pistone di dietro e quello davanti, a riposo.
const CIRCUITI := {"a": ["mandata_a", "ant_dx", "post_sx"], "b": ["mandata_b", "ant_sx", "post_dx"]}
const TINTE := {"a": Color(1.0, 0.72, 0.1), "b": Color(0.15, 0.6, 1.0)}
const NASCOSTI_DAVANTI := ["Montante", "Anello", "Gamba", "Attacco", "Avantreno", "Terra"]
const NASCOSTI_DIETRO := ["Scocca", "Molla", "Vite alta", "Tampone", "Gomma molla", "Bullone basso", "Dado basso"]
const SPURGO_ANT := Vector3(-24, -58, -42.3)   ## Punta della vite di spurgo, nel sistema della pinza.
const SPURGO_POST := Vector3(-77, -69, 0)
const RUOTE := ["posteriore destra", "anteriore sinistra", "posteriore sinistra", "anteriore destra"]  ## Ordine dello spurgo.
const PASSI := [
	["Premi il pedale", "pedale", 1.0, "Il servofreno aiuta il piede e la pompa mette in pressione due circuiti separati e incrociati: giallo anteriore destra e posteriore sinistra, azzurro gli altri due."],
	["Rilascia il pedale", "pedale", 0.0, "I pistoni della pompa tornano indietro e scoprono i fori del serbatoio: la pressione si scarica tutta."],
	["Simula una perdita", "guasto", 1.0, "Il circuito azzurro è rotto: il pedale scende molto di più, ma il giallo frena ancora una ruota davanti e quella dietro opposta. Fermarsi subito."],
	["Ripara la perdita", "guasto", 0.0, "Tubo nuovo e spurgo. Le prove su pedale e tubi si fanno sempre prima di muovere l'auto."],
	["Tira il freno a mano", "leva_tirata", 1.0, "La leva tira il bilanciere, che divide la forza sui due cavi. Dietro, le leve allargano le ganasce: niente liquido, è un impianto meccanico."],
	["Rilascia il freno a mano", "leva_tirata", 0.0, "Ruote dietro libere. Se la leva sale troppo, prima si controllano le ganasce e i loro registri; il dado in fondo al tirante si tocca per ultimo."],
	["Svuota il serbatoio", "serbatoio_svuotato", 1.0, "Per cambiare la pompa: aspira il liquido con una siringa pulita e copri la vernice, perché la corrode."],
	["Stacca i tubi dalla pompa", "tubi_pompa_staccati", 1.0, "Chiave per raccordi da 11, mai quella a forchetta. Tappa subito tubi e fori: nel gruppo ABS non deve entrare aria né sporco."],
	["Togli la pompa", "pompa_tolta", 1.0, "Due dadi, poi esce in avanti col serbatoio. Non piegare i tubi rigidi."],
	["Sgancia il pedale", "pedale_sganciato", 1.0, "In abitacolo: via lo spinotto tra pedale e asta, poi i quattro dadi della pedaliera."],
	["Togli il servofreno", "servofreno_tolto", 1.0, "Stacca il tubo di depressione ed estrai il servofreno in avanti, dritto, con la sua asta."],
	["Rimetti il servofreno", "servofreno_tolto", 0.0, "Guarnizione sulla paratia in ordine. L'asta deve finire nella forcella del pedale."],
	["Aggancia il pedale", "pedale_sganciato", 0.0, "Quattro dadi M8 a 22 Nm, dal manuale Fiat. Spinotto e fermo: senza il fermo il pedale può staccarsi."],
	["Rimetti la pompa", "pompa_tolta", 0.0, "Se è nuova, riempila e pompa a mano sul banco finché non fa più bolle: lo spurgo sarà molto più breve."],
	["Avvita i tubi", "tubi_pompa_staccati", 0.0, "Imbocca i raccordi con le dita per non rovinare il filetto, poi 16 Nm, dal manuale Fiat."],
	["Riempi il serbatoio", "serbatoio_svuotato", 0.0, "Liquido nuovo, da una confezione appena aperta, della classe scritta sul libretto. Il livello va tenuto d'occhio per tutto lo spurgo."],
	["Spurga dietro a destra", "spurgo", 1.0, "In due: uno preme e tiene, l'altro apre la vite, guarda le bolle e chiude PRIMA che il pedale risalga. Ordine delle ruote da confermare sul manuale."],
	["Spurga davanti a sinistra", "spurgo", 2.0, "È la ruota dello stesso circuito. Il tubo resta immerso nella bottiglia. Rabbocca: se il serbatoio si svuota si ricomincia da capo."],
	["Spurga dietro a sinistra", "spurgo", 3.0, "Vite di spurgo dura: sbloccante e chiave a bussola. Se si spezza bisogna cambiare il cilindretto."],
	["Spurga davanti a destra", "spurgo", 4.0, "Finché il liquido esce chiaro e senza bolle. Se è entrata aria nel gruppo ABS serve lo strumento di diagnosi."],
	["Chiudi e prova", "spurgo", 5.0, "Cappucci sulle viti, livello al massimo, tappo. Pedale alto e duro, nessuna goccia ai raccordi. Prima prova da fermo, poi a passo d'uomo."],
]

## Dove guarda la camera in ogni passo: punto (m), distanza, rotazione. Gli altri passi mostrano tutta l'auto.
const SGUARDI := {
	"leva_tirata": [Vector3(-0.02, -0.69, 1.62), 2.0, Vector2(0.75, 0.6)],
	"serbatoio_svuotato": [Vector3(-0.46, -0.88, 0.13), 0.75, Vector2(0.9, 0.45)],
	"tubi_pompa_staccati": [Vector3(-0.46, -0.88, 0.13), 0.75, Vector2(0.9, 0.45)],
	"pompa_tolta": [Vector3(-0.46, -0.88, 0.13), 0.85, Vector2(0.9, 0.45)],
	"pedale_sganciato": [Vector3(-0.42, -0.9, 0.38), 0.85, Vector2(-0.9, 0.3)],
	"servofreno_tolto": [Vector3(-0.42, -0.9, 0.25), 1.1, Vector2(0.9, 0.35)],
	"spurgo 1": [Vector3(0.05, -0.12, 2.38), 1.0, Vector2(-2.2, 0.25)],
	"spurgo 2": [Vector3(0.0, -1.3, -0.03), 0.95, Vector2(0.75, 0.3)],
	"spurgo 3": [Vector3(0.05, -1.24, 2.38), 1.0, Vector2(-0.95, 0.25)],
	"spurgo 4": [Vector3(0.0, -0.08, -0.03), 0.95, Vector2(2.4, 0.3)],
}

var centro := Vector3(-0.2, -0.68, 0.98)
var davanti: Array[FrenoAnteriore] = []
var dietro: Array[SospensionePosteriore] = []
var flessibili: Array[TuboFlessibile] = []
var pressione := {"a": 0.0, "b": 0.0}  ## 0 = scarico, 1 = pressione di una frenata.
var avanzamento := [0.0, 0.0]          ## mm: pistone di dietro, pistone davanti.
var bottiglia: Node3D
var _tubetto: MeshInstance3D
var _luci := {}
var _q := {}

var pedale := 0.0:
	set(v):
		pedale = v
		_posa()
## 1 = circuito azzurro rotto, col pedale premuto.
var guasto := 0.0:
	set(v):
		guasto = v
		_posa()
var leva_tirata := 0.0:
	set(v):
		leva_tirata = v
		_posa()
var serbatoio_svuotato := 0.0:
	set(v):
		serbatoio_svuotato = v
		_posa()
var tubi_pompa_staccati := 0.0:
	set(v):
		tubi_pompa_staccati = v
		_posa()
var pompa_tolta := 0.0:
	set(v):
		pompa_tolta = v
		_posa()
var pedale_sganciato := 0.0:
	set(v):
		pedale_sganciato = v
		_posa()
var servofreno_tolto := 0.0:
	set(v):
		servofreno_tolto = v
		_posa()
## 1-4 = ruota che si sta spurgando, nell'ordine di RUOTE; 5 = finito.
var spurgo := 0.0:
	set(v):
		spurgo = 0.0 if v >= 5.0 else v
		pedale = absf(sin(v * PI * 2.0)) * 0.9 if v > 0.0 and v < 4.99 else 0.0
		_attacca_bottiglia(roundi(v))


func _quota(id: String, nome: String) -> float:
	if not _q.has(id):
		_q[id] = Parte.carica(id)
	return _q[id].quota(nome)


func monta(usato: bool) -> void:
	for p in [["pedale", "pedale_freno"], ["servo", "servofreno"], ["pompa", "pompa_freni"], ["serbatoio", "serbatoio_freni"], ["abs", "centralina_abs"], ["tubi", "tubi_freno"], ["leva", "leva_freno_mano"]]:
		_parti(p[0], p[1], _stato(p[1], usato))
	for l in ["destro", "sinistro"]:
		_parti("cavo " + l, "cavo_freno_mano", l)
	var servo := Punti.punto("servofreno")
	var i := _quota("servofreno", "interasse_prigionieri") / 2.0
	var k := 0
	for a in [-1.0, 1.0]:
		for d in [-1.0, 1.0]:
			_aggiungi("Dado servo %d" % k, "dado_servofreno", usato, Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), servo + Vector3(a * i, d * i, FACCIA_DADO_SERVO)))
			k += 1
	var j := _quota("pompa_freni", "interasse_fori") / 2.0
	for n in 2:
		_aggiungi("Dado pompa %d" % n, "dado_pompa_freni", usato, Transform3D(Basis(Vector3.RIGHT, PI / 2.0), servo + Vector3(0, (2 * n - 1) * j, -FLANGIA_POMPA - FACCIA_DADO_POMPA)))
	for c in CIRCUITI:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.10, 0.12, 0.11) if not usato else Color(0.33, 0.17, 0.09)
		m.metallic = 0.4
		m.roughness = 0.45
		m.emission_enabled = true
		m.emission = TINTE[c]
		_luci[c] = m
		for n in CIRCUITI[c]:
			(pezzi["tubi " + n] as MeshInstance3D).material_override = m
	for s in 2:
		_monta_lato(s == 1, usato)
	bottiglia = Parte.carica("bottiglia_spurgo").modello("attrezzo")
	bottiglia.name = "Bottiglia"
	add_child(bottiglia)
	_tubetto = MeshInstance3D.new()
	_tubetto.name = "Tubetto"
	var gomma := StandardMaterial3D.new()
	gomma.albedo_color = Color(0.75, 0.6, 0.3, 0.7)
	gomma.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_tubetto.material_override = gomma
	add_child(_tubetto)
	_attacca_bottiglia(0)
	_posa()


func _monta_lato(sinistra: bool, usato: bool) -> void:
	var lato := Node3D.new()
	lato.name = "Lato sinistro" if sinistra else "Lato destro"
	if sinistra:
		lato.transform = Montaggio.specchio(Punti.numero("mezzeria"))
	add_child(lato)
	var f := FrenoAnteriore.new()
	f.name = "Anteriore"
	lato.add_child(f)
	f.monta("usurato" if usato else "nuovo", "usurata" if usato else "nuova", "usata" if usato else "nuova", sinistra)
	f.ruota_tolta = 1.0
	for n in NASCOSTI_DAVANTI:
		(f.get_node(n) as Node3D).visible = false
	for n in f.bulloni_montante + f.dadi_montante:
		n.visible = false
	davanti.append(f)
	var d := SospensionePosteriore.new()
	d.name = "Posteriore"
	lato.add_child(d)
	d.monta(usato, sinistra)
	d.position = Punti.punto("posteriore") / 1000.0
	d.ruota_tolta = 1.0
	d.a_terra = 0.0
	for n in d.pezzi:
		if n in NASCOSTI_DIETRO or n.begins_with("Ammortizzatore"):
			d.pezzi[n].visible = false
	dietro.append(d)
	var rigido := Parte.carica("tubo_assale_post").modello(_stato("tubo_assale_post", usato))
	rigido.name = "Tubo assale"
	d.mobile.add_child(rigido)
	var t := TuboFlessibile.new()
	t.name = "Flessibile"
	t.prepara(Parte.carica("tubo_freno_post"), _stato("tubo_freno_post", usato), 30.0)
	d.add_child(t)
	t.piega_libera(Punti.punto("tubo_post_assale"), Punti.punto("tubo_post_assale_verso").normalized(), Punti.punto("tubo_post_scocca"), Punti.punto("tubo_post_scocca_verso").normalized())
	flessibili.append(t)


static func _attorno(p: Vector3, angolo: float) -> Transform3D:
	var b := Basis(Vector3.UP, angolo)
	return Transform3D(b, (p - b * p) / 1000.0)


func _posa() -> void:
	if flessibili.size() < 2:
		return
	# Pompa: con un circuito rotto il primo pistone va a vuoto finche' non tocca il secondo.
	var corsa := _quota("pompa_freni", "corsa")
	var rotto := guasto > 0.0
	var forza := maxf(pedale, guasto)
	avanzamento = [(corsa + LUCE_PISTONI if rotto else corsa) * forza, corsa * forza]
	pressione = {"a": forza, "b": 0.0 if rotto else forza}
	for c in _luci:
		_luci[c].emission_energy_multiplier = 1.6 * pressione[c]
	var via_pompa := Avantreno.lungo([Vector3.ZERO, Vector3(0, 0, -0.14), Vector3(-0.35, 0, -0.14)], clampf(pompa_tolta * 2.0 - 1.0, 0.0, 1.0))
	var via_servo := Avantreno.lungo([Vector3.ZERO, Vector3(0, 0, -0.16), Vector3(-0.4, 0, -0.16)], servofreno_tolto)
	for n in ["pompa alluminio", "serbatoio plastica", "serbatoio tappo", "serbatoio gommino_a", "serbatoio gommino_b", "serbatoio liquido", "pompa pistone_a", "pompa pistone_b"]:
		_sposta(n, via_pompa)
		_nascondi(n, pompa_tolta)
	pezzi["pompa pistone_a"].position.z -= avanzamento[0] / 1000.0
	pezzi["pompa pistone_b"].position.z -= avanzamento[1] / 1000.0
	var liquido: Node3D = pezzi["serbatoio liquido"]
	var fondo := (liquido as MeshInstance3D).get_aabb().end.x  # il fondo sta dal lato +X
	var pieno := 1.0 - 0.98 * serbatoio_svuotato
	liquido.scale = Vector3(pieno, 1, 1)
	liquido.position.x += fondo * (1.0 - pieno)
	for n in 2:
		pezzi["Dado pompa %d" % n].transform = _sede[pezzi["Dado pompa %d" % n]] * _svitato(clampf(pompa_tolta * 2.0, 0.0, 1.0), 12.0)
		_nascondi("Dado pompa %d" % n, clampf(pompa_tolta * 2.0, 0.0, 1.0))
	for n in ["servo guscio", "servo asta", "servo puntale", "servo valvola"]:
		_sposta(n, via_servo)
		_nascondi(n, servofreno_tolto)
	for n in ["servo asta", "servo puntale"]:
		pezzi[n].position.z -= avanzamento[0] / 1000.0
	# Pedale: ruota attorno al perno quanto basta per spingere l'asta.
	var perno := Punti.punto("pedale_perno")
	var giro := _attorno(perno, asin(avanzamento[0] / _quota("pedale_freno", "braccio_corto")))
	for n in ["braccio", "gomma", "spinotto"]:
		pezzi["pedale " + n].transform = giro
	var sgancia := clampf(pedale_sganciato * 2.0, 0.0, 1.0)
	pezzi["pedale spinotto"].position.y += 0.07 * sgancia
	_nascondi("pedale spinotto", sgancia)
	for n in 4:
		var nome := "Dado servo %d" % n
		var v := clampf(pedale_sganciato * 2.0 - 1.0, 0.0, 1.0)
		pezzi[nome].transform = _sede[pezzi[nome]] * _svitato(v, 16.0)
		_nascondi(nome, v)
	for n in ["raccordi_pompa", "mandata_a", "mandata_b"]:
		_sposta("tubi " + n, Vector3(0, 0.03, 0) * tubi_pompa_staccati)
	_freno_a_mano()


## Un dado che si allontana dalla faccia d'appoggio girando in senso antiorario, visto da chi lo svita.
func _svitato(v: float, presa: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, -TAU * minf(40.0 * v, presa) / 1.25), Vector3(0, -0.04 * v, 0))


func _freno_a_mano() -> void:
	var perno := Punti.punto("leva_perno")
	var a := deg_to_rad(_quota("leva_freno_mano", "angolo_tirata")) * leva_tirata
	var giro := _attorno(perno, a)
	for n in ["leva", "manico", "pulsante", "spina"]:
		pezzi["leva " + n].transform = giro
	var attacco := perno + Vector3(45, 0, 4)
	var tira := (giro.basis * (attacco - perno) + perno - attacco) / 1000.0
	pezzi["leva tirante"].position = tira
	for n in ["leva bilanciere", "leva registro"]:
		pezzi[n].position = Vector3(0, 0, tira.z)
	for l in ["destro", "sinistro"]:
		for n in ["fune", "fermacavo"]:
			pezzi["cavo %s %s" % [l, n]].position = Vector3(0, 0, tira.z)
	for d in dietro:
		d.freno.freno_a_mano_rilasciato = 1.0 - leva_tirata


func _attacca_bottiglia(ruota: int) -> void:
	if bottiglia == null:
		return
	bottiglia.visible = ruota >= 1 and ruota <= 4
	_tubetto.visible = bottiglia.visible
	if not bottiglia.visible:
		return
	var sinistra := ruota in [2, 3]
	var lato: Node3D = get_node("Lato sinistro" if sinistra else "Lato destro")
	var punta: Vector3
	var verso: Vector3
	if ruota % 2 == 1:
		punta = lato.transform * ((Punti.punto("posteriore") + SPURGO_POST) / 1000.0)
		verso = lato.transform.basis * Vector3.DOWN
	else:
		var f := davanti[1 if sinistra else 0]
		var t := lato.transform * f.gruppo.transform * f.cerniera.transform * (f.cerniera.get_node("Pinza") as Node3D).transform
		punta = t * (SPURGO_ANT / 1000.0)
		verso = t.basis * Vector3.FORWARD
	var posteriore := ruota % 2 == 1
	var dentro := (-0.09 if posteriore else -0.16) * (-1.0 if sinistra else 1.0)  # dietro sta fuori dal piatto della molla
	var su := Basis(Vector3.BACK, PI / 2.0)  # +Y del modello verso l'alto
	bottiglia.transform = Transform3D(su, punta + Vector3(0.26, dentro, 0.19 if posteriore else -0.06))
	var bocca := bottiglia.position + Vector3(-0.129, 0, 0)
	var c := Curve3D.new()
	c.bake_interval = 0.004
	c.add_point(punta - verso * 0.006, Vector3.ZERO, verso * 0.09)
	c.add_point(bocca, Vector3(-0.10, 0, 0), Vector3.ZERO)
	c.add_point(bocca + Vector3(0.115, 0, 0))
	_tubetto.mesh = _tubo(c.get_baked_points(), 0.0032)


static func _tubo(punti: PackedVector3Array, r: float) -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x := Vector3.ZERO
	var giri := []
	for i in punti.size():
		var t := (punti[mini(i + 1, punti.size() - 1)] - punti[maxi(i - 1, 0)]).normalized()
		x = (t.cross(Vector3.BACK if absf(t.z) < 0.9 else Vector3.RIGHT) if i == 0 else x - t * x.dot(t)).normalized()
		var y := t.cross(x)
		giri.append(range(9).map(func(k: int) -> Array:
			var n := x * cos(TAU * k / 8.0) + y * sin(TAU * k / 8.0)
			return [n, punti[i] + n * r]))
	for i in giri.size() - 1:
		for k in 8:
			for q in [[i, k], [i, k + 1], [i + 1, k], [i, k + 1], [i + 1, k + 1], [i + 1, k]]:
				s.set_normal(giri[q[0]][q[1]][0])
				s.add_vertex(giri[q[0]][q[1]][1])
	return s.commit()


## Corsa del pedale al piede, mm.
func corsa_pedale() -> float:
	return avanzamento[0] * _quota("pedale_freno", "braccio_lungo") / _quota("pedale_freno", "braccio_corto")
