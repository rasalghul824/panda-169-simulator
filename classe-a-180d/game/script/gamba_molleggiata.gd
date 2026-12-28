class_name GambaMolleggiata
extends Montaggio
## Ammortizzatore, molla, supporto, cuscinetto, tampone e cuffia: da sola e' la vista "al banco", oppure la monta Avantreno sull'auto.
## Dentro `asse` la Y e' lo stelo, zero all'estremita' bassa dell'ammortizzatore, X = lato ruota. I conti sono gli stessi di tests/gamba.py: cambiarli insieme.

const PASSI := [
	["Comprimi la molla", "compressa", 1.0, "Montata spinge %s N: come %s chili. PERICOLO: due ganasce su spire opposte, un poco per parte. Mai la faccia sopra lo stelo."],
	["Svita il dado dello stelo", "dado_tolto", 1.0, "SOLO se la molla è già libera dal piattello: girala con la mano, deve muoversi. Tieni fermo lo stelo con la brugola."],
	["Togli il supporto", "testa_tolta", 1.0, "Supporto e cuscinetto insieme. Gira il cuscinetto: deve essere morbido, senza scatti."],
	["Allenta il compressore", "rilasciata", 1.0, "Un poco per parte, finché la molla è libera. Non lasciarla mai compressa e sola."],
	["Togli la molla", "molla_tolta", 1.0, "Guarda le due punte: è lì che si spezza. Molle e ammortizzatori si cambiano a coppie."],
	["Togli tampone e cuffia", "tampone_tolto", 1.0, "Se il tampone si sbriciola, l'ammortizzatore ha battuto a fondo corsa. Guarda lo stelo sotto la cuffia."],
	["Togli l'ammortizzatore", "ammortizzatore_tolto", 1.0, "Spingi lo stelo a mano: deve scendere piano e senza vuoti. Olio sul corpo o stelo rigato: si cambia. È in pressione: non si apre e non si buca."],
	["Metti l'ammortizzatore", "ammortizzatore_tolto", 0.0, "In piedi. Prima di montarlo, tre corse piene dello stelo a mano: toglie l'aria."],
	["Rimetti cuffia e tampone", "tampone_tolto", 0.0, "Nuovi. Prima tira fuori tutto lo stelo."],
	["Rimetti la molla", "molla_tolta", 0.0, "La spira stretta va in alto. La punta bassa contro il fermo del piattello."],
	["Stringi il compressore", "rilasciata", 0.0, "Ganasce su spire opposte, dritte. Se una scivola, fermati e ricomincia."],
	["Rimetti il supporto", "testa_tolta", 0.0, "Cuscinetto sulla spira alta, poi il supporto. Il tampone entra nella sua tazza."],
	["Avvita il dado dello stelo", "dado_tolto", 0.0, "Dado NUOVO. Coppia della casa non trovata: cercala sul manuale ufficiale."],
	["Libera la molla", "compressa", 0.0, "Allenta piano, guardando che la molla si appoggi bene sopra e sotto. Poi togli il compressore."],
]
const SGUARDI := {
	"compressa": [Vector3(-0.36, 0, 0), 1.0, Vector2(0.35, 0.12)],
	"dado_tolto": [Vector3(-0.58, 0, 0), 0.62, Vector2(0.4, 0.4)],
	"testa_tolta": [Vector3(-0.3, 0, 0.06), 1.25, Vector2(0.3, 0.22)],
	"molla_tolta": [Vector3(-0.27, 0, 0), 1.35, Vector2(0.25, 0.22)],
	"tampone_tolto": [Vector3(-0.27, 0, 0), 1.35, Vector2(0.25, 0.22)],
	"ammortizzatore_tolto": [Vector3(-0.24, 0.05, 0), 1.45, Vector2(0.25, 0.25)],
}
const LABBRO := -35.3         ## Bordo alto della cuffia, dallo spallamento. mm.
const FONDO_CUFFIA := 17.0    ## Quanto sopra il piattello si ferma il bordo basso.
const SOTTO_SUPPORTO := -8.05 ## Dove comincia il cuscinetto, dallo spallamento.
## Al banco ogni pezzo sale oltre la punta dello stelo, va di lato e si posa per terra: quanto sale, quanto va di lato (Z di `asse`), quota del suo bordo basso. mm.
const POSA := {"supporto": [75.0, 340.0, 511.4], "cuscinetto": [95.0, 172.0, 518.8], "molla": [330.0, -400.0, 298.0], "tampone": [160.0, -272.0, 456.9], "cuffia": [290.0, -170.0, 318.6]}

var centro := Vector3(-0.35, 0.0, 0.0)
var asse := Node3D.new()
var spallamento := 0.0  ## Dove comincia il filetto, a stelo tutto fuori. mm.
var appoggio := 0.0     ## Piano della molla sul piattello.
var _molla := Parte.carica("molla_ant")
var _filo: MeshInstance3D
var _pronta := false

## Millimetri di stelo rientrato: 0 = ruota sollevata. Scendono supporto, cuscinetto, tampone e dado; la cuffia si schiaccia.
var corsa := 0.0:
	set(v):
		corsa = v
		_posa()
