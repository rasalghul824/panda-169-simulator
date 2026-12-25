class_name Comandi
extends Montaggio
## Pedale e cavo della frizione, leva e cavi delle marce, collegati al cambio vero: ogni cavo ha lunghezza fissa.
## Attacchi da res://dati/comandi.json, scritto da blender/comandi.py. Stessi conti di tests/comandi.py: cambiarli insieme.
## Coordinate dell'auto come Sterzo, mm. Angoli in gradi.

const SU := Vector3(-1, 0, 0)
const DIETRO := Vector3(0, 0, 1)
const LENTO := 2.0  ## mm di cavo persi quando il registro e' svitato.
const CAPI := ["cambio", "leva"]
## Un colore per cavo, per seguirli: sull'auto sono tutti neri.
const TINTE := {"cavo_frizione": Color(0.85, 0.33, 0.08), "cavo_innesto": Color(0.9, 0.68, 0.1), "cavo_selezione": Color(0.12, 0.5, 0.85)}
const CONTORNO := {"pedale_freno": "Pedale freno", "servofreno": "Servofreno"}
## I terminali staccati si sollevano dalla sfera girando attorno alla fine della guaina: vedi _alzata. Gli altri pezzi, per ogni passo: [inizio del nome del pezzo, spostamento mm, da, a, resta in vista?].
const MOSSE := {
	"cavi_marce_staccati": [],
	"mollette_tolte": [["molletta_cavo", SU * 70, 0.0, 1.0]],
	"cavi_marce_tolti": [["cavo_innesto", SU * 260 - DIETRO * 120, 0.0, 1.0], ["cavo_selezione", SU * 260 - DIETRO * 120, 0.0, 1.0]],
	"leva_tolta": [["leva_cambio", SU * 200 + DIETRO * 200, 0.0, 1.0]],
	"registro_tolto": [["registro_frizione", -DIETRO * 70, 0.0, 0.6]],
	"cavo_frizione_tolto": [["cavo_frizione", SU * 260 - DIETRO * 120, 0.3, 1.0]],
	"pedale_tolto": [["pedale_frizione", DIETRO * 260, 0.0, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Due comandi, tre cavi: uno dal pedale, due dalla leva. Dentro ogni guaina scorre una fune: la guaina sta ferma, la fune tira o spinge."],
	["Premi la frizione", "pedale", 1.0, "140 mm al piede diventano 14 al cavo e 8 al reggispinta: è così che una gamba apre il diaframma. Il dato dei 140 mm va confermato sul manuale."],
	["Rilascia la frizione", "pedale", 0.0, "È la molla del diaframma che riporta su il pedale, tirando il cavo. Piede via dal pedale: appoggiato, consuma il reggispinta."],
	["Simula il cavo lento", "cavo_lento", 1.0, "Due millimetri persi sul cavo e il pedale parte 2 cm più in basso. A fondo corsa la frizione non stacca più del tutto: le marce grattano, la retro per prima."],
	["Regola il cavo", "cavo_lento", 0.0, "Dado da 10 sul tirante, lato cambio: avvitando il pedale sale. Misura la corsa col metro. Se esageri, la frizione slitta: con l'auto ferma prova che stacchi e riprenda bene."],
	["Frizione giù", "pedale", 1.0, "Motore spento: qui si provano solo i movimenti."],
	["Metti la prima", "marcia_1", 1.0, "Leva a sinistra: il cavo di selezione abbassa l'albero di comando. Leva avanti: quello d'innesto lo fa girare, e la forcella spinge."],
	["Torna in folle", "marcia_1", 0.0, "In folle la leva deve stare dritta e al centro, sul piano di 3ª e 4ª."],
	["Metti la quarta", "marcia_4", 1.0, "Solo indietro, senza spostarsi di lato: la selezione non si muove, lavora un cavo solo."],
	["Ancora in folle", "marcia_4", 0.0, "Se entrano dure tutte le marce, il sospetto è il cavo d'innesto: è un difetto noto, con un bollettino Fiat del 2006."],
	["Metti la retro", "marcia_R", 1.0, "A destra e indietro. Se trovi solo due marce su sei, il cavo di selezione si è staccato: guarda i terminali."],
	["Folle e basta", "marcia_R", 0.0, "Fine delle prove."],
	["Frizione su", "pedale", 0.0, "Adesso si smonta."],
	["Richiudi", "spaccato", 0.0, "Auto in piano, freno a mano, ruote bloccate, marcia in folle. Batteria e vaschetta tolte: i cavi arrivano sopra il cambio, lì sotto."],
	["Stacca i cavi marce", "cavi_marce_staccati", 1.0, "Leva larga e piatta sotto il terminale di plastica, poco per volta: salta via dalla sfera. Le due sfere hanno misure diverse, non si scambiano."],
	["Togli le mollette", "mollette_tolte", 1.0, "Quattro mollette: due sulla staffa del cambio, due sotto la leva. Volano via: occhiali, e uno straccio sotto."],
	["Sfila i cavi marce", "cavi_marce_tolti", 1.0, "Escono verso il motore, coi gommini. Prova a mano fuori dall'auto: se la fune è dura il cavo si cambia. Segna il percorso prima di toglierli."],
	["Togli la leva", "leva_tolta", 1.0, "Solo se balla o è rotta la squadretta. Via prima il mobiletto e il pomello."],
	["Stacca la frizione", "registro_tolto", 1.0, "Prima conta i giri di filetto oltre il dado: servono per rimontare. Poi svita il dado e sfila il tirante dalla leva."],
	["Sfila il cavo frizione", "cavo_frizione_tolto", 1.0, "In abitacolo il capocorda esce dal gancio in cima al pedale. Poi il cavo passa dalla paratia verso il motore."],
	["Togli il pedale", "pedale_tolto", 1.0, "Serve di rado: boccole consumate o gommino. Qui ha un supporto suo, sull'auto può essere unito a quello del freno: guarda la pedaliera."],
	["Rimetti il pedale", "pedale_tolto", 0.0, "Un velo di grasso sul perno. Deve muoversi libero e tornare senza toccare il freno."],
	["Infila il cavo frizione", "cavo_frizione_tolto", 0.0, "Curve larghe, lontano da scarico e sterzo. Gommino a posto nella paratia: tiene fuori acqua e fumi."],
	["Aggancia la frizione", "registro_tolto", 0.0, "Bussola nella leva, dado nella bussola. Riporta il dado ai giri di prima, premi cinque volte il pedale e solo dopo misura."],
	["Rimetti la leva", "leva_tolta", 0.0, "La sfera laterale entra nella forcella della squadretta."],
	["Infila i cavi marce", "cavi_marce_tolti", 0.0, "Stesso percorso di prima. Non piegarli stretti: una curva sola rovina il tubetto dentro."],
	["Rimetti le mollette", "mollette_tolte", 0.0, "Fino in fondo nella gola. Se la guaina si muove nella staffa, manca una molletta."],
	["Aggancia i cavi marce", "cavi_marce_staccati", 0.0, "Tutto in folle, poi premi ogni terminale finché scatta. Senza grasso."],
	["Prova tutto", "spaccato", 0.0, "Le sei posizioni a motore spento, poi a motore acceso con la frizione giù. Rimetti batteria e vaschetta."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const SGUARDI := {
	"pedale": [Vector3(-0.36, -0.95, 0.2), 1.35, Vector2(-1.05, 0.3)],
	"cavo_lento": [Vector3(-0.36, -0.95, 0.2), 1.35, Vector2(-1.05, 0.3)],
	"marcia_1": [Vector3(-0.32, -0.76, 0.36), 1.05, Vector2(-1.15, 0.35)],
	"marcia_4": [Vector3(-0.32, -0.76, 0.36), 1.05, Vector2(-1.15, 0.35)],
	"marcia_R": [Vector3(-0.32, -0.76, 0.36), 1.05, Vector2(-1.15, 0.35)],
	"cavi_marce_staccati": [Vector3(-0.27, -0.89, 0.06), 0.55, Vector2(-2.2, 0.55)],
	"mollette_tolte": [Vector3(-0.27, -0.89, 0.08), 0.6, Vector2(-2.2, 0.55)],
	"leva_tolta": [Vector3(-0.32, -0.69, 0.6), 0.95, Vector2(-0.7, 0.3)],
	"registro_tolto": [Vector3(-0.26, -0.85, -0.14), 0.5, Vector2(-2.3, 0.5)],
	"pedale_tolto": [Vector3(-0.4, -1.0, 0.42), 1.1, Vector2(-0.7, 0.25)],
}

var centro := Vector3(-0.27, -0.87, 0.2)
var cambio: Cambio
var moti := {}
var voci: Array[Dictionary] = []
## Gradi: pedale (premuto > 0), pomello avanti, pomello a sinistra, squadretta. Si ricavano dai cavi.
var angoli := {"pedale": 0.0, "avanti": 0.0, "lato": 0.0, "squadretta": 0.0}
var _base := {}      ## Come si e' mosso, sul cambio, cio' che porta lo snodo di ogni cavo.
var _snodo := {}     ## Punto di attacco adesso, lato cambio e lato abitacolo.
var _attacco := {}
var _braccio_laterale := 0.0
var _corsa_cavo := 0.0
var _stato_passi := {}

## 0 = piede via, 1 = a fondo corsa.
var pedale := 0.0:
	set(v):
		pedale = v
		_posa()
## 1 = dado svitato di LENTO mm.
var cavo_lento := 0.0:
	set(v):
		cavo_lento = v
		_posa()
var spaccato := 0.0:
	set(v):
		spaccato = v
		cambio.spaccato = v


## Le guaine tengono il colore che serve a seguirle, ma con la superficie della plastica vera.
func rivestito() -> void:
	cambio.rivestito()
	for v in voci:
		if v.materiale == "guaina":
			var m: ShaderMaterial = v.nodo.get_surface_override_material(0).duplicate()
			m.set_shader_parameter("tinta", TINTE[v.id])
			v.nodo.set_surface_override_material(0, m)
			v.nodo.material_override = null


func _set(nome: StringName, v: Variant) -> bool:
	var n := String(nome)
	if n.begins_with("marcia_"):
		cambio.set(n, v)
		_posa()
		return true
	if not MOSSE.has(n):
		return false
	_stato_passi[n] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	var n := String(nome)
	if n.begins_with("marcia_") and cambio:
		return cambio.get(n)
	return _stato_passi.get(n, 0.0) if MOSSE.has(n) else null


func monta(usato: bool) -> void:
	cambio = Cambio.new()
	cambio.name = "Cambio"
	add_child(cambio)
	cambio.monta(usato, false)
	for id in CONTORNO:
		_aggiungi(CONTORNO[id], id, false)
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/comandi.json"))
	for k in dati.moti:
		var v: Variant = dati.moti[k]
		if v is Array:
			moti[k] = Vector3(v[0], v[1], v[2])
		elif v is Dictionary:
			moti[k] = {}
			for c in v:
				moti[k][c] = Vector3(v[c][0], v[c][1], v[c][2])
		else:
			moti[k] = v
	_braccio_laterale = Parte.carica("leva_cambio").quota("braccio_laterale")
	for s in dati.sedi:
		var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]))
		if s.has("base"):
			dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
		var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato)))
		if TINTE.has(s.id):
			var tinta := StandardMaterial3D.new()
			tinta.albedo_color = TINTE[s.id]
			tinta.roughness = 0.6
			parti.guaina.material_override = tinta
		for m in parti:
			var nome := "%s %s" % [s.nome, m]
			_metti(nome, parti[m], dove)
			var mosse := []
			for passo in MOSSE:
				for x in MOSSE[passo]:
					if nome.begins_with(x[0]):
						mosse.append([passo] + x)
			voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse})
	cambio.pedale = 1.0
	_leggi_cambio()
	_corsa_cavo = _esce("frizione")
	cambio.pedale = 0.0
	_posa()


