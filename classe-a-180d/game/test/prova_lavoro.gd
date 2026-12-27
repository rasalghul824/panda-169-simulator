extends "res://test/prove.gd"
## Attrezzi e serraggi: le regole una per una, poi ogni vista smontata e rimontata vite per vite come farebbe un giocatore.
## godot --headless --path game -s res://test/prova_lavoro.gd


func _prove() -> void:
	_regole()
	var v: Node = await visore()
	for vista: String in Catalogo.VISTE:
		for stato: String in ["nuovi", "usurati"]:
			v.apri(vista)
			if not v._lavorabile():
				continue
			var guai := gioca(v, vista, stato)
			for g in guai.slice(0, 12):
				print("      ", g)
			verifica(guai.is_empty(), "lavoro: %s, %s: smontata e rimontata, %d viti a posto" % [vista, stato, v.lavoro.collaudo().size()])
	_a_mano(v)


func _presa(leva: String, bussola := "", prolunghe := [], altra := "", nm := 20.0) -> Dictionary:
	return {"leva": leva, "bussola": bussola, "prolunghe": prolunghe, "altra": altra, "nm": nm}


func _regole() -> void:
	var S := Serraggio
	verifica(S.coppia("vite_prova") == [60.0, "da confermare"], "coppia senza fonte: il gioco dice che e' da confermare")
	var v := S.vite("vite_prova")
	verifica(S.svita(v, _presa("cricchetto_12")).testo.contains("Manca la bussola") and S.svita(v, _presa("cricchetto_12", "bussola_12_17")).testo.contains("Non entra") and v.danno == 0.0, "senza bussola, o piu' piccola: non succede niente")
	verifica(S.svita(v, _presa("cricchetto_12", "bussola_12_19")).errore and v.danno == 0.4, "un millimetro di troppo rovina gli spigoli")
	S.svita(v, _presa("cricchetto_12", "bussola_12_19"))
	S.svita(v, _presa("cricchetto_12", "bussola_12_19"))
	verifica(not S.svita(v, _presa("snodato_12", "bussola_12_18")).ok and S.svita(v, _presa("estrattore_viti")).ok, "testa arrotondata: solo l'estrattore")
	verifica(S.svita(S.vite("vite_prova"), _presa("dinamo_100", "bussola_12_18")).errore, "la dinamometrica non svita")
	v = S.vite("vite_prova", "", true)
	verifica(is_equal_approx(S.sblocco(v), 60.0 * 1.25 * 1.5), "ruggine: serve di piu'")
	v.spruzzata = true
	verifica(is_equal_approx(S.sblocco(v), 60.0 * 1.25), "lo sbloccante la toglie")
	v = S.vite("vite_prova")
	v.stato = S.FUORI
	verifica(S.avvita(v, _presa("cricchetto_12", "bussola_12_18")).errore and S.avvita(v, _presa("mani")).ok and v.stato == S.IMBOCCATA, "prima le dita")
	verifica(S.avvita(v, _presa("cricchetto_12", "bussola_12_18")).ok and v.stato == S.ACCOSTATA and not S.giusta(v), "poi il cricchetto: accostata, non stretta")
	verifica(S.avvita(v, _presa("dinamo_100", "bussola_12_18", [], "", 60.0)).testo.begins_with("CLIC") and S.giusta(v), "infine la dinamometrica")
	v = S.vite("vite_prova")
	v.stato = S.ACCOSTATA
	v.coppia = 18.0
	verifica(S.avvita(v, _presa("dinamo_200", "bussola_12_18", [], "", 130.0)).errore and v.spezzata and S.giudizio(v) == "spezzata", "piu' del doppio: spezzata")


## Leva tirata col dito, e ordine in croce.
func _a_mano(visore: Node) -> void:
	var l: Lavoro = visore.lavoro
	visore.apri("prova")
	visore.attrezzi.button_pressed = true
	visore.mostra("nuovi")
	verifica(l.fase == "svita" and l.viti.size() == 5, "cinque viti da svitare")
	verifica(not l.premi() and l.messaggio.contains("Mancano 5"), "il passo aspetta le viti")
	l.presa = _presa("snodato_12", "bussola_12_18")
	l.a_mano = true
	l._aggancia(0)
	var giri := 0
	while l.agganciata() and giri < 200:
		l.tira(30.0)
		if absf(l._angolo) >= 100.0:
			l.tira(-200.0)
		giri += 1
	verifica(l.viti[0].fatta and giri < 60, "svitata tirando la leva, %d colpi" % giri)
	l.a_mano = false
	l.fase = "avvita"
	for f: Dictionary in l.viti:
		f.vite.stato = Serraggio.ACCOSTATA
		f.vite.coppia = f.vite.nm * Serraggio.APPENA
		f.fatta = false
	l.presa = _presa("dinamo_100", "bussola_12_18", [], "", 60.0)
	var prima: int = l.errori
	l.lavora(0)
	l.lavora(1)
	verifica(l.errori == prima + 1 and l.messaggio.contains("OPPOSTA"), "stringere quella accanto e' un errore")
	l.ripeti()
	verifica(l.viti.all(func(f: Dictionary) -> bool: return f.fatta) and l.errori == prima + 1, "ripetendo va in croce da solo")
	visore.attrezzi.button_pressed = false
	verifica(not l.attivo and l.viti.is_empty(), "spento: tornano i pulsanti di prima")


