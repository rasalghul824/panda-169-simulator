class_name FrenoAnteriore
extends Node3D
## Ruota anteriore completa: freno, montante, gamba e avantreno. Origine: asse ruota, faccia interna del disco nuovo.
## +Y = lato ruota, -X = alto, -Z = avanti. Con la pinza davanti all'asse e' il lato DESTRO dell'auto.
## Il sinistro e' lo stesso gruppo specchiato lungo Z da chi lo mostra: qui cambiano solo il verso delle viti e i pezzi con modello_sx.
## La pinza e' flottante: le dita seguono la pastiglia esterna, il pistoncino quella interna.

const CORSA := 0.05          ## Scostamento della pastiglia esterna.
const FUORI_GUIDE := -0.024  ## Dorso della pastiglia interna quando le ali sono fuori dalle guide.
const APERTURA := 75.0       ## Gradi di rotazione della pinza aperta.
const PUNTA_PERNO := -0.003  ## Punta del perno di guida, avvitato nel supporto.
## La pinza col suo perno va ad appendersi alla molla (m). Il disco e il supporto restano liberi.
const LEGATA := Vector3(-0.075, 0, -0.06)
const GUIDA_INDIETRO := 0.0162  ## Il perno di guida lascia il filetto del supporto; la pinza scorre indietro con lui.
const SUPPORTO_FUORI := Vector3(0, 0, -0.105)  ## Il supporto esce in avanti, fuori dal bordo del disco.
const STACCO := 0.0009  ## Prima il supporto si stacca dalle orecchie del montante: ha 1,5 mm di gioco dal disco.
## Ruota: i bulloni iniziano il cono a questa distanza dalla faccia del cerchio (mm); poi escono con la ruota.
const CONO_BULLONE := 2.92
const RUOTA_FUORI := 0.3
const DISCO_FUORI := 0.12
const CENTRO_CUSCINETTO := -0.0315  ## Dalla faccia del mozzo.
const PUNTA_VITE := -0.0025
const PUNTA_INFERIORE := 0.0269
const PASSO_VITE := 0.00125
## Attacco del tubo nella pinza (sistema della pinza, mm) e fissaggi del tubo (sistema disco, mm).
const ATTACCO := Vector3(-25.17, -62.75, -6.0)
const VERSO_ATTACCO := Vector3(-0.8662, -0.4997, 0.0)
const SCOCCA := Vector3(-266, -198, 83)           ## Provvisorio: staffa della scocca, ancora da fare.
const VERSO_SCOCCA := Vector3(-0.91, -0.39, -0.13)
const LIBERO := Vector3(-203, -98, -26)  ## Gommino sganciato: davanti all'ammortizzatore, senza toccarlo (mm).
const VERSO_LIBERO := Vector3(-0.26, 0.48, 0.84)
const APPESO := Vector3(-209, -101, -21)  ## Gommino con la pinza appesa.
const VERSO_APPESO := Vector3(-0.073, 0.498, 0.7)
const ANGOLO_SENSORE := 60.0       ## Dall'indietro verso l'alto: li' si apre l'anello elastico.
## La gamba esce dal basso: il fondo rientra ruotando attorno alla cima, poi tutto scende e il perno lascia il duomo.
const RIENTRO := 8.0        ## Gradi.
const DISCESA := [0.0025, 0.06]  ## m: durante il rientro, alla fine.
const AVVITATO := 9.1  ## mm di raccordo dentro la femmina.
const FILETTO_IN_PRESA := 0.0115

var disco := Parte.carica("disco_freno_ant")
var pastiglia := Parte.carica("pastiglia_freno_ant")
var pinza := Parte.carica("pinza_freno_ant")
var pistoncino := Parte.carica("pistoncino_freno_ant")
var perno := Parte.carica("perno_guida_pinza_ant")
var supporto := Parte.carica("supporto_pinza_ant")
var vite := Parte.carica("vite_supporto_ant")
var perno_inferiore := Parte.carica("perno_inferiore_pinza_ant")
var coppiglia := Parte.carica("coppiglia_pinza_ant")
var mozzo := Parte.carica("mozzo_ant")
var cuscinetto := Parte.carica("cuscinetto_ruota_ant")
var vite_spina := Parte.carica("vite_spina_disco_ant")
var vite_corta := Parte.carica("vite_disco_ant")

