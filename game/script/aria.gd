class_name Aria
extends Montaggio
## Filtro dell'aria del motore e riscaldamento dell'abitacolo: aria che entra, acqua calda, ventola, sportelli.
## Posizioni, moti e strade da res://dati/aria.json (blender/aria.py). Stessi conti di tests/aria.py: cambiarli insieme. Coordinate dell'auto come Sterzo, mm.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const FREDDA := Color(0.25, 0.55, 0.95)
const CALDA := Color(0.96, 0.25, 0.1)
const SPORCA := Color(0.55, 0.42, 0.25)
const PULITA := Color(0.75, 0.92, 1.0)
const PALLINE := {"motore": 16, "abitacolo": 22, "acqua": 26}
## Pezzi di altri gruppi: file -> id.
const ATTORNO := {
	"motore": ["blocco_motore", "testata", "coperchio_punterie", "collettore_aspirazione", "corpo_farfallato", "termostato", "collettore_scarico", "carter_distribuzione"],
	"raffreddamento": ["tubo_acqua", "radiatore"],
	"scocca": ["traversa_superiore_ant"],
	"elettrico": ["batteria"],
}
const VELATI := ["scatola_filtro", "coperchio_filtro", "manicotto_aria", "presa_aria", "mezza_scatola_dx", "mezza_scatola_sx", "riparo_tubi", "guarnizione_paratia", "manicotto_riscaldamento", "manicotto_ritorno", "tubi_riscaldamento"]
## Tutto quello che esce dall'abitacolo insieme alla scatola.
const BLOCCO := ["mezza_scatola", "radiatore_riscaldamento", "tubi_riscaldamento", "riparo_tubi", "guarnizione_paratia", "sportello_miscela", "sportelli_aria", "ventola_abitacolo", "resistenza_ventola", "vite_riscaldatore", "vite_spurgo_riscaldamento"]
const USCITA := [[Vector3(-160, 0, 0), 0.0, 0.4], [Vector3(0, 0, 420), 0.4, 1.0]]
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a]. Il pezzo sparisce quando ha finito tutte le mosse di un passo.
const MOSSE := {
	"coperchio_tolto": [["gancio_filtro", Vector3(0, 0, -40), 0.0, 0.4], ["coperchio_filtro", DIETRO * 8, 0.4, 0.55], ["coperchio_filtro", SU * 220, 0.55, 1.0]],
	"filtro_tolto": [["filtro_aria", SU * 220, 0.0, 1.0]],
	"tubi_aria_tolti": [["tubo_vapori_olio", DX * 26 + SU * 26, 0.0, 0.4], ["tubo_vapori_olio", SU * 170, 0.4, 1.0], ["manicotto_aria", SU * 190, 0.2, 1.0], ["vite_filtro_aria presa", "vite", 0.2, 0.5], ["presa_aria", SU * 170, 0.5, 1.0]],
	"scatola_tolta": [["vite_filtro_aria scatola", "vite", 0.0, 0.4], ["scatola_filtro", SU * 230, 0.4, 1.0], ["guarnizione_farfalla", SU * 120, 0.6, 1.0]],
	"manicotti_tolti": [["fascetta", SU * 120, 0.0, 0.5], ["manicotto_riscaldamento", SU * 200, 0.4, 1.0], ["manicotto_ritorno", SU * 220, 0.4, 1.0]],
	"comandi_tolti": [["comandi_riscaldatore", DIETRO * 260, 0.0, 1.0], ["cavi_riscaldatore", DIETRO * 260, 0.0, 1.0]],
	"ventola_tolta": [["vite_riscaldatore ventola", "vite", 0.0, 0.4], ["ventola_abitacolo", DX * 260, 0.4, 1.0]],
	"resistenza_tolta": [["vite_riscaldatore resistenza", "vite", 0.0, 0.4], ["resistenza_ventola", DX * 180, 0.4, 1.0]],
	"radiatore_tolto": [["guarnizione_paratia", -DIETRO * 160, 0.0, 0.3], ["vite_riscaldatore riparo", "vite", 0.0, 0.3], ["riparo_tubi", -DX * 200, 0.3, 0.6], ["radiatore_riscaldamento", -DX * 330, 0.6, 1.0],
		["tubi_riscaldamento", -DX * 330, 0.6, 1.0], ["vite_riscaldatore tubi", -DX * 330, 0.6, 1.0], ["vite_spurgo_riscaldamento", -DX * 330, 0.6, 1.0]],
	"scatola_aperta": [["vite_riscaldatore scatola", "vite", 0.0, 0.4], ["mezza_scatola_sx", -DX * 230, 0.4, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Marrone: aria com'è fuori. Celeste: aria filtrata, che va al motore. Il filtro sta sopra la farfalla: quello che passa di lato finisce nei cilindri."],
	["Accendi la ventola", "velocita", 2.0, "Seconda velocità. L'aria entra dalla base del parabrezza, attraversa la chiocciola e arriva al radiatore piccolo. Alla 4 non passa dalla resistenza: se va SOLO la 4, è bruciata quella."],
	["Gira sul caldo", "miscela", 1.0, "Non c'è un rubinetto: l'acqua calda gira sempre. Si muove lo sportello ocra, che scopre il radiatore e chiude il passaggio freddo."],
	["Manda sul parabrezza", "direzione", 2.0, "Lo sportello alto si abbassa: chiude le bocchette e apre in alto. Vetri appannati: caldo, parabrezza, ventola forte, ricircolo SPENTO."],
	["Prova il ricircolo", "ricircolo", 1.0, "Chiude l'aria di fuori e ripesca quella dell'abitacolo. Utile in galleria o in coda. Solo per poco: con le persone dentro i vetri si appannano."],
	["Togli il ricircolo", "ricircolo", 0.0, "Rientra aria di fuori. Se il cursore è duro, spesso è la guaina uscita dal fermaglio."],
	["Torna alle bocchette", "direzione", 0.0, "In mezzo c'è la posizione piedi. Se una direzione non funziona più, guarda la leva a sinistra della scatola: il cavo si sgancia."],
	["Torna sul freddo", "miscela", 0.0, "Diagnosi a motore caldo, manopola sul caldo e aria fredda: tocca i due manicotti alla paratia. Freddi: termostato aperto o poca acqua. Uno solo caldo: radiatore intasato. Caldi: sportello."],
	["Spegni la ventola", "velocita", 0.0, "Ventola ferma a tutte le velocità: prima il fusibile, poi la spina, poi la ventola."],
	["Richiudi", "spaccato", 0.0, "Ora si smonta. Prima il filtro: dieci minuti, senza attrezzi speciali. Motore spento e freddo."],
	["Togli il coperchio", "coperchio_tolto", 1.0, "Apri i due ganci davanti. Spingi il coperchio INDIETRO un dito, poi alzalo: tirando dritto in su si rompono le linguette."],
	["Togli il filtro", "filtro_tolto", 1.0, "Guarda com'era messo. Ora la farfalla è scoperta: coprila con un panno pulito, una vite caduta lì dentro rovina il motore. Aspira foglie e polvere dalla scatola."],
	["Stacca i tubi", "tubi_aria_tolti", 1.0, "Il manicotto dell'aria fredda, la sua presa davanti, il tubo dei vapori d'olio a destra. Per cambiare il filtro NON serve: solo se togli la scatola."],
	["Togli la scatola", "scatola_tolta", 1.0, "Due viti dietro, poi si sfila dalla farfalla verso l'alto. Guarda se l'anello di gomma è rimasto attaccato. Così arrivi a candele, bobina e farfalla."],
	["Stacca i manicotti", "manicotti_tolti", 1.0, "PERICOLO: solo a motore FREDDO, impianto scolato (vista 'Raffredd.'). Le fascette a orecchio si tagliano. Gomma incollata: tagliala per il lungo, non fare leva sui tubi di plastica."],
	["Togli i comandi", "comandi_tolti", 1.0, "PERICOLO AIRBAG: chiave tolta, batteria staccata, poi 10 minuti di attesa. Il manuale smonta volante, airbag, plancia e la sua traversa: vista 'Plancia'. Lavoro da fare con chi l'ha già fatto."],
	["Porta la scatola al banco", "scatola_fuori", 1.0, "Era appesa alla traversa della plancia. In un forum c'è chi cambia solo il radiatore allentando la plancia senza toglierla: spazio minimo, sconsigliato la prima volta."],
	["Togli la ventola", "ventola_tolta", 1.0, "Una vite e un gancio, poi si gira e si sfila. Pulisci la chiocciola: foglie e semi fanno rumore e puzza."],
	["Togli la resistenza", "resistenza_tolta", 1.0, "Stacca la spina O30 e due viti. È fredda solo se la ventola è ferma da un po': in uso scotta. Mai provarla fuori dal condotto."],
	["Sfila il radiatore", "radiatore_tolto", 1.0, "Via la spugna, tre viti e il riparo, poi radiatore e tubi escono a sinistra insieme. Straccio pronto: dentro resta acqua. Una vite li separa: le due guarnizioni si buttano."],
	["Apri la scatola", "scatola_aperta", 1.0, "Prima le levette fuori dalla scatola, a scatto, poi cinque viti attorno. Ora si vedono i tre sportelli e la miscela. Muovili con un dito: devono andare da un fermo all'altro senza grattare."],
	["Chiudi la scatola", "scatola_aperta", 0.0, "Perni di tutti gli sportelli nei loro fori PRIMA di stringere. Viti nella plastica: a mano nel vecchio filetto, poca coppia."],
	["Infila il radiatore", "radiatore_tolto", 0.0, "Guarnizioni nuove, bagnate con antigelo. Entra dritto nelle guide, poi riparo e spugna. Prova a tenuta PRIMA di rimontare la plancia: è l'errore che costa due giorni."],
	["Rimetti la resistenza", "resistenza_tolta", 0.0, "Spirali nel condotto, senza toccare le pareti. Spina a fondo: se è annerita va cambiata."],
	["Rimetti la ventola", "ventola_tolta", 0.0, "Falla girare a mano: non deve strisciare. Provala con la batteria prima di chiudere."],
	["Rimetti la scatola", "scatola_fuori", 0.0, "In due. Tubi nei fori della paratia, spugna ben schiacciata tutto attorno, nessun filo pizzicato dietro."],
	["Rimetti i comandi", "comandi_tolti", 0.0, "Aggancia fune e guaina, poi prova: ogni manopola deve portare lo sportello a fondo corsa dai due lati. Batteria per ultima, e nessuno seduto davanti."],
	["Rimetti i manicotti", "manicotti_tolti", 0.0, "Fascette nuove, dietro il bordino. Riempi piano, manopola sul caldo, e apri la vite di spurgo rossa vicino alla paratia: chiudila quando esce liquido senza bolle."],
	["Rimetti la scatola filtro", "scatola_tolta", 0.0, "Togli il panno! Anello di gomma pulito, bocca dentro l'anello, poi le due viti a mano. Poca coppia: è plastica."],
	["Attacca i tubi", "tubi_aria_tolti", 0.0, "Prima la presa davanti, poi il soffietto ben a fondo. Il tubo dei vapori: se dentro c'è morchia, puliscilo o cambialo."],
	["Metti il filtro nuovo", "filtro_tolto", 0.0, "282 x 123 x 48: confrontalo col vecchio. Bordo in sede tutto attorno, pieghe in giù. Passa un dito sul giro."],
	["Chiudi il coperchio", "coperchio_tolto", 0.0, "Prima le linguette dietro, poi giù davanti e i due ganci. Accendi: minimo regolare e nessun fischio. Un fischio è aria che passa di lato."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const FILTRO := [Vector3(-0.56, -0.58, -0.18), 1.15, Vector2(2.6, 0.75)]
const PLANCIA := [Vector3(-0.54, -0.62, 0.46), 1.25, Vector2(-0.75, 0.3)]
const BANCO := [Vector3(-0.7, -0.62, 0.86), 1.35, Vector2(-0.75, 0.3)]
const SGUARDI := {
	"velocita": PLANCIA, "miscela": [Vector3(-0.54, -0.64, 0.46), 0.95, Vector2(-1.35, 0.12)], "direzione": PLANCIA, "ricircolo": [Vector3(-0.58, -0.54, 0.42), 1.0, Vector2(0.75, 0.35)],
	"coperchio_tolto": FILTRO, "filtro_tolto": FILTRO, "tubi_aria_tolti": FILTRO, "scatola_tolta": FILTRO,
	"manicotti_tolti": [Vector3(-0.42, -0.68, 0.0), 1.3, Vector2(-2.0, 0.7)], "comandi_tolti": PLANCIA, "scatola_fuori": [Vector3(-0.6, -0.62, 0.65), 1.7, Vector2(-0.75, 0.3)],
	"ventola_tolta": [Vector3(-0.72, -0.5, 0.86), 1.15, Vector2(0.75, 0.25)], "resistenza_tolta": [Vector3(-0.65, -0.48, 0.84), 0.9, Vector2(0.75, 0.15)],
	"radiatore_tolto": [Vector3(-0.64, -0.78, 0.84), 1.35, Vector2(-1.0, 0.25)], "scatola_aperta": BANCO,
}

var centro := Vector3(-0.5, -0.63, 0.12)
var voci: Array[Dictionary] = []
var moti := {}
var linee := {}
var giro := 0.0      ## Gradi della girante.
var flusso := 0.0    ## Secondi di scorrimento delle palline.
var _palline := {}
var _stato_passi := {}
var _veli := {}
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()
## 0 ferma, 1-4 velocita'.
var velocita := 0.0:
	set(v):
		velocita = v
		_posa()
## Manopola della temperatura: 0 freddo, 1 caldo.
var miscela := 0.0:
	set(v):
		miscela = v
		_posa()
## 0 bocchette, 1 piedi, 2 parabrezza.
var direzione := 0.0:
	set(v):
		direzione = v
		_posa()
var ricircolo := 0.0:
	set(v):
		ricircolo = v
		_posa()
var scatola_fuori := 0.0:
	set(v):
		scatola_fuori = v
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
	var dati := _dati("aria")
	moti = dati.moti
	for k in dati.linee:
		linee[k] = PackedVector3Array(dati.linee[k].map(func(p: Array) -> Vector3: return _v(p)))
	for s in dati.sedi:
		_voce(s, usato, Vector3.ZERO, true)
	for file in ATTORNO:
		for s in _dati(file).sedi:
			if s.id in ATTORNO[file]:
				_voce(s, false, Punti.punto("motore") if file == "motore" else Vector3.ZERO, false)
	var sfera := SphereMesh.new()
	sfera.radius = 0.008
	sfera.height = 0.016
	sfera.radial_segments = 12
	sfera.rings = 6
	for gruppo in PALLINE:
		_palline[gruppo] = []
		for i in PALLINE[gruppo]:
			var n := MeshInstance3D.new()
			n.mesh = sfera
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			n.material_override = m
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(n)
			_palline[gruppo].append(n)
	_posa()
	_vela()


func _dati(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % file))


func _v(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


func _voce(s: Dictionary, usato: bool, origine: Vector3, proprio: bool) -> void:
	var dove := Transform3D(Basis(), origine + _v(s.p))
	if s.has("base"):
		dove.basis = Basis(_v(s.base[0]), _v(s.base[1]), _v(s.base[2]))
	var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato)))
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if proprio and nome.begins_with(x[0]):
					mosse.append([passo] + x)
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse, "proprio": proprio,
				"blocco": proprio and BLOCCO.any(func(c: String) -> bool: return nome.begins_with(c))})