# --- Conti ------------------------------------------------------------------------------------------------------------
static func _attorno(asse: Vector3, gradi: float, p: Vector3) -> Transform3D:
	var b := Basis(asse, deg_to_rad(gradi))
	return Transform3D(b, p - b * p)


## Zero di una funzione monotona.
static func _zero(f: Callable, a: float, b: float) -> float:
	var segno: bool = f.call(a) > 0.0
	for i in 40:
		var m := (a + b) / 2.0
		if (f.call(m) > 0.0) == segno:
			a = m
		else:
			b = m
	return (a + b) / 2.0


func _voce_del_cambio(nome: String) -> Dictionary:
	return cambio.voci.filter(func(v: Dictionary) -> bool: return v.nome == nome)[0]


func _leggi_cambio() -> void:
	var origine := Transform3D(Basis(), Punti.punto("motore"))
	for c in [["frizione", "forcella_frizione"], ["innesto", "albero_comando"], ["selezione", "rinvio_selezione leva"]]:
		var v := _voce_del_cambio(c[1])
		_base[c[0]] = origine * cambio._dove(v) * v.sede.affine_inverse() * origine.affine_inverse()
		_snodo[c[0]] = _base[c[0]] * moti.snodo[c[0]]


## Quanto cavo e' uscito dal lato abitacolo, mm.
func _esce(k: String) -> float:
	return moti.snodo[k].distance_to(moti.uscita[k]) - _snodo[k].distance_to(moti.uscita[k])