var montante := Parte.carica("montante_ant")
var anello := Parte.carica("anello_cuscinetto_ant")
var ammortizzatore := Parte.carica("ammortizzatore_ant")
var bullone_montante := Parte.carica("bullone_montante_ant")
var dado_montante := Parte.carica("dado_montante_ant")

var mano := 1.0  ## -1 a sinistra: svitare resta antiorario anche nel gruppo specchiato.
var avantreno: Avantreno
var terra: MeshInstance3D
var _portati := {}  ## Nodo -> posizione: escono insieme al montante.
var _attacco_sede: Transform3D
var _raccordo_sede: Transform3D
var gamba: GambaMolleggiata  ## Ammortizzatore e molla: asse Y = stelo, origine all'altezza del bullone superiore.
var attacco: Node3D  ## Duomo della scocca, scodellino e dado da 19. Origine: spallamento dello stelo.
var _dado_duomo_sede: Vector3
var _gamba_sede: Transform3D
var bulloni_montante: Array[Node3D] = []
var dadi_montante: Array[Node3D] = []
var _fissaggi_sede: Array[Transform3D] = []  ## Bulloni, poi dadi.
var gommino := Vector3.ZERO  ## Centro del gommino nella staffa dell'ammortizzatore, mm.
var _verso_gommino := Vector3.BACK
var interna: Node3D
var esterna: Node3D
var corpo: Node3D
var _cerniera_sede: Vector3
var cerniera: Node3D  ## Ruota attorno al perno di guida e porta pinza e pistoncino.
var tubo := Parte.carica("tubo_freno_ant")
var raccordo := Parte.carica("raccordo_tubo_freno_ant")
var flessibile: TuboFlessibile
var gruppo: Node3D    ## Supporto, pinza e perno di guida.
var _guida: Node3D
var _guida_sede: Vector3
var _staffa: Node3D
var viti: Array[Node3D] = []
var cerchio := Parte.carica("cerchio_ant")
var pneumatico := Parte.carica("pneumatico_ant")
var bullone := Parte.carica("bullone_ruota")
var ruota: Node3D  ## Cerchio, pneumatico e bulloni.
var bulloni: Array[Node3D] = []
var _bulloni_sede: Array[Vector3] = []
var _ruota_sede: Vector3
var viti_disco: Array[Node3D] = []
var _viti_disco_sede: Array[Vector3] = []
var _uscita_esterna: Array
var spina: Node3D
var molletta: Node3D
var _spina_sede: Vector3
var _molletta_sede: Vector3
var _viti_sede: Array[Vector3] = []
var sporgenza := 0.0  ## Quanto esce il pistoncino dal cilindro, in mm.
var _interna_sede: Vector3
var _esterna_sede: Vector3
var _uscita: Array  ## Percorso della pastiglia interna, provato in tests/.
var _y_interna: float
var _y_esterna: float

## 0 = pinza chiusa, 1 = aperta sul perno di guida.
var apertura := 0.0:
	set(v):
		apertura = v
		if cerniera:
			cerniera.rotation.y = deg_to_rad(APERTURA) * v
			_segui()

## 0 = pastiglie a contatto, 1 = scostate del tutto. Possibile solo a pinza aperta.
var scostamento := 0.0:
	set(v):
		scostamento = v
		if interna:
			interna.position = _interna_sede + _lungo(_uscita, v)
			esterna.position = _esterna_sede + _lungo(_uscita_esterna, v)

## 1 = coppiglia tolta e messa da parte.
var coppiglia_tolta := 0.0:
	set(v):
		coppiglia_tolta = v
		if molletta:
			molletta.position = _molletta_sede + _lungo([Vector3.ZERO, Vector3(0.0282, 0, 0.0103), Vector3(0.06, 0, -0.02)], v)

## 1 = perno inferiore sfilato verso l'interno della vettura.
var perno_tolto := 0.0:
	set(v):
		perno_tolto = v
		if spina:
			spina.position = _spina_sede + _lungo([Vector3.ZERO, Vector3(0, -0.055, 0), Vector3(0.06, -0.055, 0)], v)

