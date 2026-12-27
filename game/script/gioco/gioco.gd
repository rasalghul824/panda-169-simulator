class_name Gioco
extends Node
## Tiene insieme l'officina: la partita (Carriera), le pagine (PagineGioco) e il Visore, dove si fa la diagnosi e si lavora.
## Il Visore resta quello di sempre: chiede qui solo i passi, il contenuto della diagnosi e se si puo' andare avanti.

const NUOVO := ["Monta il pezzo nuovo", "pezzo_nuovo", "monta", "Eccolo in mano. Prima di montare quello nuovo mettili vicini: se sono uguali e il vecchio è sano, forse la diagnosi era sbagliata."]

var visore: Node3D
var pagine: PagineGioco
var scuola: Scuola
var elettrica: ScuolaElettrica
var teoria: ScuolaTeoria
var prestazioni := Prestazioni.new()
var carriera: Carriera
var modo := "menu"          ## menu, officina, diagnosi, ripara, libero, impara, schema (le lezioni di diagnosi di Impara), teoria
var aperto := {}            ## Il lavoro su cui si sta.
var file := Salvataggio.FILE
var avviso := ""            ## Da dire una volta: salvataggio recuperato, giorno nuovo...
var _strada := {}
var _passi: Array = []
var _prima := 0             ## Passo mostrato l'ultima volta.
var _secondi := 0           ## Secondi di lavoro gia' passati sull'orologio.
var _ripresa := false       ## Si sta rimettendo un lavoro com'era: non segnare niente.
var _torna: Button


func _ready() -> void:
	name = "Gioco"
	visore.gioco = self
	pagine = PagineGioco.new()
	pagine.gioco = self
	add_child(pagine)
	scuola = Scuola.new()
	scuola.gioco = self
	add_child(scuola)
	elettrica = ScuolaElettrica.new()
	elettrica.gioco = self
	add_child(elettrica)
	teoria = ScuolaTeoria.new()
	teoria.gioco = self
	add_child(teoria)
	prestazioni.visore = visore
	add_child(prestazioni)
	_torna = visore._pulsante("Menu")
	_torna.toggle_mode = false
	_torna.pressed.connect(esci)
	visore.scegli.get_parent().add_child(_torna)
	visore.scegli.get_parent().move_child(_torna, 0)
	for b: Button in visore.scegli.get_parent().get_children():
		b.custom_minimum_size.y = 40  # da dito
	get_tree().quit_on_go_back = false
	get_tree().auto_accept_quit = false


func _notification(cosa: int) -> void:
	match cosa:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			salva()
		NOTIFICATION_WM_CLOSE_REQUEST:
			salva()
			get_tree().quit()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			indietro()


# --- partita --------------------------------------------------------------------------------------------------------

func apri_menu() -> void:
	scuola.spegni()
	elettrica.spegni()
	teoria.spegni()
	modo = "menu"
	aperto = {}
	pagine.inizio()


func nuova_partita() -> void:
	var tieni := carriera.libero if carriera else {}
	carriera = Carriera.nuova()
	carriera.libero = tieni
	salva()
	apri_officina()


## Legge la partita dal disco, se non e' gia' in memoria. Vero se ce n'e' una.
func leggi() -> bool:
	if carriera:
		return true
	var r := Salvataggio.carica(file)
	avviso = r.testo
	if r.stato.is_empty():
		return false
	carriera = Carriera.da_dati(r.stato)
	if carriera.scartati:
		avviso += "\n%d lavori riguardavano guasti che in questa versione non ci sono più: tolti." % carriera.scartati
	return true


func salva() -> void:
	if carriera and not Salvataggio.salva(carriera.in_dati(), file):
		avviso = "Non riesco a salvare: controlla lo spazio libero sul dispositivo."


func apri_officina() -> void:
	modo = "officina"
	aperto = {}
	_metti_da_parte()
	pagine.officina()


func apri_lavoro(l: Dictionary) -> void:
	modo = "officina"
	aperto = l
	_metti_da_parte()
	pagine.lavoro(l)


