class_name Raffreddamento
extends Montaggio
## Radiatore, elettroventola, manicotti e vaschetta attorno al motore. La temperatura comanda tutto: termostato, ventola, livello.
## Posizioni, linee d'asse e soglie da res://dati/raffreddamento.json, scritto da blender/raffreddamento.py. Stessi conti di tests/raffreddamento.py: cambiarli insieme.
## Coordinate dell'auto come Sterzo, mm. Temperature in gradi centigradi.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const FREDDO := 20.0
const BOLLE := 24        ## Palline che mostrano il giro dell'acqua.
const VELOCE := 260.0    ## mm al secondo, a termostato tutto aperto.
const TINTA_FREDDA := Color(0.16, 0.42, 0.9)
const TINTA_CALDA := Color(0.95, 0.2, 0.08)
## In trasparenza la ventola si schiarisce, per vederla girare dietro il radiatore.
const CHIARI := ["elettroventola girante", "elettroventola motore"]
## Pezzi che diventano trasparenti: "id materiale".
const VELATI := ["radiatore vaschette", "radiatore tubi", "radiatore alette", "elettroventola telaio", "vaschetta_acqua plastica", "manicotto_superiore gomma", "manicotto_inferiore gomma", "tubo_vaschetta gomma", "tubo_sfiato gomma", "tubo_acqua ferro"]
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a].
const MOSSE := {
	"tappo_tolto": [["tappo_vaschetta", SU * 130, 0.0, 1.0]],
	"manicotto_basso_tolto": [["fascetta_grande manicotto_inferiore", DIETRO * 40 - SU * 170, 0.0, 0.5], ["fascetta_media manicotto_inferiore", -DIETRO * 40 - SU * 170, 0.0, 0.5], ["manicotto_inferiore", -SU * 260, 0.4, 1.0]],
	"manicotto_alto_tolto": [["fascetta_grande manicotto_superiore", SU * 170, 0.0, 0.5], ["fascetta_media manicotto_superiore", SU * 170, 0.0, 0.5], ["manicotto_superiore", SU * 260, 0.4, 1.0]],
	"ventola_tolta": [["vite_ventola", "vite", 0.0, 0.4], ["elettroventola", SU * 420, 0.4, 1.0]],
	"tubetti_tolti": [["fascetta_piccola", -DX * 120, 0.0, 0.5], ["tubo_vaschetta", -DX * 260, 0.4, 1.0], ["tubo_sfiato", SU * 160, 0.2, 0.8]],
	"radiatore_tolto": [["vite_spurgo_radiatore", "vite", 0.0, 0.3], ["gommino_radiatore 0", SU * 120, 0.2, 0.5], ["gommino_radiatore 1", SU * 120, 0.2, 0.5], ["radiatore", SU * 480, 0.4, 0.9], ["gommino_radiatore 2", -SU * 80, 0.7, 1.0], ["gommino_radiatore 3", -SU * 80, 0.7, 1.0]],
	"vaschetta_tolta": [["vaschetta_acqua", SU * 260, 0.0, 1.0]],
	"tubo_acqua_tolto": [["vite_tubo_acqua", "vite", 0.0, 0.4], ["tubo_acqua", -DX * 16, 0.4, 0.6], ["tubo_acqua", SU * 55, 0.6, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Motore freddo, 20 gradi. La pompa gira ma il termostato è chiuso: l'acqua resta nel motore, così si scalda presto."],
	["Scalda il motore", "temperatura", 80.0, "A 80 gradi il manicotto alto è ancora freddo: è giusto così. Nella vaschetta il livello comincia a salire, perché l'acqua si dilata."],
	["Apri il termostato", "temperatura", 95.0, "A 87 gradi apre. Segui le palline: acqua calda in alto a sinistra, attraverso il radiatore, fredda in basso a destra, poi alla pompa. Toccando il manicotto alto lo senti scaldare di colpo."],
	["Resta fermo in coda", "temperatura", 98.0, "Senza aria di marcia non basta: a circa 97 gradi parte la ventola, prima velocità. La soglia è stimata, va confermata."],
	["Fa molto caldo", "temperatura", 103.0, "Seconda velocità. Se la prima non va e la seconda sì, di solito è la resistenza, non la ventola."],
	["Riprendi a viaggiare", "temperatura", 90.0, "L'aria della marcia raffredda da sola: la ventola si ferma sotto i 92 gradi circa."],
	["Lascia raffreddare", "temperatura", 20.0, "PERICOLO: a caldo il tappo non si tocca. L'impianto è a 1,4 bar: togliendolo l'acqua bolle di colpo e ti ustiona. Aspetta un paio d'ore."],
	["Richiudi", "spaccato", 0.0, "Adesso si smonta. Chiave tolta, spina della ventola staccata: può partire da sola."],
	["Togli il tappo", "tappo_tolto", 1.0, "Solo a motore freddo, con uno straccio, piano. Si toglie per primo: entra aria e l'acqua scende meglio."],
	["Apri lo spurgo", "spurgo_aperto", 1.0, "La vite in cima al radiatore. L'altra è rossa, sul tubo del riscaldamento vicino alla paratia: si vede nella vista 'Aria'."],
	["Scola l'impianto", "manicotto_basso_tolto", 1.0, "Bacinella da 6 litri sotto, poi stacca il manicotto basso dal radiatore. L'antigelo è velenoso e dolce: lontano da bambini e animali. Va all'isola ecologica. Rovina anche la vernice."],
	["Togli il manicotto alto", "manicotto_alto_tolto", 1.0, "Allenta le fascette e falle scorrere. Se la gomma è incollata ruotala, non fare leva: il bocchettone di plastica si spezza."],
	["Togli la ventola", "ventola_tolta", 1.0, "Quattro viti nella plastica. Sfila il telaio verso l'alto senza strisciare sulle alette."],
	["Stacca i tubetti", "tubetti_tolti", 1.0, "Quello grosso va alla vaschetta, quello sottile è lo sfiato. Segna dove passano."],
	["Togli il radiatore", "radiatore_tolto", 1.0, "Sta appoggiato su gommini. Copri le alette con un cartone: si piegano con niente. Sull'auto prima vanno tolte staffe e traversa superiore: vista 'Scocca'."],
	["Togli la vaschetta", "vaschetta_tolta", 1.0, "Lavala con acqua calda. Se è gialla e opaca non leggi più il livello: cambiala."],
	["Togli il tubo di ferro", "tubo_acqua_tolto", 1.0, "Solo se è arrugginito o perde. Motore FREDDO: passa dietro lo scarico. Via il paracalore e il manicotto del riscaldamento, poi la vite da 10: se è dura si spezza. Tira verso il cambio finché esce dalla pompa, poi giralo e sfilalo."],
	["Rimetti il tubo di ferro", "tubo_acqua_tolto", 0.0, "Togli la guarnizione vecchia se è rimasta nella sede. Quella nuova con un velo d'acqua saponata, mai olio minerale. Spingi il tubo verso la distribuzione finché la staffa combacia col suo foro."],
	["Rimetti la vaschetta", "vaschetta_tolta", 0.0, "Tubi rivolti dalla parte giusta prima di fissarla."],
	["Rimetti il radiatore", "radiatore_tolto", 0.0, "Gommini morbidi e al loro posto, sotto e sopra: deve muoversi appena, non ballare."],
	["Attacca i tubetti", "tubetti_tolti", 0.0, "Lontano dalla ventola e dallo scarico."],
	["Rimetti la ventola", "ventola_tolta", 0.0, "Girala a mano: non deve toccare il telaio. Viti nella plastica, poca coppia. Riattacca la spina."],
	["Metti il manicotto alto", "manicotto_alto_tolto", 0.0, "Infilalo tutto, oltre il bordino. La fascetta va dietro il bordino, non sopra."],
	["Metti il manicotto basso", "manicotto_basso_tolto", 0.0, "Fascetta nuova. Ora riempi piano dalla vaschetta: PARAFLU UP e acqua demineralizzata, metà e metà. Non mescolare antigelo di altro tipo."],
	["Chiudi lo spurgo", "spurgo_aperto", 0.0, "Quando dalla vite esce liquido senza bolle. Prima questa, poi quella sul tubo del riscaldamento."],
	["Metti il tappo", "tappo_tolto", 0.0, "Livello tra MIN e MAX a freddo, tappo stretto a mano. Riscaldamento dell'abitacolo tutto aperto."],
	["Prova a caldo", "temperatura", 98.0, "Accendi e aspetta la ventola guardando la lancetta. Manicotto alto caldo, nessuna goccia, aria calda in abitacolo. Se la lancetta va nel rosso, spegni subito."],
	["Ricontrolla a freddo", "temperatura", 20.0, "Il giorno dopo il livello può essere sceso: l'ultima aria è uscita. Rabbocca. Se cala ancora c'è una perdita."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const SGUARDI := {
	"tappo_tolto": [Vector3(-0.38, -1.0, -0.36), 0.85, Vector2(2.6, 0.55)],
	"spurgo_aperto": [Vector3(-0.33, -0.95, -0.45), 0.8, Vector2(2.6, 0.55)],
	"manicotto_basso_tolto": [Vector3(-0.1, -0.4, -0.42), 0.75, Vector2(0.15, 0.1)],
	"manicotto_alto_tolto": [Vector3(-0.3, -0.83, -0.33), 0.85, Vector2(-1.9, 0.75)],
	"ventola_tolta": [Vector3(-0.25, -0.66, -0.45), 1.35, Vector2(-0.8, 0.5)],
	"tubetti_tolti": [Vector3(-0.22, -1.02, -0.42), 0.95, Vector2(-2.7, 0.3)],
	"radiatore_tolto": [Vector3(-0.3, -0.66, -0.48), 1.6, Vector2(2.3, 0.3)],
	"vaschetta_tolta": [Vector3(-0.38, -1.0, -0.36), 1.0, Vector2(2.6, 0.45)],
	"tubo_acqua_tolto": [Vector3(-0.2, -0.6, -0.3), 1.0, Vector2(1.45, 0.12)],
}

var centro := Vector3(-0.2, -0.68, -0.36)
var motore: Motore
var moti := {}
var linee := {}
var voci: Array[Dictionary] = []
var bolle: Array[MeshInstance3D] = []
var ventola := 0          ## 0 ferma, 1 prima velocita', 2 seconda.
var giro_ventola := 0.0   ## Gradi.
var flusso := 0.0         ## mm percorsi dall'acqua.
var _strada := PackedVector3Array()
var _lunga := 0.0
var _fondo := 0.0         ## x del fondo del liquido, metri.
var _alto_a_freddo := 0.0 ## Liquido nella vaschetta com'e' nel modello, mm.
var _stato_passi := {}
var _veli := {}
var _chiaro := StandardMaterial3D.new()

var temperatura := FREDDO:
	set(v):
		temperatura = v
		# Isteresi: parte a una soglia e si ferma piu' in basso.
		if v >= moti.soglie.ventola_forte:
			ventola = 2
		elif v >= moti.soglie.ventola:
			ventola = 1
		elif v <= moti.soglie.ventola_ferma:
			ventola = 0
		elif ventola == 2:
			ventola = 1
		_posa()
var spaccato := 0.0:
	set(v):
		spaccato = v
		motore.spaccato = v
		_posa()
## Vite di spurgo: due giri bastano, non si toglie.
var spurgo_aperto := 0.0:
	set(v):
		spurgo_aperto = v
		_posa()


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool, con_auto := true) -> void:
	motore = Motore.new()
	motore.name = "Motore"
	add_child(motore)
	motore.monta(usato, con_auto)
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/raffreddamento.json"))
	moti = dati.moti
	for s in dati.sedi:
		var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]))
		if s.has("base"):
			dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
		var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato)))
		for m in parti:
			var nome := "%s %s" % [s.nome, m]
			_metti(nome, parti[m], dove)
			var mosse := []
			for passo in MOSSE:
				for x in MOSSE[passo]:
					if nome.begins_with(x[0]):
						mosse.append([passo] + x)
			voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse})
	var liquido: AABB = pezzi["vaschetta_acqua liquido"].mesh.get_aabb()
	_alto_a_freddo = liquido.size.x * 1000.0
	_fondo = liquido.end.x
	for k in ["calda", "radiatore", "fredda"]:
		linee[k] = PackedVector3Array(dati.linee[k].map(func(p: Array) -> Vector3: return Vector3(p[0], p[1], p[2])))
		_strada.append_array(linee[k])
	for i in _strada.size() - 1:
		_lunga += _strada[i].distance_to(_strada[i + 1])
	var sfera := SphereMesh.new()
	sfera.radius = 0.007
	sfera.height = 0.014
	for i in BOLLE:
		var n := MeshInstance3D.new()
		n.mesh = sfera
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		n.material_override = mat
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		bolle.append(n)
	_chiaro.albedo_color = Color(0.82, 0.84, 0.86)
	_chiaro.roughness = 0.5
	temperatura = FREDDO


