extends Node
## Prima scena del gioco: il Visore piu' l'officina coi clienti. Con argomenti dalla riga di comando (foto.sh) resta il Visore da solo, com'era.

func _ready() -> void:
	var si := OS.get_cmdline_user_args().is_empty() or "--gioco" in OS.get_cmdline_user_args()
	if si:
		var g := Gioco.new()
		g.visore = $Visore
		add_child(g)
		g.apri_menu()
