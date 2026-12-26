extends RefCounted
## Lavori su commissione: salvataggio, regole dell'officina, e clienti serviti dall'inizio alla fine da un giocatore automatico.

const FILE := "user://prova_officina.json"

var t: Object
var mani: RefCounted = load("res://test/prova_lavoro.gd").new()


func _ok(si: bool, nome: String) -> void:
	t.verifica(si, "gioco: " + nome)


func _scrivi(file: String, testo: String) -> void:
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(testo)
	f.close()


func _pulisci() -> void:
	for f in DirAccess.get_files_at("user://"):
		if f.begins_with("prova_officina"):
			DirAccess.remove_absolute("user://" + f)


# --- salvataggio ----------------------------------------------------------------------------------------------------

func salvataggio() -> void:
	_pulisci()
	var S := Salvataggio
	_ok(S.carica(FILE).esito == "vuoto" and not S.esiste(FILE), "nessun file: partita nuova")
	_ok(S.salva({"soldi": 10.5, "nome": "è così"}, FILE) and S.carica(FILE).stato == {"soldi": 10.5, "nome": "è così"}, "scritto e riletto uguale")
	_ok(S.salva({"soldi": 20.0}, FILE) and S.carica(FILE).stato.soldi == 20.0 and FileAccess.file_exists("user://prova_officina.copia.json"), "la volta dopo resta la copia")
	var buono := FileAccess.get_file_as_string(FILE)
	for x in [["troncato", buono.left(buono.length() / 2)], ["vuoto", ""], ["a caso", "\u0001\u0002 non sono json"], ["ritoccato a mano", buono.replace("20.0", "99999.0")], ["di un altro gioco", "{\"gioco\":\"altro\"}"], ["una lista", "[1,2]"]]:
		_scrivi(FILE, x[1])
		var r := S.carica(FILE)
		_ok(r.esito == "recuperato" and r.stato.soldi == 10.5 and "copia" in r.testo and FileAccess.file_exists("user://prova_officina.rovinato.json"), "file %s: si riparte dalla copia" % x[0])
	_scrivi(FILE, "rotto")
	S.salva({"soldi": 30.0}, FILE)
	_scrivi(FILE, "rotto")
	_ok(S.carica(FILE).stato.soldi == 10.5, "salvare sopra un file rovinato non butta la copia buona")
	S.salva({"soldi": 30.0}, FILE)
	DirAccess.rename_absolute(FILE, "user://prova_officina.nuovo.json")
	_ok(S.carica(FILE).stato.soldi == 30.0, "spento a meta' del salvataggio: vale il file nuovo")
	_scrivi(FILE, buono.replace("\"versione\": 1", "\"versione\": 9"))
	var f := S.carica(FILE)
	_ok(f.esito == "futuro" and f.stato.is_empty(), "file di un gioco piu' nuovo: non si tocca")
	S.salva({"soldi": 1.0}, FILE)
	_ok(FileAccess.file_exists("user://prova_officina.versione_9.json") and S.carica(FILE).stato.soldi == 1.0, "ricominciando, il file piu' nuovo resta da parte")
	_pulisci()
	_scrivi(FILE, "rotto")
	_ok(S.carica(FILE).esito == "rovinato", "rovinato e senza copia: lo dice")
	_pulisci()


# --- regole ---------------------------------------------------------------------------------------------------------

