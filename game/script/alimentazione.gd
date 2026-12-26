class_name Alimentazione
extends Montaggio
## Serbatoio, pompa, tubi, bocchettone e recupero vapori. Il cursore sono i litri: livello, galleggiante e spia li seguono.
## Posizioni, contorni del serbatoio, litri e percorsi da res://dati/alimentazione.json, scritto da blender/alimentazione.py. Stessi conti di tests/alimentazione.py: cambiarli insieme.
## Coordinate dell'auto come Sterzo, mm.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const LITRI := 20.0             ## All'inizio.
const BOLLE := 22               ## Palline per ogni percorso.
const VELOCE := {"mandata": 420.0, "vapori": 90.0, "lavaggio": 420.0, "pieno": 520.0, "sfiato": 420.0}  ## mm al secondo: rallentato o accelerato per vedere.
const TINTE := {"mandata": Color(1.0, 0.72, 0.1), "vapori": Color(0.65, 0.9, 0.6), "lavaggio": Color(0.45, 0.75, 1.0), "pieno": Color(1.0, 0.72, 0.1), "sfiato": Color(0.65, 0.9, 0.6)}
## Pezzi che diventano trasparenti: "id materiale".
const VELATI := ["serbatoio_benzina plastica", "serbatoio_benzina alone", "serbatoio_benzina valvola", "pompa_benzina cestello", "pompa_benzina flangia", "canister plastica", "canister alone", "bocchettone_benzina acciaio", "bocchettone_benzina bocca",
	"manicotto_benzina gomma", "tubo_mandata tubo", "tubo_mandata raccordi", "tubo_vapori_serbatoio tubo", "tubo_vapori_serbatoio raccordi", "tubo_vapori_motore tubo", "tubo_vapori_motore raccordi", "tubo_vapori_aspirazione tubo",
	"tubo_vapori_aspirazione raccordi", "tubo_sfiato_serbatoio tubo", "tubo_sfiato_serbatoio raccordi", "valvola_vapori plastica", "valvola_vapori morchia"]
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a].
const MOSSE := {
	"mandata_staccata": [["tubo_mandata", SU * 190, 0.0, 1.0]],
	"cavi_sganciati": [["scarico", -SU * 200, 0.0, 0.8], ["cavo", -SU * 110, 0.2, 1.0]],
	"vapori_staccati": [["tubo_vapori_serbatoio", SU * 170, 0.0, 0.6], ["tubo_vapori_motore", -SU * 150, 0.3, 1.0]],
	"canister_tolto": [["vite_canister", "vite", 0.0, 0.5], ["canister", DX * 260, 0.4, 1.0]],
	"manicotto_tolto": [["fascetta_benzina", -DIETRO * 90, 0.0, 0.5], ["tubo_sfiato_serbatoio", -DIETRO * 160, 0.1, 0.7], ["manicotto_benzina", SU * 120, 0.4, 1.0]],
	"bocchettone_tolto": [["tappo_benzina", "vite", 0.0, 0.4], ["bocchettone_benzina", DX * 260, 0.4, 1.0]],
	"serbatoio_calato": [["vite_serbatoio", "vite", 0.0, 0.4], ["serbatoio_benzina", -SU * 330, 0.4, 1.0, "resta"], ["pompa_benzina", -SU * 330, 0.4, 1.0, "resta"], ["guarnizione_pompa", -SU * 330, 0.4, 1.0, "resta"], ["ghiera_pompa", -SU * 330, 0.4, 1.0, "resta"]],
	"ghiera_svitata": [["ghiera_pompa", "vite", 0.0, 1.0]],
	"pompa_tolta": [["pompa_benzina", SU * 330, 0.0, 1.0], ["guarnizione_pompa", SU * 150, 0.6, 1.0]],
	"valvola_tolta": [["tubo_vapori_aspirazione", SU * 90, 0.0, 0.5], ["valvola_vapori", SU * 160, 0.4, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "20 litri. Il corpo è basso, la cupola sta sotto il sedile e lascia posto alla pompa. Il galleggiante sta mezzo immerso: è lui che muove la lancetta."],
	["Gira la chiave", "quadro", 1.0, "Su MAR la pompa ronza un paio di secondi e il tubo sale a 3,5 bar. Se non senti niente: fusibile, interruttore inerziale, poi la pompa."],
	["Avvia il motore", "quadro", 2.0, "Un tubo solo, senza ritorno: il regolatore è nel serbatoio. Le palline gialle vanno dalla pompa agli iniettori sotto il pianale."],
	["Scalda il motore", "lavaggio", 1.0, "A motore caldo la centralina apre l'elettrovalvola a colpetti. L'aria entra sotto il filtro, strappa i vapori dai carboni e li porta all'aspirazione: si bruciano, non puzzano."],
	["Prova un urto", "urto", 1.0, "L'interruttore sotto il sedile di guida scatta e toglie corrente alla pompa. Prima di premerlo guarda sotto l'auto: con odore o macchie di benzina non si riarma."],
	["Riarma", "urto", 0.0, "Tutto asciutto: premi il pulsante. Gira la chiave e controlla di nuovo che non ci siano perdite."],
	["Spegni e lascia al sole", "vapori", 1.0, "Il serbatoio si scalda e la benzina evapora. I vapori passano dalla valvola in alto e si fermano nei carboni. Se la valvola è rotta, entra liquido e il filtro è da buttare."],
	["Fai il pieno", "litri", 35.0, "35 litri. La benzina scende dal tubo grosso, l'aria torna su dal piccolo. Al primo scatto della pistola basta: sopra servono circa 6 litri d'aria. I rabbocchi mandano liquido nel filtro a carboni."],
	["Consuma fino alla riserva", "litri", 5.0, "A 5 litri si accende la spia. Non girare sempre così: la benzina raffredda la pompa, e in curva può mancare."],
	["Scarica la pressione", "scaricata", 1.0, "PERICOLO: nel tubo restano 3,5 bar. Stacca il fusibile della pompa e avvia: il motore si spegne da solo quando il tubo è vuoto. Poi stacca la batteria, meno per primo."],
	["Svuota il serbatoio", "litri", 1.0, "All'aperto, estintore vicino, niente fiamme, telefoni o lampade a filo. Serve un aspiratore antiscintilla e una tanica omologata. Sotto ci resta sempre un litro: conta come pieno, i vapori scoppiano."],
	["Richiudi", "spaccato", 0.0, "Adesso si smonta. Solo per la pompa basta alzare il sedile dietro e il coperchio sotto: il serbatoio può restare al suo posto."],
	["Stacca la mandata", "mandata_staccata", 1.0, "Straccio attorno, occhiali, premi le due linguette e sfila. Stacca anche la spina della pompa. Tappa i due capi."],
	["Libera sotto", "cavi_sganciati", 1.0, "Sotto il serbatoio passano lo scarico e, in questo modello, i cavi del freno a mano. Scarico freddo: si toglie come nella vista Scarico. Freno a mano giù e registro lento, poi sposta i cavi."],
	["Stacca i tubi dei vapori", "vapori_staccati", 1.0, "Ruota posteriore destra e riparo del passaruota già tolti: lo chiede anche il manuale Fiat. Segna quale va al serbatoio e quale al motore."],
	["Togli il filtro a carboni", "canister_tolto", 1.0, "Due viti da 10. Pesalo in mano: se è pesante o gocciola è pieno di benzina."],
	["Stacca il manicotto", "manicotto_tolto", 1.0, "Allenta le fascette, sfila manicotto e sfiato. Esce sempre qualche goccia: vaschetta sotto e guanti."],
	["Togli il bocchettone", "bocchettone_tolto", 1.0, "Solo se è arrugginito. Tappo, poi le viti alla carrozzeria, che qui non sono disegnate."],
	["Cala il serbatoio", "serbatoio_calato", 1.0, "Cric da cambio con un asse largo sotto. Togli le quattro viti e scendi piano, guardando che nessun tubo tiri."],
	["Svita la ghiera", "ghiera_svitata", 1.0, "Chiave Fiat 1.870.736.000 o universale a bracci. Prima soffia via lo sporco: cade dritto nel serbatoio. Niente martello: fa scintille."],
	["Sfila la pompa", "pompa_tolta", 1.0, "Dritta fin quasi in cima, poi inclinala: il braccio del galleggiante esce per ultimo e si piega con niente. La guarnizione si butta."],
	["Togli l'elettrovalvola", "valvola_tolta", 1.0, "Nel vano motore, vicino al collettore. Spina, due attacchi. Soffiaci dentro: senza corrente deve essere chiusa."],
	["Rimetti l'elettrovalvola", "valvola_tolta", 0.0, "La freccia guarda il collettore. Al contrario non lava il filtro."],
	["Rimetti la pompa", "pompa_tolta", 0.0, "Guarnizione nuova e asciutta sul collo pulito. Prima il galleggiante, poi il resto. La mandata guarda avanti."],
	["Avvita la ghiera", "ghiera_svitata", 0.0, "Tieni ferma la flangia mentre stringi: se gira, l'indicatore segna male. 60 Nm è il valore della 500L: da confermare."],
	["Alza il serbatoio", "serbatoio_calato", 0.0, "Piano, coi tubi liberi. Quattro viti a mano, poi in croce: 35 Nm presi dalla 500L, da confermare."],
	["Rimetti il bocchettone", "bocchettone_tolto", 0.0, "Pulito e verniciato dietro: è il punto dove si ferma il fango."],
	["Attacca il manicotto", "manicotto_tolto", 0.0, "Oltre il bordino, fascette nuove dietro il bordino. Lo sfiato senza pieghe, altrimenti la pistola scatta di continuo."],
	["Rimetti il filtro a carboni", "canister_tolto", 0.0, "La presa d'aria sotto deve essere libera."],
	["Attacca i tubi dei vapori", "vapori_staccati", 0.0, "Spingi finché scattano, poi tira: non devono uscire."],
	["Rimetti cavi e scarico", "cavi_sganciati", 0.0, "Cavi nelle loro mollette, poi regola il freno a mano. Lo scarico non deve toccare il serbatoio: scotta."],
	["Attacca la mandata", "mandata_staccata", 0.0, "Un velo di benzina sull'anello, spingi fino allo scatto e tira per prova. Riattacca spina e fusibile."],
	["Metti 10 litri", "litri", 10.0, "Prima di avviare guarda sotto: manicotto, sfiato e attacchi asciutti."],
	["Prova la tenuta", "quadro", 1.0, "Batteria, chiave su MAR tre o quattro volte senza avviare: il tubo si riempie. Controlla ogni attacco con la torcia."],
	["Spegni", "quadro", 0.0, "Il giorno dopo annusa di nuovo, in garage chiuso. Se senti benzina non accendere niente, nemmeno la luce: apri e cerca la perdita."],
	["Rabbocca", "litri", 20.0, "Lancetta a poco più di metà: 20 litri su 35. Se segna altro, il braccio del galleggiante si è piegato."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const SGUARDI := {
	"spaccato": [Vector3(-0.09, -0.62, 1.8), 1.55, Vector2(0.75, 0.55)],
	"quadro": [Vector3(-0.2, -0.55, 0.85), 3.1, Vector2(0.95, 0.5)],
	"lavaggio": [Vector3(-0.2, -0.45, 0.95), 3.1, Vector2(0.75, 0.55)],
	"vapori": [Vector3(-0.2, -0.33, 1.8), 1.1, Vector2(0.55, 0.45)],
	"urto": [Vector3(-0.06, -1.0, 0.95), 0.7, Vector2(-0.6, 0.45)],
	"litri": [Vector3(-0.2, -0.45, 1.85), 1.7, Vector2(0.6, 0.42)],
	"scaricata": [Vector3(-0.2, -0.55, 0.85), 3.1, Vector2(0.95, 0.5)],
	"mandata_staccata": [Vector3(-0.2, -0.45, 1.7), 0.95, Vector2(0.75, 0.75)],
	"cavi_sganciati": [Vector3(0.0, -0.66, 1.75), 1.6, Vector2(0.9, -0.55)],
	"vapori_staccati": [Vector3(-0.23, -0.2, 1.85), 0.95, Vector2(0.75, 0.35)],
	"canister_tolto": [Vector3(-0.23, -0.12, 1.93), 0.8, Vector2(0.75, 0.3)],
	"manicotto_tolto": [Vector3(-0.2, -0.28, 1.79), 0.8, Vector2(0.75, 0.5)],
	"bocchettone_tolto": [Vector3(-0.4, -0.1, 1.95), 1.15, Vector2(0.65, 0.3)],
	"serbatoio_calato": [Vector3(0.02, -0.62, 1.8), 2.0, Vector2(0.7, 0.12)],
	"ghiera_svitata": [Vector3(0.12, -0.52, 1.8), 1.0, Vector2(0.75, 0.75)],
	"pompa_tolta": [Vector3(0.04, -0.55, 1.8), 1.45, Vector2(0.75, 0.5)],
	"valvola_tolta": [Vector3(-0.47, -0.5, 0.0), 0.8, Vector2(1.5, 0.6)],
}

var centro := Vector3(-0.2, -0.6, 0.85)
var motore: Motore
var moti := {}
var linee := {}
var voci: Array[Dictionary] = []
var bolle := {}                ## Per percorso: palline.
var flusso := {}               ## Per percorso: mm percorsi.
var _lunghe := {}
var _contorni := []            ## [altezza, contorno (y, z)] dell'interno del serbatoio.
var _tabella := []             ## [altezza, litri]
var _stato_passi := {}
var _veli := {}
var _benzina: MeshInstance3D
var _nome_benzina: Material  ## Il materiale del GLB: la forma si rifa' a ogni livello, il nome deve restare.

var litri := LITRI:
	set(v):
		if vapori > 0.0 and absf(v - litri) > 0.01:
			vapori = 0.0  # si riparte o si fa il pieno: finita la sosta al sole
		litri = clampf(v, 0.0, moti.get("capacita", 35.0))
		_posa()
var spaccato := 0.0:
	set(v):
		spaccato = v
		motore.spaccato = v
		_posa()
## 0 = chiave su STOP, 1 = quadro acceso, 2 = motore in moto.
var quadro := 0.0:
	set(v):
		quadro = v
		if v > 0.0:
			scaricata = 0.0
		_posa()
## Elettrovalvola aperta, a motore caldo.
var lavaggio := 0.0:
	set(v):
		lavaggio = v
		_posa()
## Motore spento al sole: i vapori vanno nei carboni.
var vapori := 0.0:
	set(v):
		vapori = v
		if v > 0.0:
			quadro = 0.0
			lavaggio = 0.0
		_posa()
var urto := 0.0:
	set(v):
		urto = v
		_posa()
## Pressione tolta dal tubo.
var scaricata := 0.0:
	set(v):
		scaricata = v
		if v > 0.0:
			quadro = 0.0
			vapori = 0.0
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
	motore.monta(usato, false)
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/alimentazione.json"))
	moti = dati.moti
	_tabella = dati.litri
	for c in dati.contorni:
		_contorni.append([c[0], PackedVector2Array(c[1].map(func(p: Array) -> Vector2: return Vector2(p[0], p[1])))])
	for s in dati.sedi:
		var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]))
		if s.has("base"):
			dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
		_voce(s.nome, s.id, _stato(s.id, usato), dove)
	_benzina = pezzi["serbatoio_benzina benzina"]
	_nome_benzina = _benzina.mesh.surface_get_material(0)
	if con_auto:
		_contorno_auto(usato)
	for k in dati.linee:
		linee[k] = PackedVector3Array(dati.linee[k].map(func(p: Array) -> Vector3: return Vector3(p[0], p[1], p[2])))
		_lunghe[k] = 0.0
		for i in linee[k].size() - 1:
			_lunghe[k] += linee[k][i].distance_to(linee[k][i + 1])
		_prepara_bolle(k)
	litri = LITRI


