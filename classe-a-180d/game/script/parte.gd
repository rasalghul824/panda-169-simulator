class_name Parte
extends RefCounted
## Scheda di un pezzo, letta da res://dati/parti/<id>.json.

var dati: Dictionary


static func carica(id: String) -> Parte:
	var testo := FileAccess.get_file_as_string("res://dati/parti/%s.json" % id)
	var letto: Variant = JSON.parse_string(testo)
	if not letto is Dictionary:
		push_error("Scheda non valida: " + id)
		return null
	var p := Parte.new()
	p.dati = letto
	return p


func quota(nome: String) -> float:
	return dati.quote[nome].valore


## A sinistra si usa lo stesso modello, specchiato da chi lo monta. Fanno eccezione i pezzi con modello_sx.
func modello(variante: String, sinistra := false) -> Node3D:
	var v: Dictionary = dati.varianti[variante]
	var percorso: String = v.get("modello_sx", v.modello) if sinistra else v.modello
	var n: Node3D = (load(percorso) as PackedScene).instantiate()
	n.set_meta("pezzo", [dati.id, variante, percorso.get_file().get_basename()])  # serve a LibreriaMateriali
	return n


## Vero se destra e sinistra sono diverse.
func ha_lato() -> bool:
	return str(dati.get("lato", "")).begins_with("destro")


## Un nodo per ogni materiale del modello, con quel nome: serve quando le parti di un pezzo si muovono tra loro.
static func separa(modello_: Node3D) -> Dictionary:
	var origine := (modello_ if modello_ is MeshInstance3D else modello_.find_children("*", "MeshInstance3D", true, false)[0]) as MeshInstance3D
	var parti := {}
	var facce: Array = origine.mesh.get("_surfaces")  # come stanno in memoria: tengono le versioni semplificate per quando il pezzo e' lontano
	for sup in origine.mesh.get_surface_count():
		var m := ArrayMesh.new()
		m.set("_surfaces", [facce[sup]])
		var n := MeshInstance3D.new()
		n.mesh = m
		n.name = origine.mesh.surface_get_material(sup).resource_name
		if modello_.has_meta("pezzo"):
			n.set_meta("pezzo", modello_.get_meta("pezzo"))  # LibreriaMateriali veste anche le parti separate
			n.set_meta("pezzo_di", modello_.get_meta("pezzo")[0])  # serve a Bulloneria
		parti[String(n.name)] = n
	modello_.free()
	return parti


## Esito del controllo: {esito, testo} e, per i pezzi soggetti a usura, anche {misura}.
func controlla(variante: String) -> Dictionary:
	if dati.has("ispezione"):
		return {"esito": int(dati.ispezione[variante].esito), "testo": dati.ispezione[variante].testo}
	var c: Dictionary = dati.controllo
	var v: Dictionary = dati.varianti[variante]
	var mm: float = v.get("misura", v.get("spessore", 0.0))
	# Il tamburo si allarga consumandosi: ha un massimo, non un minimo. Stessa regola, col segno cambiato.
	var esito := Diagnosi.usura(-mm, -quota(c.quota_nuovo), -quota(c.quota_massima)) if c.has("quota_massima") else Diagnosi.usura(mm, quota(c.quota_nuovo), quota(c.quota_minimo))
	return {"esito": esito, "misura": mm, "testo": c.testi[esito]}


## Quote non ancora verificate su catalogo o pezzo reale.
func da_verificare() -> Array:
	return dati.quote.keys().filter(func(q): return not dati.quote[q].stato in ["catalogo", "misurato"])
