class_name Plancia
extends Montaggio
## Plancia: rivestimento, bocchette, condotti dell'aria e la traversa che regge piantone, riscaldatore e body computer.
## Posizioni, moti e strade da res://dati/plancia.json (blender/plancia.py). Stessi conti di tests/plancia.py: cambiarli insieme. Coordinate dell'auto come Sterzo, mm.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const ASSE_VOLANTE := Vector3(-0.5729, -0.0071, 0.8196)    ## Dal piantone verso chi guida.
const ARIA := Color(0.35, 0.75, 1.0)
const PALLINE := 42
## Pezzi di altri gruppi: file -> id.
const ATTORNO := {
	"aria": ["mezza_scatola_dx", "mezza_scatola_sx", "tubi_riscaldamento", "riparo_tubi", "ventola_abitacolo", "resistenza_ventola", "comandi_riscaldatore", "cavi_riscaldatore"],
	"elettrico": ["quadro_strumenti", "blocchetto_accensione", "devioguida", "body_computer", "presa_diagnosi", "cablaggio_plancia", "cablaggio_porte", "interruttore_alzacristallo", "pulsantiera_plancia", "centralina_airbag", "dado_airbag", "interruttore_airbag", "cablaggio_airbag", "autoradio", "cavo_antenna"],
}
const IN_SEDE := ["piantone_sterzo", "volante"]
const VELATI := ["rivestimento_plancia", "condotto_parabrezza", "condotto_centrale", "condotto_laterale", "condotto_piedi", "mezza_scatola_dx", "mezza_scatola_sx", "vano_plancia"]
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a]. Il pezzo sparisce quando ha finito tutte le mosse di un passo.
const MOSSE := {
	"airbag_guida_tolto": [["volante coperchio", ASSE_VOLANTE * 260, 0.0, 1.0], ["airbag_guida", ASSE_VOLANTE * 260, 0.0, 1.0]],
	"volante_tolto": [["volante corona", DIETRO * 260, 0.0, 0.6], ["volante razze", DIETRO * 260, 0.0, 0.6], ["devioguida", DIETRO * 220, 0.5, 1.0]],
	"quadro_tolto": [["cornice_quadro", DIETRO * 200, 0.0, 0.5], ["quadro_strumenti", DIETRO * 220, 0.5, 1.0]],
	"cassetto_tolto": [["interruttore_airbag", -DX * 60, 0.0, 0.2], ["interruttore_airbag", DIETRO * 260, 0.2, 0.5], ["cassetto_plancia", DIETRO * 260, 0.4, 1.0]],
	"airbag_pass_tolto": [["vite_airbag", "vite", 0.0, 0.4], ["airbag_passeggero", DIETRO * 260, 0.4, 1.0]],
	"bocchette_tolte": [["bocchetta_plancia", DIETRO * 160, 0.0, 1.0]],
	"radio_tolta": [["autoradio", DIETRO * 260, 0.0, 1.0]],
	"vano_tolto": [["vano_plancia", DIETRO * 160, 0.0, 1.0]],
	"comandi_tolti": [["comandi_riscaldatore", DIETRO * 220, 0.0, 1.0], ["cavi_riscaldatore", DIETRO * 220, 0.0, 1.0], ["interruttore_alzacristallo", DIETRO * 160, 0.0, 1.0], ["pulsantiera_plancia", DIETRO * 160, 0.0, 1.0]],
	"plancia_tolta": [["vite_plancia cielo", "vite", 0.0, 0.35], ["vite_plancia fianco", "vite", 0.0, 0.35], ["rivestimento_plancia", SU * 60 + DIETRO * 45, 0.35, 0.55], ["rivestimento_plancia", DIETRO * 375, 0.55, 1.0]],
	"condotti_tolti": [["condotto_laterale destro", DX * 14, 0.0, 0.15], ["condotto_laterale destro", DIETRO * 260, 0.15, 0.5], ["condotto_laterale sinistro", SU * 45 - DX * 14, 0.0, 0.15], ["condotto_laterale sinistro", DIETRO * 260, 0.15, 0.5],
		["condotto_centrale", DIETRO * 260, 0.4, 0.8], ["condotto_piedi", DIETRO * 60 + DX * 240, 0.4, 0.8], ["condotto_parabrezza", SU * 220, 0.6, 1.0]],
	"centralina_tolta": [["dado_airbag", "vite", 0.0, 0.4], ["centralina_airbag", SU * 14, 0.4, 0.5], ["centralina_airbag", DX * 330, 0.5, 1.0]],
	"piantone_calato": [["dado_piantone", "vite", 0.0, 0.3], ["vite_traversa_plancia piantone", "vite", 0.1, 0.4], ["blocchetto_accensione", -SU * 260, 0.4, 1.0], ["piantone_sterzo", -SU * 260, 0.4, 1.0]],
	"body_tolto": [["vite_plancia body", "vite", 0.0, 0.4], ["body_computer", DIETRO * 220, 0.4, 0.8], ["presa_diagnosi", DIETRO * 220, 0.4, 0.8], ["cablaggio_plancia", -SU * 200, 0.4, 1.0], ["cablaggio_porte", -SU * 200, 0.4, 1.0], ["cablaggio_airbag", -SU * 200, 0.4, 1.0], ["cavo_antenna", SU * 200, 0.4, 1.0]],
	"traversa_tolta": [["vite_plancia riscaldatore", "vite", 0.0, 0.3], ["vite_traversa_plancia destra", "vite", 0.0, 0.4], ["vite_traversa_plancia sinistra", "vite", 0.0, 0.4], ["traversa_plancia", SU * 90, 0.4, 0.55], ["traversa_plancia", DIETRO * 420, 0.55, 1.0], ["staffa_airbag", SU * 90, 0.4, 0.55], ["staffa_airbag", DIETRO * 420, 0.55, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Il guscio di plastica non regge niente: dietro c'è un tubo d'acciaio da montante a montante. In trasparenza vedi i condotti dell'aria."],
	["Accendi la ventola", "velocita", 3.0, "L'aria esce dalla scatola del riscaldatore e va alle bocchette: due al centro, due ai lati, più un diffusore fisso per il vetro di ogni porta."],
	["Manda sul parabrezza", "direzione", 2.0, "Una bocchetta debole e le altre buone: condotto sfilato o alette chiuse. Tutte deboli: ventola, massa C16 o foglie nella griglia sotto il parabrezza."],
	["Manda ai piedi", "direzione", 1.0, "La fessura è lunga e stretta, alla base del vetro. Se si appanna solo un lato, lì sotto c'è caduto qualcosa."],
	["Torna alle bocchette", "direzione", 0.0, "Il condotto basso passa dietro la leva del cambio e scarica ai due lati. L'aria calda sale da sola."],
	["Spegni la ventola", "velocita", 0.0, "Se la ventola non va, il circuito è nella vista 'Schema', tavola 'Ventola int.'."],
	["Gira le bocchette", "bocchette_girate", 1.0, "Si orientano girando tutta la griglia. Le alette rotte sono il difetto tipico: si cambia la bocchetta."],
	["Rimettile dritte", "bocchette_girate", 0.0, "Pulizia: pennello morbido, non aria compressa, che soffia la polvere nei condotti."],
	["Apri il cassetto", "cassetto_aperto", 1.0, "Dietro il cassetto c'è la ventola con la sua resistenza."],
	["Chiudi il cassetto", "cassetto_aperto", 0.0, "Se non si aggancia, guarda la maniglia prima dello sportello."],
	["Richiudi", "spaccato", 0.0, "Ora si smonta. PERICOLO AIRBAG: chiave tolta, batteria staccata, ALMENO 10 minuti di attesa. Lavoro da fare con chi l'ha già fatto."],
	["Togli l'airbag di guida", "airbag_guida_tolto", 1.0, "Tre ganci a molla, si premono dai fori dietro il volante. Poi la spina gialla: prima la sicura, poi si sfila. Si appoggia col cuscino in SU, lontano da te e da fonti di calore. MAI il tester su quella spina."],
	["Togli il volante", "volante_tolto", 1.0, "Ruote dritte, poi volante, rivestimento del piantone, leve. Nel devioguida c'è il contatto a spirale: bloccalo col nastro adesivo, se gira da solo poi si strappa."],
	["Togli il quadro", "quadro_tolto", 1.0, "Prima la cornice, a scatto, poi il quadro. Il connettore ha una leva: non tirare i fili."],
	["Togli il cassetto", "cassetto_tolto", 1.0, "Prima l'interruttore dell'airbag, a scatto, e la sua spina. Poi il cassetto intero. Qui sono sparite anche le viti che lo tengono: contale tu."],
	["Togli l'airbag passeggero", "airbag_pass_tolto", 1.0, "Dal vano del cassetto, tre viti dal basso nella staffa della traversa. Spina gialla, poi esce con il suo sportello. Stesse regole: sportello in SU, nessuno davanti."],
	["Togli le bocchette", "bocchette_tolte", 1.0, "Spatola di plastica e nastro sulla plancia: il cacciavite lascia il segno."],
	["Sfila la radio", "radio_tolta", 1.0, "Due chiavi a U nei quattro forellini, spingi fino allo scatto e tira dritto. Dietro: la spina grande e il cavo dell'antenna. Fotografa le spine prima di staccarle."],
	["Togli il vano centrale", "vano_tolto", 1.0, "In cima alla consolle: portadocumenti sopra, vano della radio DIN sotto. Il manuale poi svita il vano. Dietro, in questo modello, ci sono due viti della plancia."],
	["Togli i comandi", "comandi_tolti", 1.0, "Sgancia i tre cavi e la spina H80 della ventola. Fotografa prima quale cavo va dove. Sotto gli interruttori dei vetri, sopra la mostrina dei pulsanti, tra le due bocchette: escono a scatto, prima la cornicetta."],
	["Togli la plancia", "plancia_tolta", 1.0, "Quattro viti in questo modello, due nei fianchi: si vedono a porte aperte. In due, verso di te. Se non viene c'è ancora una vite o una spina: NON forzare."],
	["Togli i condotti", "condotti_tolti", 1.0, "Si sfilano senza attrezzi. Segna destra e sinistra e guarda dentro: foglie, monete, penne."],
	["Togli la centralina airbag", "centralina_tolta", 1.0, "Tre dadi sul tunnel e due spine gialle. Dentro ci sono i sensori d'urto: non farla cadere. La freccia va verso il muso. Lì accanto c'è la sua massa, C50."],
	["Cala il piantone", "piantone_calato", 1.0, "Dadi davanti e viti dietro, dice il manuale: qui due e due. Appoggialo sul pavimento, senza tirare i cavi. La sua vite in basso sull'albero può restare."],
	["Togli il body computer", "body_tolto", 1.0, "Due viti e undici connettori: etichette su tutti. Poi si libera il cablaggio dalla traversa."],
	["Togli la traversa", "traversa_tolta", 1.0, "Prima le porte davanti, secondo il manuale. Quattro viti ai montanti, due sul riscaldatore. In due: pesa quasi cinque chili ed è larga quanto l'abitacolo."],
	["Rimetti la traversa", "traversa_tolta", 0.0, "Tutte le viti a mano, poi si stringono. Il riscaldatore va appeso prima di chiudere: controlla la spugna sulla paratia."],
	["Rimetti il body computer", "body_tolto", 0.0, "Cablaggio nelle sue fascette, lontano dagli spigoli. Connettori a fondo, uno per etichetta."],
	["Rimonta la centralina airbag", "centralina_tolta", 0.0, "Freccia avanti, piano pulito, tre dadi stretti. Batteria ancora staccata: mai collegarla con la centralina libera, un colpo può far scoppiare tutto."],
	["Rimonta il piantone", "piantone_calato", 0.0, "Dadi davanti accostati, poi viti dietro, poi coppia dal manuale d'officina. Qui c'è lo sterzo: nessuna vite \"a occhio\"."],
	["Rimetti i condotti", "condotti_tolti", 0.0, "Parabrezza, piedi, centrale, poi i rami laterali: devono infilarsi. Un condotto sfilato adesso vuol dire rismontare tutto."],
	["Rimetti la plancia", "plancia_tolta", 0.0, "Prima di stringere tira fuori ogni spina dalla sua finestra: quadro, comandi, interruttori. Contale."],
	["Rimetti i comandi", "comandi_tolti", 0.0, "Aggancia i tre cavi e prova: caldo, freddo, parabrezza, piedi. Meglio scoprirlo adesso."],
	["Rimetti il vano", "vano_tolto", 0.0, "Prima le due viti dietro, poi le spine della radio verso di te, poi il vano."],
	["Rimetti la radio", "radio_tolta", 0.0, "Spina e antenna, provala, poi spingi fino allo scatto dei due lati. Non deve premere sui cavi: se torna indietro, sono piegati dietro."],
	["Rimetti le bocchette", "bocchette_tolte", 0.0, "Entrano a scatto. Accendi la ventola e senti l'aria da tutte e quattro."],
	["Rimetti l'airbag passeggero", "airbag_pass_tolto", 0.0, "Spina fino allo scatto, sicura chiusa, TUTTE e tre le viti. La coppia si legge sul manuale: qui non si va a occhio."],
	["Rimetti il cassetto", "cassetto_tolto", 0.0, "Deve aprirsi senza grattare. Per ultimo l'interruttore dell'airbag, con la sua spina: lascialo su ON, OFF serve solo col seggiolino girato all'indietro."],
	["Rimetti il quadro", "quadro_tolto", 0.0, "Connettore a fondo, poi la cornice."],
	["Rimetti il volante", "volante_tolto", 0.0, "Ruote dritte, razze dritte, spirale centrata: via il nastro adesivo solo adesso."],
	["Rimetti l'airbag di guida", "airbag_guida_tolto", 0.0, "Spina e sicura, poi premi finché scattano tutti e tre i ganci. Batteria per ultima, con NESSUNO seduto davanti. Poi il controllo airbag con lo strumento, come chiede il manuale."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const GUIDA := [Vector3(-0.68, -0.98, 0.65), 1.25, Vector2(-0.35, 0.25)]
const CENTRO := [Vector3(-0.66, -0.68, 0.7), 1.15, Vector2(-0.3, 0.2)]
const PASSEGGERO := [Vector3(-0.6, -0.28, 0.65), 1.2, Vector2(0.35, 0.2)]
const TUTTA := [Vector3(-0.68, -0.68, 0.5), 2.3, Vector2(-0.45, 0.3)]
const SGUARDI := {
	"cassetto_aperto": PASSEGGERO, "cassetto_tolto": PASSEGGERO, "volante_tolto": GUIDA, "airbag_guida_tolto": GUIDA, "airbag_pass_tolto": PASSEGGERO, "centralina_tolta": [Vector3(-0.2, -0.62, 0.52), 1.0, Vector2(0.75, 0.45)], "quadro_tolto": GUIDA, "radio_tolta": [Vector3(-0.74, -0.68, 0.72), 0.9, Vector2(-0.4, 0.25)], "vano_tolto": [Vector3(-0.75, -0.68, 0.72), 1.0, Vector2(-0.4, 0.25)], "comandi_tolti": CENTRO, "bocchette_girate": CENTRO,
	"bocchette_tolte": TUTTA, "plancia_tolta": TUTTA, "condotti_tolti": TUTTA, "traversa_tolta": TUTTA,
	"piantone_calato": [Vector3(-0.6, -0.98, 0.55), 1.4, Vector2(-0.9, 0.15)], "body_tolto": [Vector3(-0.5, -1.2, 0.42), 1.3, Vector2(-0.6, 0.2)],
}

var centro := Vector3(-0.66, -0.68, 0.52)
var voci: Array[Dictionary] = []
var moti := {}
var linee := {}
var flusso := 0.0    ## Secondi di scorrimento delle palline.
var _palline := []
var _stato_passi := {}
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()
## 0 ferma, 1-4 velocita'.
var velocita := 0.0:
	set(v):
		velocita = v
		_scorri()
## 0 bocchette, 1 piedi, 2 parabrezza.
var direzione := 0.0:
	set(v):
		direzione = v
		_scorri()
var cassetto_aperto := 0.0:
	set(v):
		cassetto_aperto = v
		_posa()
var bocchette_girate := 0.0:
	set(v):
		bocchette_girate = v
		_posa()


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool) -> void:
	var dati := _dati("plancia")
	moti = dati.moti
	for k in dati.linee:
		linee[k] = dati.linee[k].map(func(l: Array) -> PackedVector3Array: return PackedVector3Array(l.map(func(p: Array) -> Vector3: return _v(p))))
	for s in dati.sedi:
		_voce(s, usato, true)
	for file in ATTORNO:
		for s in _dati(file).sedi:
			if s.id in ATTORNO[file]:
				_voce(s, false, false)
	for id in IN_SEDE:
		var p := [0.0, 0.0, 0.0]
		_voce({"nome": id, "id": id, "p": p}, false, false)
	var sfera := SphereMesh.new()
	sfera.radius = 0.008
	sfera.height = 0.016
	sfera.radial_segments = 12
	sfera.rings = 6
	var tinta := StandardMaterial3D.new()
	tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tinta.albedo_color = ARIA
	for i in PALLINE:
		var n := MeshInstance3D.new()
		n.mesh = sfera
		n.material_override = tinta
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		_palline.append(n)
	_posa()
	_vela()


func _dati(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % file))


func _v(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


func _voce(s: Dictionary, usato: bool, proprio: bool) -> void:
	var dove := Transform3D(Basis(), _v(s.p))
	if s.has("base"):
		dove.basis = Basis(_v(s.base[0]), _v(s.base[1]), _v(s.base[2]))
	if s.get("specchio", false):
		dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0)) * dove
	var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato)))
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if nome.begins_with(x[0]):
					mosse.append([passo] + x)
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse, "proprio": proprio})


