class_name FrenoPosteriore
extends Node3D
## Ruota posteriore con freno a tamburo. Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo.
## +Y = lato ruota, -X = alto, -Z = avanti: lato DESTRO. Il sinistro lo specchia chi lo mostra, come FrenoAnteriore.
## Quasi tutti i modelli nascono gia' in sede. Le altre posizioni sono le stesse di tests/posteriore.py: cambiarle insieme.

const MEZZO := -28.0           ## Piano di mezzo delle ganasce, mm.
const SEDE_DADO := -6.0
const TESTA_VITI := -51.5
const PUNTA_RACCORDO := -46.0
const TUBO := 60.0             ## Il raccordo sta a questa altezza sopra l'asse.
const PASSO_FERMI := 144.0
const PERNO_LEVA := Vector3(-54, 0, 51)
const PUNTONE := 11.0          ## Braccio corto della leva, dal perno al puntone.
const VIA := 0.09              ## m: quanto si allontana quello che si sfila.
const PANNELLO := [Vector3.ZERO, Vector3(0, 0.085, 0), Vector3(0.2, 0.085, 0)]  ## Le ganasce si posano sotto al piatto.

var mano := 1.0  ## -1 a sinistra: svitare resta antiorario anche nel gruppo specchiato.
var pezzi := {}
var ruota: Node3D
var _sede := {}
var _gioco := 0.4  ## mm tra guarnizione e tamburo, a freno rilasciato.

## 1 = leva dell'abitacolo giu': le ganasce lasciano il tamburo.
var freno_a_mano_rilasciato := 0.0:
	set(v):
		freno_a_mano_rilasciato = v
		_ganasce()

var bulloni_tolti := 0.0:
	set(v):
		bulloni_tolti = v
		for i in 4 if ruota else 0:
			var t := clampf(v * 2.5 - [0, 2, 1, 3].find(i) * 0.5, 0.0, 1.0)
			_svita("Bullone %d" % i, 60.0 * t, 12.0, 1.25)

var ruota_tolta := 0.0:
	set(v):
		ruota_tolta = v
		if ruota:
			ruota.position.y = _sede[ruota].origin.y + 0.25 * v
			ruota.visible = v < 1.0

var viti_tamburo_tolte := 0.0:
	set(v):
		viti_tamburo_tolte = v
		for n in ["Vite spina", "Vite corta"]:
			_svita(n, 60.0 * v, 14.0, 1.25)
			_nascondi(n, v)

var tamburo_tolto := 0.0:
	set(v):
		tamburo_tolto = v
		_sposta("Tamburo", Vector3(0, VIA * 1.6 * v, 0))
		_nascondi("Tamburo", v)

var coperchietto_tolto := 0.0:
	set(v):
		coperchietto_tolto = v
		_sposta("Coperchietto", Vector3(0, VIA * v, 0))
		_nascondi("Coperchietto", v)

var dado_tolto := 0.0:
	set(v):
		dado_tolto = v
		_svita("Dado", 80.0 * v, 18.0, 1.5)
		_nascondi("Dado", v)

var mozzo_tolto := 0.0:
	set(v):
		mozzo_tolto = v
		_sposta("Mozzo", Vector3(0, VIA * 1.2 * v, 0))
		_nascondi("Mozzo", v)

var molla_bassa_tolta := 0.0:
	set(v):
		molla_bassa_tolta = v
		_sposta("Molla bassa", FrenoPosteriore.lungo([Vector3.ZERO, Vector3(0, 0.04, 0), Vector3(0.09, 0.06, 0)], v))
		_nascondi("Molla bassa", v)