## Uscendo da una vista: via gli attrezzi, e sul telefono via anche i materiali che non servono piu'.
func _metti_da_parte() -> void:
	prestazioni.alleggerisci()
	if visore.lavoro.attivo:
		visore.lavoro.accendi(false)
		visore.attrezzi.set_pressed_no_signal(false)


func esci() -> void:
	salva()
	if modo == "impara":
		scuola.chiudi()
		return
	if modo == "schema":
		elettrica.chiudi()
		return
	if modo == "teoria":
		teoria.chiudi()
		return
	if modo in ["diagnosi", "ripara"]:
		apri_lavoro(aperto)
	else:
		_metti_da_parte()
		apri_menu()


## Il tasto indietro del telefono.
func indietro() -> void:
	if pagine.visible:
		if not pagine.indietro():
			salva()
			get_tree().quit()
	elif visore.lavoro.attivo and visore.lavoro._cassetta.visible:
		visore.lavoro.apri_cassetta(false)
	else:
		esci()


## Il pannello del Visore: con un lavoro in corso non si cambia pezzo e non si torna ai pulsanti facili.
func _pannello(titolo: String, sotto: String) -> void:
	var cliente: bool = modo in ["diagnosi", "ripara"]
	pagine.chiudi()
	visore.get_node("UI").visible = true
	_torna.text = "Lavoro" if cliente else "Menu"
	visore.scegli.visible = not cliente
	visore._apri_menu(false)
	if cliente:
		visore.attrezzi.visible = false
		visore.lati.visible = false
		visore.get_node("%Varianti").visible = false
		visore.get_node("%Titolo").text = titolo
		visore.get_node("%Info").text = sotto
	else:
		visore.get_node("%Varianti").visible = true


# --- pezzi ----------------------------------------------------------------------------------------------------------

func prezzo_e_attesa(sospetto: String) -> String:
	var p := Listino.prezzo(Paziente.dati().sospetti[sospetto].pezzo)
	var q := carriera.consegna_pezzo(sospetto)
	return "Ti costa %s (listino %s%s). Arriva %s alle %d:%02d." % [Listino.euro(Carriera.costo(sospetto)), Listino.euro(p.euro), ", stimato" if p.stato == "stimato" else "", "oggi" if q[0] == carriera.giorno else "domani", q[1] / 60, q[1] % 60]


func ordina(l: Dictionary, sospetto: String) -> void:
	carriera.ordina(l, sospetto)
	salva()
	apri_lavoro(l)


## Il filo malato e' stato rifatto sull'auto, durante la diagnosi: resta il collaudo.
func filo_rifatto(l: Dictionary, euro: float) -> void:
	carriera.giunta(l, euro)
	salva()
	apri_lavoro(l)


## La carica sbagliata e' stata rifatta con la stazione, durante la diagnosi.
func gas_rifatto(l: Dictionary) -> void:
	carriera.giunta(l, Listino.stimato("gas_clima"), "carica_gas")
	salva()
	apri_lavoro(l)


# --- diagnosi -------------------------------------------------------------------------------------------------------

func inizia_diagnosi(l: Dictionary) -> void:
	modo = "diagnosi"
	aperto = l
	visore.apri("diagnosi")
	visore.get_node("%Azione").visible = true
	_pannello("L'auto di %s" % l.nome, "%s, %d, %s km" % [String(l.auto.colore).capitalize(), l.auto.anno, _migliaia(l.auto.km)])


static func _migliaia(n: int) -> String:
	return "%d.%03d" % [n / 1000, n % 1000] if n >= 1000 else str(n)


## Chiamato dal Visore: nella diagnosi di un cliente mette la sua auto al posto di quella di prova.
func contenuto(c: Node3D) -> Node3D:
	if modo != "diagnosi" or not c is DiagnosiAuto:
		return c
	c.free()
	var d := DiagnosiCliente.new()
	d.gioco = self
	d.lavoro = aperto
	return d