func _voce(nome: String, id: String, stato: String, dove: Transform3D, padre: Node3D = self) -> void:
	var parti := Parte.separa(Parte.carica(id).modello(stato))
	for m in parti:
		var intero := "%s %s" % [nome, m]
		_metti(intero, parti[m], dove, padre)
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if intero.begins_with(x[0]):
					mosse.append([passo] + x)
		voci.append({"nome": intero, "id": id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse})


## Cio' che sta attorno e fa capire dove siamo: assale, scocca, cavi del freno a mano, tubi freno.
func _contorno_auto(usato: bool) -> void:
	var attorno := Node3D.new()
	attorno.name = "Attorno"
	add_child(attorno)
	for sinistra in [false, true]:
		var lato := Node3D.new()
		lato.name = "Sinistra" if sinistra else "Destra"
		if sinistra:
			lato.transform = Montaggio.specchio(Punti.numero("mezzeria"))
		attorno.add_child(lato)
		for id in ["assale_post", "scocca_post"]:
			var n := Parte.carica(id).modello(_stato(id, usato))
			n.position = Punti.punto("posteriore") / 1000.0
			lato.add_child(n)
	attorno.add_child(Parte.carica("tubi_freno").modello(_stato("tubi_freno", usato)))
	for l in ["destro", "sinistro"]:
		_voce("cavo " + l, "cavo_freno_mano", l, Transform3D(), attorno)
	for id in ["tubo_scarico_centrale", "silenziatore_post"]:
		_voce("scarico " + id, id, _stato(id, usato), Transform3D(), attorno)


