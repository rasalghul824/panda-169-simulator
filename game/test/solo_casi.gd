extends "res://test/esegui_test.gd"
## Casi difficili: due guasti insieme e guasti che vanno e vengono. godot --headless --path game -s res://test/solo_casi.gd


func _colpevole(i: String) -> String:
	return Paziente.scheda_guasto(i).colpevole


func _esegui() -> void:
	var d := DiagnosiAuto.new()
	root.add_child(d)
	d.monta(true)
	for c: Dictionary in DiagnosiAuto.casi().casi:
		if c.has("guasti"):
			for prima in 2:
				_doppio(d, c, prima)
		else:
			_viene(d, c)
	d.dove = DiagnosiAuto.DIFFICILI
	var visti := {}
	var era := ""
	var uguale := false
	for i in 60:
		d.scegli_guasto()
		uguale = uguale or d.caso.id == era
		era = d.caso.id
		visti[era] = true
	verifica(visti.size() >= 10 and not uguale, "casi: a sorte escono tutti, mai due volte di fila (%d)" % visti.size())
	d.soluzione = 1.0
	verifica(d.risolto, "casi: la soluzione li ripara tutti")
	d.dove = DiagnosiAuto.TUTTI
	d.scegli_guasto()
	verifica(d.caso.is_empty() and d.resta.size() == 1 and d.sintomo() != "", "casi: si torna ai guasti semplici")
	d.queue_free()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _doppio(d: DiagnosiAuto, c: Dictionary, prima: int) -> void:
	d.scegli_guasto("caso:" + c.id)
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	var uno: String = c.guasti[prima]
	var due: String = c.guasti[1 - prima]
	d.prova("sotto_cofano")
	var tempo := d.minuti
	var bene: bool = d.sintomo() == c.sintomo and not d.accusa("clacson")
	bene = bene and d.accusa(_colpevole(uno)) and not d.risolto and d.resta == [due]
	bene = bene and d.minuti == tempo and d.sbagliati == ["clacson"] and d.quaderno.is_empty() and d.appunti.size() >= 1
	bene = bene and d.paziente.guasto.id == due and c.dopo[due] in d._messaggio and int(d.pagina) == 0
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	var chiave: String = d.paziente.guasto.chiave[0]
	bene = bene and d.prova(chiave) == Paziente.new(due).prova(chiave)
	bene = bene and d.accusa(_colpevole(due)) and d.risolto
	verifica(bene, "casi: %s, prima %s" % [c.id, uno])


func _viene(d: DiagnosiAuto, c: Dictionary) -> void:
	d.scegli_guasto("caso:" + c.id)
	var chiave: String = Paziente.scheda_guasto(c.guasto).chiave[0]
	var sana := Paziente.new().prova(chiave)
	var bene: bool = d.prova(chiave) == sana and (d._codici + d._altre).is_empty() != c.memoria
	d.mostra_pagina(1)
	if d._codici:
		d.scanner.scelto = d._codici[0]
		d.scanner.vai("errore")
		bene = bene and d.scanner._dentro.get_children().any(func(n: Node) -> bool: return n is Label and n.text == c.quadro)
	for x: Dictionary in DiagnosiAuto.casi().prove:
		if x.id != c.quando:
			d.provoca(x.id)
			bene = bene and d.compare == "" and d.paziente.guasti.is_empty()
	var tempo := d.minuti
	bene = bene and d.provoca(c.quando) == c.compare and d.compare == c.quando and d.minuti == tempo + int(DiagnosiAuto.prova_per(c.quando).minuti)
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	bene = bene and d.prova(chiave) != sana and d.multimetro.circuito.guasto.get("id", "") == d.paziente.id_circuito
	bene = bene and d.appunti.keys().any(func(k: String) -> bool: return k.begins_with("Difetto assente"))
	d.provoca("raffredda" if c.quando == "caldo" else c.quando)
	bene = bene and d.compare == "" and d.prova(chiave) == sana
	d.provoca(c.quando)
	bene = bene and d.accusa(_colpevole(c.guasto)) and d.risolto and int(d.pagina) == 0
	verifica(bene, "casi: %s compare, si misura, sparisce" % c.id)
