extends "res://test/prove.gd"
## Prove di base: schede, catalogo, viste, circuito, strumenti, disegni. godot --headless --path game -s res://test/esegui_test.gd

const STATI := ["misurato", "catalogo", "da_foto", "stimato", "da_confermare"]


func _prove() -> void:
	_schede()
	_identita()
	_circuito()
	_strumenti()
	_disegni()
	var v: Node = await visore()
	_tubo_freno()
	_freno_dietro()
	_mozzo_dietro()
	_gamba()
	_braccio()
	_semiasse()
	_catalogo(v)
	await _viste(v)


func _ids() -> Array:
	return Array(DirAccess.get_files_at("res://dati/parti")).filter(func(f: String) -> bool: return f.ends_with(".json")).map(func(f: String) -> String: return f.get_basename())


func _schede() -> void:
	for id: String in _ids():
		var p := Parte.carica(id)
		var guai := []
		for q: String in p.dati.quote:
			var d: Dictionary = p.dati.quote[q]
			if not d.stato in STATI:
				guai.append("%s: stato %s" % [q, d.stato])
			if d.stato == "catalogo" and not p.dati.fonti.has(d.get("fonte", "")):
				guai.append("%s: catalogo senza fonte" % q)
		for s: String in p.dati.get("serraggi", {}):
			var d: Dictionary = p.dati.serraggi[s]
			if not d.stato in STATI or d.stato == "catalogo" and not p.dati.fonti.has(d.get("fonte", "")):
				guai.append("coppia %s senza fonte" % s)
		for n: String in p.dati.varianti:
			var m := p.modello(n)
			if Montaggio.mesh_di(m).is_empty():
				guai.append("%s: modello vuoto" % n)
			for x: MeshInstance3D in Montaggio.mesh_di(m):
				for i in x.mesh.get_surface_count():
					if LibreriaMateriali.ricetta(id, x.mesh.surface_get_material(i).resource_name).is_empty():
						guai.append("%s: materiale %s non vestito" % [n, x.mesh.surface_get_material(i).resource_name])
			p.controlla(n)
			m.free()
		verifica(guai.is_empty(), "scheda %s%s" % [id, ": " + ", ".join(guai) if guai else ""])
	var d := Parte.carica("disco_freno_ant")
	verifica(d.controlla("nuovo").esito == Diagnosi.Esito.OK and d.controlla("usurato").esito == Diagnosi.Esito.SOSTITUIRE, "disco: 28,0 buono, 24,6 da sostituire")
	verifica(Diagnosi.usura(25.4, 28.0, 25.4) == Diagnosi.Esito.ATTENZIONE and Diagnosi.usura(25.39, 28.0, 25.4) == Diagnosi.Esito.SOSTITUIRE, "disco: 25,4 ancora ammesso, 25,39 no")


## Niente dell'altro gioco: nomi, salvataggio, identificativo.
func _identita() -> void:
	var guai := []
	var vietati := ["pan" + "da", "fi" + "at"]
	for cartella: String in ["res://script", "res://script/gioco", "res://script/strumenti", "res://dati", "res://dati/parti", "res://scene"]:
		for f in DirAccess.get_files_at(cartella):
			if f.get_extension() in ["gd", "json", "tscn"]:
				var t := FileAccess.get_file_as_string(cartella + "/" + f).to_lower()
				for x: String in vietati:
					var r := RegEx.create_from_string("\\b%s\\b" % x)
					if r.search(t):
						guai.append("%s: %s" % [f, x])
	verifica(guai.is_empty(), "nessun nome dell'altra auto %s" % [guai])
	verifica(ProjectSettings.get_setting("application/config/name") == "Officina Classe A 180 d", "nome dell'app: anche la cartella dei salvataggi e' un'altra")
	verifica(Salvataggio.GIOCO == "classe_a_180d", "un salvataggio dell'altro gioco non si apre")


