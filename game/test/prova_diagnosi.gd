extends RefCounted
## Diagnosi completa: gli stessi numeri di Python, ogni guasto si trova, le pagine si aprono.

var _t: Object


func _ok(v: bool, testo: String) -> void:
	_t.verifica(v, "diagnosi: " + testo)


func esegui(t: Object) -> void:
	_t = t
	var attesi: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://test/attesi_diagnosi.json"))
	var guasti: Array = Paziente.dati().guasti
	_ok(attesi.size() == guasti.size() + 1, "un confronto per ogni guasto")
	for id: String in attesi:
		var f := Paziente.new(id).firma()
		var diversi: Array = attesi[id].keys().filter(func(k: String) -> bool: return f.get(k) != attesi[id][k])
		_ok(diversi.is_empty() and f.size() == attesi[id].size(), "%s, %d valori come in Python %s" % [id if id else "auto sana", f.size(), diversi])
	_sana()
	for g in guasti:
		_guasto(g)


func _sana() -> void:
	var d := DiagnosiAuto.new()
	_t.root.add_child(d)
	d.monta(false)
	for p in DiagnosiAuto.PASSI:
		_ok(d.has_method("mostra_pagina") and p[1] in d, "passo " + p[0])
		d.set(p[1], p[2])
	_ok(d.pagina == 0.0 and d.quaderno.size() == 2 and d.collegato, "giro guidato: due prove nel quaderno")
	_ok(not d.accusa("batteria"), "sull'auto sana non si cambia niente")
	d.free()


func _guasto(g: Dictionary) -> void:
	var d := DiagnosiAuto.new()
	_t.root.add_child(d)
	d.monta(true)
	d.scegli_guasto(g.id)
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	var dopo := d.minuti
	for i in g.chiave:
		d.prova(i)
		d.prova(i)  # la seconda volta non costa
	var spesi := 0
	for i in g.chiave:
		spesi += int(Paziente.scheda_prova(i).minuti)
	var altro := "clacson" if g.colpevole != "clacson" else "batteria"
	var sbagliato := d.accusa(altro)
	var avviso: String = d._messaggio
	var giusto := d.accusa(g.colpevole)
	var visto := []
	d.guarda_pezzo.connect(func(p: String, v: String) -> void: visto.append_array([p, v]))
	(d._corpo.get_child(-1) as Button).pressed.emit()
	var parte := Parte.carica(visto[0]) if visto else null
	_ok(dopo == DiagnosiAuto.COLLEGA and d.minuti == dopo + spesi and not sbagliato and "resta uguale" in avviso and giusto and d.risolto and d.sbagliati == [altro]
		and d.sintomo() in d.passi[0][3] and parte != null and parte.dati.varianti.has(visto[1]), "%s: provato, trovato, pezzo da guardare" % g.id)
	d.free()
