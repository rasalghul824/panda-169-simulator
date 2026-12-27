class_name Salvataggio
extends RefCounted
## Scrive e rilegge la partita. Il file ha una versione e un'impronta: se e' rovinato si torna alla copia di prima, e il file guasto resta da parte.
## Si scrive sempre prima un file nuovo, lo si rilegge, e solo allora prende il posto del vecchio: spegnere il telefono a meta' non perde la partita.

const FILE := "user://officina.json"
const VERSIONE := 1
const GIOCO := "classe_a_180d"


static func _copia(file: String) -> String:
	return file.get_basename() + ".copia.json"


static func _nuovo(file: String) -> String:
	return file.get_basename() + ".nuovo.json"


static func _rovinato(file: String) -> String:
	return file.get_basename() + ".rovinato.json"


static func esiste(file := FILE) -> bool:
	return [file, _nuovo(file), _copia(file)].any(func(f: String) -> bool: return FileAccess.file_exists(f))


## Vero se la partita e' al sicuro sul disco.
static func salva(stato: Dictionary, file := FILE) -> bool:
	var dentro := JSON.stringify(stato, "", true, true)
	var busta := {"gioco": GIOCO, "versione": VERSIONE, "salvato": Time.get_datetime_string_from_system(), "impronta": dentro.md5_text(), "stato": dentro}
	var f := FileAccess.open(_nuovo(file), FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(busta, " "))
	f.flush()
	f.close()
	if _leggi(_nuovo(file)).esito != "ok":  # disco pieno?
		return false
	var c := DirAccess.open(file.get_base_dir())
	if FileAccess.file_exists(file) and _leggi(file).esito == "ok":  # un file rovinato non deve cancellare la copia buona
		c.rename(file, _copia(file))
	elif _leggi(file).esito == "futuro":
		c.rename(file, file.get_basename() + ".versione_%d.json" % _leggi(file).versione)
	return c.rename(_nuovo(file), file) == OK


## {esito, stato, testo}. Esito: "ok", "recuperato" (dalla copia), "vuoto" (mai giocato), "rovinato" (perso tutto), "futuro" (gioco piu' vecchio del file).
static func carica(file := FILE) -> Dictionary:
	if not esiste(file):
		return {"esito": "vuoto", "stato": {}, "testo": ""}
	var primo := _leggi(file)
	if primo.esito == "futuro":
		return {"esito": "futuro", "stato": {}, "testo": "Questa partita è di una versione più nuova del gioco: aggiornalo per riaprirla. Il file non è stato toccato."}
	if primo.esito == "ok":
		return {"esito": "ok", "stato": primo.stato, "testo": ""}
	if primo.esito == "guasto":
		DirAccess.open(file.get_base_dir()).rename(file, _rovinato(file))
	for altro: String in [_nuovo(file), _copia(file)]:
		var r := _leggi(altro)
		if r.esito == "ok":
			return {"esito": "recuperato", "stato": r.stato, "testo": "Il salvataggio era rovinato: ripresa la copia del %s." % String(r.salvato).replace("T", ", ore ").left(-3)}
	return {"esito": "rovinato", "stato": {}, "testo": "Il salvataggio era rovinato e non c'è una copia buona: si ricomincia. Il file guasto è stato messo da parte."}


static func cancella(file := FILE) -> void:
	for f: String in [file, _nuovo(file), _copia(file)]:
		if FileAccess.file_exists(f):
			DirAccess.open(file.get_base_dir()).remove(f)


static func _leggi(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {"esito": "manca"}
	var lettore := JSON.new()  # parse() e non parse_string: un file rovinato non e' un errore del gioco
	var testo := FileAccess.get_file_as_bytes(file).get_string_from_utf8()
	if lettore.parse(testo) != OK or not lettore.data is Dictionary:
		return {"esito": "guasto"}
	var b: Dictionary = lettore.data
	if b.get("gioco") != GIOCO or not b.get("versione") is float or not b.get("stato") is String:
		return {"esito": "guasto"}
	if b.versione > VERSIONE:
		return {"esito": "futuro", "versione": int(b.versione)}
	if b.stato.md5_text() != b.get("impronta") or lettore.parse(b.stato) != OK or not lettore.data is Dictionary:
		return {"esito": "guasto"}
	return {"esito": "ok", "stato": _porta_avanti(lettore.data, int(b.versione)), "salvato": str(b.get("salvato", "")), "versione": int(b.versione)}


## Porta un salvataggio vecchio alla versione di oggi, un gradino alla volta. Cambiando la forma dei dati: alzare VERSIONE e aggiungere qui il gradino.
static func _porta_avanti(stato: Dictionary, versione: int) -> Dictionary:
	for v in range(versione, VERSIONE):
		match v:
			0:
				pass  # la versione 0 non e' mai uscita
	return stato
