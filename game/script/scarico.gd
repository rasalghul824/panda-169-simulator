class_name Scarico
extends Montaggio
## Impianto di scarico dal collettore alla coda: gas, flessibile che segue il motore, smontaggio nell'ordine del manuale Fiat.
## Posizioni da res://dati/scarico.json, scritto da blender/scarico.py. Stessi conti di tests/scarico.py: cambiarli insieme.
## Coordinate dell'auto come Sterzo, mm. Angoli in gradi.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const DONDOLIO := 2.0      ## Gradi: quanto il motore gira sui supporti dando gas.
const CON_MOTORE := ["guarnizione_scarico", "paracalore_scarico", "vite_paracalore", "fascetta_catalizzatore", "dado_scarico catalizzatore", "staffa_catalizzatore", "vite_staffa_scarico", "collettore_scarico", "sonda_lambda", "sonda_valle", "dado_collettore", "blocco_motore", "coppa_olio"]
const DAL_MOTORE := ["collettore_scarico", "sonda_lambda", "sonda_valle", "dado_collettore", "blocco_motore", "coppa_olio"]  ## Presi da motore.json.
const VELATI := ["silenziatore_post", "tubo_scarico_centrale"]
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a]. Le viti escono verso la testa, i dadi dalla parte opposta.
const MOSSE := {
	"paracalore_tolto": [["vite_paracalore", "vite", 0.0, 0.5], ["paracalore_scarico", -DIETRO * 170, 0.4, 1.0]],
	"fascetta_tolta": [["dado_scarico silenziatore", "vite", 0.0, 0.6], ["fascetta_scarico", DX * 90, 0.5, 1.0]],
	"gommini_dietro_tolti": [["gommino_scarico silenziatore", (DIETRO - SU) * 70, 0.0, 1.0]],
	"silenziatore_tolto": [["silenziatore_post", DIETRO * 60, 0.0, 0.4], ["silenziatore_post", DIETRO * 200 - SU * 240, 0.4, 1.0]],
	"dadi_flangia_tolti": [["dado_scarico catalizzatore", "vite", 0.0, 0.6], ["fascetta_catalizzatore", -DIETRO * 90, 0.5, 1.0]],
	"gommini_centrali_tolti": [["gommino_scarico tubo", (DIETRO - SU) * 70, 0.0, 1.0]],
	"tubo_tolto": [["tubo_scarico_centrale", -SU * 330, 0.0, 1.0]],
	"guarnizione_tolta": [["guarnizione_scarico", -SU * 90, 0.0, 1.0]],
	"scudo_tolto": [["scudo vite", "vite", 0.0, 0.5], ["paracalore_pianale", -SU * 260, 0.5, 1.0]],
	"staffa_tolta": [["vite_staffa_scarico", "vite", 0.0, 0.5], ["staffa_catalizzatore", -SU * 170, 0.5, 1.0]],
	"catalizzatore_tolto": [["sonda_lambda", "vite", 0.0, 0.4], ["sonda_valle", -DX * 110, 0.0, 0.4], ["dado_collettore", "vite", 0.2, 0.7], ["collettore_scarico", -DIETRO * 230, 0.6, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Catalizzatore, flessibile, tubo, silenziatore. Arancione: i ganci della scocca. Sopra il tubo, lo scudo che ripara il pavimento. Nel silenziatore tre camere e tre tubi forati, con lana che assorbe il rumore."],
	["Segui i gas", "gas", 1.0, "Escono dal motore a centinaia di gradi e si raffreddano per strada. Nel silenziatore vanno avanti, tornano indietro e ripartono: ogni giravolta toglie rumore."],
	["Spegni il motore", "gas", 0.0, "PERICOLO: il monossido di carbonio non ha odore e uccide. Motore acceso solo all'aperto, mai in garage, neanche col portone aperto."],
	["Richiudi", "spaccato", 0.0, "Adesso guarda che cosa succede quando il motore si muove."],
	["Dai gas", "dondolo", 1.0, "Il motore gira un poco sui suoi supporti e si porta dietro il catalizzatore. Il flessibile si piega: senza di lui si spezzerebbe il tubo."],
	["Lascia il gas", "dondolo", 0.0, "Se il flessibile si strappa spesso, il colpevole può essere un supporto motore rotto."],
	["Togli il paracalore", "paracalore_tolto", 1.0, "Auto sui cavalletti e scarico FREDDO: scotta ancora un'ora dopo. Occhiali, perché cade ruggine. L'ordine dei lavori è quello del manuale Fiat: si parte da qui."],
	["Togli il collare dietro", "fascetta_tolta", 1.0, "Un dado M10 solo. Sbloccante la sera prima. Se gira a vuoto o si arrotonda, si taglia: il collare è da cambiare comunque."],
	["Sfila i gommini dietro", "gommini_dietro_tolti", 1.0, "Acqua e sapone, poi leva o pinza per gommini. Prima metti un sostegno sotto: tolti questi, il silenziatore cade."],
	["Togli il silenziatore", "silenziatore_tolto", 1.0, "Si sfila all'indietro dal capo del tubo, girandolo piano. Se è bloccato: calore, o un taglio lungo il capo vecchio. Il suo tubo passa sopra l'assale, quindi va ruotato per uscire."],
	["Togli il collare davanti", "dadi_flangia_tolti", 1.0, "Il manuale Fiat la chiama flangia, ma il suo disegno mostra un collare con un dado M10 solo. Piano, avanti e indietro: se il bullone si spezza si cambia il collare, non il catalizzatore."],
	["Sfila i gommini centrali", "gommini_centrali_tolti", 1.0, "Il tubo va tenuto in due punti: il flessibile non deve reggere il peso né piegarsi troppo."],
	["Togli il tubo centrale", "tubo_tolto", 1.0, "Scende dritto. Appoggialo in piano. Guarda la calza del flessibile e l'interno del capo."],
	["Togli la guarnizione", "guarnizione_tolta", 1.0, "Striscia nera sulla faccia = da lì soffiava. Spazzola i due labbri e controlla con una riga che siano piani."],
	["Togli lo scudo", "scudo_tolto", 1.0, "Il paracalore sotto il pavimento: quattro viti da 10. Si toglie solo se è strappato o se dietro c'è da lavorare. Guarda il pavimento: vernice bollita = lì il calore passava."],
	["Togli la staffa", "staffa_tolta", 1.0, "Lega il catalizzatore al basamento: due viti nel motore, una sul tubo. Va tolta PRIMA dei dadi del collettore, altrimenti resta appeso qui e si crepa."],
	["Togli il catalizzatore", "catalizzatore_tolto", 1.0, "Solo se serve. Dentro ha una ceramica fragile: non batterlo e non farlo cadere. Contiene metalli preziosi: va consegnato, non buttato. Le sonde sono due: segna le spine, non scambiarle."],
	["Rimetti il catalizzatore", "catalizzatore_tolto", 0.0, "Guarnizione nuova sulla testata, dadi dal centro verso fuori. La sonda va a mano per i primi giri."],
	["Rimetti la staffa", "staffa_tolta", 0.0, "Collettore già stretto, poi le tre viti a mano e solo alla fine la chiave: 25 Nm, dal manuale Fiat. Se la staffa va forzata per arrivare ai fori, il collettore è montato storto."],
	["Rimetti lo scudo", "scudo_tolto", 0.0, "Bordi verso il basso, attorno al tubo. Tra scudo e pavimento deve restare aria: niente stracci, niente antirombo."],
	["Metti la guarnizione", "guarnizione_tolta", 0.0, "Nuova e asciutta, appoggiata al labbro del catalizzatore."],
	["Rimetti il tubo", "tubo_tolto", 0.0, "Sostenuto, coi due labbri che combaciano. Il flessibile deve restare dritto: se nasce storto si strappa presto."],
	["Metti i gommini centrali", "gommini_centrali_tolti", 0.0, "Gommini nuovi, bagnati con acqua e sapone. Mai grasso o olio: rovinano la gomma."],
	["Metti il collare davanti", "dadi_flangia_tolti", 0.0, "La gola a V deve prendere tutti e due i labbri. Dado nuovo: prima solo accostato, si stringe quando lo scarico ha trovato la sua posizione. Poi 40 Nm."],
	["Rimetti il silenziatore", "silenziatore_tolto", 0.0, "Pasta per scarichi sull'innesto. Il tubo entra nel capo per circa 5 cm, da misurare su quello vecchio."],
	["Metti i gommini dietro", "gommini_dietro_tolti", 0.0, "Tutti alla stessa altezza e non tirati di lato. Scuoti lo scarico: non deve toccare assale, scocca o cavi del freno a mano."],
	["Rimetti il collare dietro", "fascetta_tolta", 0.0, "A cavallo dei tagli del capo. Stringi dal catalizzatore verso la coda: 40 Nm ogni dado, dal manuale Fiat."],
	["Rimetti il paracalore", "paracalore_tolto", 0.0, "Grasso al rame sulle viti. Se è crepato attorno a un foro, una rondella larga lo ferma."],
	["Prova le perdite", "spaccato", 0.0, "All'aperto, motore al minimo: ascolta e passa la mano VICINO alle giunzioni, senza toccare. Un soffio ritmico o fuliggine fresca = perdita. Ristringi dopo i primi chilometri."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const SGUARDI := {
	"gas": [Vector3(-0.07, -0.63, 2.2), 1.05, Vector2(0.9, 0.55)],
	"dondolo": [Vector3(0.0, -0.6, -0.15), 0.95, Vector2(0.95, -0.12)],
	"paracalore_tolto": [Vector3(-0.2, -0.55, -0.3), 0.95, Vector2(2.5, 0.15)],
	"fascetta_tolta": [Vector3(0.06, -0.6, 1.76), 0.6, Vector2(0.7, -0.3)],
	"gommini_dietro_tolti": [Vector3(-0.06, -0.62, 2.3), 1.25, Vector2(0.7, 0.35)],
	"silenziatore_tolto": [Vector3(0.0, -0.62, 2.2), 1.7, Vector2(0.7, 0.3)],
	"dadi_flangia_tolti": [Vector3(0.0, -0.585, -0.27), 0.6, Vector2(1.9, -0.25)],
	"guarnizione_tolta": [Vector3(0.0, -0.585, -0.27), 0.6, Vector2(1.9, -0.25)],
	"scudo_tolto": [Vector3(0.0, -0.6, 0.8), 1.15, Vector2(0.7, -0.35)],
	"staffa_tolta": [Vector3(-0.1, -0.54, -0.28), 0.55, Vector2(1.55, -0.1)],
	"catalizzatore_tolto": [Vector3(-0.2, -0.55, -0.3), 1.25, Vector2(2.5, 0.15)],
}

var centro := Vector3(-0.05, -0.64, 1.1)
var moti := {}
var voci: Array[Dictionary] = []
var _stato_passi := {}
var _motore := Vector3.ZERO
var _flessibile: MeshInstance3D
var _arrays := []
var _dondolo_fatto := INF
var _veli := {}
var _bolle: Array[MeshInstance3D] = []

## 1 = si dà gas: il motore si inclina.
var dondolo := 0.0:
	set(v):
		dondolo = v
		_posa()
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()
## 0 = motore spento, 1 = i gas riempiono tutta la strada.
var gas := 0.0:
	set(v):
		gas = v
		_soffia()


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool) -> void:
	_motore = Punti.punto("motore")
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/scarico.json"))
	moti = dati.moti
	for s in dati.sedi:
		_voce(s, usato, Vector3.ZERO)
	var motore: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/motore.json"))
	for s in motore.sedi:
		if s.id in DAL_MOTORE:
			_voce(s, usato, _motore)
	_contorno("Traversa", "traversa_ant", Transform3D())
	var specchio_mm := Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0))
	var ruota := Transform3D(Basis(), Punti.punto("posteriore"))
	_contorno("Assale destro", "assale_post", ruota)
	_contorno("Assale sinistro", "assale_post", specchio_mm * ruota)
	_flessibile = pezzi["tubo_scarico_centrale flessibile"]
	_arrays = _flessibile.mesh.surface_get_arrays(0)
	_prepara_bolle()
	_posa()


## Pezzi che danno solo il contorno: sempre come nuovi, grigi.
func _contorno(nome: String, id: String, dove: Transform3D) -> void:
	_aggiungi(nome, id, false, dove)


func _voce(s: Dictionary, usato: bool, origine: Vector3) -> void:
	var dove := Transform3D(Basis(), origine + Vector3(s.p[0], s.p[1], s.p[2]))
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
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse,
				"col_motore": m == "davanti" or CON_MOTORE.any(func(c: String) -> bool: return nome.begins_with(c))})