# --- Conti ------------------------------------------------------------------------------------------------------------
## Attorno a un asse lungo y che passa per [su, z]: positivo = la parte bassa va in avanti.
func _gira(perno: Array, gradi: float) -> Transform3D:
	var b := Basis(Vector3.UP, deg_to_rad(gradi))
	var p := Vector3(-perno[0], 0, perno[1])
	return Transform3D(b, p - b * p)


## Parte dell'aria che attraversa il radiatore, 0-1.
func calda() -> float:
	return clampf(miscela, 0.0, 1.0)


func moto(nome: String) -> Transform3D:
	if nome.begins_with("sportello_miscela"):
		return _gira(moti.perni.miscela, moti.corse.miscela * miscela)
	if nome == "sportelli_aria alto":
		return _gira(moti.perni.alto, -moti.corse.alto * clampf(direzione - 1.0, 0.0, 1.0))
	if nome == "sportelli_aria piedi":
		return _gira(moti.perni.piedi, moti.corse.piedi * maxf(0.0, 1.0 - absf(direzione - 1.0)))
	if nome == "sportelli_aria ricircolo":
		return _gira(moti.perni.ricircolo, -moti.corse.ricircolo * (1.0 - ricircolo))
	if nome == "ventola_abitacolo girante":
		return _gira(moti.asse_ventola, giro)
	for m in moti.manopole:
		if nome == "comandi_riscaldatore " + m:
			var quanto: float = {"manopola_temperatura": miscela, "manopola_ventola": velocita / 4.0, "manopola_aria": direzione / 2.0}[m]
			var c := _v(moti.manopole[m])
			# Visto dal sedile, in senso orario.
			var b := Basis(DIETRO, -deg_to_rad(moti.giri_manopole[m] * quanto))
			return Transform3D(b, c - b * c)
	if nome == "comandi_riscaldatore cursore":
		return Transform3D(Basis(), DX * moti.corsa_ricircolo * ricircolo)
	return Transform3D()