func _prepara_bolle(k: String) -> void:
	var sfera := SphereMesh.new()
	sfera.radius = 0.006
	sfera.height = 0.012
	sfera.radial_segments = 12
	sfera.rings = 6
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = TINTE[k]
	bolle[k] = []
	flusso[k] = 0.0
	for i in BOLLE:
		var n := MeshInstance3D.new()
		n.mesh = sfera
		n.material_override = mat
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visible = false
		add_child(n)
		bolle[k].append(n)


# --- Conti ------------------------------------------------------------------------------------------------------------
## Interpola la tabella [altezza, litri]: da = colonna nota.
func _dalla_tabella(v: float, da: int) -> float:
	for i in _tabella.size() - 1:
		var a: Array = _tabella[i]
		var b: Array = _tabella[i + 1]
		if v <= b[da]:
			return lerpf(a[1 - da], b[1 - da], clampf((v - a[da]) / maxf(b[da] - a[da], 1e-6), 0.0, 1.0))
	return _tabella[-1][1 - da]


## Quota del pelo della benzina, mm sopra il centro ruota.
func livello(l: float) -> float:
	return _dalla_tabella(l, 1)


## Gradi del braccio sopra l'orizzontale: il galleggiante sta mezzo immerso, finche' non tocca.
func galleggiante(l: float) -> float:
	var su := clampf(livello(l), moti.corsa_galleggiante[0], moti.corsa_galleggiante[1])
	return rad_to_deg(asin(clampf((su + moti.perno_galleggiante[0]) / moti.braccio, -1.0, 1.0)))