# --- Conti ------------------------------------------------------------------------------------------------------------
## Quanto e' aperto il termostato, 0-1.
func apertura() -> float:
	return clampf((temperatura - moti.soglie.apre) / (moti.soglie.aperto - moti.soglie.apre), 0.0, 1.0)


## Di quanti mm sale il livello nella vaschetta: il liquido dell'impianto si dilata e lo spazio e' solo li'.
func salita() -> float:
	return moti.litri * 1e6 * moti.dilatazione * (temperatura - FREDDO) / moti.area_vaschetta


func scolato() -> bool:
	return _stato_passi.get("manicotto_basso_tolto", 0.0) > 0.0


## Temperatura lungo il giro (0 = termostato, 1 = pompa): il radiatore ne toglie una parte.
func _calda_a(t: float) -> float:
	var a := linee_a("calda") / _lunga
	var b := a + linee_a("radiatore") / _lunga
	return 1.0 - smoothstep(a, b, t)


func linee_a(k: String) -> float:
	var l := 0.0
	for i in linee[k].size() - 1:
		l += linee[k][i].distance_to(linee[k][i + 1])
	return l


## Punto della strada dell'acqua a s mm dal termostato.
func _sulla_strada(s: float) -> Vector3:
	for i in _strada.size() - 1:
		var d := _strada[i].distance_to(_strada[i + 1])
		if s <= d and d > 0.0:
			return _strada[i].lerp(_strada[i + 1], s / d)
		s -= d
	return _strada[-1]