# --- Conti ------------------------------------------------------------------------------------------------------------
## Movimento di un pezzo rispetto alla sua sede, in coordinate dell'auto.
func moto(nome: String, sede: Transform3D) -> Transform3D:
	if nome == "cassetto_plancia sportello":
		# Attorno alla cerniera in basso, lungo y: il bordo alto viene verso chi siede.
		var b := Basis(Vector3.UP, deg_to_rad(moti.corsa_cassetto * cassetto_aperto))
		var c := Vector3(-moti.cerniera[0], 0, moti.cerniera[1])
		return Transform3D(b, c - b * c)
	if nome.begins_with("bocchetta_plancia") and nome.ends_with("alette"):
		var b := Basis(DIETRO, deg_to_rad(moti.corsa_bocchette * bocchette_girate))
		return Transform3D(b, sede.origin - b * sede.origin)
	return Transform3D()


func _posa() -> void:
	if moti.is_empty():
		return
	for v in voci:
		var t: Transform3D = moto(v.nome, v.sede) * v.sede if v.proprio else v.sede
		var finiti := {}
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			finiti[m[0]] = finiti.get(m[0], true) and k == 1.0
			if m[2] is Vector3:
				t.origin += m[2] * k
			elif k > 0.0:
				# Le viti escono dalla parte della testa, i dadi dall'altra.
				var verso := -1.0 if v.id in ["dado_piantone", "dado_airbag"] else 1.0
				t = t * Transform3D(Basis(Vector3.UP, verso * TAU * 8.0 * k), Vector3(0, verso * 60.0 * k, 0))
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = not true in finiti.values()
	_scorri()