func regole() -> void:
	var c := Carriera.nuova(5)
	_ok(c.clienti.size() == 3 and c.soldi == Listino.stimato("soldi_inizio") and c.ora() == "8:00", "si apre con tre clienti")
	var tutti: Array = Paziente.dati().guasti
	var muti := tutti.filter(func(g: Dictionary) -> bool: return Carriera.sintomo({"guasto": g.id}) == "" or PagineGioco._spiegazione(g) == "")
	_ok(muti.is_empty(), "ogni guasto di diagnosi.json ha sintomo e spiegazione (%d guasti) %s" % [tutti.size(), muti.map(func(g: Dictionary) -> String: return g.id)])
	var strani: Array = Paziente.dati().sospetti.keys().filter(func(s: String) -> bool: return Listino.prezzo(Paziente.dati().sospetti[s].pezzo).euro <= 0.0)
	_ok(strani.is_empty(), "ogni pezzo sospetto ha un prezzo")
	_ok(Listino.prezzo("alternatore").stato == "catalogo" and Listino.prezzo("sensore_mai_visto").stato == "stimato" and Listino.dati().prezzi.values().all(func(p: Array) -> bool: return Listino.dati().fonti.has(p[1])), "prezzi con fonte, o segnati come stimati")
	_ok(Listino.euro(1234.5) == "1.234 €" or Listino.euro(1234.5) == "1.235 €", "migliaia: %s" % Listino.euro(1234.5))
	_ok(Listino.euro(-7.5) == "-7,50 €" and Listino.euro(30.0) == "30 €", "euro con la virgola")
	var visti := {}
	for i in 400:
		c.fatti = i / 4
		c.clienti.clear()
		c.riempi()
		for l in c.clienti:
			visti[l.guasto] = true
	_ok(visti.size() == tutti.size(), "col tempo arrivano tutti i guasti: %d su %d" % [visti.size(), tutti.size()])
	# orologio
	c = Carriera.nuova(5)
	c.passa(90)
	_ok(c.ora() == "9:30" and c.giorno == 1, "novanta minuti")
	c.passa(9 * 60)
	_ok(c.giorno == 2 and c.ora() == "8:30" and is_equal_approx(c.soldi, Listino.stimato("soldi_inizio") - Listino.stimato("spese_giorno")), "la sera si chiude, le spese si pagano")
	c.passa(3 * 600)
	_ok(c.giorno == 5 and c.clienti.size() == 3 and c.clienti.all(func(l: Dictionary) -> bool: return c.giorno - l.giorno < 3), "chi aspetta troppo se ne va, ne arrivano altri")
	# un lavoro fatto bene
	c = _con("alternatore_fermo")
	var l := c.lavori[0]
	var colpevole: String = Carriera.guasto(l.guasto).colpevole
	var prima := c.soldi
	c.ordina(l, colpevole)
	_ok(is_equal_approx(c.soldi, prima - Carriera.costo(colpevole)) and not c.arrivato(l), "il pezzo si paga subito e arriva dopo")
	c.ordina(l, colpevole)
	_ok(is_equal_approx(l.costi, Carriera.costo(colpevole)), "due volte lo stesso ordine non si paga")
	c.aspetta(l)
	_ok(c.arrivato(l), "aspettare lo fa arrivare: giorno %d, %s" % [c.giorno, c.ora()])
	_ok(c.consegna(l).is_empty(), "non si consegna un'auto non riparata")
	c.monta(l)
	c.rimontata(l, [])
	_ok(c.collauda(l) and l.collaudato, "pezzo giusto: difetto sparito")
	var bene := c.conto(l)
	var fine := c.consegna(l)
	_ok(fine.utile > 0.0 and fine.reputazione == 6 and c.lavori.is_empty() and c.fatti == 1, "lavoro giusto: %s di utile, reputazione +%d" % [Listino.euro(fine.utile), fine.reputazione])
	# lo stesso, sbagliando
	c = _con("alternatore_fermo")
	l = c.lavori[0]
	c.ordina(l, "batteria")
	c.aspetta(l)
	c.monta(l)
	c.rimontata(l, [["Vite", "lenta"], ["Vite", "troppo stretta"]], 1)
	_ok(not c.collauda(l) and l.montato == "" and l.sbagliati == ["batteria"], "pezzo sbagliato: si scopre al collaudo, si torna alla diagnosi")
	c.ordina(l, colpevole)
	c.aspetta(l)
	c.monta(l)
	c.rimontata(l, [["Vite", "lenta"], ["Vite", "troppo stretta"]])
	c.collauda(l)
	var male := c.conto(l)
	_ok(male.size() == bene.size() + 1 and male[-1][1] == -30.0, "due viti lente: torna in garanzia")
	var peggio := c.consegna(l)
	_ok(peggio.utile < fine.utile - Carriera.costo("batteria") and peggio.reputazione < 0, "gli errori si pagano: %s contro %s, reputazione %d" % [Listino.euro(peggio.utile), Listino.euro(fine.utile), peggio.reputazione])
	c = _con("alternatore_fermo")
	l = c.lavori[0]
	c.giorno = l.entro + 2
	_ok(c.conto(l)[-1][1] < 0.0 and "ritardo" in c.conto(l)[-1][0], "due giorni di ritardo: sconto")
	prima = c.soldi
	c.ordina(l, "batteria")
	c.rendi(l)
	_ok(c.soldi < prima and c.soldi > prima - Carriera.costo("batteria") and l.ordine.is_empty(), "il pezzo reso rende meno")
	c.rinuncia(l)
	_ok(c.reputazione == 42 and c.lavori.is_empty(), "rinunciare costa reputazione")
	c.soldi = -100.0
	c.domani()
	_ok(is_equal_approx(c.soldi, (-100.0 - Listino.stimato("spese_giorno")) * (1.0 + Listino.stimato("interesse_giorno"))), "sotto zero si pagano interessi, ma si continua")
	_dal_disco()