# --- Conti ------------------------------------------------------------------------------------------------------------
## Il motore gira attorno all'albero; positivo = la parte bassa va indietro. mm.
func dondola(gradi: float) -> Transform3D:
	var b := Basis(Vector3.UP, deg_to_rad(gradi))
	return Transform3D(b, _motore - b * _motore)


## Quanto una sezione del flessibile segue il motore: 1 davanti, 0 dietro.
func peso(z: float) -> float:
	var t: float = clampf((z - moti.flessibile[0] - 18.0) / (moti.flessibile[1] - moti.flessibile[0] - 36.0), 0.0, 1.0)
	return 1.0 - t * t * (3.0 - 2.0 * t)


func _posa() -> void:
	if voci.is_empty() or _arrays.is_empty():
		return
	var giro := dondola(DONDOLIO * dondolo)
	for v in voci:
		var t: Transform3D = giro * v.sede if v.col_motore else v.sede
		var finito := true  # sparisce quando ha completato tutte le mosse di un passo
		var ultimo := ""
		var visibile := true
		for m in v.mosse:
			if m[0] != ultimo:
				visibile = visibile and (ultimo == "" or not finito)
				ultimo = m[0]
				finito = true
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			finito = finito and k == 1.0
			if m[2] is Vector3:
				t.origin += m[2] * k
			elif k > 0.0:
				var verso := -1.0 if v.id.begins_with("dado") else 1.0
				t = t * Transform3D(Basis(Vector3.UP, TAU * minf(60.0 * k, 20.0) / 1.25), Vector3(0, 60.0 * k * verso, 0))
		visibile = visibile and (ultimo == "" or not finito)
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile
	_piega()