# --- riparazione ----------------------------------------------------------------------------------------------------

## Il pezzo su cui si lavora: ordinato, o gia' montato se si riprende a meta'.
func pezzo_in_mano(l: Dictionary) -> String:
	return l.ordine.pezzo if l.ordine else l.montato


## Le viste coi passi si trovano da sole. Vuoto: quel pezzo non ha ancora il suo smontaggio.
func strada(l: Dictionary) -> Dictionary:
	var s := pezzo_in_mano(l)
	return Smontaggi.trova(Paziente.dati().sospetti[s].pezzo, s, visore) if s else {}


## Smontaggio senza passi: conta solo il tempo.
func ripara_diretta(l: Dictionary) -> void:
	carriera.passa(Carriera.DIRETTA)
	carriera.monta(l)
	carriera.rimontata(l, [])
	salva()
	apri_lavoro(l)


func inizia_riparazione(l: Dictionary) -> void:
	aperto = l
	modo = "officina"
	_strada = strada(l)
	var tutti := Smontaggi._passi_di(_strada.vista, visore)
	_passi = _strada.passi.map(func(i: int) -> Array: return tutti[i])
	_passi = _passi.map(_a_terra)
	_passi.insert(_strada.giro, NUOVO)
	var firma := Smontaggi.firma(_passi)
	if l.officina.get("firma", "") != firma or l.officina.get("pezzo", "") != pezzo_in_mano(l):
		l.officina = {"firma": firma, "pezzo": pezzo_in_mano(l), "passo": 0, "viti": {}, "secondi": 0, "errori": 0, "aiuti": 0, "rotte": []}
	modo = "ripara"
	_apri_al_passo(_strada.vista, "usurati" if Carriera.vecchia(l) else "nuovi", false, l.officina)
	if not l.montato:
		metti_variante(l.ordine.pezzo, _stato_vecchio(l))
	elif Carriera.vecchia(l):
		metti_variante(l.montato, "")
	_pannello(Carriera.nome_pezzo(pezzo_in_mano(l)), "%s, l'auto di %s." % ["Ruota destra" if _strada.vista in ["montati", "posteriore", "sospensione_post"] else "In officina", l.nome])


## Il pezzo tolto e' rovinato solo se la diagnosi era giusta.
func _stato_vecchio(l: Dictionary) -> String:
	return Paziente.dati().sospetti[l.ordine.pezzo].variante if l.ordine.pezzo in Carriera.colpevoli(l) else "nessuna"


## Apre la vista in modalita' Lavora, rifa' in un colpo i passi gia' fatti e rimette le viti com'erano.
func _apri_al_passo(vista: String, variante: String, sinistra: bool, dove: Dictionary) -> void:
	_ripresa = true
	var l: Lavoro = visore.lavoro
	visore.sinistra = sinistra
	visore.attrezzi.set_pressed_no_signal(true)
	l.accendi(true)
	visore.apri(vista)
	if variante != "nuovi":
		visore.mostra(variante)
	var passi: Array = visore._passi()
	var fin_qui := clampi(int(dove.get("passo", 0)), 0, passi.size() - 1)
	for i in fin_qui:
		visore.contenuto.set(passi[i][1], passi[i][2])
	visore.passo = fin_qui
	l._memoria = _viti_da_disco(dove.get("viti", {}))
	l.secondi = int(dove.get("secondi", 0))
	l.errori = int(dove.get("errori", 0))
	l.aiuti = int(dove.get("aiuti", 0))
	_secondi = l.secondi
	_prima = fin_qui
	if fin_qui > 0:
		visore._mostra_passo()
	_ripresa = false


## Vuoto = decide il Visore.
func passi() -> Array:
	return _passi if modo in ["ripara", "impara"] and visore.vista == _strada.get("vista", "") else []


## Vero se queste viti fanno parte del lavoro. Senza cliente, tutte.
func riguarda(proprieta: String) -> bool:
	return not modo in ["ripara", "impara"] or _passi.any(func(p: Array) -> bool: return p[1] == proprieta)


