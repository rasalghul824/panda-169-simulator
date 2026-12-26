extends RefCounted
## Attrezzi e serraggi: le regole una per una, poi ogni vista smontata e rimontata vite per vite come farebbe un giocatore.

var t: Object


func esegui(prove: Object) -> void:
	t = prove
	_regole()


func _ok(si: bool, nome: String) -> void:
	t.verifica(si, "lavoro: " + nome)


func _presa(leva: String, bussola := "", prolunghe := [], altra := "", nm := 20.0) -> Dictionary:
	return {"leva": leva, "bussola": bussola, "prolunghe": prolunghe, "altra": altra, "nm": nm}


func _regole() -> void:
	var S := Serraggio
	var c := S.coppia("bullone_ruota")
	_ok(c == [86.0, "manuale"] and S.coppia("dado_servofreno") == [22.0, "manuale"] and S.coppia("vite_carter") == [8.0, "usuale"], "coppie dalla scheda, o usuali se la scheda tace")
	_ok(S.coppia("vite_sedile", "interni.viti_davanti_tolte")[0] == 24.0 and S.coppia("vite_sedile", "interni.cinture_tolte")[0] == 20.0, "stessa vite, coppia del punto dove sta")
	var v := S.vite("bullone_ruota")
	_ok(S.svita(v, _presa("cricchetto_12")).testo.contains("Manca la bussola") and S.svita(v, _presa("cricchetto_12", "bussola_12_16")).testo.contains("Non entra") and v.danno == 0.0, "senza bussola o piccola: non entra")
	_ok(S.svita(v, _presa("cricchetto_12", "bussola_12_18")).errore and v.danno == 0.4 and S.svita(v, _presa("cricchetto_12", "bussola_12_19")).testo.contains("a vuoto"), "un millimetro di troppo rovina, due girano a vuoto")
	S.svita(v, _presa("cricchetto_12", "bussola_12_18"))
	S.svita(v, _presa("cricchetto_12", "bussola_12_18"))
	_ok(not S.svita(v, _presa("snodato_12", "bussola_12_17")).ok and S.svita(v, _presa("estrattore_viti")).ok, "testa arrotondata: solo l'estrattore")
	v = S.vite("bullone_ruota")
	_ok(not S.svita(v, _presa("cricchetto_38", "bussola_38_17")).ok and S.svita(v, _presa("snodato_12", "bussola_12_17")).ok, "86 Nm: il cricchetto piccolo non la muove")
	_ok(S.svita(v, _presa("avvitatore", "bussola_12_17")).errore and S.svita(v, _presa("avvitatore", "impatto_12_17")).ok, "sull'avvitatore solo la bussola nera")
	_ok(S.svita(v, _presa("dinamo_200", "bussola_12_17")).errore, "la dinamometrica non svita")
	v = S.vite("bullone_ruota", "", true)
	_ok(is_equal_approx(S.sblocco(v), 86.0 * 1.25 * 1.5), "ruggine: serve di piu'")
	v.spruzzata = true
	_ok(is_equal_approx(S.sblocco(v), 86.0 * 1.25), "lo sbloccante la toglie")
	v = S.vite("dado_montante_ant")
	_ok(S.svita(v, _presa("cricchetto_12", "bussola_12_17")).testo.contains("altra mano") and S.svita(v, _presa("cricchetto_12", "bussola_12_17", [], "chiave_15")).ok, "bullone passante: chiave da 15 dall'altra parte")
	_ok(S.svita(S.vite("candela"), _presa("cricchetto_38", "bussola_38_16")).testo.contains("candele") and S.svita(S.vite("candela"), _presa("cricchetto_38", "bussola_candele")).ok, "la candela vuole la sua bussola")
	v = S.vite("raccordo_tubo_freno_ant")
	_ok(S.svita(v, _presa("chiave_11")).errore and S.svita(v, _presa("chiave_raccordi")).ok, "raccordo dei freni: bocca aperta no")
	_ok(S.svita(S.vite("vite_paraurti"), _presa("cricchetto_14", "torx_14_30")).ok and S.svita(S.vite("vite_paraurti"), _presa("cricchetto_14", "torx_14_25")).errore and not S.svita(S.vite("vite_paraurti"), _presa("cricchetto_14", "torx_14_40")).ok, "Torx 30: con la 25 balla, la 40 non entra")
	_ok(S.svita(S.vite("dado_stelo_ant"), _presa("avvitatore", "impatto_12_27", [], "brugola_7")).errore, "dado dello stelo: mai l'avvitatore")
	# montaggio
	v = S.vite("bullone_ruota")
	v.stato = S.FUORI
	_ok(S.avvita(v, _presa("cricchetto_12", "bussola_12_17")).errore and S.avvita(v, _presa("mani")).ok and v.stato == S.IMBOCCATA, "prima le dita")
	_ok(not S.avvita(v, _presa("dinamo_200", "bussola_12_17", [], "", 86.0)).ok and S.avvita(v, _presa("cricchetto_12", "bussola_12_17")).ok and v.stato == S.ACCOSTATA and not S.giusta(v), "poi il cricchetto: accostata non basta")
	_ok(not S.avvita(v, _presa("dinamo_25", "bussola_14_13", [], "", 25.0)).ok and S.avvita(v, _presa("dinamo_200", "bussola_12_17", [], "", 86.0)).testo.begins_with("CLIC") and S.giusta(v) and S.giudizio(v) == "a posto", "clic a 86: a posto")
	_ok(S.avvita(v, _presa("dinamo_200", "bussola_12_17", [], "", 80.0)).errore and v.coppia == 86.0, "un clic piu' basso non dice niente")
	v = S.vite("vite_carter")
	v.stato = S.ACCOSTATA
	v.coppia = 2.4
	_ok(S.avvita(v, _presa("dinamo_25", "bussola_14_10", [], "", 20.0)).errore and v.spezzata and S.giudizio(v) == "spezzata", "20 Nm su una M6: spezzata")
	v = S.vite("vite_testata")
	v.stato = S.ACCOSTATA
	v.coppia = 9.0
	v.angoli = 0
	_ok(not S.avvita(v, _presa("snodato_12", "bussola_12_13", [], "goniometro")).ok and S.avvita(v, _presa("dinamo_100", "bussola_12_13", [], "", 30.0)).ok and not S.giusta(v), "testata: prima 30 Nm")
	S.avvita(v, _presa("snodato_12", "bussola_12_13", [], "goniometro"))
	_ok(v.angoli == 1 and S.giudizio(v) == "mancano i gradi" and S.avvita(v, _presa("snodato_12", "bussola_12_13", [], "goniometro")).ok and S.giusta(v), "poi 90 e 90 gradi")
	S.avvita(v, _presa("snodato_12", "bussola_12_13", [], "goniometro"))
	_ok(v.spezzata, "un terzo giro la spezza")