func _process(delta: float) -> void:
	if ventola == 0 and (apertura() == 0.0 or spaccato == 0.0):
		return
	giro_ventola = fposmod(giro_ventola + delta * [0.0, 700.0, 1300.0][ventola], 360.0)
	flusso = fposmod(flusso + delta * VELOCE * apertura(), _lunga)
	_gira()


func _gira() -> void:
	var v: Dictionary = voci.filter(func(x: Dictionary) -> bool: return x.nome == "elettroventola girante")[0]
	var c := Vector3(moti.ventola[0], moti.ventola[1], moti.ventola[2])
	var b := Basis(DIETRO, deg_to_rad(giro_ventola))
	v.nodo.basis = b
	v.nodo.position = (c - b * c + _spostata(v)[0].origin - v.sede.origin) / 1000.0
	for i in BOLLE:
		var s := fposmod(flusso + _lunga * i / BOLLE, _lunga)
		bolle[i].visible = spaccato > 0.5 and apertura() > 0.0 and not scolato()
		if bolle[i].visible:
			bolle[i].position = _sulla_strada(s) / 1000.0
			bolle[i].material_override.albedo_color = TINTA_FREDDA.lerp(TINTA_CALDA, _calda_a(s / _lunga))


## [posizione in mm, si vede?]
func _spostata(v: Dictionary) -> Array:
	var t: Transform3D = v.sede
	var visibile := true
	for m in v.mosse:
		var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
		if k == 0.0:
			continue
		if m[2] is Vector3:
			t.origin += m[2] * k
		else:
			t = t * Transform3D(Basis(Vector3.UP, TAU * 12.0 * k), Vector3(0, 60.0 * k, 0))
		visibile = visibile and k < 1.0
	if v.id == "vite_spurgo_radiatore" and spurgo_aperto > 0.0:
		t = t * Transform3D(Basis(Vector3.UP, TAU * 2.0 * spurgo_aperto), Vector3(0, 3.0 * spurgo_aperto, 0))
	return [t, visibile]