## Le viti che si allentano e si stringono a terra: se il lavoro ne tocca solo una parte, il testo della vista parlerebbe anche delle altre.
func _a_terra(p: Array) -> Array:
	var prima: Array = Serraggio.lavori().allenta.get(_strada.vista, {}).get(p[1], [])
	if prima.all(func(q: String) -> bool: return _passi.any(func(x: Array) -> bool: return x[1] == q)):
		return p
	if p[2] == 1.0:
		return ["Allenta a terra", p[1], p[2], "Auto a terra, freno a mano tirato, marcia inserita. Mezzo giro e basta: con la ruota sollevata girerebbe tutto insieme."]
	return ["Stringi a terra", p[1], p[2], "Ora che la ruota è ferma si danno le coppie rimaste in sospeso. Bulloni ruota in croce, con la dinamometrica."]


## Il passo del pezzo nuovo aspetta il ricambista.
func si_puo() -> bool:
	if modo != "ripara" or _passi[visore.passo][1] != "pezzo_nuovo" or aperto.montato or carriera.arrivato(aperto):
		return true
	visore.esito.text = "Il ricambio non è ancora arrivato: lo aspetti %s alle %d:%02d. Torna al lavoro e aspetta, o fai altro." % ["oggi" if int(aperto.ordine.giorno) == carriera.giorno else "domani", aperto.ordine.minuto / 60, int(aperto.ordine.minuto) % 60]
	return false


## Il Visore e' pronto su un passo: quello di prima e' finito, si segna tutto.
func passo_mostrato() -> void:
	if modo == "impara":
		if not _ripresa:
			scuola.mostrato()
		return
	if _ripresa or not modo in ["ripara", "libero"] or not visore.lavoro.attivo:
		return
	var l: Lavoro = visore.lavoro
	var ora: int = visore.passo
	if modo == "libero":
		if l.fase != "avvita" and carriera:
			carriera.libero = _da_parte() if ora > 0 else {}
			salva()
		return
	if not visore.vista == _strada.vista or ora == _prima:
		return
	if _passi[_prima][1] == "pezzo_nuovo" and not aperto.montato:
		carriera.monta(aperto)
		metti_variante(aperto.montato, "")
	carriera.passa(ceili((l.secondi - _secondi) / 60.0) + 1)
	_secondi = l.secondi
	_prima = ora
	_conta_rotte()
	if ora == 0:
		_finito()
		return
	aperto.officina.merge(_da_parte(), true)
	salva()


## Le viti spezzate o arrotondate: la vite nuova prende il posto, il conto resta.
func _conta_rotte() -> void:
	var viti := _viti_in_disco(visore.lavoro._memoria)
	for k: String in viti:
		if (viti[k].spezzata or viti[k].danno >= 1.0) and not k in aperto.officina.rotte:
			aperto.officina.rotte.append(k)


func _finito() -> void:
	var male := []
	for x: Array in visore.lavoro.collaudo():
		if x[1] != "a posto":
			male.append([Parte.carica(x[0].id).dati.nome, x[1]])
	carriera.rimontata(aperto, male, aperto.officina.rotte.size())
	salva()
	apri_lavoro(aperto)


# --- mettere da parte uno smontaggio --------------------------------------------------------------------------------

func _da_parte() -> Dictionary:
	var l: Lavoro = visore.lavoro
	return {"vista": visore.vista, "variante": visore.variante, "sinistra": visore.sinistra, "passo": visore.passo, "viti": _viti_in_disco(l._memoria), "secondi": l.secondi, "errori": l.errori, "aiuti": l.aiuti}


