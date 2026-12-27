class_name Scanner
extends VBoxContainer
## Lo scanner. L'apparecchio c'e', le centraline dell'auto no: arrivano ai passi 19 e 22. Fino ad allora lo dice, invece di mostrare numeri inventati.

var diagnosi: DiagnosiAuto
var apparecchio := Apparecchio.new("scanner")


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	apparecchio.schermo.draw.connect(_disegna)
	add_child(apparecchio)
	add_child(DiagnosiAuto._testo("Nel gioco non ci sono ancora le centraline di quest'auto. Arrivano al passo 19 (reti di bordo) e al passo 22 (diagnosi).", 17))


func nuovo() -> void:
	aggiorna()


func aggiorna() -> void:
	apparecchio.schermo.queue_redraw()


func _disegna() -> void:
	var s: Control = apparecchio.schermo
	s.draw_rect(Rect2(Vector2.ZERO, s.size), Color("0b1118"))
	var corpo := clampi(int(s.size.y / 16.0), 12, 26)
	var y := s.size.y * 0.42
	for t: String in ["Nessuna centralina", "Passi 19 e 22"]:
		s.draw_string(ThemeDB.fallback_font, Vector2(0, y), t, HORIZONTAL_ALIGNMENT_CENTER, s.size.x, corpo, DiagnosiAuto.TENUE)
		y += corpo * 1.6
