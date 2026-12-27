extends SceneTree
## Base delle prove: conta quelle fatte e quelle sbagliate. Chi eredita scrive `_prove()`.

var errori := 0
var prove := 0


func verifica(ok: bool, nome: String) -> void:
	prove += 1
	if not ok:
		errori += 1
	print("  ok   " if ok else "  ERRORE ", nome)


func _initialize() -> void:
	_vai.call_deferred()


func _vai() -> void:
	await _prove()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _prove() -> void:
	pass


func visore() -> Node:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	return v