## 1 = fermi tolti: premi e gira il piattello di un quarto, poi il perno esce da dietro.
var fermi_tolti := 0.0:
	set(v):
		fermi_tolti = v
		for lato in ["davanti", "dietro"]:
			for p in ["zinco", "molla", "perno"]:
				var n := "Fermo %s %s" % [lato, p]
				if pezzi.has(n):
					var via := clampf(v * 2.0 - 1.0, 0.0, 1.0)
					var s: Transform3D = _sede[pezzi[n]]
					var asse := Vector3(0, 0, -0.072)
					var g := Basis(Vector3.UP, -mano * PI / 2.0 * clampf(v * 2.0, 0.0, 1.0)) if p == "zinco" else Basis()
					pezzi[n].transform = s * Transform3D(g, asse - g * asse + Vector3(0, -0.055 if p == "perno" else 0.07, 0) * via)
				_nascondi(n, v)

var cavo_staccato := 0.0:
	set(v):
		cavo_staccato = v
		_ganasce()

var ganasce_tolte := 0.0:
	set(v):
		ganasce_tolte = v
		_ganasce()

var ganasce_separate := 0.0:
	set(v):
		ganasce_separate = v
		_ganasce()

## 1 = cilindretto staccato: prima il raccordo del tubo, poi le due viti da dietro.
var cilindretto_tolto := 0.0:
	set(v):
		cilindretto_tolto = v
		_svita("Raccordo", 22.0 * clampf(v * 3.0, 0.0, 1.0), 9.5, 1.0)
		for i in 2:
			_svita("Vite cilindretto %d" % i, 45.0 * clampf(v * 3.0 - 1.0, 0.0, 1.0), 11.5, 1.0)
			_nascondi("Vite cilindretto %d" % i, v)
		_sposta("Cilindretto", Vector3(0, VIA * clampf(v * 3.0 - 2.0, 0.0, 1.0), 0))
		_nascondi("Cilindretto", v)


static func lungo(tappe: Array, v: float) -> Vector3:
	return Avantreno.lungo(tappe, v)