func _process(delta: float) -> void:
	if spaccato > 0.0 and velocita > 0.0:
		flusso += delta
		_scorri()


# --- Palline ----------------------------------------------------------------------------------------------------------
## Dove esce l'aria adesso.
func uscita() -> String:
	return ["bocchette", "piedi", "parabrezza"][clampi(roundi(direzione), 0, 2)]


## Strada della pallina i: dalla ventola all'uscita aperta, a turno su ogni ramo.
func strada(i: int) -> PackedVector3Array:
	var rami: Array = linee[uscita()]
	var p := PackedVector3Array(linee.ingresso[0])
	p.append_array(linee.freddo[0])
	p.append_array(rami[i % rami.size()])
	return p


func _su_linea(p: PackedVector3Array, t: float) -> Vector3:
	var tot := 0.0
	for i in p.size() - 1:
		tot += p[i].distance_to(p[i + 1])
	var s := t * tot
	for i in p.size() - 1:
		var d := p[i].distance_to(p[i + 1])
		if s <= d and d > 0.0:
			return p[i].lerp(p[i + 1], s / d)
		s -= d
	return p[-1]


func _scorri() -> void:
	var visibili := spaccato > 0.5 and velocita > 0.0 and not ["plancia_tolta", "condotti_tolti", "bocchette_tolte"].any(func(p: String) -> bool: return _stato_passi.get(p, 0.0) > 0.0)
	for i in _palline.size():
		_palline[i].visible = visibili
		if visibili:
			_palline[i].position = _su_linea(strada(i), fposmod(flusso * 0.1 * (1.0 + velocita) + i * 0.618, 1.0)) / 1000.0


func _vela() -> void:
	for v in voci:
		if v.id in VELATI:
			var guscio: bool = v.id in ["rivestimento_plancia", "vano_plancia"]
			v.nodo.material_override = null if spaccato == 0.0 else _velo(guscio)
			v.nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if spaccato > 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_scorri()


func _velo(guscio: bool) -> Material:
	return _vetro_colorato("guscio" if guscio else "condotti", Color(0.62, 0.68, 0.76) if guscio else Color(0.50, 0.75, 1.0), spaccato, 0.03 if guscio else 0.12)