## 1 = viti del supporto svitate. Girano col passo vero del filetto finche' sono in presa.
var viti_tolte := 0.0:
	set(v):
		viti_tolte = v
		for i in viti.size():
			var corsa := 0.05 * v
			viti[i].position = _viti_sede[i] + Vector3(0, -corsa, 0)
			viti[i].rotation.y = -mano * TAU * minf(corsa, FILETTO_IN_PRESA) / PASSO_VITE

## 1 = perno di guida svitato dal supporto: arretra quanto basta, e la pinza con lui.
var guida_tolta := 0.0:
	set(v):
		guida_tolta = v
		_muovi_pinza()

## 1 = pinza staccata, col suo perno, e appesa alla molla: il tubo resta collegato.
var pinza_tolta := 0.0:
	set(v):
		pinza_tolta = v
		_muovi_pinza()

## 1 = il solo supporto sfilato dal disco. La pinza e' gia' appesa.
var supporto_tolto := 0.0:
	set(v):
		supporto_tolto = v
		if _staffa:
			_staffa.position = SUPPORTO_FUORI * v + Vector3(0, STACCO * minf(v * 20.0, 1.0), 0)

## 1 = i quattro bulloni svitati, uno dopo l'altro in croce.
var bulloni_tolti := 0.0:
	set(v):
		bulloni_tolti = v
		for i in bulloni.size():
			var turno := [0, 2, 1, 3].find(i)
			var t := clampf(v * 2.5 - turno * 0.5, 0.0, 1.0)
			bulloni[i].position = _bulloni_sede[i] + Vector3(0, 0.06 * t, 0)
			bulloni[i].rotation.y = mano * TAU * minf(0.06 * t, 0.012) / PASSO_VITE

## 1 = ruota sfilata e messa da parte (non si vede piu': coprirebbe il freno).
var ruota_tolta := 0.0:
	set(v):
		ruota_tolta = v
		if ruota:
			ruota.position = _ruota_sede + Vector3(0, RUOTA_FUORI * v, 0)
			ruota.visible = v < 1.0

## 1 = le due viti del disco svitate.
var viti_disco_tolte := 0.0:
	set(v):
		viti_disco_tolte = v
		for i in viti_disco.size():
			var corsa := 0.05 * v
			var lato := signf(_viti_disco_sede[i].x)
			viti_disco[i].position = _viti_disco_sede[i] + _lungo([Vector3.ZERO, Vector3(0, 0.05, 0), Vector3(lato * 0.11, 0.05, 0)], v)
			viti_disco[i].rotation.y = mano * TAU * minf(corsa * 2.0, 0.014) / PASSO_VITE  # testa verso +Y: svitare gira al contrario

## 1 = disco sfilato dal mozzo.
var disco_tolto := 0.0:
	set(v):
		disco_tolto = v
		if corpo:
			corpo.position.y = DISCO_FUORI * v


## 1 = gommino del tubo fuori dalla staffa dell'ammortizzatore.
var tubo_sganciato := 0.0:
	set(v):
		tubo_sganciato = v
		_segui()

## 1 = i due bulloni del montante tolti: prima il dado, poi il bullone si sfila in avanti.
var bulloni_montante_tolti := 0.0:
	set(v):
		bulloni_montante_tolti = v
		var dado := clampf(v * 2.0, 0.0, 1.0)
		var vite_fuori := clampf(v * 2.0 - 1.0, 0.0, 1.0)
		for i in bulloni_montante.size():
			var s := _fissaggi_sede[i]
			bulloni_montante[i].transform = Transform3D(s.basis, s.origin + s.basis.y * 0.075 * vite_fuori)
			var d := _fissaggi_sede[i + bulloni_montante.size()]
			var giri := mano * TAU * minf(0.05 * dado, 0.0186) / PASSO_VITE
			dadi_montante[i].transform = Transform3D(d.basis * Basis(Vector3.UP, -giri), d.origin - d.basis.y * 0.05 * dado)