func _posa() -> void:
	if voci.is_empty() or _strada.is_empty():
		return
	for v in voci:
		var r := _spostata(v)
		var t: Transform3D = r[0]
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = r[1]
		if v.nome == "vaschetta_acqua liquido":
			# Il fondo sta fermo, la superficie sale. Impianto scolato: vaschetta vuota.
			var k := (_alto_a_freddo + salita()) / _alto_a_freddo
			v.nodo.transform = t * Transform3D(Basis.from_scale(Vector3(k, 1, 1)), Vector3(_fondo * (1.0 - k), 0, 0))
			v.nodo.visible = r[1] and not scolato()
	_gira()
	_vela()


# --- Vista in trasparenza ---------------------------------------------------------------------------------------------
## La vaschetta e' sempre un po' trasparente: il livello si legge da fuori.
func _vela() -> void:
	for v in voci:
		var chi := "%s %s" % [v.id, v.materiale]
		if chi in CHIARI:
			v.nodo.material_override = _chiaro if spaccato > 0.5 else null
		if not chi in VELATI:
			continue
		var n: MeshInstance3D = v.nodo
		if spaccato == 0.0 and v.id != "vaschetta_acqua":
			n.material_override = null
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			continue
		if not _veli.has(v.nome):
			var c := n.mesh.surface_get_material(0).duplicate() as BaseMaterial3D
			c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			c.cull_mode = BaseMaterial3D.CULL_BACK
			_veli[v.nome] = [c, c.albedo_color]
		var m: BaseMaterial3D = _veli[v.nome][0]
		var opaco := 0.3 if v.id.begins_with("manicotto") or v.id == "tubo_acqua" else 0.16
		var tinta: Color = _veli[v.nome][1].lerp(Color(0.6, 0.68, 0.76), 0.7)
		var caldo := clampf((temperatura - FREDDO) / 75.0, 0.0, 1.0)
		match v.id:
			"vaschetta_acqua":
				tinta = _veli[v.nome][1]
				opaco = 0.38
			"manicotto_superiore":  # freddo finche' il termostato non apre
				tinta = TINTA_FREDDA.lerp(TINTA_CALDA, caldo * minf(1.0, apertura() * 4.0))
			"manicotto_inferiore", "tubo_acqua":
				tinta = TINTA_FREDDA
		m.albedo_color = Color(tinta, opaco if v.id == "vaschetta_acqua" else lerpf(1.0, opaco, spaccato))
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
