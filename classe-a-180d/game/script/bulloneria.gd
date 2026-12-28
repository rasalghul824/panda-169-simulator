class_name Bulloneria
extends RefCounted
## Trova viti e dadi che un passo svita: non c'e' un elenco, si guarda chi gira ed esce lungo il proprio asse mentre il passo si muove.
## Cosi' ogni pezzo aggiunto al gioco si lavora con gli attrezzi senza scrivere altro.

const CAMPIONI := [0.07, 0.17, 0.29, 0.41, 0.53, 0.67, 0.79, 0.91]
## Pezzi che girano ed escono ma non si svitano con una chiave: a mano o con un attrezzo da passo.
const A_MANO := ["filtro_olio", "tappo_benzina", "tappo_vaschetta", "ghiera_pompa"]


static func pezzo_di(n: Node) -> String:
	return n.get_meta("pezzo_di") if n.has_meta("pezzo_di") else n.get_meta("pezzo")[0] if n.has_meta("pezzo") else ""


## {nome: {id, nodi, sede (in `radice`), verso}} delle viti del passo. `montato` e' il valore della proprieta' a viti strette.
## Alla fine la proprieta' torna com'era.
static func del_passo(radice: Node3D, proprieta: String, montato: float, smontato: float) -> Dictionary:
	var prima: Variant = radice.get(proprieta)
	if not (prima is float or prima is int):
		return {}
	var nodi := {}
	for n: Node3D in radice.find_children("*", "Node3D", true, false):
		var id := pezzo_di(n)
		if id != "" and impronta(id):
			nodi[n] = id
	if nodi.is_empty():
		return {}
	radice.set(proprieta, montato)
	var sedi := {}
	for n in nodi:
		if n.is_visible_in_tree() or not n.is_inside_tree():
			sedi[n] = _in(radice, n)
	var trovati := {}
	for k in CAMPIONI:
		radice.set(proprieta, lerpf(montato, smontato, k))
		for n in sedi:
			if trovati.has(n):
				continue
			var d: Transform3D = sedi[n].affine_inverse() * _in(radice, n)
			var su: float = d.origin.y * 1000.0
			var lato := Vector2(d.origin.x, d.origin.z).length() * 1000.0
			var gira := Vector2(d.basis.x.x, d.basis.x.z).angle_to(Vector2.RIGHT)
			if absf(su) > 0.4 and lato < 0.3 and absf(gira) > 0.02 and d.basis.y.normalized().y > 0.999:
				trovati[n] = signf(su)
	radice.set(proprieta, prima)
	# I pezzi con piu' materiali sono piu' nodi nello stesso posto: una vite sola.
	var out := {}
	for n in trovati:
		var s: Transform3D = sedi[n]
		var chiave := "%s %d %d %d" % [nodi[n], roundi(s.origin.x * 1000), roundi(s.origin.y * 1000), roundi(s.origin.z * 1000)]
		if out.has(chiave):
			out[chiave].nodi.append(n)
		else:
			out[chiave] = {"id": nodi[n], "nodi": [n], "sede": s, "verso": trovati[n]}
	return out


static func _in(radice: Node3D, n: Node3D) -> Transform3D:
	var t := n.transform
	var p := n.get_parent()
	while p != radice and p is Node3D:
		t = p.transform * t
		p = p.get_parent()
	return t


static var _impronte := {}


## Che attrezzo vuole: ["esagono", mm], ["brugola", mm], ["torx", T] o ["torx_esterno", E]. Vuoto se non e' una vite.
static func impronta(id: String) -> Array:
	if _impronte.has(id):
		return _impronte[id]
	var r := []
	var p := Parte.carica(id)
	if p and not id in A_MANO and _vite(id):
		var q: Dictionary = p.dati.quote
		if q.has("torx_esterno"):
			r = ["torx_esterno", int(q.torx_esterno.valore)]
		elif q.has("impronta"):
			r = ["torx", int(q.impronta.valore)]
		elif q.has("chiave_esagonale") and not q.has("chiave"):
			r = ["brugola", int(q.chiave_esagonale.valore)]
		elif q.has("chiave"):
			r = ["brugola" if id == "tappo_scatto" else "esagono", int(q.chiave.valore)]
	_impronte[id] = r
	return r


static func _vite(id: String) -> bool:
	for i in ["vite_", "dado_", "bullone_", "tappo_", "candela", "sonda_", "sensore_", "interruttore_", "pressostato", "perno_guida", "raccordo_"]:
		if id.begins_with(i):
			return true
	return false