func monta(usato: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	var giu := Basis(Vector3.RIGHT, PI)
	ruota = Node3D.new()
	ruota.name = "Ruota"
	var tamburo := Parte.carica("tamburo_post")
	var faccia := tamburo.quota("spessore_flangia")
	for p in [["Tamburo", "tamburo_post"], ["Coperchietto", "coperchietto_post"], ["Dado", "dado_mozzo_post", Vector3(0, SEDE_DADO, 0)], ["Mozzo", "mozzo_post"], ["Fuso", "fuso_post"], ["Piatto", "piatto_post"],
			["Cilindretto", "cilindretto_post"], ["Registro", "registro_post"], ["Leva", "leva_freno_mano_post"], ["Cavo", "cavo_freno_mano_post"], ["Molla alta", "molla_superiore_post"], ["Molla bassa", "molla_inferiore_post"],
			["Ganascia davanti", "ganascia_post"], ["Ganascia dietro", "ganascia_post", Vector3(0, 2.0 * MEZZO, 0), giu]]:
		_aggiungi(p[0], p[1], usato, Transform3D(p[3] if p.size() > 3 else Basis(), p[2] if p.size() > 2 else Vector3.ZERO))
	for i in 2:
		var parti := Parte.separa(Parte.carica("fermo_ganascia_post").modello("nuovo"))
		for n in parti:
			_metti("Fermo %s %s" % [["davanti", "dietro"][i], n], parti[n], Transform3D(Basis(), Vector3(0, 0, PASSO_FERMI * i)))
	var cil := Parte.carica("cilindretto_post")
	for i in 2:
		_aggiungi("Vite cilindretto %d" % i, "vite_cilindretto_post", usato, Transform3D(giu, Vector3(-cil.quota("altezza_asse"), TESTA_VITI, cil.quota("interasse_viti") * (0.5 - i))))
	_aggiungi("Raccordo", "raccordo_tubo_freno_ant", usato, Transform3D(giu, Vector3(-TUBO, PUNTA_RACCORDO, 0)))
	# Viti, bulloni e ruota sono gli stessi dell'anteriore.
	for i in 2:
		var a := deg_to_rad(45.0 + 180.0 * i)
		var r := tamburo.quota("interasse_fori") / 2.0
		_aggiungi(["Vite spina", "Vite corta"][i], ["vite_spina_disco_ant", "vite_disco_ant"][i], false, Transform3D(Basis(), Vector3(r * cos(a), faccia, -r * sin(a))))
	_metti("Ruota", ruota, Transform3D(Basis(), Vector3(0, faccia, 0)))
	_aggiungi("Cerchio", "cerchio_ant", usato, Transform3D(), ruota)
	_metti("Pneumatico", Parte.carica("pneumatico_ant").modello("consumato" if usato else "nuovo"), Transform3D(Basis.from_scale(Vector3(1, 1, mano)), Vector3.ZERO), ruota)  # non specchiato: le scritte
	var g := Parte.carica("cerchio_ant").quota("interasse_fori") / 2.0
	for i in 4:
		_aggiungi("Bullone %d" % i, "bullone_ruota", usato, Transform3D(Basis(), Vector3(g * cos(TAU * i / 4.0), FrenoAnteriore.CONO_BULLONE, -g * sin(TAU * i / 4.0))), ruota)
	_ganasce()


## Il primo stato e' il pezzo nuovo, il secondo (quando c'e') quello vecchio.
func _aggiungi(nome: String, id: String, usato: bool, dove: Transform3D, padre: Node3D = self) -> void:
	var p := Parte.carica(id)
	var stati: Array = p.dati.varianti.keys()
	_metti(nome, p.modello(stati[1 if usato and stati.size() > 1 else 0]), dove, padre)


## dove = posizione in mm.
func _metti(nome: String, n: Node3D, dove: Transform3D, padre: Node3D = self) -> void:
	n.name = nome
	n.transform = Transform3D(dove.basis, dove.origin / 1000.0)
	padre.add_child(n)
	pezzi[nome] = n
	_sede[n] = n.transform


func _sposta(nome: String, via: Vector3) -> void:
	if pezzi.has(nome):
		pezzi[nome].position = _sede[pezzi[nome]].origin + via


func _nascondi(nome: String, v: float) -> void:
	if pezzi.has(nome):
		pezzi[nome].visible = v < 1.0


## Esce verso la propria testa (mm) e gira col passo del filetto finche' e' in presa.
func _svita(nome: String, corsa: float, presa: float, passo: float) -> void:
	if pezzi.has(nome):
		var s: Transform3D = _sede[pezzi[nome]]
		pezzi[nome].transform = s * Transform3D(Basis(Vector3.UP, mano * TAU * minf(corsa, presa) / passo), Vector3(0, corsa / 1000.0, 0))


## Ganasce, leva, puntone, molla alta e cavo si muovono insieme: tirando il freno a mano la leva spinge il puntone e le allarga.
func _ganasce() -> void:
	if pezzi.is_empty():
		return
	var tira := _gioco * (1.0 - freno_a_mano_rilasciato) / 1000.0
	var via := FrenoPosteriore.lungo(PANNELLO, ganasce_tolte)
	var s := ganasce_separate
	_sposta("Ganascia davanti", via + Vector3(0, 0, -tira - 0.025 * s))
	_sposta("Ganascia dietro", via + Vector3(0, 0, tira + 0.025 * s))
	_sposta("Registro", via + Vector3(0.055 * s, 0.02 * s, -tira))
	_sposta("Molla alta", via + Vector3(-0.012 * s, 0.045 * s, 0))
	if pezzi.has("Leva"):
		var g := Basis(Vector3.UP, angolo_leva())
		var p := PERNO_LEVA / 1000.0
		pezzi.Leva.transform = Transform3D(g, p - g * p + via + Vector3(0, 0, tira + 0.025 * s))
		var corsa: Vector3 = g * (Vector3(42, 0, 50) / 1000.0 - p) + p - Vector3(42, 0, 50) / 1000.0
		_sposta("Cavo", Vector3(0, 0, corsa.z) + Vector3(0.004, -0.006, -0.004) * cavo_staccato)


## Il puntone deve avanzare di due volte il gioco: una ganascia per parte.
func angolo_leva() -> float:
	return asin(2.0 * _gioco * (1.0 - freno_a_mano_rilasciato) / PUNTONE)