func _circuito() -> void:
	var c := Circuito.new()
	verifica(absf(c.v("30")  - 12.6) < 0.01 and absf(c.v("15", "31")) < 0.01, "banco spento: 12,6 volt sulla 30, zero sulla 15")
	c.comanda({"chiave": 1, "luce": 1})
	# a mano: 144/21 = 6,857 ohm, piu' 0,01 + 0,001 + 0,004 + 0,00667 + 0,004
	verifica(absf(c.ampere.L1 - 12.6 / (144.0 / 21.0 + 0.02567)) < 0.002, "lampada: %.3f ampere, come da legge di Ohm" % c.ampere.L1)
	verifica(absf(c.ampere.M1) < 0.001, "motorino fermo finche' il rele' e' a riposo")
	c.comanda({"ventola": 1})
	verifica(c.chiusi.K1 and c.ampere.M1 > 4.5 and c.ampere.K1b < 0.2, "rele': pochi milliampere ne comandano %.1f" % c.ampere.M1)
	verifica(not c.acceso, "senza un motore nello schema non si accende niente")
	for g: Dictionary in Circuito.dati().guasti:
		var x := Circuito.new(g.id).comanda({"chiave": 1, "luce": 1, "ventola": 1})
		var sano := Circuito.new().comanda({"chiave": 1, "luce": 1, "ventola": 1})
		var quale: String = "L1" if g.id == "lampada_bruciata" else "M1"
		verifica(x.ampere[quale] < sano.ampere[quale] * 0.7, "guasto %s: si vede dagli ampere" % g.id)


func _strumenti() -> void:
	var s := Segnali.new().prepara(Paziente.new(), "mar")
	var m := s.misura("generatore")
	verifica(absf(m[0] - 1.5) < 0.05 and absf(m[2] - 100.0) < 6.0, "generatore: media %.2f volt, %.0f hertz" % [m[0], m[2]])
	verifica(absf(s.misura("batteria")[0] - 12.6) < 0.05, "batteria del banco: 12,6 volt")
	var d := DiagnosiAuto.new()
	root.add_child(d)
	d.monta(false)
	d.mostra_pagina(5)
	var t := d.multimetro
	t.gira("V")
	t.foglio.tocca("15")
	verifica(absf(t.valore - 12.6) < 0.05, "multimetro sulla 15: %s" % t.scritto())
	t.gira("ohm")
	verifica(is_nan(t.valore) and t.avviso.contains("C'è tensione"), "ohm con la tensione: il multimetro avvisa")
	t.batteria = false
	t.foglio.tocca("b")
	verifica(absf(t.valore - 144.0 / 21.0 * 0.1) < 0.1, "lampada a freddo: %s" % t.scritto())
	d.mostra_pagina(6)
	verifica(d.oscilloscopio._agganciato and d.oscilloscopio.letture[0].contains("Hz"), "oscilloscopio: %s" % d.oscilloscopio.letture[0])
	d.oscilloscopio.tasto("auto")
	d.oscilloscopio.tasto("buona")
	verifica(d.oscilloscopio.confronto[0].size() > 0, "oscilloscopio: confronto con l'auto sana")
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	verifica(d.scanner != null, "tutte le pagine della diagnosi si aprono")
	d.scegli_guasto("disco_consumato")
	verifica(d.prova("spessore_disco") == "24,6 mm" and Paziente.new().prova("spessore_disco").begins_with("27,6"), "la prova cambia col guasto")
	verifica(d.accusa("disco_freno_ant") and d.risolto, "trovato")
	d.free()


func _disegni() -> void:
	var chiuso := DisegnoTeoria.stringe(5.0, 1.5)
	verifica(DisegnoTeoria.stringe(2.0, 1.5) == {"corsa": 3.0, "spinge": 0.0} and chiuso.corsa == DisegnoTeoria.A_VUOTO and chiuso.spinge == 1.0, "freno di stazionamento: prima la strada a vuoto, poi la spinta")
	verifica(DisegnoTeoria.frena(true, 0.3).metri < DisegnoTeoria.frena(false, 0.3).metri, "sul bagnato con l'ABS ci si ferma prima")
	for l: Dictionary in ScuolaTeoria.dati().lezioni:
		verifica(DisegnoTeoria.new().has_method("_" + l.disegno), "teoria %s: il disegno c'e'" % l.id)


## Il tubo segue la pinza fino al gancio senza tirare, e la spia sta da una parte sola.
func _tubo_freno() -> void:
	for usato: bool in [false, true]:
		var f := FrenoAnteriore.new()
		root.add_child(f)
		f.monta(usato)
		var teso := 0.0
		var stretto := INF
		var lungo := []
		for k in 21:
			f.pinza_tolta = k / 20.0
			teso = maxf(teso, f._tubo.tensione)
			stretto = minf(stretto, f._tubo.raggio_minimo())
			lungo.append(f._tubo.lunghezza())
		verifica(teso < 0.96 and stretto > 41.0 and lungo.min() > 565.0 and lungo.max() < 576.0, "tubo freno, %s: teso al massimo %.2f, raggio %.0f mm, lungo %.0f" % ["usato" if usato else "nuovo", teso, stretto, lungo.max()])
		f.free()
	var sinistra := FrenoAnteriore.new()
	root.add_child(sinistra)
	sinistra.monta(false, true)
	sinistra.spia_tolta = 1.0
	verifica(not sinistra.pezzi.has("spia") and sinistra.pezzi.has("sensore"), "a sinistra niente spia, e il passo non si rompe")
	sinistra.free()