func _con(guasto: String) -> Carriera:
	var c := Carriera.nuova(3)
	var g := Carriera.guasto(guasto)
	if g.is_empty():  # il nome puo' cambiare: basta che il colpevole sia lo stesso
		g = Paziente.dati().guasti.filter(func(x: Dictionary) -> bool: return x.colpevole == "alternatore")[0]
	c.clienti[0].guasto = g.id
	c.clienti[0].standard = Carriera.tempario(g)
	c.accetta(c.clienti[0].id)
	return c


func _dal_disco() -> void:
	var c := _con("alternatore_fermo")
	c.ordina(c.lavori[0], "batteria")
	c.lavori[0].prove = ["avviamento", "minimo"]
	c.visto = {"officina": true}
	Salvataggio.salva(c.in_dati(), FILE)
	var d := Carriera.da_dati(Salvataggio.carica(FILE).stato)
	_ok(d.lavori.size() == 1 and d.clienti.size() == 2 and d.lavori[0].prove == ["avviamento", "minimo"] and d.lavori[0].ordine.pezzo == "batteria" and d.soldi == c.soldi and d.prossimo == c.prossimo, "la partita torna com'era")
	_ok(d.lavori[0].id is int and d.lavori[0].entro is int and d.lavori[0].auto.anno is int and d.arrivato(d.lavori[0]) == c.arrivato(c.lavori[0]), "i numeri interi restano interi")
	var strano: Dictionary = JSON.parse_string(JSON.stringify(c.in_dati()))
	strano.lavori[0].guasto = "guasto_tolto_dal_gioco"
	strano.clienti[0].erase("auto")
	strano.soldi = "tanti"
	strano.giorno = null
	strano.movimenti = [1, [1, "x", 2.0]]
	strano.lavori.append("non un lavoro")
	d = Carriera.da_dati(strano)
	_ok(d.lavori.is_empty() and d.scartati == 2 and d.soldi == Listino.stimato("soldi_inizio") and d.giorno == 1 and d.movimenti.size() == 1, "dati strani: si tiene il buono, senza fermarsi")
	_ok(Carriera.da_dati({}).lavori.is_empty(), "anche da un file vuoto")
	_pulisci()


# --- prestazioni ----------------------------------------------------------------------------------------------------

func prestazioni() -> void:
	var p := Prestazioni.new()
	for i in 300:
		p.misura(45.0)
	_ok(p.finezza == Prestazioni.MINIMO, "telefono lento: il 3D scende fino al minimo")
	for i in 239:
		p.misura(8.0)
	_ok(p.finezza == Prestazioni.MINIMO, "e non risale subito")
	for i in 6000:
		p.misura(8.0)
	_ok(p.finezza == 1.0, "se va bene a lungo torna pieno")
	for i in 60:
		p.misura(18.0)
	_ok(p.finezza == 1.0, "una velocita' giusta non cambia niente")
	p.free()
	var intero := Parte.carica("porta_ant").modello("nuova" if Parte.carica("porta_ant").dati.varianti.has("nuova") else Parte.carica("porta_ant").dati.varianti.keys()[0])
	var mesh: Mesh = (intero if intero is MeshInstance3D else intero.find_children("*", "MeshInstance3D", true, false)[0]).mesh
	var facce := 0
	for i in mesh.get_surface_count():
		facce += mesh.surface_get_array_index_len(i)
	var parti := Parte.separa(intero)
	var dopo := 0
	var semplici := 0
	for n in parti:
		dopo += parti[n].mesh.surface_get_array_index_len(0)
		semplici += parti[n].mesh.get("_surfaces")[0].get("lods", []).size()
		_ok(parti[n].mesh.surface_get_material(0) != null and parti[n].mesh.surface_get_material(0).resource_name == n, "parte separata col suo materiale: %s" % n)
		parti[n].free()
	_ok(dopo == facce and semplici > 0, "pezzi separati: stesse facce, e le forme semplici per quando sono lontani (%d)" % semplici)


# --- clienti veri ---------------------------------------------------------------------------------------------------