## Litri letti dallo strumento.
func indicati(l: float) -> float:
	return _dalla_tabella(-moti.perno_galleggiante[0] + moti.braccio * sin(deg_to_rad(galleggiante(l))), 0)


func in_riserva() -> bool:
	return indicati(litri) <= moti.riserva + 0.05


## Bar nel tubo di mandata. A chiave tolta la pressione resta, finche' non la si scarica.
func pressione() -> float:
	return 0.0 if scaricata > 0.0 or staccata() else moti.pressione


func pompa_gira() -> bool:
	return quadro >= 2.0 and urto == 0.0 and litri > 0.5 and not staccata()


func staccata() -> bool:
	return _stato_passi.get("mandata_staccata", 0.0) > 0.0 or _stato_passi.get("pompa_tolta", 0.0) > 0.0


## Percorsi in cui adesso si muove qualcosa.
func attivi() -> Array:
	var out := []
	if pompa_gira():
		out.append("mandata")
		if lavaggio > 0.0:
			out.append("lavaggio")
	if vapori > 0.0 and quadro == 0.0:
		out.append("vapori")
	return out


## Contorno dell'interno alla quota su, interpolato tra due strati.
func sezione(su: float) -> PackedVector2Array:
	for i in _contorni.size() - 1:
		var a: float = _contorni[i][0]
		var b: float = _contorni[i + 1][0]
		if su <= b and b > a:
			var out := PackedVector2Array()
			var t := clampf((su - a) / (b - a), 0.0, 1.0)
			for k in _contorni[i][1].size():
				out.append(_contorni[i][1][k].lerp(_contorni[i + 1][1][k], t))
			return out
	return _contorni[-1][1]


