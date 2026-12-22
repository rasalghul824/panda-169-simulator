extends SceneTree
## Test di gioco: godot --headless --path game -s res://test/esegui_test.gd

var errori := 0
var prove := 0
var _triangoli := {}  ## Mesh gia' convertite in mm.


func verifica(ok: bool, nome: String) -> void:
	prove += 1
	if not ok:
		errori += 1
	print("  ok   " if ok else "  ERRORE ", nome)


func _initialize() -> void:
	_esegui.call_deferred()


func _esegui() -> void:
	var disco := Parte.carica("disco_freno_ant")
	var past := Parte.carica("pastiglia_freno_ant")
	_prova_modelli(disco, Vector3(240, 40, 240), 2)
	_prova_modelli(past, Vector3(114.9, 0, 0), 3)
	_prova_modelli(Parte.carica("pinza_freno_ant"), Vector3.ZERO, 4)
	_prova_modelli(Parte.carica("pistoncino_freno_ant"), Vector3(47.9, 50, 47.9), 1)
	_prova_modelli(Parte.carica("perno_guida_pinza_ant"), Vector3(17, 90, 17), 1)
	_prova_modelli(Parte.carica("supporto_pinza_ant"), Vector3.ZERO, 2)
	_prova_modelli(Parte.carica("vite_supporto_ant"), Vector3(0, 32, 0), 1)
	_prova_modelli(Parte.carica("perno_inferiore_pinza_ant"), Vector3(7, 42, 7), 1)
	_prova_modelli(Parte.carica("coppiglia_pinza_ant"), Vector3.ZERO, 1)
	_prova_modelli(Parte.carica("tubo_freno_ant"), Vector3(29, 465, 29), 2)
	_prova_modelli(Parte.carica("cerchio_ant"), Vector3.ZERO, 3)
	_prova_modelli(Parte.carica("pneumatico_ant"), Vector3(0, 158.6, 0), 2)
	_prova_modelli(Parte.carica("bullone_ruota"), Vector3(0, 48.5, 0), 1)
	_prova_modelli(Parte.carica("mozzo_ant"), Vector3(116, 62.5, 116), 2)
	_prova_modelli(Parte.carica("cuscinetto_ruota_ant"), Vector3(66, 33, 66), 4)
	_prova_modelli(Parte.carica("vite_spina_disco_ant"), Vector3(0, 37, 0), 1)
	_prova_modelli(Parte.carica("vite_disco_ant"), Vector3(0, 19, 0), 1)
	_prova_modelli(Parte.carica("raccordo_tubo_freno_ant"), Vector3(0, 60, 0), 2)

	_prova_modelli(Parte.carica("montante_ant"), Vector3.ZERO, 2)
	_prova_modelli(Parte.carica("anello_cuscinetto_ant"), Vector3(0, 2.5, 68.8), 1)
	_prova_modelli(Parte.carica("bullone_montante_ant"), Vector3(0, 62, 0), 1)
	_prova_modelli(Parte.carica("dado_montante_ant"), Vector3(0, 10, 0), 1)
	for v in [["nuovo", 542.0], ["trasudante", 542.0], ["scarico", 383.0]]:
		var n := Parte.carica("ammortizzatore_ant").modello(v[0])
		verifica(absf(_mesh(n).get_aabb().size.y * 1000.0 - v[1]) < 0.05 and _mesh(n).mesh.get_surface_count() == 3, "ammortizzatore %s: lungo %.0f mm" % v)
		n.free()

	for m in [["supporto_ammortizzatore_ant", Vector3(0, 43, 0), 2], ["cuscinetto_ammortizzatore_ant", Vector3(45.3, 20.8, 45.3), 2], ["piattello_superiore_ant", Vector3(132.2, 0, 132.2), 1],
			["tampone_ant", Vector3(56, 0, 56), 2], ["cuffia_ammortizzatore_ant", Vector3(64, 164.5, 64), 1], ["dado_stelo_ant", Vector3(0, 12, 0), 1], ["dado_duomo_ant", Vector3(0, 10.3, 0), 1],
			["scodellino_duomo_ant", Vector3(72, 0, 72), 1], ["duomo_ant", Vector3(180, 0, 180), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	_prova_banco()

	var E := Diagnosi.Esito
	var d := func(mm): return Diagnosi.usura(mm, 11.0, 9.2)
	verifica(d.call(11.0) == E.OK and d.call(9.5) == E.ATTENZIONE, "disco: 11,0 utilizzabile, 9,5 vicino al limite")
	verifica(d.call(9.2) == E.ATTENZIONE and d.call(9.19) == E.SOSTITUIRE, "disco: 9,2 ancora ammesso, 9,19 da sostituire")
	var esiti: Array = past.dati.varianti.keys().map(func(v): return past.controlla(v).esito)
	verifica(esiti == [E.OK, E.ATTENZIONE, E.SOSTITUIRE], "pastiglia: un esito diverso per ogni stato")

	for stato in [["nuovo", "nuova"], ["usurato", "usurata"], ["nuovo", "usurata"], ["usurato", "nuova"]]:
		var f := FrenoAnteriore.new()
		root.add_child(f)
		f.monta(stato[0], stato[1])
		var s: float = disco.dati.varianti[stato[0]].spessore / 1000.0
		var gola: float = _faccia(f.esterna, true) - _faccia(f.interna, false)
		verifica(absf(gola - s) < 0.00002, "disco %s, pastiglie %s: contatto senza gioco ne' compenetrazione" % stato)
		var pist: float = _faccia(f.cerniera.get_node("Pistoncino"), false)
		verifica(absf(pist - f.interna.global_position.y) < 0.00002, "  il pistoncino tocca la pastiglia interna")
		var dita: float = f.cerniera.get_node("Pinza").global_position.y + f.pinza.quota("apertura_gola") / 1000.0
		verifica(absf(dita - f.esterna.global_position.y) < 0.00002, "  le dita toccano la pastiglia esterna")
		var attesa: float = {"nuovonuova": 2.4, "usuratousurata": 24.4}.get(stato[0] + stato[1], f.sporgenza)
		verifica(absf(f.sporgenza - attesa) < 0.01, "  sporgenza del pistoncino %.1f mm" % f.sporgenza)
		f.scostamento = 0.5
		verifica(absf(f.esterna.position.y - f._esterna_sede.y - 0.05) < 0.00002 and is_equal_approx(f.esterna.position.z, f._esterna_sede.z), "  la pastiglia esterna esce dritta di 5 cm")
		var inf: Vector3 = f.spina.position * 1000.0
		verifica(inf.distance_to(Vector3(60.5, 26.9, -122)) < 0.01 and absf(f.molletta.position.y * 1000.0 - 25.3) < 0.01, "  perno inferiore e coppiglia in sede")
		var h: float = f.get_node("Mozzo").position.y
		verifica(absf(h - 0.033) < 0.00001 and absf(f.viti_disco[0].position.y - 0.04) < 0.00001, "  mozzo contro il disco, viti in sede")
		_prova_sospensione(f)
		f.viti_tolte = 1.0
		verifica(absf(f.viti[0].rotation.y + TAU * 9.2) < 0.01, "  la vite si svita in senso antiorario, 9,2 giri")
		f.queue_free()

	for stato in [["nuovo", "nuova", "nuova"], ["usurato", "usurata", "usata"]]:
		await _prova_tubo(stato)

	var visore: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(visore)
	await process_frame
	for caso in [["disco_freno_ant", 0, "11,00 mm", "utilizzabile"], ["disco_freno_ant", 1, "9,00 mm", "entrambi i dischi"],
			["pastiglia_freno_ant", 0, "11,50 mm", "utilizzabile"], ["pastiglia_freno_ant", 1, "3,50 mm", "pianificare"],
			["pastiglia_freno_ant", 2, "1,50 mm", "tutte e 4"], ["pinza_freno_ant", 1, "superficie", "normale"],
			["pistoncino_freno_ant", 1, "bucata", "sostituire"], ["perno_guida_pinza_ant", 1, "non scorre", "Sostituire"],
			["supporto_pinza_ant", 1, "incepparsi", "spazzola"], ["perno_inferiore_pinza_ant", 1, "blocca", "perno nuovo"],
			["vite_supporto_ant", 0, "55 Nm", "manuale"], ["coppiglia_pinza_ant", 0, "riutilizzabile", "sostituirla"],
			["tubo_freno_ant", 1, "Crepe", "entrambi"], ["tubo_freno_ant", 2, "spugnoso", "Non guidare"], ["cerchio_ant", 1, "perde aria", "Smontare"], ["cerchio_ant", 2, "buca", "sostituisce"], ["pneumatico_ant", 1, "1,6", "sostituire"], ["pneumatico_ant", 2, "sgonfia", "bordi"],
			["pneumatico_ant", 3, "gonfia", "centro"], ["bullone_ruota", 0, "Non ingrassare", "libretto"], ["mozzo_ant", 1, "vibra", "oscillazione"], ["cuscinetto_ruota_ant", 1, "Ronza", "sostituisce"], ["cuscinetto_ruota_ant", 2, "Due corone", "Pressare"],
			["montante_ant", 1, "gola", "si sostituisce"], ["anello_cuscinetto_ant", 0, "sensore ABS", "uscire"], ["ammortizzatore_ant", 0, "gas", "Asciutto"],
			["ammortizzatore_ant", 1, "tenuta", "entrambi"], ["ammortizzatore_ant", 2, "rimbalza", "entrambi"], ["bullone_montante_ant", 0, "75 Nm", "manuale"], ["dado_montante_ant", 0, "autobloccante", "a mano"],
			["molla_ant", 0, "compressore", "compressa"], ["molla_ant", 1, "spira bassa", "entrambe"], ["supporto_ammortizzatore_ant", 1, "crepata", "cuscinetto"], ["cuscinetto_ammortizzatore_ant", 1, "scatti", "sterzo duro"],
			["piattello_superiore_ant", 1, "spazzola", "deformato"], ["tampone_ant", 1, "metallo", "cuffia"], ["cuffia_ammortizzatore_ant", 1, "riga lo stelo", "tenuta"], ["dado_stelo_ant", 0, "PERICOLO", "compressore"],
			["dado_duomo_ant", 0, "scocca", "manuale"], ["scodellino_duomo_ant", 0, "acqua", "gamba"], ["duomo_ant", 0, "crepe", "carrozziere"],
			["vite_spina_disco_ant", 0, "guida", "allineati"], ["vite_disco_ant", 0, "bulloni", "Poca coppia"], ["raccordo_tubo_freno_ant", 1, "chiave per raccordi", "Sbloccante"]]:
		_premi_vista(visore, caso[0])
		visore.get_node("%Varianti").get_child(caso[1]).pressed.emit()
		visore.get_node("%Azione").pressed.emit()
		verifica(caso[2] in visore.esito.text and caso[3] in visore.esito.text, "pulsanti: %s, stato %d" % [caso[0], caso[1]])
	_premi_vista(visore, "montati")
	# Ordine reale: ogni pezzo si toglie solo dopo quelli che lo bloccano, e si rimonta al contrario.
	var ordine := ["bulloni_tolti", "ruota_tolta", "coppiglia_tolta", "perno_tolto", "apertura", "scostamento", "viti_tolte", "tubo_sganciato", "supporto_tolto", "viti_disco_tolte", "disco_tolto",
			"bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto"]
	for giro in [[ordine, 1.0], [ordine.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(visore.contenuto.get(proprieta), giro[1]), "sequenza: %s = %s" % [proprieta, giro[1]])
	verifica("Ruota montata" in visore.esito.text and visore.contenuto.ruota.visible, "sequenza: a fine giro la ruota e' di nuovo montata")
	verifica(is_equal_approx(visore.distanza, 0.76 * visore.LONTANO), "la camera torna alla distanza iniziale")
	visore.get_node("%Azione").pressed.emit()
	await create_timer(1.1).timeout
	visore.get_node("%Azione").pressed.emit()
	await create_timer(1.1).timeout
	verifica("2,4 mm" in visore.esito.text and not visore.contenuto.ruota.visible, "tolta la ruota mostra la sporgenza del pistoncino")

	_premi_vista(visore, "banco")
	verifica("PERICOLO" in visore.esito.text and "N, come" in visore.esito.text, "banco: il primo passo avverte del pericolo")
	var banco := ["compressa", "dado_tolto", "testa_tolta", "tampone_tolto", "rilasciata", "molla_tolta"]
	for giro in [[banco, 1.0], [banco.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(visore.contenuto.get(proprieta), giro[1]), "banco: %s = %s" % [proprieta, giro[1]])
	var visti := {}
	for g in visore.GRUPPI:
		for id in visore.GRUPPI[g]:
			visti[id] = visti.get(id, 0) + 1
	verifica(visti.size() == visore.PEZZI.size() and visti.values().all(func(n): return n == 1), "ogni vista sta in un solo gruppo di pulsanti")

	print("Godot: %d prove, %d errori" % [prove, errori])
	quit(1 if errori else 0)


## Il tubo segue la pinza in tutta la sequenza: lunghezza costante, mai teso, mai troppo piegato, senza toccare nulla.
func _prova_tubo(stato: Array) -> void:
	var f := FrenoAnteriore.new()
	root.add_child(f)
	f.monta(stato[0], stato[1], stato[2])
	var t := f.flessibile
	var pinza := f.cerniera.get_node("Pinza") as Node3D
	var peggio := {"lunghezza": 0.0, "tensione": 0.0, "raggio": INF, "attacco": 0.0}
	var urti := {}
	for i in 81:  # stesso ordine del gioco: apri la pinza, sgancia il tubo, sposta il supporto, togli l'ammortizzatore
		f.apertura = clampf(i / 20.0, 0.0, 1.0)
		f.tubo_sganciato = clampf(i / 20.0 - 1.0, 0.0, 1.0)
		f.supporto_tolto = clampf(i / 20.0 - 2.0, 0.0, 1.0)
		f.disco_tolto = 1.0 if i > 60 else 0.0
		f.bulloni_montante_tolti = f.disco_tolto
		f.dado_duomo_tolto = f.disco_tolto
		f.ammortizzatore_tolto = clampf(i / 20.0 - 3.0, 0.0, 1.0)
		peggio.lunghezza = maxf(peggio.lunghezza, absf(t.lunghezza() - 465.0))
		peggio.tensione = maxf(peggio.tensione, t.tensione)
		peggio.raggio = minf(peggio.raggio, t.raggio_minimo())
		peggio.attacco = maxf(peggio.attacco, (pinza.global_transform * (FrenoAnteriore.ATTACCO / 1000.0)).distance_to(t.punti[0] / 1000.0) * 1000.0)
		for n: Node3D in [pinza, f.gruppo.get_node("Supporto"), f.gruppo.get_node("Perno"), f.corpo, f.get_node("Montante"), f.gamba, f.attacco]:
			if _tocca(t, n):
				urti[n.name] = urti.get(n.name, []) + [i]
	var chi := "tubo %s: " % stato[0]
	verifica(peggio.lunghezza < 1.0, chi + "lunghezza costante, scarto %.2f mm" % peggio.lunghezza)
	verifica(peggio.tensione < 0.95, chi + "mai teso, massimo %.2f" % peggio.tensione)
	verifica(peggio.raggio >= f.tubo.quota("raggio_minimo_curva"), chi + "curva piu' stretta %.0f mm" % peggio.raggio)
	verifica(peggio.attacco < 0.01, chi + "resta avvitato alla pinza")
	for p in ["apertura", "tubo_sganciato", "supporto_tolto", "disco_tolto", "bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto"]:
		f.set(p, 0.0)
	verifica(_tocca(t, f.gamba, 0.0, 2.5, true), chi + "la prova dei contatti funziona: il gommino sta davvero nella staffa")
	verifica(not _tocca(t, f.ruota.get_node("Cerchio")) and not _tocca(t, f.ruota.get_node("Pneumatico")), chi + "non tocca la ruota montata")
	verifica(not _raccordo_tocca(f), chi + "il tubo rigido verso la scocca non tocca molla e duomo")
	verifica(urti.is_empty(), chi + "non tocca pinza, supporto, perno, disco, montante e ammortizzatore %s" % urti)
	f.queue_free()
	await process_frame


## Vero se la superficie del tubo, dal raccordo in poi, attraversa la mesh. Tutto in mm: in metri i segmenti sono
## troppo corti e TriangleMesh non vede nessun contatto. Il gommino si salta, perche' tocca la staffa di proposito.
func _tocca(t: TuboFlessibile, n: Node3D, aria := 0.0, mezzo_gommino := 8.0, solo_gommino := false) -> bool:
	for m: MeshInstance3D in _tutte(n):
		var tri := _in_mm(m)
		var inv := m.global_transform.affine_inverse()
		inv.origin *= 1000.0
		for i in range(3, t.punti.size() - 1):
			var s := (i + 0.5) * TuboFlessibile.PASSO
			if (absf(s - t._g) < mezzo_gommino) != solo_gommino:
				continue
			var r := aria + (12.0 if solo_gommino else 9.0 if s < 40 or s > 336 else 6.0)
			if _cilindro_tocca(tri, inv, t.punti[i], t.punti[i + 1], r):
				return true
	return false


## Raccordo e tubo rigido dopo il flessibile: 60 mm nel verso della scocca.
func _raccordo_tocca(f: FrenoAnteriore) -> bool:
	var v := FrenoAnteriore.VERSO_SCOCCA.normalized()
	for m: MeshInstance3D in _tutte(f.gamba) + _tutte(f.attacco):
		var inv := m.global_transform.affine_inverse()
		inv.origin *= 1000.0
		for i in 12:
			if _cilindro_tocca(_in_mm(m), inv, FrenoAnteriore.SCOCCA + v * i * 5.0, FrenoAnteriore.SCOCCA + v * (i + 1) * 5.0, 8.0):
				return true
	return false


func _cilindro_tocca(tri: TriangleMesh, inv: Transform3D, a: Vector3, b: Vector3, r: float) -> bool:
	var y := (b - a).normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
	for k in 12:
		var fuori := x.rotated(y, TAU * k / 12.0) * r
		if not tri.intersect_segment(inv * (a + fuori), inv * (b + fuori)).is_empty():
			return true
	return false


func _tutte(n: Node3D) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else [])


## Triangoli in mm, con la forma chiave applicata (la molla nel file e' libera, sull'auto e' compressa).
func _in_mm(m: MeshInstance3D) -> TriangleMesh:
	var peso := m.get_blend_shape_value(0) if m.get_blend_shape_count() else 0.0
	var chiave := [m.mesh, peso]
	if not _triangoli.has(chiave):
		var facce := PackedVector3Array()
		for sup in m.mesh.get_surface_count():
			var dati: Array = m.mesh.surface_get_arrays(sup)
			var punti: PackedVector3Array = dati[Mesh.ARRAY_VERTEX]
			if peso:
				var forma: PackedVector3Array = m.mesh.surface_get_blend_shape_arrays(sup)[0][Mesh.ARRAY_VERTEX]
				var relativa: bool = m.mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE
				for i in punti.size():
					punti[i] += (forma[i] if relativa else forma[i] - punti[i]) * peso
			for i in dati[Mesh.ARRAY_INDEX]:
				facce.append(punti[i] * 1000.0)
		_triangoli[chiave] = TriangleMesh.new()
		_triangoli[chiave].create_from_faces(facce)
	return _triangoli[chiave]


## La gamba al banco: la molla riempie lo spazio, si stringe, si rilascia, e i pezzi tornano in sede.
func _prova_banco() -> void:
	var g := GambaMolleggiata.new()
	root.add_child(g)
	g.monta(false)
	var spazio := (g.spallamento - g.appoggio) * 1000.0
	verifica(absf(g.lunghezza_molla() - spazio) < 0.05, "banco: molla montata lunga quanto lo spazio tra i piattelli, %.1f mm" % spazio)
	verifica(g.spinta() > 1200 and g.spinta() < 2000, "banco: la molla spinge %.0f N anche a ruota sollevata" % g.spinta())
	verifica(absf(_alta(g) - spazio) < 0.3, "banco: anche il modello e' compresso, %.1f mm" % _alta(g))
	g.compressa = 1.0
	verifica(absf(_alta(g) - 225.0) < 0.3 and g.spinta() > 1800, "banco: compressore stretto, %.0f mm" % _alta(g))
	g.rilasciata = 1.0
	verifica(absf(_alta(g) - 357.0) < 0.3 and absf(g.spinta()) < 0.1, "banco: molla libera, nessuna spinta")
	for p in ["dado_tolto", "testa_tolta", "tampone_tolto", "molla_tolta"]:
		g.set(p, 1.0)
		g.set(p, 0.0)
	verifica(g.pezzi.keys().all(func(n): return g.pezzi[n].position.is_equal_approx(g._sede[n])), "banco: rimontando ogni pezzo torna in sede")
	g.queue_free()


## Altezza vera della mesh della molla, in mm.
func _alta(g: GambaMolleggiata) -> float:
	var su := -INF
	var giu := INF
	var facce := _in_mm(g._filo).get_faces()
	for p in facce:
		su = maxf(su, p.y)
		giu = minf(giu, p.y)
	return su - giu


## Montante, cuscinetto e ammortizzatore al loro posto, e bulloni che escono nel verso giusto.
func _prova_sospensione(f: FrenoAnteriore) -> void:
	var q := f.montante
	var alto := Vector3(-q.quota("altezza_bullone_superiore"), -q.quota("rientro_bullone_superiore"), 0)
	var b0: Vector3 = f.bulloni_montante[0].position * 1000.0
	var b1: Vector3 = f.bulloni_montante[1].position * 1000.0
	verifica(Vector2(b0.x, b0.y).distance_to(Vector2(alto.x, alto.y)) < 0.01 and absf(b0.distance_to(b1) - q.quota("interasse_bulloni")) < 0.01, "  bulloni nei fori del montante")
	var a: Node3D = f.get_node("Anello")
	verifica(absf(a.position.y * 1000.0 + 16.3) < 0.01, "  anello elastico contro il cuscinetto, dal lato interno")
	verifica(f.gamba.basis.y.x < -0.95 and f.gamba.basis.y.y < 0.0, "  ammortizzatore verso l'alto e inclinato verso il centro auto")
	f.bulloni_montante_tolti = 1.0
	verifica(f.bulloni_montante[0].position.z < b0.z / 1000.0 - 0.07 and f.dadi_montante[0].position.z > 0.06, "  bulloni in avanti, dadi all'indietro")
	f.bulloni_montante_tolti = 0.0


func _mesh(n: Node3D) -> MeshInstance3D:
	return n if n is MeshInstance3D else n.find_children("*", "MeshInstance3D", true, false)[0]


## Quota Y piu' vicina al disco: il minimo per la pastiglia esterna, il massimo per l'interna.
func _faccia(pastiglia: Node3D, minimo: bool) -> float:
	var m := _mesh(pastiglia)
	var a := m.global_transform * m.get_aabb()
	return a.position.y if minimo else a.end.y


## Controlla la scala reale (0 = asse non controllato) e il numero di materiali.
func _prova_modelli(p: Parte, mm: Vector3, materiali: int) -> void:
	for v in p.dati.varianti:
		var n := p.modello(v)
		var m := _mesh(n)
		var s := m.get_aabb().size * 1000.0
		var ok := true
		for i in 3:
			ok = ok and (mm[i] == 0 or absf(s[i] - mm[i]) < 0.05)
		verifica(ok and m.mesh.get_surface_count() == materiali, "%s %s: scala reale e %d materiali" % [p.dati.id, v, materiali])
		n.free()


func _premi_vista(visore: Node, id: String) -> void:
	for b in visore.get_node("%Viste").get_children():
		if b.get_meta("vista") == id:
			b.pressed.emit()