## Il flessibile e' l'unico pezzo che cambia forma: ogni vertice segue il motore in proporzione a peso().
func _piega() -> void:
	if is_equal_approx(_dondolo_fatto, dondolo):
		return
	_dondolo_fatto = dondolo
	var giro := dondola(DONDOLIO * dondolo)
	var punti := PackedVector3Array()
	for p: Vector3 in _arrays[Mesh.ARRAY_VERTEX]:
		var q := p * 1000.0
		punti.append(q.lerp(giro * q, peso(q.z)) / 1000.0)
	var nuovi := _arrays.duplicate()
	nuovi[Mesh.ARRAY_VERTEX] = punti
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, nuovi)
	m.surface_set_material(0, _flessibile.mesh.surface_get_material(0))
	_flessibile.mesh = m


# --- Gas e trasparenza ------------------------------------------------------------------------------------------------
func _prepara_bolle() -> void:
	for i in moti.gas.size():
		var sfera := SphereMesh.new()
		sfera.radius = 0.011
		sfera.height = 0.022
		sfera.radial_segments = 12
		sfera.rings = 6
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		# Dal giallo caldo al grigio azzurro: il colore dice la temperatura.
		m.albedo_color = Color(1.0, 0.62, 0.12).lerp(Color(0.45, 0.55, 0.65), float(i) / moti.gas.size())
		sfera.material = m
		var n := MeshInstance3D.new()
		n.mesh = sfera
		n.name = "Gas %d" % i
		n.position = Vector3(moti.gas[i][0], moti.gas[i][1], moti.gas[i][2]) / 1000.0
		n.visible = false
		add_child(n)
		_bolle.append(n)


func _soffia() -> void:
	for i in _bolle.size():
		_bolle[i].visible = i < roundi(gas * _bolle.size())


func _vela() -> void:
	for v in voci:
		if not v.id in VELATI or v.materiale in ["interno", "lana"]:
			continue
		var n: MeshInstance3D = v.nodo
		n.material_override = null if spaccato == 0.0 else _velo(v.materiale)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if spaccato > 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	pezzi["silenziatore_post lana"].material_override = null if spaccato == 0.0 else _velo("lana", Color(0.8, 0.68, 0.3), 0.3)


func _velo(chiave: String, colore := Color(0.55, 0.65, 0.75), minimo := 0.16) -> Material:
	if not _veli.has(chiave):
		var c := StandardMaterial3D.new()
		c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		c.roughness = 0.5
		_veli[chiave] = c
	_veli[chiave].albedo_color = Color(colore, lerpf(1.0, minimo, spaccato))
	return _veli[chiave]