func _posa() -> void:
	if moti.is_empty():
		return
	for v in voci:
		var t: Transform3D = moto(v.nome) * v.sede if v.proprio else v.sede
		if v.blocco:
			for u in USCITA:
				t.origin += u[0] * clampf((scatola_fuori - u[1]) / (u[2] - u[1]), 0.0, 1.0)
		var finiti := {}
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			finiti[m[0]] = finiti.get(m[0], true) and k == 1.0
			if m[2] is Vector3:
				t.origin += m[2] * k
			elif k > 0.0:
				t = t * Transform3D(Basis(Vector3.UP, TAU * 8.0 * k), Vector3(0, 60.0 * k, 0))
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = not true in finiti.values()
	_scorri()


func _process(delta: float) -> void:
	if spaccato == 0.0 and velocita == 0.0:
		return
	giro = fposmod(giro + delta * 260.0 * velocita, 360.0)
	flusso += delta
	for v in voci:
		if v.nome == "ventola_abitacolo girante" and v.nodo.visible:
			_posa()
			return
	_scorri()


# --- Palline ----------------------------------------------------------------------------------------------------------
## Strada dell'aria nell'abitacolo per la pallina i: caldo o freddo secondo la manopola, poi verso l'uscita aperta.
func strada(i: int) -> Array:
	var passa_dal_caldo := fposmod(i * 0.618, 1.0) < calda()
	var uscita: String = ["bocchette", "piedi", "parabrezza"][clampi(roundi(direzione), 0, 2)]
	var p := PackedVector3Array(linee.ingresso)
	var fin_qui := p.size()
	p.append_array(linee.caldo if passa_dal_caldo else linee.freddo)
	p.append_array(linee[uscita])
	return [p, fin_qui, passa_dal_caldo]