## Dietro: pinza dietro l'asse e spurgo in alto, tubo che segue fino al gancio, madrevite che lascia posto al pistoncino. Gli stessi numeri in tests/test_freno_post.py.
func _freno_dietro() -> void:
	for sinistra: bool in [false, true]:
		for usato: bool in [false, true]:
			var f := FrenoPosteriore.new()
			root.add_child(f)
			f.monta(usato, sinistra)
			var pinza: Vector3 = f.pezzi["pinza"].global_position * 1000.0
			var spina: Vector3 = f.pezzi["motorino"].global_transform * Vector3(0.07, 0, 0) * 1000.0
			verifica(absf(pinza.z - 113.0) < 0.1 and absf(pinza.x) < 0.1 and spina.x < -60.0, "la pinza sta dietro l'asse, la spina del motorino in alto")
			var nome := "%s, %s" % ["sinistra" if sinistra else "destra", "usato" if usato else "nuovo"]
			var fronte := Parte.carica("pistoncino_freno_post").quota("spessore_fronte")
			var resta: float = f.sporgenza - fronte - f.corsa_madrevite()
			verifica(f.corsa_madrevite() > f.sporgenza and resta + 0.01 < -fronte, "%s: il pistoncino sporge %.1f mm, la madrevite arretra %.1f e gli lascia posto" % [nome, f.sporgenza, f.corsa_madrevite()])
			var teso := 0.0
			var stretto := INF
			var lungo := []
			for k in 21:
				f.pinza_tolta = k / 20.0
				teso = maxf(teso, f._tubo.tensione)
				stretto = minf(stretto, f._tubo.raggio_minimo())
				lungo.append(f._tubo.lunghezza())
			f.pinza_tolta = 0.0
			var via := Vector3.ZERO
			for k in 21:
				f.tubo_scostato = k / 20.0
				teso = maxf(teso, f._tubo.tensione)
				stretto = minf(stretto, f._tubo.raggio_minimo())
				via = f._tubo.punti[0]
			f.pinza_staccata = 0.9
			verifica(f._tubo.punti[0].is_equal_approx(via) and via.x > 100.0, "%s: la pinza se ne va, il tubo resta fermo in alto" % nome)
			f.pinza_staccata = 0.0
			f.alberino_girato = 1.0
			var a_mano: Vector3 = f.pezzi["madrevite"].position
			f.alberino_girato = 0.0
			f.modo_officina = 1.0
			verifica(a_mano.is_equal_approx(f.pezzi["madrevite"].position), "%s: a mano o col motorino la madrevite arretra uguale" % nome)
			verifica(teso < 0.96 and stretto > 34.0 and lungo.min() > 308.0 and lungo.max() < 316.0, "tubo dietro, %s: teso al massimo %.2f, raggio %.0f mm, lungo %.0f" % [nome, teso, stretto, lungo.max()])
			f.free()


## Dietro: la punta del sensore giri sta dentro il mozzo, sopra l'anello magnetico; mozzo e parapolvere escono uno dopo l'altro. Le distanze vere le prova tests/test_freno_post.py.
func _mozzo_dietro() -> void:
	for sinistra: bool in [false, true]:
		var m := MozzoPosteriore.new()
		root.add_child(m)
		m.monta(false, sinistra)
		var nome := "sinistra" if sinistra else "destra"
		var h := Parte.carica("mozzo_post")
		var s := Parte.carica("sensore_giri_post")
		var punta: Vector3 = (m.pezzi["mozzo"].global_transform.affine_inverse() * m.pezzi["sensore"].global_transform * Vector3(0, -s.quota("sonda") / 1000.0, 0)) * 1000.0
		verifica(absf(punta.y - (h.quota("altezza_centraggio") - h.quota("altezza_totale") + s.quota("sonda"))) < 0.01 and absf(Vector2(punta.x, punta.z).length() - h.quota("raggio_sensore")) < 0.01, "sensore giri dietro, %s: la punta sta a %.1f mm dalla faccia del disco" % [nome, punta.y])
		var vite: Vector3 = m.pezzi["sensore"].global_transform.affine_inverse() * m.pezzi["vite sensore"].global_position * 1000.0
		verifica(vite.is_equal_approx(Vector3(s.quota("distanza_vite"), s.quota("spessore_flangia"), 0)), "%s: la vite entra nell'orecchia del sensore" % nome)
		m.mozzo_tolto = 1.0
		verifica(not m.pezzi["mozzo"].visible and m.pezzi["parapolvere"].visible, "%s: tolto il mozzo il parapolvere e' ancora li'" % nome)
		m.free()