# --- il giocatore automatico ----------------------------------------------------------------------------------------

## Fa tutti i passi di una vista con gli attrezzi. Restituisce i problemi.
func gioca(visore: Node, vista: String, variante := "nuovi") -> Array:
	var guai := []
	var l: Lavoro = visore.lavoro
	visore.apri(vista)
	visore.mostra(variante)
	visore.attrezzi.button_pressed = true
	var passi: Array = visore._passi()
	for n in passi.size():
		var p: Array = passi[visore.passo]
		if l.fase in ["svita", "allenta"]:
			guai += _finisci(l, vista, p[1])
		var s := l.speciale(p)
		if s and l.presa.leva != s:
			if l.premi():
				guai.append("%s.%s: va senza %s" % [vista, p[1], s])
			l.prendi(s)
		if not l.premi():
			guai.append("%s.%s: il passo non parte, %s" % [vista, p[1], l.messaggio])
			break
		visore.contenuto.set(p[1], p[2])
		visore.passo = (visore.passo + 1) % passi.size()
		if l.in_sospeso():
			l.dopo_il_movimento()
			if l.viti.is_empty():
				guai.append("%s.%s: nessuna vite da stringere" % [vista, p[1]])
			guai += _finisci(l, vista, p[1])
			l.premi()  # fa scrivere il passo dopo
		else:
			visore._mostra_passo()
	var ancora := l._memoria.values().filter(func(v: Dictionary) -> bool: return v.stato in [Serraggio.TOLTA, Serraggio.FUORI, Serraggio.ALLENTATA])
	if ancora:
		guai.append("%s: %d viti non rimontate" % [vista, ancora.size()])
	for x in l.collaudo():
		if x[1] != "a posto":
			guai.append("%s: %s %s" % [vista, x[0].id, x[1]])
	return guai


func _finisci(l: Lavoro, vista: String, passo: String) -> Array:
	var guai := []
	for i in l.viti.size():
		for giro in 7:
			var f: Dictionary = l.viti[i]
			if f.fatta:
				break
			var buona := {}
			for p in _candidate(l, f):
				if Serraggio.adatta(f.vite, p).testo and f.vite.stato != Serraggio.FUORI:
					continue
				l.presa = p
				if l.accesso(f)[0] == "":
					buona = p
					break
			if buona.is_empty() and f.vite.vecchia and not f.vite.spruzzata:  # arrugginita: il dado da 240 Nm vuole lo sbloccante
				f.vite.spruzzata = true
				continue
			if buona.is_empty():
				guai.append("%s.%s: nessun attrezzo per %s (stato %d, %.1f Nm)" % [vista, passo, f.id, f.vite.stato, f.vite.coppia])
				break
			l.presa = buona
			l.lavora(i)
		if not l.viti[i].fatta:
			guai.append("%s.%s: %s non finita, %s" % [vista, passo, l.viti[i].id, l.messaggio])
			break
	return guai


func _candidate(l: Lavoro, f: Dictionary) -> Array:
	var S := Serraggio
	var c: Array = S.lavori().contrasto.get(f.id, [])
	var altra := "" if c.is_empty() else ("chiave_%d" if c[0] == "esagono" else "brugola_%d") % c[1]
	var out := []
	if l.fase == "avvita" and f.vite.stato == S.FUORI:
		return [_presa("mani")]
	var stringe: bool = l.fase == "avvita" and f.vite.stato == S.ACCOSTATA
	var gradi: bool = stringe and f.vite.coppia >= f.vite.nm * 0.9
	var serve: float = S.sblocco(f.vite) if l.fase != "avvita" else f.vite.nm * 0.3
	for leva in S.attrezzi():
		var a := S.attrezzo(leva)
		if a.famiglia != "leve" or a.get("impulsi", false) or a.has("dinamometrica") != (stringe and not gradi) or gradi and not leva in ["snodato_12", "cricchetto_12"]:
			continue
		if a.has("dinamometrica") and (f.vite.nm < a.dinamometrica[0] or f.vite.nm > a.dinamometrica[1]) or a.coppia_max < serve:
			continue
		for b in S.attrezzi():
			if not S.attrezzo(b).famiglia in ["bussole", "inserti"] or S.attrezzo(b).attacco != a.attacco or S.attrezzo(b).get("impatto", false):
				continue
			var i := Bulloneria.impronta(f.id)
			if S.attrezzo(b).impronta[0] != i[0] or absf(S.attrezzo(b).impronta[1] - i[1]) > 0.1:
				continue
			for x in [[]] + S.attrezzi().keys().filter(func(k: String) -> bool: return S.attrezzo(k).famiglia == "prolunghe" and S.attrezzo(k).attacco == a.attacco and not S.attrezzo(k).has("snodo")).map(func(k: String) -> Array: return [k]):
				out.append(_presa(leva, b, x, "goniometro" if gradi else altra, f.vite.nm))
	for k in S.attrezzi():
		if S.attrezzo(k).famiglia == "chiavi" and S.attrezzo(k).impronta[0] == Bulloneria.impronta(f.id)[0] and absf(S.attrezzo(k).impronta[1] - Bulloneria.impronta(f.id)[1]) < 0.1 and S.attrezzo(k).coppia_max >= serve:
			out.append(_presa(k, "", [], altra))
	return out