func _su_linea(p: PackedVector3Array, t: float) -> Array:
	var tot := 0.0
	for i in p.size() - 1:
		tot += p[i].distance_to(p[i + 1])
	var s := t * tot
	for i in p.size() - 1:
		var d := p[i].distance_to(p[i + 1])
		if s <= d and d > 0.0:
			return [p[i].lerp(p[i + 1], s / d), i]
		s -= d
	return [p[-1], p.size() - 1]


func _smontato(passi: Array) -> bool:
	return passi.any(func(p: String) -> bool: return _stato_passi.get(p, 0.0) > 0.0)


func _scorri() -> void:
	if _palline.is_empty():
		return
	var dentro := spaccato > 0.5
	for i in _palline.motore.size():
		var n: MeshInstance3D = _palline.motore[i]
		n.visible = dentro and not _smontato(["coperchio_tolto", "tubi_aria_tolti", "scatola_tolta"])
		var r := _su_linea(linee["aria motore"], fposmod(flusso * 0.35 + float(i) / _palline.motore.size(), 1.0))
		n.position = r[0] / 1000.0
		n.material_override.albedo_color = SPORCA if r[0].x > -575.0 and r[1] < linee["aria motore"].size() - 4 else PULITA
	for i in _palline.abitacolo.size():
		var n: MeshInstance3D = _palline.abitacolo[i]
		n.visible = dentro and velocita > 0.0 and scatola_fuori == 0.0
		if n.visible:
			var s := strada(i)
			var p: PackedVector3Array = s[0]
			if ricircolo > 0.5:       # l'aria arriva dall'alto, dall'abitacolo
				p[0] = Vector3(-745, -513, 420)
				p[1] = Vector3(-690, -513, 385)
			var r := _su_linea(p, fposmod(flusso * 0.12 * (1.0 + velocita) + float(i) / _palline.abitacolo.size(), 1.0))
			n.position = r[0] / 1000.0
			n.material_override.albedo_color = CALDA if s[2] and r[1] > s[1] else FREDDA
	for i in _palline.acqua.size():
		var n: MeshInstance3D = _palline.acqua[i]
		n.visible = dentro and not _smontato(["manicotti_tolti"]) and scatola_fuori == 0.0
		if n.visible:
			var t := fposmod(flusso * 0.15 + float(i) / _palline.acqua.size(), 1.0)
			n.position = _su_linea(linee.acqua, t)[0] / 1000.0
			n.material_override.albedo_color = CALDA.lerp(Color(0.95, 0.6, 0.15), smoothstep(0.25, 0.4, t))


func _vela() -> void:
	for v in voci:
		if v.id in ["sportello_miscela", "sportelli_aria"]:
			v.nodo.material_overlay = _segna() if spaccato > 0.0 else null
		if not v.id in VELATI:
			continue
		var n: MeshInstance3D = v.nodo
		n.material_override = null if spaccato == 0.0 else _velo()
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if spaccato > 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_scorri()


func _velo() -> Material:
	if not _veli.has("velo"):
		_veli["velo"] = ShaderMaterial.new()
		_veli["velo"].shader = load("res://materiali/shader/velo.gdshader")
	_veli["velo"].set_shader_parameter("quanto", spaccato)
	return _veli["velo"]


## Gli sportelli veri sono neri: in trasparenza una luce ocra li fa vedere.
func _segna() -> Material:
	if not _veli.has("ocra"):
		var c := StandardMaterial3D.new()
		c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		c.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		_veli["ocra"] = LibreriaMateriali.strato(c)
	_veli["ocra"].albedo_color = Color(0.30, 0.17, 0.02) * spaccato
	return _veli["ocra"]