## 1 = molla stretta nel compressore: non spinge piu' sul cuscinetto.
var compressa := 0.0:
	set(v):
		compressa = v
		_posa()
var dado_tolto := 0.0:
	set(v):
		dado_tolto = v
		_svita("dado", 70.0 * v, 24.0, 1.5)
		_nascondi("dado", v)
var testa_tolta := 0.0:
	set(v):
		testa_tolta = v
		_sfila("supporto", v)
		_sfila("cuscinetto", v)
var tampone_tolto := 0.0:
	set(v):
		tampone_tolto = v
		_sfila("tampone", v)
		_sfila("cuffia", v)
var ammortizzatore_tolto := 0.0:
	set(v):
		ammortizzatore_tolto = v
		for n: String in pezzi:
			if n.begins_with("ammortizzatore"):
				_sposta(n, Vector3(260.0 * v, 0, 0) / 1000.0)
## 1 = compressore allentato, molla alla sua lunghezza libera.
var rilasciata := 0.0:
	set(v):
		rilasciata = v
		_posa()
var molla_tolta := 0.0:
	set(v):
		molla_tolta = v
		_sfila("molla", v)


func monta(usato: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	var a := Parte.carica("ammortizzatore_ant")
	var s := Parte.carica("supporto_ammortizzatore_ant")
	spallamento = a.quota("lunghezza_estesa") - a.quota("lunghezza_filetto")
	appoggio = a.quota("distanza_piattello") + 0.02
	_metti("asse", asse, Transform3D(Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1)), Vector3.ZERO))
	_parti("ammortizzatore", "ammortizzatore_ant", _stato("ammortizzatore_ant", usato), asse)
	var su := Transform3D(Basis(), Vector3(0, spallamento, 0))
	# La molla e' la stessa sui due lati: a sinistra si annulla lo specchio, e la punta resta contro il fermo.
	_aggiungi("molla", "molla_ant", usato, Transform3D(Basis.from_scale(Vector3(mano, 1, 1)), Vector3(0, appoggio, 0)), asse)
	_aggiungi("supporto", "supporto_ammortizzatore_ant", usato, su, asse)
	_aggiungi("cuscinetto", "cuscinetto_ammortizzatore_ant", usato, su, asse)
	_aggiungi("tampone", "tampone_ant", usato, su, asse)
	_aggiungi("cuffia", "cuffia_ammortizzatore_ant", usato, su, asse)
	_aggiungi("dado", "dado_stelo_ant", usato, Transform3D(Basis(), Vector3(0, spallamento + s.quota("altezza_bussola"), 0)), asse)
	_filo = mesh_di(pezzi["molla"])[0]
	_pronta = true
	_posa()


## Lunghezza della molla adesso, mm.
func lunghezza_molla() -> float:
	var c := Parte.carica("cuscinetto_ammortizzatore_ant")
	var montata := spallamento + SOTTO_SUPPORTO - c.quota("altezza") + c.quota("altezza_centraggio") - 0.02 - appoggio
	return lerpf(lerpf(montata, _molla.quota("lunghezza_banco"), compressa), _molla.quota("lunghezza_libera"), rilasciata) - corsa


## Spinta della molla in N, dalla formula delle molle elicoidali sulle spire attive.
func spinta() -> float:
	var d := _molla.quota("diametro_filo")
	var attive := _molla.quota("spire") - 2.0 * _molla.quota("spire_appoggio")
	return _molla.quota("modulo_taglio") * pow(d, 4) / (8.0 * pow(_molla.quota("diametro_esterno") - d, 3) * attive) * (_molla.quota("lunghezza_libera") - lunghezza_molla())


func valori(proprieta: String) -> Array:
	var n := roundf(spinta() / 100.0) * 100.0
	return ["%d" % n, "%d" % roundi(n / 98.1 * 10.0)] if proprieta == "compressa" else []


func _posa() -> void:
	if not _pronta:
		return
	var libera := _molla.quota("lunghezza_libera")
	_filo.set_blend_shape_value(0, (libera - lunghezza_molla()) / (libera - _molla.quota("lunghezza_minima")))
	if testa_tolta == 0.0:
		for n: String in ["supporto", "cuscinetto", "tampone", "dado", "ammortizzatore cromo"]:
			_sposta(n, Vector3(0, -corsa / 1000.0, 0))
		var k := minf(1.0, (spallamento - corsa + LABBRO - appoggio - FONDO_CUFFIA) / Parte.carica("cuffia_ammortizzatore_ant").quota("lunghezza"))
		pezzi["cuffia"].scale.y = k
		_sposta("cuffia", Vector3(0, (-corsa + LABBRO * (1.0 - k)) / 1000.0, 0))


func _sfila(nome: String, v: float) -> void:
	var p: Array = POSA[nome]
	var su := minf(1.0, v * 3.0)
	var via := clampf(v * 3.0 - 1.0, 0.0, 1.0)
	var giu := maxf(0.0, v * 3.0 - 2.0)
	_sposta(nome, Vector3(0, p[0] * su - (p[0] + p[2]) * giu, p[1] * via) / 1000.0)


## Al banco l'ammortizzatore sta dritto, in piedi.
func suolo() -> float:
	return 0.002
