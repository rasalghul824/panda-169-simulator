class_name Smontaggi
extends RefCounted
## Come si arriva a un pezzo: in che vista si smonta e quali passi servono davvero. Nessun elenco scritto a mano: si fa scorrere ogni vista
## e si guarda chi sparisce o si sposta a ogni passo. Il risultato sta in res://dati/smontaggi.json, rifatto da prova_gioco.gd quando cambia qualcosa.
## Se nel gioco c'e' una vista o un pezzo piu' nuovo del file, si studia al momento.

const FILE := "res://dati/smontaggi.json"
const DIMOSTRA := ["spaccato", "dentro", "miscela", "ricircolo"]  ## Passi che fanno solo vedere: trasparenza, manopole.
const MOSSO := 0.015   ## m: meno di cosi' il pezzo e' ancora al suo posto.
const VICINO := 0.003  ## m: due pezzi a meno di cosi' si toccano.
const TANTI := 14      ## Un passo che porta via piu' pezzi diversi di cosi' non serve a togliere uno di loro.
const LUNGO := 120     ## Minuti: una strada piu' lunga, che non nomina mai il pezzo, non e' la sua (il motorino d'avviamento non si cambia smontando il motore).
const PASSO := 2.0     ## Minuti per passo. Stimato.
const VITE := 1.5      ## Minuti per vite. Stimato.

static var _dati := {}


static func dati() -> Dictionary:
	if _dati.is_empty():
		var letto: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
		_dati = letto if letto is Dictionary else {"viste": {}}
	return _dati


## Cambia quando cambiano i passi di una vista.
static func firma(passi: Array) -> String:
	return JSON.stringify(passi.map(func(p: Array) -> Array: return [p[0], p[1], str(p[2])])).md5_text()


## Le viste che si smontano, come le conosce il Visore.
static func viste(visore: Node) -> Array:
	return visore.AUTO.keys()


## {vista, passi (indici: prima si smonta, poi si rimonta), giro (quanti ne servono per averlo in mano), minuti, viti, prima (minuti per portarlo al banco, gia' contati)}. Vuoto se il pezzo non si smonta in nessuna vista.
## `sospetto` aiuta a scegliere il punto quando lo stesso pezzo sta in piu' posti: la lampada della targa, non quella della plafoniera.
static func trova(id: String, sospetto := "", visore: Node = null) -> Dictionary:
	var meglio := _cerca(id, sospetto)
	if visore and (meglio.is_empty() or not _fresca(meglio.vista, visore)) and not _studiato.has(id):
		_studiato[id] = true  # pezzo o vista piu' nuovi del file: una volta sola
		aggiorna(visore)
		meglio = _cerca(id, sospetto)
	return meglio


static var _studiato := {}


static func _cerca(id: String, sospetto: String) -> Dictionary:
	var scelte := []
	for v: String in dati().viste:
		for s: Dictionary in dati().viste[v].passi:
			if id in s.ids and s.ids.size() <= TANTI and (s.minuti <= LUNGO or s.nomi.any(func(n: String) -> bool: return _parla(n, id.split("_")))):
				scelte.append([v, s])
	if scelte.is_empty():
		return {}
	var parole := Array(sospetto.split("_")).filter(func(x: String) -> bool: return not x in id.split("_"))
	var casa: String = dati().get("case", {}).get(Parte.carica(id).dati.gruppo, "")
	var si_svita := not Bulloneria.impronta(id).is_empty()
	var voto := func(x: Array) -> Array:
		var qui := [0 if _parla(x[1].passo, parole) else 1, 0 if _parla(x[1].passo, id.split("_")) else 1]
		if si_svita:  # sensori e candele: si svitano da soli, vince la strada corta
			return [qui[0], x[1].minuti, x[1].ids.size(), 0, 0]
		return qui + [0 if x[0] == casa else 1, x[1].ids.size(), x[1].minuti]
	scelte.sort_custom(func(a: Array, b: Array) -> bool: return voto.call(a) < voto.call(b))
	var s: Dictionary = scelte[0][1]
	return {"vista": scelte[0][0], "passi": s.passi.map(func(x: Variant) -> int: return int(x)), "giro": int(s.giro), "minuti": int(s.minuti) + _prima(scelte[0][0]), "viti": int(s.viti), "prima": _prima(scelte[0][0])}


## Minuti per portare al banco il gruppo di questa vista e poi rimetterlo sull'auto. 0 = si lavora gia' sull'auto.
static func _prima(vista: String) -> int:
	var p: Array = Serraggio.lavori().get("prima", {}).get(vista, [])
	if p.is_empty() or not dati().viste.has(p[0]):
		return 0
	for s: Dictionary in dati().viste[p[0]].passi:
		if s.passo == p[1]:
			return int(s.minuti)
	return 0


