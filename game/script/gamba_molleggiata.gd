class_name GambaMolleggiata
extends Node3D
## Ammortizzatore con molla, supporto superiore, cuscinetto, tampone e cuffia. Asse Y = stelo, +X = lato ruota.
## Origine all'altezza del bullone superiore del montante, come il modello dell'ammortizzatore.
## Le proprieta' da 0 a 1 sono i passi dello smontaggio al banco, nell'ordine in cui si possono fare.

const SOPRA_DADO := 0.01932  ## Faccia del dado da 27, dallo spallamento dello stelo.
const PASSO := 0.00125
const LABBRO_CUFFIA := -0.0728  ## Bordo alto della cuffia, dallo spallamento.
const PEZZI_TESTA := ["Supporto", "Cuscinetto", "Piattello"]
## Dove finiscono i pezzi tolti: prima su, oltre la punta dello stelo, poi di lato, in fila (m).
const SU := {"Supporto": 0.13, "Cuscinetto": 0.10, "Piattello": 0.075, "Tampone": 0.20, "Cuffia": 0.29, "Molla": 0.33}
const LATO := {"Supporto": Vector3(0.21, 0.02, 0), "Cuscinetto": Vector3(0.21, -0.03, 0), "Piattello": Vector3(0.21, -0.08, 0),
	"Tampone": Vector3(0.20, -0.22, 0), "Cuffia": Vector3(0.30, -0.26, 0), "Molla": Vector3(-0.24, -0.36, 0)}

var ammortizzatore := Parte.carica("ammortizzatore_ant")
var molla := Parte.carica("molla_ant")
var spallamento := 0.0  ## Quota dello spallamento dello stelo, dove comincia il filetto (m).
var appoggio := 0.0     ## Quota del piano d'appoggio basso della molla (m).
var pezzi := {}         ## Nome -> nodo.
var mano := 1.0         ## -1 a sinistra: il gruppo e' specchiato e le viti devono girare comunque nel verso giusto.
var stelo: Node3D       ## Rientra nel tubo quando l'auto poggia a terra.
var _sede := {}
var _filo: MeshInstance3D

## Millimetri di stelo rientrato: 0 = ruota sollevata, corsa_a_terra = auto sulle ruote.
## Scendono testa, molla e tampone; la cuffia si schiaccia quando tocca il piattello basso.
var corsa := 0.0:
	set(v):
		corsa = v
		if pezzi.is_empty():
			return
		var giu := Vector3(0, -v / 1000.0, 0)
		stelo.position = giu
		for n in ["Supporto", "Cuscinetto", "Piattello", "Tampone", "Dado"]:
			pezzi[n].position = _sede[n] + giu
		var alto := LABBRO_CUFFIA - v / 1000.0
		var lunga: float = Parte.carica("cuffia_ammortizzatore_ant").quota("lunghezza") / 1000.0
		var k := minf(1.0, (spallamento + alto - appoggio - 0.0085) / lunga)
		pezzi.Cuffia.scale.y = k
		pezzi.Cuffia.position.y = spallamento + alto - LABBRO_CUFFIA * k
		_allunga()

## 1 = molla stretta nel compressore: non spinge piu' sul piattello.
var compressa := 0.0:
	set(v):
		compressa = v
		_allunga()

var dado_tolto := 0.0:
	set(v):
		dado_tolto = v
		if pezzi:
			var su := 0.075 * v
			pezzi.Dado.position = _sede.Dado + Vector3(0, su, 0)
			pezzi.Dado.rotation.y = mano * TAU * minf(su, 0.0257) / PASSO

## 1 = supporto, cuscinetto e piattello sfilati dallo stelo.
var testa_tolta := 0.0:
	set(v):
		testa_tolta = v
		for n in PEZZI_TESTA:
			_sfila(n, v)

var tampone_tolto := 0.0:
	set(v):
		tampone_tolto = v
		_sfila("Tampone", v)
		_sfila("Cuffia", v)

## 1 = compressore allentato, molla alla sua lunghezza libera.
var rilasciata := 0.0:
	set(v):
		rilasciata = v
		_allunga()

var molla_tolta := 0.0:
	set(v):
		molla_tolta = v
		_sfila("Molla", v)


func monta(usata: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	var intero := ammortizzatore.modello("trasudante" if usata else "nuovo", sinistra)
	var ingombro := _mesh(intero).get_aabb()
	var corpo := Node3D.new()
	corpo.name = "Ammortizzatore"
	add_child(corpo)
	var parti := Parte.separa(intero)
	for n in parti:
		corpo.add_child(parti[n])
	stelo = parti.cromo
	spallamento = ingombro.end.y - ammortizzatore.quota("lunghezza_filetto") / 1000.0
	appoggio = ingombro.position.y + (ammortizzatore.quota("lunghezza_corpo") - ammortizzatore.quota("distanza_piattello") - 2.5) / 1000.0
	var elenco := {"Molla": ["molla_ant", "nuova", "spezzata"], "Supporto": ["supporto_ammortizzatore_ant", "nuovo", "ceduto"],
		"Cuscinetto": ["cuscinetto_ammortizzatore_ant", "nuovo", "grippato"], "Piattello": ["piattello_superiore_ant", "nuovo", "arrugginito"],
		"Tampone": ["tampone_ant", "nuovo", "sbriciolato"], "Cuffia": ["cuffia_ammortizzatore_ant", "nuova", "strappata"], "Dado": ["dado_stelo_ant", "nuovo", "nuovo"]}
	for nome in elenco:
		var n := Parte.carica(elenco[nome][0]).modello(elenco[nome][2 if usata else 1])
		n.name = nome
		n.position.y = appoggio if nome == "Molla" else spallamento + (SOPRA_DADO if nome == "Dado" else 0.0)
		pezzi[nome] = n
		_sede[nome] = n.position
		add_child(n)
	if sinistra:
		pezzi.Molla.scale.z = -1.0  # la molla e' la stessa sui due lati: annulla lo specchio
	_filo = _mesh(pezzi.Molla)
	_allunga()


## Lunghezza attuale della molla in mm.
func lunghezza_molla() -> float:
	var corta := lerpf(molla.quota("lunghezza_montata"), molla.quota("lunghezza_banco"), compressa)
	return lerpf(corta, molla.quota("lunghezza_libera"), rilasciata) - corsa


## Spinta della molla in N, dalla formula delle molle elicoidali sulle spire attive.
func spinta() -> float:
	var d := molla.quota("diametro_filo")
	var medio := molla.quota("diametro_esterno") - d
	var attive := molla.quota("spire") - 2.0 * molla.quota("spire_appoggio")
	var rigidezza := molla.quota("modulo_taglio") * pow(d, 4) / (8.0 * pow(medio, 3) * attive)
	return rigidezza * (molla.quota("lunghezza_libera") - lunghezza_molla())


func _allunga() -> void:
	if _filo:
		var libera := molla.quota("lunghezza_libera")
		_filo.set_blend_shape_value(0, (libera - lunghezza_molla()) / (libera - molla.quota("lunghezza_banco")))


func _sfila(nome: String, v: float) -> void:
	if pezzi:
		var su := Vector3(0, SU[nome], 0)
		pezzi[nome].position = _sede[nome] + (su * v * 2.0 if v < 0.5 else su + LATO[nome] * (v * 2.0 - 1.0))


func _mesh(n: Node3D) -> MeshInstance3D:
	return n if n is MeshInstance3D else n.find_children("*", "MeshInstance3D", true, false)[0]