## Serve un cliente dalla porta alla cassa. `a_meta`: chiude il gioco a meta' smontaggio e lo riapre dal disco.
func servi(g: Gioco, guasto: String, a_meta := false, sbaglia := "") -> Array:
	var guai := []
	var c := g.carriera
	c.lavori.clear()
	if c.clienti.is_empty():
		c.riempi()
	c.clienti[0].guasto = guasto
	c.clienti[0].standard = Carriera.tempario(Carriera.guasto(guasto))
	c.clienti[0].auto.km = 210000 if a_meta else 80000
	var id: int = c.clienti[0].id
	c.accetta(id)
	var l := c.lavoro(id)
	g.apri_lavoro(l)
	g.inizia_diagnosi(l)
	var d: DiagnosiCliente = g.visore.contenuto
	for p in Carriera.guasto(guasto).chiave:
		d.prova(p)
	for i in 5:
		d.mostra_pagina(i)
		if i != 1 and d._corpo.get_child(0).find_children("*", "ScrollContainer", true, false) or d._corpo.find_children("*", "Button", true, false).is_empty() and d._corpo.find_children("*", "Label", true, false).is_empty():
			guai.append("%s: pagina %d vuota" % [guasto, i])
	var spesi: int = l.minuti
	d.mostra_pagina(5)
	d.multimetro.gira("V")
	d.multimetro.foglio.tocca("30")
	d.multimetro.segna()
	d.mostra_pagina(6)
	d.oscilloscopio.collega(0, "batteria")
	g.inizia_diagnosi(l)  # si esce e si rientra: quello che si e' misurato resta
	d = g.visore.contenuto
	if l.minuti != spesi + 5 or l.appunti.size() != 1 or d.appunti != l.appunti or d.misurati.size() != 2:
		guai.append("%s: misure degli strumenti non tenute" % guasto)
	if l.minuti == 0 or l.prove.size() != Carriera.guasto(guasto).chiave.size():
		guai.append("%s: prove non segnate" % guasto)
	for pezzo: String in ([sbaglia] if sbaglia else []) + [Carriera.guasto(guasto).colpevole]:
		d.accusa(pezzo)
		if g.modo != "officina" or l.ordine.is_empty():
			return guai + ["%s: ordine non partito" % guasto]
		c.aspetta(l)
		if g.strada(l).is_empty():
			g.ripara_diretta(l)
		else:
			g.inizia_riparazione(l)
			var ferma: int = g._passi.size() / 2 if a_meta else -1
			guai += _smonta(g, ferma)
			if a_meta:
				var com_era: Array = [g.visore.passo, g.visore.lavoro.secondi, g._viti_in_disco(g.visore.lavoro._memoria), g.carriera.soldi, l.montato]
				g.esci()
				g.carriera = null
				g.leggi()
				c = g.carriera
				l = c.lavoro(id)
				g.inizia_riparazione(l)
				var com_e: Array = [g.visore.passo, g.visore.lavoro.secondi, g._viti_in_disco(g.visore.lavoro._memoria), g.carriera.soldi, l.montato]
				if JSON.stringify(com_era, "", true) != JSON.stringify(com_e, "", true):
					for k in 5:
						print("       ", str(com_era[k]).left(600), "\n        ", str(com_e[k]).left(600))
					guai.append("%s: ripreso diverso da come era, passo %d e %d" % [guasto, com_era[0], com_e[0]])
				guai += _smonta(g, -1)
		if g.modo != "officina" or l.montato == "" or l.officina:
			return guai + ["%s: smontaggio non finito, modo %s, montato %s" % [guasto, g.modo, l.montato]]
		if l.viti_male:
			guai.append("%s: viti %s" % [guasto, l.viti_male])
		if c.collauda(l) != (pezzo != sbaglia):
			guai.append("%s: collaudo sbagliato con %s" % [guasto, pezzo])
		if pezzo == sbaglia:
			g.inizia_diagnosi(l)
			d = g.visore.contenuto
			if d.quaderno.size() != l.prove.size() or not sbaglia in d.sbagliati:
				guai.append("%s: il quaderno si e' perso" % guasto)
	g.pagine.lavoro(l)
	var fine := c.consegna(l)
	if fine.is_empty() or fine.incasso <= 0.0:
		return guai + ["%s: non si consegna" % guasto]
	g.pagine.consegnata(l, fine)
	return guai


## I passi del lavoro, come li farebbe un giocatore, fino al passo `ferma` (o alla fine).
func _smonta(g: Gioco, ferma: int) -> Array:
	var guai := []
	var v: Node = g.visore
	var l: Lavoro = v.lavoro
	var volte := 0
	while g.modo == "ripara" and v.passo != ferma and volte < 80:
		volte += 1
		var p: Array = v._passi()[v.passo]
		if not g.si_puo():
			return guai + ["il pezzo non e' arrivato"]
		if l.fase in ["svita", "allenta"]:
			if v.variante == "usurati":  # auto vecchia: prima lo sbloccante
				l.presa = mani._presa("sbloccante")
				for i in l.viti.size():
					if not l.viti[i].fatta:
						l.lavora(i)
			guai += mani._finisci(l, v.vista, p[1])
		var s := l.speciale(p)
		if s and l.presa.leva != s:
			l.prendi(s)
		if not l.premi():
			return guai + ["%s.%s: il passo non parte, %s" % [v.vista, p[1], l.messaggio]]
		v.contenuto.set(p[1], p[2])
		v.passo = (v.passo + 1) % v._passi().size()
		if l.in_sospeso():
			l.dopo_il_movimento()
			guai += mani._finisci(l, v.vista, p[1])
			l.premi()
		else:
			v._mostra_passo()
	return guai