func _m_pedale(g: float) -> Transform3D:
	return _attorno(Vector3.UP, g, moti.perno_pedale)


func _m_squadretta(g: float) -> Transform3D:
	return _attorno(Vector3.UP, g, moti.perno_squadretta)


func _m_leva(avanti: float, lato: float) -> Transform3D:
	return _attorno(Vector3.BACK, lato, moti.perno_leva) * _attorno(Vector3.UP, -avanti, moti.perno_leva)


## Angolo a cui l'attacco sta alla distanza giusta dalla fine della sua guaina.
func _cerca(k: String, m: Callable, esce: float, a: float, b: float) -> float:
	var voluta: float = moti.attacco[k].distance_to(moti.entrata[k]) + esce
	return _zero(func(g: float) -> float: return (m.call(g) * moti.attacco[k]).distance_to(moti.entrata[k]) - voluta, a, b)


func _calcola() -> void:
	# Col cavo lento il pedale arriva a fondo prima di aver tirato tutta la leva.
	cambio.pedale = pedale * (1.0 - cavo_lento * LENTO / _corsa_cavo)
	_leggi_cambio()
	angoli.pedale = _cerca("frizione", _m_pedale, _esce("frizione") + cavo_lento * LENTO, -5.0, moti.angolo_pedale + 5.0)
	angoli.squadretta = _cerca("selezione", _m_squadretta, _esce("selezione"), -40.0, 40.0)
	var braccio: float = moti.perno_squadretta.z - moti.sfera_lato.z
	angoli.lato = rad_to_deg(asin(-tan(deg_to_rad(angoli.squadretta)) * braccio / _braccio_laterale))
	angoli.avanti = _cerca("innesto", _m_leva.bind(angoli.lato), _esce("innesto"), -40.0, 40.0)
	_attacco = {"frizione": _m_pedale(angoli.pedale) * moti.attacco.frizione, "selezione": _m_squadretta(angoli.squadretta) * moti.attacco.selezione, "innesto": _m_leva(angoli.avanti, angoli.lato) * moti.attacco.innesto}