## Lavoro chiama le viti col percorso del nodo, che cambia a ogni avvio. Sul disco si chiamano "pezzo#numero", nell'ordine in cui stanno nella vista.
func _nomi_viti() -> Dictionary:
	var nomi := {}
	var conto := {}
	var c: Node3D = visore.contenuto
	for n in c.find_children("*", "Node3D", true, false):
		var id := Bulloneria.pezzo_di(n)
		if id and Bulloneria.impronta(id):
			conto[id] = conto.get(id, 0) + 1
			nomi[str(c.get_path_to(n))] = "%s#%d" % [id, conto[id]]
	return nomi


func _viti_in_disco(memoria: Dictionary) -> Dictionary:
	var nomi := _nomi_viti()
	var fuori := {}
	for k: String in memoria:
		if nomi.has(k):
			fuori[nomi[k]] = memoria[k].duplicate()
	return fuori


func _viti_da_disco(viti: Dictionary) -> Dictionary:
	var nomi := _nomi_viti()
	var dentro := {}
	for k: String in nomi:
		var v: Variant = viti.get(nomi[k])
		if v is Dictionary and v.has_all(["id", "nm", "fonte", "coppia", "stato", "danno", "spezzata", "vecchia", "spruzzata", "senza_dinamo", "angoli", "toccata"]):
			dentro[k] = v.duplicate()
			dentro[k].stato = int(v.stato)  # il json non conosce gli interi
			dentro[k].angoli = int(v.angoli)
	return dentro


# --- officina libera ------------------------------------------------------------------------------------------------

func officina_libera(riprendi := false) -> void:
	modo = "libero"
	aperto = {}
	visore.get_node("%Varianti").visible = true
	var da: Dictionary = carriera.libero if carriera else {}
	if riprendi and da.get("vista", "") in Smontaggi.viste(visore):
		_apri_al_passo(da.vista, da.get("variante", "nuovi"), da.get("sinistra", false), da)
	else:
		visore.apri("montati")
	_pannello("", "")
	visore.attrezzi.visible = visore._lavorabile()


# --- vecchio e nuovo ------------------------------------------------------------------------------------------------

## Cambia l'aspetto di un pezzo gia' in vista. Variante vuota: quella da nuovo. Dei fusibili solo quello giusto, se i nomi lo dicono.
func metti_variante(sospetto: String, variante: String) -> void:
	var id: String = Paziente.dati().sospetti[sospetto].pezzo
	var varianti: Dictionary = Parte.carica(id).dati.varianti
	if variante == "":
		variante = varianti.keys()[0]
	if not varianti.has(variante):
		return
	var nodi: Array = visore.contenuto.find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool: return Bulloneria.pezzo_di(n) == id)
	var suoi := nodi.filter(func(n: Node) -> bool: return sospetto != id and sospetto in String(n.name))
	for n: Node3D in suoi if suoi else nodi:
		var sx: bool = n.has_meta("pezzo") and String(n.get_meta("pezzo")[2]).ends_with("_sx")
		var modello := Parte.carica(id).modello(variante, sx)
		var origine := (modello if modello is MeshInstance3D else modello.find_children("*", "MeshInstance3D", true, false)[0]) as MeshInstance3D
		var intera: Mesh = origine.mesh
		n.set_meta("pezzo", modello.get_meta("pezzo"))
		for m: MeshInstance3D in Montaggio.mesh_di(n):
			if m.get_parent() is Skeleton3D or m.mesh == null or m.get_script() != null:
				continue  # tubi e soffietti che si piegano tengono la loro forma
			if m.mesh.get_surface_count() == intera.get_surface_count():
				m.mesh = intera
			elif m.mesh.get_surface_count() == 1 and m.mesh.surface_get_material(0):
				var nome: String = m.mesh.surface_get_material(0).resource_name
				for i in intera.get_surface_count():
					if intera.surface_get_material(i).resource_name == nome:
						var una := ArrayMesh.new()
						una.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, intera.surface_get_arrays(i))
						una.surface_set_material(0, intera.surface_get_material(i))
						m.mesh = una
			for i in m.mesh.get_surface_count():
				m.set_surface_override_material(i, null)
		modello.free()
	visore._solidi_chiusi()
	visore._ambienta()