## Vero se il nome di un passo parla di una di queste parole: "sensori_staccati" e "sensore", "valvole_tolte" e "valvola".
static func _parla(passo: String, parole: Array) -> bool:
	return Array(passo.split("_")).any(func(a: String) -> bool:
		return parole.any(func(b: String) -> bool: return b.length() > 3 and a.length() > 3 and a.left(maxi(4, b.length() - 1)) == b.left(maxi(4, b.length() - 1))))


static func _passi_di(vista: String, visore: Node) -> Array:
	var prima: String = visore.vista
	visore.vista = vista
	var p: Array = visore._passi() if prima == vista or not visore.AUTO.has(vista) else Catalogo.passi(vista)
	visore.vista = prima
	return p


static func _fresca(vista: String, visore: Node) -> bool:
	return dati().viste.get(vista, {}).get("firma", "") == firma(_passi_di(vista, visore))


## Ristudia le viste nuove o cambiate. Restituisce quali. `tutte` le rifa' comunque.
static func aggiorna(visore: Node, tutte := false) -> Array:
	var rifatte := []
	var esistono := viste(visore).filter(func(v: String) -> bool:
		return not v in Catalogo.FOGLI and not _passi_di(v, visore).is_empty())
	for v: String in dati().viste.keys():
		if not v in esistono:
			dati().viste.erase(v)
	for v: String in esistono:
		if tutte or not _fresca(v, visore):
			dati().viste[v] = studia(visore, v)
			rifatte.append(v)
	if rifatte:
		_case()
	return rifatte


## La vista di casa di ogni gruppo: quella dove i suoi pezzi si tolgono uno per uno.
static func _case() -> void:
	var gruppi := {}
	var conto := {}
	for v: String in dati().viste:
		for s: Dictionary in dati().viste[v].passi:
			for id: String in s.ids:
				if not gruppi.has(id):
					gruppi[id] = Parte.carica(id).dati.gruppo
				if s.ids.size() <= TANTI:
					var g: Dictionary = conto.get_or_add(gruppi[id], {})
					g[v] = g.get(v, 0.0) + 1.0 / s.ids.size()
	var case := {}
	for g: String in conto:
		case[g] = conto[g].keys().reduce(func(a: String, b: String) -> String: return b if conto[g][b] > conto[g][a] else a)
	dati()["case"] = case


## Smonta la vista passo per passo, senza animazioni, e per ogni passo segna chi toglie e quali altri servono prima.
static func studia(visore: Node, vista: String) -> Dictionary:
	visore.apri(vista)
	visore.mostra("nuovi")
	var c: Node3D = visore.contenuto
	var passi: Array = visore._passi()
	var nodi := []
	for n: Node3D in c.find_children("*", "Node3D", true, false):
		if Bulloneria.pezzo_di(n) != "":
			nodi.append(n)
	var andata := {}   # indice -> {ritorno, ids, nodi, scatole, viti, sparisce}
	var inizio := {}
	for i in passi.size():
		var p: Array = passi[i]
		if not p[2] is float or p[1] in DIMOSTRA or p[2] > 1.0:
			continue
		if not inizio.has(p[1]):
			inizio[p[1]] = c.get(p[1])
		var valori: Array = passi.filter(func(q: Array) -> bool: return q[1] == p[1]).map(func(q: Array) -> Variant: return q[2])
		if valori.size() != 2 or not inizio[p[1]] is float or p[2] == inizio[p[1]] or valori[1] != inizio[p[1]]:
			c.set(p[1], p[2])  # si muove e basta: volante, chiave, litri
			continue
		var viti := Bulloneria.del_passo(c, p[1], inizio[p[1]], p[2])
		var prima := _stato(c, nodi)
		c.set(p[1], p[2])
		var dopo := _stato(c, nodi)
		var ids := {}
		var presi := {}
		var scatole := []
		var sparisce := false
		for n in nodi:
			if prima[n][0] != dopo[n][0]:
				presi[n] = true
			if prima[n][0] and (not dopo[n][0] or _lontano(prima[n], dopo[n]) > MOSSO):
				presi[n] = true
				sparisce = sparisce or not dopo[n][0]
				ids[Bulloneria.pezzo_di(n)] = true
				scatole.append(_scatola(c, n, prima[n][1]))
		var ritorno := -1
		for j in range(i + 1, passi.size()):
			if passi[j][1] == p[1]:
				ritorno = j
		andata[i] = {"ritorno": ritorno, "ids": ids.keys(), "nodi": presi, "scatole": scatole, "viti": viti.size(), "sparisce": sparisce}
	for i in andata.keys():  # prove che si fanno e si disfano subito, a meta' lavoro: premi il pedale, metti la retro
		var a: Dictionary = andata[i]
		if not a.sparisce and a.viti == 0 and andata.keys().any(func(j: int) -> bool: return j > a.ritorno) and not andata.keys().any(func(j: int) -> bool: return j > i and j < a.ritorno):
			andata.erase(i)
	var fuori := []
	for k in andata:
		if passi[k][1] == "a_terra" or andata[k].ids.is_empty():
			continue
		var servono := _servono(andata, k, passi, vista)
		var ordine: Array = servono + _ritorni(andata, servono)
		var viti := 0
		for i in servono:
			viti += andata[i].viti
		fuori.append({"passo": passi[k][1], "nomi": servono.map(func(i: int) -> String: return passi[i][1]), "ids": andata[k].ids, "passi": ordine, "giro": servono.size(), "viti": viti, "minuti": maxi(6, ceili((ordine.size() * PASSO + viti * 2 * VITE) / 6.0) * 6)})
	return {"firma": firma(passi), "passi": fuori}