## 1 = dado da 19 e scodellino tolti da sopra il duomo. Il dado da 27, sotto, non si tocca: trattiene la molla.
var dado_duomo_tolto := 0.0:
	set(v):
		dado_duomo_tolto = v
		if attacco:
			var dado := attacco.get_node("Dado") as Node3D
			dado.position = _dado_duomo_sede + Vector3(0, 0.07 * v, 0)
			dado.rotation.y = mano * TAU * minf(0.07 * v, 0.0107) / PASSO_VITE
			(attacco.get_node("Scodellino") as Node3D).position.y = 0.045 * clampf(v * 2.0 - 1.0, 0.0, 1.0)

## 1 = gamba sfilata da sotto e portata al banco (non si vede piu').
var ammortizzatore_tolto := 0.0:
	set(v):
		ammortizzatore_tolto = v
		if gamba:
			var cima := Vector3(0, gamba.spallamento, 0)
			var t := clampf(v * 2.0, 0.0, 1.0)
			var giu := lerpf(DISCESA[0] * t, DISCESA[1], clampf(v * 2.0 - 1.0, 0.0, 1.0))
			var giro := Basis(Vector3.BACK, -deg_to_rad(RIENTRO) * t)
			gamba.transform = _gamba_sede * Transform3D(giro, cima - giro * cima - Vector3(0, giu, 0))
			gamba.visible = v < 1.0

## 1 = auto sulle ruote: lo stelo rientra e la scocca scende. Solo a gruppo tutto montato.
var a_terra := 0.0:
	set(v):
		a_terra = v
		if avantreno == null or attacco == null:
			return
		avantreno.corsa = ammortizzatore.quota("corsa_a_terra") * v
		gamba.corsa = avantreno.corsa
		var s := Transform3D(avantreno.scocca.basis, avantreno.scocca.origin / 1000.0)
		attacco.transform = s * _attacco_sede
		(get_node("Raccordo") as Node3D).transform = s * _raccordo_sede
		terra.position.x = pneumatico.quota("diametro_esterno") / 2000.0 + 0.0105 + 0.1 * (1.0 - v)
		terra.visible = v > 0.0
		_segui()

## Passi dell'avantreno, da 0 a 1: vedi Avantreno.
var dado_semiasse_allentato := 0.0:
	set(v):
		dado_semiasse_allentato = v
		if avantreno:
			avantreno.dado_allentato = v
var dado_semiasse_tolto := 0.0:
	set(v):
		dado_semiasse_tolto = v
		if avantreno:
			avantreno.dado_tolto = v
var sensore_tolto := 0.0:
	set(v):
		sensore_tolto = v
		if avantreno:
			avantreno.sensore_tolto = v
var bielletta_tolta := 0.0:
	set(v):
		bielletta_tolta = v
		if avantreno:
			avantreno.bielletta_tolta = v
var testina_tolta := 0.0:
	set(v):
		testina_tolta = v
		if avantreno:
			avantreno.testina_tolta = v
var bullone_sfera_tolto := 0.0:
	set(v):
		bullone_sfera_tolto = v
		if avantreno:
			avantreno.bullone_sfera_tolto = v

var bulloni_braccio_tolti := 0.0:
	set(v):
		bulloni_braccio_tolti = v
		if avantreno:
			avantreno.bulloni_braccio_tolti = v
var braccio_tolto := 0.0:
	set(v):
		braccio_tolto = v
		if avantreno:
			avantreno.braccio_tolto = v

## 1 = montante, mozzo e cuscinetto fuori: prima su, dal perno della sfera, poi verso di noi, dalla semiasse.
var montante_tolto := 0.0:
	set(v):
		montante_tolto = v
		if avantreno:
			avantreno.montante_tolto = v
			# Cio' che e' gia' smontato e' sul banco: resterebbe sulla strada del montante.
			for n in [corpo, interna, esterna, spina, molletta, _staffa] + viti + viti_disco + bulloni_montante + dadi_montante:
				n.visible = v == 0.0
			for n in _portati:
				n.position = _portati[n] + Avantreno.lungo(Avantreno.USCITA, v)


## Punto a frazione v (0-1) di una spezzata, un tratto alla volta.
func _lungo(tappe: Array, v: float) -> Vector3:
	return Avantreno.lungo(tappe, v)