## Ripetere sulle altre, ordine in croce, leva tirata col dito.
func prove_a_mano(visore: Node) -> void:
	var l: Lavoro = visore.lavoro
	visore.apri("posteriore")
	visore.attrezzi.button_pressed = true
	visore._azione()
	visore.contenuto.freno_a_mano_rilasciato = 1.0
	_ok(l.fase == "svita" and l.viti.size() == 4 and visore.get_node("%Azione").text.contains("4 da svitare"), "quattro bulloni ruota da svitare")
	_ok(not l.premi() and l.messaggio.contains("Mancano 4"), "il passo aspetta le viti")
	l.prendi("bussola_12_17")
	_ok(l.presa.leva == "cricchetto_12", "presa la bussola, arriva il suo cricchetto")
	l.prendi("bussola_38_17")
	l.lavora(0)
	_ok(not l.viti[0].fatta and l.messaggio.contains("leva più lunga"), "il cricchetto non basta: %s" % l.messaggio)
	l.prendi("bussola_12_17")
	l.prendi("snodato_12")
	l.lavora(0)
	_ok(l.viti[0].fatta and l._da_ripetere().size() == 3, "snodato: fatta una, tre da ripetere")
	l.ripeti()
	_ok(l.viti.all(func(f: Dictionary) -> bool: return f.fatta), "le altre in un colpo")
	visore._azione()
	visore.contenuto.bulloni_tolti = 1.0
	while visore._passi()[visore.passo][1] != "bulloni_tolti":
		var p: Array = visore._passi()[visore.passo]
		if l.fase in ["svita", "avvita"]:
			_finisci(l, "posteriore", p[1])
		if l.speciale(p):
			l.prendi(l.speciale(p) if l.presa.leva != l.speciale(p) else "mani")
			l.presa.leva = l.speciale(p)
		l.premi()
		visore.contenuto.set(p[1], p[2])
		visore.passo += 1
		if l.in_sospeso():
			l.dopo_il_movimento()
			_finisci(l, "posteriore", p[1])
			l.premi()
		else:
			visore._mostra_passo()
	l.premi()
	visore.contenuto.bulloni_tolti = 0.0
	visore.passo += 1
	l.dopo_il_movimento()
	_ok(l.fase == "avvita" and l.viti.all(func(f: Dictionary) -> bool: return f.vite.stato == Serraggio.FUORI), "bulloni in mano")
	l.presa = _presa("mani")
	l.lavora(0)
	l.ripeti()
	l.presa = _presa("cricchetto_12", "bussola_12_17")
	l.lavora(0)
	l.ripeti()
	_ok(l.viti.all(func(f: Dictionary) -> bool: return f.vite.stato == Serraggio.ACCOSTATA), "dita, poi cricchetto: tutti accostati")
	l.presa = _presa("dinamo_200", "bussola_12_17", [], "", 86.0)
	var prima: int = l.errori
	l.lavora(0)
	var vicino := 1 if l.viti[0].centro.distance_to(l.viti[1].centro) < l.viti[0].centro.distance_to(l.viti[2].centro) + 0.001 else 2
	l.lavora(vicino)
	_ok(l.errori == prima + 1 and l.messaggio.contains("OPPOSTA"), "stringere quello accanto e' un errore")
	l.ripeti()
	_ok(l.viti.all(func(f: Dictionary) -> bool: return f.fatta) and l.errori == prima + 1, "ripetendo va in croce da solo")
	# leva a mano, sui bulloni appena stretti
	visore.apri("posteriore")
	visore.contenuto.freno_a_mano_rilasciato = 1.0
	visore.passo = 1
	visore._mostra_passo()
	l.presa = _presa("snodato_12", "bussola_12_17")
	l.a_mano = true
	l._aggancia(0)
	_ok(l.agganciata(), "a mano: agganciata")
	var giri := 0
	while l.agganciata() and giri < 200:
		l.tira(30.0)
		if absf(l._angolo) >= 100.0:
			l.tira(-200.0)
		giri += 1
	_ok(l.viti[0].fatta and giri < 60, "svitata tirando la leva, %d colpi" % giri)
	l.fase = "avvita"
	var f: Dictionary = l.viti[1]
	f.vite.stato = Serraggio.ACCOSTATA
	f.vite.coppia = f.vite.nm * Serraggio.APPENA
	l.presa = _presa("dinamo_200", "bussola_12_17", [], "", 86.0)
	l._aggancia(1)
	giri = 0
	while not l.messaggio.begins_with("CLIC") and giri < 100:
		l.tira(-4.0)
		giri += 1
	_ok(f.fatta and absf(f.vite.coppia - 86.0) < 7.0, "a mano fino al clic: %.0f Nm" % f.vite.coppia)
	for i in 8:
		l.tira(-4.0)
	_ok(not f.fatta and Serraggio.giudizio(f.vite).begins_with("troppo stretta"), "tirare oltre il clic la rovina")
	l.a_mano = false
	visore.attrezzi.button_pressed = false
	_ok(not l.attivo and l.viti.is_empty(), "spento: tornano i pulsanti di prima")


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