## Indietro dal passo che interessa: serve chi ha gia' spostato gli stessi pezzi, e chi tocca o copre qualcosa che si deve muovere.
static func _servono(andata: Dictionary, k: int, passi: Array, vista: String) -> Array:
	var detti: Dictionary = Serraggio.lavori().get("servono", {}).get(vista, {})
	if detti.has(passi[k][1]):
		return andata.keys().filter(func(i: int) -> bool: return i == k or i < k and passi[i][1] in detti[passi[k][1]])
	var servono := [k]
	var scatole: Array = andata[k].scatole.duplicate()
	var nodi: Dictionary = andata[k].nodi.duplicate()
	var prima: Array = andata.keys().filter(func(i: int) -> bool: return i < k)
	prima.reverse()
	var senza: Array = Serraggio.lavori().non_serve.get(vista, {}).get(passi[k][1], [])  # si puo' fare anche senza: le scatole sono prudenti
	for i: int in prima:
		var a: Dictionary = andata[i]
		if passi[i][1] in senza:
			continue
		if passi[i][1] == "a_terra":
			servono.append(i)
		elif a.nodi.keys().any(func(n: Node) -> bool: return nodi.has(n)) or a.scatole.any(func(x: AABB) -> bool: return scatole.any(func(y: AABB) -> bool: return x.intersects(y))):
			servono.append(i)
			scatole.append_array(a.scatole)
			nodi.merge(a.nodi)
	var nomi := servono.map(func(i: int) -> String: return passi[i][1])
	var allenta: Dictionary = Serraggio.lavori().allenta.get(vista, {})
	for i: int in prima:  # il dado che si allenta a terra, prima di alzare
		if not i in servono and allenta.get(passi[i][1], []).any(func(q: String) -> bool: return q in nomi):
			servono.append(i)
	servono.sort()
	return servono


static func _ritorni(andata: Dictionary, servono: Array) -> Array:
	var r := servono.map(func(i: int) -> int: return andata[i].ritorno)
	r.sort()
	return r


## Per ogni pezzo: si vede?, dov'e', e dove stanno le ossa di tubi e cavi che si piegano.
static func _stato(c: Node3D, nodi: Array) -> Dictionary:
	var d := {}
	for n: Node3D in nodi:
		var ossa := []
		for s: Skeleton3D in n.find_children("*", "Skeleton3D", true, false) + ([n.get_parent()] if n.get_parent() is Skeleton3D else []):
			for i in s.get_bone_count():
				ossa.append(s.get_bone_global_pose(i).origin)
		d[n] = [n.is_visible_in_tree(), Bulloneria._in(c, n), ossa]
	return d


static func _lontano(a: Array, b: Array) -> float:
	var l: float = a[1].origin.distance_to(b[1].origin)
	for i in mini(a[2].size(), b[2].size()):
		l = maxf(l, a[2][i].distance_to(b[2][i]))
	return l


static func _scatola(c: Node3D, n: Node3D, dove: Transform3D) -> AABB:
	var tutta := AABB()
	var primo := true
	for m: MeshInstance3D in Montaggio.mesh_di(n):
		if m.mesh == null:
			continue
		var a := dove * (AABB(m.get_aabb()) if m == n else Bulloneria._in(n, m) * m.get_aabb())
		tutta = a if primo else tutta.merge(a)
		primo = false
	return tutta.grow(VICINO)