## Quanto e perche' un capo e' sollevato dal suo attacco, mm.
func _alzata(k: String, abitacolo: bool) -> Vector3:
	if k == "frizione":
		return SU * (22.0 * clampf(_stato_passi.get("cavo_frizione_tolto", 0.0) / 0.3, 0.0, 1.0) if abitacolo else 30.0 * clampf(_stato_passi.get("registro_tolto", 0.0) * 2.5 - 1.5, 0.0, 1.0))
	return SU * (_stato_passi.get("cavi_marce_staccati", 0.0) * (-14.0 if abitacolo and k == "innesto" else 20.0))


## Un capo del cavo: segue il suo snodo e punta verso la fine della guaina.
func _mira(k: String, abitacolo: bool) -> Transform3D:
	var a0: Vector3 = moti.attacco[k] if abitacolo else moti.snodo[k]
	var a: Vector3 = _attacco[k] if abitacolo else _snodo[k]
	var g: Vector3 = moti.entrata[k] if abitacolo else moti.uscita[k]
	if k == "frizione" and not abitacolo:
		a += (g - a).normalized() * cavo_lento * LENTO
	a += _alzata(k, abitacolo)
	var b := Basis(Quaternion((g - a0).normalized(), (g - a).normalized()))
	return Transform3D(b, a - b * a0)


func _dove(v: Dictionary) -> Transform3D:
	var id: String = v.id
	var m: String = v.materiale
	match id:
		"pedale_frizione":
			return _m_pedale(angoli.pedale) if m in ["braccio", "gomma"] else v.sede
		"leva_cambio":
			return _m_leva(angoli.avanti, angoli.lato) if m in ["leva", "pomello"] else _m_squadretta(angoli.squadretta) if m == "squadretta" else v.sede
		"registro_frizione":
			var t := _mira("frizione", false)
			if _stato_passi.get("registro_tolto", 0.0) == 0.0:
				t.origin += _snodo.frizione - t * moti.snodo.frizione
			if m == "dado":  # un giro per ogni millimetro
				t = t * _attorno(DIETRO, 360.0 * cavo_lento * LENTO, moti.snodo.frizione)
			return t
		"cavo_frizione":
			return _mira("frizione", true) if m == "fune_pedale" else _mira("frizione", false) if m == "tirante" else v.sede
		"cavo_innesto", "cavo_selezione":
			for capo in CAPI:
				if m in ["terminale_" + capo, "stelo_" + capo]:
					return _mira(id.trim_prefix("cavo_"), capo == "leva")
	return v.sede


func _posa() -> void:
	if voci.is_empty() or cambio.voci.is_empty() or _corsa_cavo == 0.0:
		return
	_calcola()
	for v in voci:
		var t := _dove(v)
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			t.origin += m[2] * k
			visibile = visibile and (k < 1.0 or m.size() > 5)
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile


## Corsa del piede da adesso al riposo, mm.
func corsa_piede() -> float:
	return (_m_pedale(angoli.pedale) * moti.piede).distance_to(moti.piede)


## Spostamento del pomello rispetto al folle, mm.
func pomello() -> Vector3:
	return _m_leva(angoli.avanti, angoli.lato) * moti.pomello - moti.pomello