## La benzina riempie davvero la forma del serbatoio: contorni fino al pelo, poi una superficie piana.
func _forma_benzina(su: float) -> ArrayMesh:
	var giri := []
	for c in _contorni:
		if c[0] < su - 0.2:
			giri.append([c[0], c[1]])
	giri.append([su, sezione(su)])
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	s.set_material(_nome_benzina)
	var n: int = giri[0][1].size()
	var p := func(g: Array, k: int) -> Vector3: return Vector3(-g[0], g[1][k % n].x, g[1][k % n].y) / 1000.0
	for i in giri.size() - 1:
		for k in n:
			var q: Array = [p.call(giri[i], k), p.call(giri[i], k + 1), p.call(giri[i + 1], k + 1), p.call(giri[i + 1], k)]
			for t in [[0, 1, 2], [0, 2, 3]]:
				_triangolo(s, q[t[0]], q[t[1]], q[t[2]])
	for capo in [[giri[0], true], [giri[-1], false]]:
		# Il contorno ha l'incavo per lo scarico: non e' convesso.
		var t := Geometry2D.triangulate_polygon(capo[0][1])
		for k in range(0, t.size(), 3):
			var a: Vector3 = p.call(capo[0], t[k])
			var b: Vector3 = p.call(capo[0], t[k + 1])
			var c: Vector3 = p.call(capo[0], t[k + 2])
			# Verso scelto dalla faccia: il fondo guarda in basso, il pelo in alto.
			var giu: bool = (b - a).cross(c - a).x > 0.0
			_triangolo(s, a, b, c) if giu != capo[1] else _triangolo(s, a, c, b)
	return s.commit()