## La molla spinge quanto deve, la scocca scende a terra, e il tubo regge anche col montante abbassato.
func _gamba() -> void:
	var g := GambaMolleggiata.new()
	root.add_child(g)
	g.monta(false)
	var libera := g.spinta()
	g.corsa = SospensioneAnteriore.posti_gamba().corsa_a_terra
	verifica(libera > 2700.0 and libera < 3500.0 and g.spinta() > 4100.0 and g.spinta() < 4800.0, "molla: %.0f N a ruota alzata, %.0f a terra" % [libera, g.spinta()])
	g.corsa = 0.0
	g.compressa = 1.0
	verifica(g.spinta() > libera, "stretta nel compressore spinge ancora di piu'")
	g.rilasciata = 1.0
	verifica(absf(g.spinta()) < 1.0, "libera non spinge")
	g.free()
	for sinistra: bool in [false, true]:
		var s := SospensioneAnteriore.new()
		root.add_child(s)
		s.monta(false, sinistra)
		var teso := 0.0
		var stretto := INF
		var alto: Array = []
		for k in 11:
			s.alzata = k / 10.0
			teso = maxf(teso, s._tubo.tensione)
			stretto = minf(stretto, s._tubo.raggio_minimo())
			alto.append(s.pezzi["duomo"].global_position.x)
		verifica(teso < 0.96 and stretto > 34.0 and absf(absf(alto[0] - alto[-1]) * 1000.0 - 75.0 * cos(deg_to_rad(12.0))) < 0.5, "alzata, %s: tubo teso %.2f, raggio %.0f mm" % ["sinistra" if sinistra else "destra", teso, stretto])
		s.tubo_sganciato = 1.0
		for k in 11:
			s.montante_abbassato = k / 10.0
			teso = maxf(teso, s._tubo.tensione)
		verifica(teso < 0.98, "montante abbassato col tubo sganciato: teso %.2f" % teso)
		s.free()


func _catalogo(v: Node) -> void:
	var guai := []
	var nei_gruppi := []
	for g: String in Catalogo.GRUPPI:
		nei_gruppi.append_array(Catalogo.GRUPPI[g])
	for id: String in Catalogo.PEZZI:
		if nei_gruppi.count(id) != 1:
			guai.append("%s sta in %d gruppi" % [id, nei_gruppi.count(id)])
	for id: String in _ids():
		if not Catalogo.PEZZI.has(id):
			guai.append(id + " non e' nel catalogo")
	for vista: String in Catalogo.VISTE:
		if Catalogo.classe(vista) == null or Catalogo.passi(vista).is_empty():
			guai.append(vista + " senza classe o senza passi")
	verifica(guai.is_empty(), "catalogo %s" % [guai])
	for id: String in Catalogo.PEZZI:
		v.apri(id)
		verifica(v.vista == id and v.contenuto != null, "si apre: " + id)


## Ogni passo muove una proprieta' che esiste, e a fine giro tutto e' tornato com'era.
func _viste(v: Node) -> void:
	for vista: String in Catalogo.VISTE:
		if vista in Catalogo.FOGLI:
			continue
		for stato: String in ["nuovi", "usurati"]:
			v.apri(vista)
			v.mostra(stato)
			var c: Node3D = v.contenuto
			var prima := {}
			for n: Node3D in c.pezzi.values():
				prima[n] = [n.transform, n.visible]
			var guai := []
			for p: Array in v._passi():
				if c.get(p[1]) == null:
					guai.append(p[1] + " non esiste")
				v._azione()
				c.set(p[1], p[2])
			for t in get_processed_tweens():
				t.kill()
			for n: Node3D in prima:
				if not n.transform.is_equal_approx(prima[n][0]) or n.visible != prima[n][1]:
					guai.append("%s non e' tornato al suo posto" % n.name)
			verifica(guai.is_empty() and v.passo == 0, "vista %s, %s: %d passi %s" % [vista, stato, v._passi().size(), guai])
	await process_frame