func _muovi_pinza() -> void:
	if cerniera == null or _guida == null:
		return
	var via := LEGATA * pinza_tolta + Vector3(0, -GUIDA_INDIETRO * guida_tolta, 0)
	cerniera.position = _cerniera_sede + via
	_guida.position = _guida_sede + via
	_guida.rotation.y = -mano * TAU * GUIDA_INDIETRO * guida_tolta / PASSO_VITE
	_segui()


## Il tubo segue la pinza.
func _segui() -> void:
	if flessibile == null or gruppo == null:
		return
	var t := gruppo.transform * cerniera.transform * (cerniera.get_node("Pinza") as Node3D).transform
	flessibile.piega(t * (ATTACCO / 1000.0) * 1000.0, (t.basis * VERSO_ATTACCO).normalized(),
			gommino.lerp(LIBERO.lerp(APPESO, pinza_tolta), tubo_sganciato),
			_verso_gommino.lerp(VERSO_LIBERO.lerp(VERSO_APPESO, pinza_tolta).normalized(), tubo_sganciato).normalized(),
			avantreno.scocca * SCOCCA, (avantreno.scocca.basis * VERSO_SCOCCA).normalized())


func monta(var_disco: String, var_pastiglia: String, var_pinza := "nuova", sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	for n in get_children():
		remove_child(n)
		n.queue_free()
	corpo = disco.modello(var_disco)
	interna = pastiglia.modello(var_pastiglia)
	esterna = pastiglia.modello(var_pastiglia)
	var nuovo := disco.quota("spessore_nuovo")
	var consumo: float = (nuovo - disco.dati.varianti[var_disco].spessore) / 2.0
	var pacco: float = pastiglia.quota("spessore_totale") - pastiglia.quota("spessore_guarnizione") \
			+ pastiglia.dati.varianti[var_pastiglia].spessore
	_y_interna = (consumo - pacco) / 1000.0
	_y_esterna = (nuovo - consumo + pacco) / 1000.0
	var raggio := -pastiglia.quota("raggio_montaggio") / 1000.0
	_interna_sede = Vector3(0, _y_interna, raggio)
	var indietro := FUORI_GUIDE - _y_interna  # poi scavalca la sede del perno di guida ed esce
	_uscita = [Vector3.ZERO, Vector3(0, indietro, 0), Vector3(0.004, indietro, -0.006), Vector3(0.004, -CORSA, -0.006)]
	interna.position = _interna_sede
	_esterna_sede = Vector3(0, _y_esterna, raggio)
	_uscita_esterna = [Vector3.ZERO, Vector3(0, CORSA, 0), Vector3(0, CORSA, -0.09)]  # poi si leva dalla strada del disco
	esterna.position = _esterna_sede
	esterna.rotation = Vector3(0, 0, PI)  # stessa pastiglia, girata verso il disco

	var asse := Vector3(-pinza.quota("distanza_guida"), 0, -pinza.quota("raggio_asse_pistoncino")) / 1000.0
	var y_pinza := _y_esterna - pinza.quota("apertura_gola") / 1000.0
	sporgenza = (_y_interna - y_pinza) * 1000.0
	cerniera = Node3D.new()
	cerniera.position = asse
	_cerniera_sede = asse
	var getto := pinza.modello(var_pinza)
	getto.name = "Pinza"
	getto.position = Vector3(-asse.x, y_pinza, 0)
	var stelo := pistoncino.modello("nuovo")
	stelo.name = "Pistoncino"
	stelo.position = Vector3(-asse.x, _y_interna, 0)
	cerniera.add_child(getto)
	cerniera.add_child(stelo)
	var guida := perno.modello("nuovo")
	guida.name = "Perno"
	guida.position = asse + Vector3(0, PUNTA_PERNO, 0)
	_guida = guida
	_guida_sede = guida.position
	var usato := var_pinza != "nuova"
	var staffa := supporto.modello("arrugginito" if usato else "nuovo")
	staffa.name = "Supporto"
	_staffa = staffa
	gruppo = Node3D.new()
	for n in [staffa, cerniera, guida]:
		gruppo.add_child(n)

	viti.clear()
	_viti_sede.clear()
	for lato in [-0.5, 0.5]:
		var v := vite.modello("nuova")
		viti.append(v)
		_viti_sede.append(Vector3(lato * supporto.quota("interasse_viti") / 1000.0, PUNTA_VITE, -supporto.quota("raggio_viti_y") / 1000.0))
	spina = perno_inferiore.modello("bloccato" if usato else "nuovo")
	_spina_sede = Vector3(supporto.quota("raggio_perno_inferiore_x") / 1000.0, PUNTA_INFERIORE, -supporto.quota("raggio_perno_inferiore_y") / 1000.0)
	molletta = coppiglia.modello("nuova")
	molletta.rotation.y = deg_to_rad(-110.0)  # lo spazio tra pinza e cerchio e' poco: la coppiglia sta di traverso
	_molletta_sede = _spina_sede - Vector3(0, perno_inferiore.quota("distanza_foro_coppiglia") / 1000.0, 0)
	_monta_sospensione(usato, sinistra)
	flessibile = TuboFlessibile.new()
	flessibile.name = "Tubo"
	flessibile.prepara(tubo, "screpolato" if usato else "nuovo")
	var dado := raccordo.modello("corroso" if usato else "nuovo")
	dado.name = "Raccordo"
	var y := VERSO_SCOCCA.normalized()
	var x := y.cross(Vector3.BACK).normalized()
	dado.transform = Transform3D(Basis(x, y, x.cross(y)), (SCOCCA - y * AVVITATO) / 1000.0) * dado.transform
	_raccordo_sede = dado.transform
	var faccia := (disco.quota("altezza_totale") - disco.quota("spessore_flangia")) / 1000.0
	var perno_ruota := mozzo.modello("arrugginito" if usato else "nuovo")
	perno_ruota.name = "Mozzo"
	perno_ruota.position.y = faccia
	var sfere := cuscinetto.modello("usurato" if usato else "nuovo")
	sfere.name = "Cuscinetto"
	sfere.position.y = faccia + CENTRO_CUSCINETTO
	viti_disco.assign([vite_spina.modello("nuova"), vite_corta.modello("nuova")])
	_viti_disco_sede.clear()
	for i in 2:
		var angolo := deg_to_rad(disco.quota("angolo_fori_fissaggio") + 180.0 * i)
		var r := disco.quota("interasse_fori") / 2000.0
		_viti_disco_sede.append(Vector3(r * cos(angolo), disco.quota("altezza_totale") / 1000.0, -r * sin(angolo)))
	_ruota_sede = Vector3(0, disco.quota("altezza_totale") / 1000.0, 0)
	ruota = Node3D.new()
	ruota.name = "Ruota"
	var ferro := cerchio.modello("arrugginito" if usato else "nuovo")
	ferro.name = "Cerchio"
	var gomma := pneumatico.modello("consumato" if usato else "nuovo")
	gomma.name = "Pneumatico"
	gomma.scale.z = mano  # e' lo stesso ricambio sui due lati: specchiato avrebbe le scritte al contrario
	ruota.add_child(ferro)
	ruota.add_child(gomma)
	bulloni.clear()
	_bulloni_sede.clear()
	for i in 4:
		var b := bullone.modello("arrugginito" if usato else "nuovo")
		var g := cerchio.quota("interasse_fori") / 2000.0
		bulloni.append(b)
		_bulloni_sede.append(Vector3(g * cos(TAU * i / 4.0), CONO_BULLONE / 1000.0, -g * sin(TAU * i / 4.0)))
		ruota.add_child(b)
	for n in [ruota, corpo, interna, esterna, gruppo, spina, molletta, flessibile, dado, perno_ruota, sfere, gamba, attacco, avantreno, terra] + viti + viti_disco + bulloni_montante + dadi_montante:
		add_child(n)
	_portati = {}
	for n in ["Montante", "Anello", "Mozzo", "Cuscinetto"]:
		_portati[get_node(n)] = (get_node(n) as Node3D).position
	for p in ["a_terra", "dado_semiasse_allentato", "dado_semiasse_tolto", "sensore_tolto", "bielletta_tolta", "testina_tolta", "bullone_sfera_tolto", "montante_tolto", "bulloni_braccio_tolti", "braccio_tolto",
			"bulloni_tolti", "ruota_tolta", "apertura", "scostamento", "coppiglia_tolta", "perno_tolto", "guida_tolta", "pinza_tolta", "viti_tolte", "supporto_tolto", "viti_disco_tolte", "disco_tolto",
			"tubo_sganciato", "bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto"]:
		set(p, get(p))


## Posizione dell'ammortizzatore dalle quote del montante: i bulloni devono cadere negli stessi fori.
func _posa_gamba() -> Transform3D:
	var a := deg_to_rad(montante.quota("inclinazione"))
	var su := Vector3(-cos(a), -sin(a), 0)
	var fuori := Vector3(-sin(a), cos(a), 0)
	var bullone_alto := Vector3(-montante.quota("altezza_bullone_superiore"), -montante.quota("rientro_bullone_superiore"), 0)
	return Transform3D(Basis(fuori, su, Vector3.BACK), (bullone_alto - fuori * ammortizzatore.quota("distanza_bulloni")) / 1000.0)


func _monta_sospensione(usato: bool, sinistra: bool) -> void:
	var fuso := montante.modello("arrugginito" if usato else "nuovo")
	fuso.name = "Montante"
	add_child(fuso)
	var ferma := anello.modello("nuovo")
	ferma.name = "Anello"
	var faccia := (disco.quota("altezza_totale") - disco.quota("spessore_flangia")) / 1000.0
	ferma.position.y = faccia + CENTRO_CUSCINETTO - (cuscinetto.quota("larghezza") + anello.quota("spessore")) / 2000.0 - 0.00005
	ferma.rotation.y = -deg_to_rad(90.0 + ANGOLO_SENSORE)
	add_child(ferma)
	_gamba_sede = _posa_gamba()
	gamba = GambaMolleggiata.new()
	gamba.name = "Gamba"
	gamba.monta(usato, sinistra)
	avantreno = Avantreno.new()
	avantreno.name = "Avantreno"
	avantreno.monta(usato, sinistra, _gamba_sede, gamba.spallamento)
	terra = MeshInstance3D.new()
	terra.name = "Terra"
	var lastra := BoxMesh.new()
	lastra.size = Vector3(0.02, 0.42, 0.7)
	var grigio := StandardMaterial3D.new()
	grigio.albedo_color = Color(0.32, 0.33, 0.35)
	lastra.material = grigio
	terra.mesh = lastra
	attacco = Node3D.new()
	attacco.name = "Attacco"
	_attacco_sede = _gamba_sede.translated_local(Vector3(0, gamba.spallamento, 0))
	attacco.transform = _attacco_sede
	_dado_duomo_sede = Vector3(0, 0.03436, 0)
	for p in [["Duomo", "duomo_ant"], ["Scodellino", "scodellino_duomo_ant"], ["Dado", "dado_duomo_ant"]]:
		var n := Parte.carica(p[1]).modello("nuovo")
		n.name = p[0]
		attacco.add_child(n)
	attacco.get_node("Dado").position = _dado_duomo_sede
	gommino = _gamba_sede * (Vector3(ammortizzatore.quota("gommino_x"), ammortizzatore.quota("gommino_y"), -ammortizzatore.quota("gommino_avanti")) / 1000.0) * 1000.0
	var piega := deg_to_rad(ammortizzatore.quota("gommino_angolo"))
	_verso_gommino = _gamba_sede.basis * Vector3(sin(piega), 0, cos(piega))
	bulloni_montante.clear()
	dadi_montante.clear()
	_fissaggi_sede.clear()
	var mezza := (ammortizzatore.quota("luce_staffa") / 2.0 + ammortizzatore.quota("spessore_staffa") + 0.02) / 1000.0
	var giro := Basis(Vector3.RIGHT, -PI / 2.0)  # testa davanti, dado dietro
	for z in [-mezza, mezza]:
		for y in [0.0, -ammortizzatore.quota("interasse_bulloni") / 1000.0]:
			_fissaggi_sede.append(_gamba_sede * Transform3D(giro, Vector3(ammortizzatore.quota("distanza_bulloni") / 1000.0, y, z)))
	for i in 2:
		bulloni_montante.append(bullone_montante.modello("arrugginito" if usato else "nuovo"))
		dadi_montante.append(dado_montante.modello("nuovo"))