func _triangolo(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3) -> void:
	# In Godot la faccia si vede quando i vertici girano in senso orario.
	s.set_normal((b - a).cross(c - a).normalized() * -1.0)
	s.add_vertex(a)
	s.add_vertex(b)
	s.add_vertex(c)


## Punto di un percorso a s mm dall'inizio.
func _sulla_strada(k: String, s: float) -> Vector3:
	var l: PackedVector3Array = linee[k]
	for i in l.size() - 1:
		var d := l[i].distance_to(l[i + 1])
		if s <= d and d > 0.0:
			return l[i].lerp(l[i + 1], s / d)
		s -= d
	return l[-1]


var _litri_prima := LITRI

func _process(delta: float) -> void:
	# Mentre i litri salgono si vede il pieno: benzina giu' dal tubo grosso, aria su da quello piccolo.
	var riempie: bool = litri > _litri_prima + 1e-4 and _stato_passi.get("bocchettone_tolto", 0.0) == 0.0
	_litri_prima = litri
	var vivi := attivi() + (["pieno", "sfiato"] if riempie else [])
	for k in bolle:
		var si: bool = k in vivi and spaccato > 0.5
		if si:
			flusso[k] = fposmod(flusso[k] + delta * VELOCE[k], _lunghe[k])
		for i in BOLLE:
			bolle[k][i].visible = si
			if si:
				bolle[k][i].position = _sulla_strada(k, fposmod(flusso[k] + _lunghe[k] * i / BOLLE, _lunghe[k])) / 1000.0


# --- Posizioni --------------------------------------------------------------------------------------------------------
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
			t = t * Transform3D(Basis(Vector3.UP, TAU * (3.0 if v.id in ["ghiera_pompa", "tappo_benzina"] else 12.0) * k), Vector3(0, 90.0 * k, 0))
		visibile = visibile and (k < 1.0 or m.size() > 5)
	return [t, visibile]


func _posa() -> void:
	if voci.is_empty() or _benzina == null:
		return
	for v in voci:
		var r := _spostata(v)
		var t: Transform3D = r[0]
		if v.id == "pompa_benzina" and v.materiale in ["leva", "galleggiante"]:
			var perno := Vector3(moti.perno_galleggiante[0], moti.perno_galleggiante[1], moti.perno_galleggiante[2])
			# Il braccio punta verso sinistra: salire e' una rotazione negativa attorno all'asse dell'auto.
			var g := galleggiante(litri) if _stato_passi.get("pompa_tolta", 0.0) == 0.0 else galleggiante(0.0)
			var b := Basis(DIETRO, deg_to_rad(moti.angolo_modello - g))
			t = t * Transform3D(b, perno - b * perno)
		if v.nome == "interruttore_inerziale pulsante" and urto > 0.0:
			t.origin += SU * 8.0 * urto
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = r[1]
	var mat := _materiale_benzina()
	_benzina.mesh = _forma_benzina(maxf(livello(litri), _contorni[0][0] + 1.0))
	_benzina.material_override = mat
	_vela()


func _materiale_benzina() -> Material:
	if not _veli.has("benzina"):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(1.0, 0.68, 0.12, 0.62)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.roughness = 0.15
		_veli["benzina"] = m
	return _veli["benzina"]


## Dopo LibreriaMateriali.vesti: il livello che si muove prende la benzina realistica del serbatoio.
func rivestito() -> void:
	if motore:
		motore.rivestito()
	for v in voci:
		if v.id == "serbatoio_benzina" and v.materiale == "benzina":
			_veli["benzina"] = mesh_di(v.nodo)[0].get_surface_override_material(0)
	_posa()


# --- Vista in trasparenza ---------------------------------------------------------------------------------------------
func _vela() -> void:
	for v in voci:
		if not "%s %s" % [v.id, v.materiale] in VELATI:
			continue
		var n: MeshInstance3D = v.nodo
		if spaccato == 0.0:
			n.material_override = null
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			continue
		var tinta := Color(0.6, 0.68, 0.76)
		if v.id == "tubo_mandata" and pressione() > 0.0:
			tinta = TINTE.mandata
		n.material_override = _vetro_colorato(v.nome, tinta, spaccato, 0.25 if v.id.begins_with("tubo") else 0.05)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