## Braccio, barra e bielletta seguono la scocca senza allungarsi. Gli stessi numeri li controlla tests/test_braccio_ant.py.
func _braccio() -> void:
	for sinistra: bool in [false, true]:
		var s := BraccioAnteriore.new()
		root.add_child(s)
		s.monta(false, sinistra)
		s.alzata = 1.0
		var sede: Transform3D = s.pezzi["telaio"].transform
		verifica(sede.origin.length() < 1e-5 and s.pezzi["barra"].transform.is_equal_approx(Transform3D()), "a ruota appesa braccio e barra stanno come nel modello")
		var peggio := 0.0
		for k in 11:
			s.alzata = k / 10.0
			var asta: Transform3D = s.pezzi["bielletta"].transform
			var silent: Vector3 = s._silent / 1000.0
			peggio = maxf(peggio, (s.pezzi["telaio"].transform * silent).distance_to(s.pezzi["braccio"].transform * silent))
			peggio = maxf(peggio, (asta * (s._alto / 1000.0)).distance_to(s._alto / 1000.0))
			peggio = maxf(peggio, (asta * (s._basso / 1000.0)).distance_to(s.pezzi["barra"].transform * (s._basso / 1000.0)))
		verifica(peggio < 1e-4, "braccio e bielletta restano attaccati ai due capi in tutta l'alzata (%.3f mm)" % (peggio * 1000.0))
		s.alzata = 0.0
		var t: Basis = s.pezzi["telaio"].transform.basis
		var gradi := [rad_to_deg(atan2(t.x.y, t.x.x)), rad_to_deg(s.pezzi["braccio"].transform.basis.get_euler().z), rad_to_deg((t.inverse() * s.pezzi["barra"].transform.basis).get_euler().y)]
		verifica(absf(gradi[0] + 1.93) < 0.03 and absf(gradi[1] - 9.93) < 0.03 and absf(gradi[2] - 14.43) < 0.03, "a terra: auto %.2f, braccio %.2f, barra %.2f gradi, come nelle prove" % gradi)
		s.free()


## La semiasse segue l'auto senza allungarsi, esce dal mozzo e resta legata mentre il montante scende. Gli stessi numeri in tests/test_semiasse_ant.py.
func _semiasse() -> void:
	for sinistra: bool in [false, true]:
		var s := SospensioneAnteriore.new()
		root.add_child(s)
		s.monta(false, sinistra)
		var a: Semiasse = s._semiasse
		var piu := 0.0
		var peggio := 0.0
		for k in 11:
			s.alzata = k / 10.0
			piu = maxf(piu, absf(a.scorre))
			var fondo := a._c1 - Vector3(0, a.corda, 0)
			peggio = maxf(peggio, absf((a.pose.barra * fondo).distance_to(a.pose.interno * fondo) - absf(a.scorre)))
			verifica(a.pose.giunto.is_equal_approx(Transform3D(Basis(), Avantreno.qui(0, 0, -15))), "alzata %.1f: il codolo resta nel mozzo" % s.alzata)
		verifica(piu < 6.0 and peggio < 0.01, "%s: il giunto interno scorre di %.1f mm al massimo" % ["sinistra" if sinistra else "destra", piu])
		if not sinistra:
			s.alzata = 0.0
			verifica(absf(a.scorre + 3.56) < 0.03 and absf(a.piega_ruota - 0.39) < 0.03 and absf(a.piega_cambio - 1.55) < 0.03, "a terra: scorre %.2f, pieghe %.2f e %.2f, come nelle prove" % [a.scorre, a.piega_ruota, a.piega_cambio])
			s.alzata = 1.0
		s.tubo_sganciato = 1.0
		s.bielletta_scostata = 1.0
		s.sfera_staccata = 1.0
		var teso := 0.0
		for k in 11:
			s.semiasse_sfilata = k / 10.0
			teso = maxf(teso, s._tubo.tensione)
		var punta: Vector3 = a.pose.giunto * Vector3(0, 48, 0)
		verifica(punta.y < Avantreno.qui(0, 0, -15).y - 25.0, "sfilata: la punta sta %.0f mm dietro il mozzo" % (Avantreno.qui(0, 0, -15).y - punta.y))
		for k in 11:
			s.montante_abbassato = k / 10.0
			teso = maxf(teso, s._tubo.tensione)
			piu = maxf(piu, a.piega_cambio)
		verifica(teso < 0.96 and piu < 23.0, "montante giu' con la semiasse legata: giunto interno a %.1f gradi, tubo teso %.2f" % [piu, teso])
		if not sinistra:
			var o: Vector3 = a.pose.giunto * a._c1
			verifica(absf(a.piega_ruota - 30.2) < 0.05 and absf(a.piega_cambio - 20.75) < 0.05 and o.distance_to(Avantreno.qui(-228.41, -108.24, -122.85)) < 0.1, "legata: %.2f e %.2f gradi, centro %s, come nelle prove" % [a.piega_ruota, a.piega_cambio, o])
		s.free()
