class_name DisegnoTeoria
extends Control
## I disegni che si muovono di «Come funziona»: uno per tipo, in un foglio di 1000 x 600 che si adatta allo schermo.
## Sono schemi, non modelli: contano i conti, che stanno in funzioni a parte e hanno le loro prove (test/esegui_test.gd).
## Quote e rapporti dalle schede dei pezzi con `q`; quelli stimati li dice la pagina.
## Per ora: corrente, rele, sospensione, antibloccaggio, stazionamento. Motore diesel, cambio e il resto si disegnano al passo 24.

const FOGLIO := Vector2(1000, 600)
const FERRO := Color("8fa3b5")
const FERRO_SCURO := Color("46545f")
const FONDO := Color("141b23")
const TESTO := Color("eef2f6")
const TENUE := Color("a9b8c6")
const ARANCIO := Color("ffb340")
const VERDE := Color("6fcf97")
const ROSSO := Color("ff8a80")
const ARIA := Color("6db8ff")
const BENZINA := Color("ffc861")
const FUOCO := Color("ff7038")
const FUMO := Color("a89a90")
const OLIO := Color("d7a23c")
const FREDDA := Color("4f9dff")
const CALDA := Color("ff5a4a")
const CORRENTE := Color("ffe066")
const G := 9.81

var tipo := ""
var par := {}
var va := true
var lento := 1.0
var fase := 0.0           ## Secondi, o gradi di manovella per il motore.
var _corre := 0.0         ## Strada fatta dai pallini della corrente e dell'acqua.
var _sosp := [0.0, 0.0]   ## Altezza e velocita' della scocca.
var _traccia := PackedVector2Array()
var _giro := [0.0, 0.0]   ## Angoli di due cose che girano.
var _vel := 0.0
var _abs := {}
var _abs_di := []


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func mostra(quale: String, valori: Dictionary) -> void:
	if quale != tipo:
		fase = 0.0
		_corre = 0.0
		_sosp = [0.0, 0.0]
		_traccia.clear()
		_giro = [0.0, 0.0]
		_vel = 0.0
	tipo = quale
	par = valori.duplicate()
	queue_redraw()


func v(nome: String, se_manca := 0.0) -> float:
	return float(par.get(nome, se_manca))


# --- i conti --------------------------------------------------------------------------------------------------------

static func q(pezzo: String, quota: String) -> float:
	return Parte.carica(pezzo).quota(quota)


## Aderenza della gomma secondo quanto striscia: 0 = rotola, 1 = bloccata. Cresce fino a circa il 15 per cento, poi cala.
static func aderenza(striscio: float, fondo: float) -> float:
	return fondo * sin(1.5 * atan(10.0 * striscio))


## Una frenata a fondo da 80 all'ora: [[t, auto, ruota, pressione]...], metri. L'ABS molla quando la ruota sta per bloccarsi.
static func frena(con_abs: bool, fondo: float) -> Dictionary:
	var dt := 0.0005
	var auto := 80.0 / 3.6
	var ruota := auto
	var p := 0.0
	var metri := 0.0
	var righe := []
	var molla := false
	var t := 0.0
	var i := 0
	while auto > 0.3 and t < 30.0:
		var s := clampf(1.0 - ruota / auto, 0.0, 1.0)
		var mu := aderenza(s, fondo)
		if con_abs and auto > 1.5:
			molla = s > 0.22
			p = clampf(p + (-60.0 if molla else 25.0 if s < 0.14 else 0.0) * dt, 0.0, 14.0)
		else:
			p = minf(p + 60.0 * dt, 14.0)
		auto -= mu * G * dt
		ruota = clampf(ruota + (mu * G - p) / 0.06 * dt, 0.0, auto)
		metri += auto * dt
		t += dt
		if i % 40 == 0:
			righe.append([t, auto * 3.6, ruota * 3.6, p / 14.0])
		i += 1
	return {"righe": righe, "metri": metri, "tempo": t}


## Un passo della scocca appoggiata su molla e ammortizzatore: 1,3 oscillazioni al secondo. `smorza` 0 = scarico, 0,3 = buono.
static func dondola(alto: float, vel: float, strada: float, smorza: float, dt: float) -> Array:
	var w := TAU * 1.3
	var a := -w * w * (alto - strada) - 2.0 * smorza * w * vel
	vel += a * dt
	return [alto + vel * dt, vel]


# --- il tempo che passa ---------------------------------------------------------------------------------------------

func _process(d: float) -> void:
	if visible and va and tipo:
		avanza(minf(d, 0.05) * lento)


func avanza(d: float) -> void:
	match tipo:
		"corrente":
			_corre += d * minf(v("volt", 12.0) / v("ohm", 6.0), 12.0) * 14.0 if not _saltato() else 0.0
			fase += d
		"antibloccaggio":
			fase = fposmod(fase + d, _prova_abs().tempo + 1.5)
		"sospensione":
			for i in 5:
				_sosp = dondola(_sosp[0], _sosp[1], _strada(fase), v("smorza", 0.3), d / 5.0)
				fase += d / 5.0
			_traccia.append(Vector2(fase, _sosp[0]))
			while _traccia.size() > 2 and _traccia[0].x < fase - 4.0:
				_traccia.remove_at(0)
		_:
			fase += d
			_corre += d * 80.0
	queue_redraw()


func _saltato() -> bool:
	return v("volt", 12.0) / v("ohm", 6.0) > 10.0


func _prova_abs() -> Dictionary:
	var chi := [v("abs", 1.0) >= 0.5, v("fondo", 1.0)]
	if _abs_di != chi:
		_abs_di = chi
		_abs = frena(chi[0], chi[1])
	return _abs


## La strada sotto la ruota: un dosso ogni quattro secondi.
static func _strada(t: float) -> float:
	var x := fposmod(t, 4.0)
	return 60.0 * pow(sin(PI * (x - 1.0) / 0.35), 2.0) if x > 1.0 and x < 1.35 else 0.0


# --- la matita ------------------------------------------------------------------------------------------------------

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), FONDO)
	if tipo == "":
		return
	var k := minf(size.x / FOGLIO.x, size.y / FOGLIO.y)
	draw_set_transform((size - FOGLIO * k) / 2.0, 0.0, Vector2(k, k))
	call("_" + tipo)


func _scrivi(p: Vector2, t: String, corpo := 22, colore := TESTO, centro := false) -> void:
	var f := get_theme_default_font()
	var riga := p.y
	for r in t.split("\n"):
		var x := p.x - (f.get_string_size(r, HORIZONTAL_ALIGNMENT_LEFT, -1, corpo).x / 2.0 if centro else 0.0)
		draw_string(f, Vector2(x, riga), r, HORIZONTAL_ALIGNMENT_LEFT, -1, corpo, colore)
		riga += corpo * 1.25


func _riga(a: Vector2, b: Vector2, colore := FERRO, largo := 4.0) -> void:
	draw_line(a, b, colore, largo, true)


func _spezzata(p: Array, colore := FERRO, largo := 4.0) -> void:
	draw_polyline(PackedVector2Array(p), colore, largo, true)


func _pieno(p: Array, colore: Color, orlo := Color.TRANSPARENT) -> void:
	draw_colored_polygon(PackedVector2Array(p), colore)
	if orlo.a > 0.0:
		_spezzata(p + [p[0]], orlo, 3.0)


func _scatola(r: Rect2, colore: Color, orlo := FERRO, largo := 3.0) -> void:
	draw_rect(r, colore)
	if orlo.a > 0.0:
		draw_rect(r, orlo, false, largo)


func _cerchio(c: Vector2, r: float, colore: Color, orlo := Color.TRANSPARENT, largo := 4.0) -> void:
	draw_circle(c, r, colore, true, -1.0, true)
	if orlo.a > 0.0:
		draw_arc(c, r, 0.0, TAU, 48, orlo, largo, true)


func _freccia(a: Vector2, b: Vector2, colore := ARANCIO, largo := 5.0) -> void:
	var u := (b - a).normalized()
	var n := Vector2(-u.y, u.x)
	var testa := largo * 3.2
	_riga(a, b - u * testa * 0.8, colore, largo)
	_pieno([b, b - u * testa + n * testa * 0.55, b - u * testa - n * testa * 0.55], colore)


## Pallini che camminano su una spezzata, uno ogni `ogni`.
func _pallini(p: Array, strada: float, colore: Color, r := 5.0, ogni := 34.0) -> void:
	var lunga := 0.0
	for i in p.size() - 1:
		lunga += p[i].distance_to(p[i + 1])
	var s := fposmod(strada, ogni)
	while s < lunga:
		var resta := s
		for i in p.size() - 1:
			var l: float = p[i].distance_to(p[i + 1])
			if resta <= l:
				draw_circle(p[i].lerp(p[i + 1], resta / l), r, colore, true, -1.0, true)
				break
			resta -= l
		s += ogni


## Un quadrante con la lancetta: `t` da 0 a 1.
func _lancetta(c: Vector2, r: float, t: float, nome: String, dice: String, colore := ARANCIO) -> void:
	_cerchio(c, r, Color("0d1218"), FERRO_SCURO, 4.0)
	draw_arc(c, r * 0.82, PI * 0.75, PI * 2.25, 40, Color(FERRO, 0.4), 5.0, true)
	draw_arc(c, r * 0.82, PI * 0.75, lerpf(PI * 0.75, PI * 2.25, clampf(t, 0.005, 1.0)), 40, colore, 7.0, true)
	var a := lerpf(PI * 0.75, PI * 2.25, clampf(t, 0.0, 1.0))
	_riga(c, c + Vector2(cos(a), sin(a)) * r * 0.7, TESTO, 3.0)
	_scrivi(c + Vector2(0, r * 0.62), dice, 22, TESTO, true)
	_scrivi(c + Vector2(0, r + 26), nome, 20, TENUE, true)


static func _num(x: float, cifre := 0) -> String:
	return Paziente.virgola(x, cifre)




# --- freni ----------------------------------------------------------------------------------------------------------

func _antibloccaggio() -> void:
	var r := _prova_abs()
	var acceso: bool = _abs_di[0]
	var righe: Array = r.righe
	var i := clampi(int(fase / 0.02), 0, righe.size() - 1)
	var ora: Array = righe[i]
	var bloccata: bool = ora[1] > 8.0 and ora[2] < 1.0
	# ruota
	var c := Vector2(170, 210)
	var metri := 0.0
	for j in i:
		metri += righe[j][2] / 3.6 * 0.02
	_cerchio(c, 118, Color("1b1f24"), FERRO_SCURO, 6.0)
	_cerchio(c, 76, FERRO_SCURO, FERRO)
	for j in 5:
		var b := metri / 0.289 + TAU * j / 5.0
		_riga(c, c + Vector2(cos(b), sin(b)) * 72, FERRO, 9.0)
	_cerchio(c, 34, Color("22303d"), VERDE, 3.0)
	_riga(Vector2(20, 332), Vector2(340, 332), FERRO, 5.0)
	if bloccata:
		for j in 4:
			_riga(Vector2(60 + j * 14, 326 - j * 5), Vector2(30 + j * 6, 318 - j * 14), FUMO, 3.0)
	_scrivi(Vector2(170, 368), "BLOCCATA: striscia" if bloccata else "gira ancora", 24, ROSSO if bloccata else VERDE, true)
	_scrivi(Vector2(170, 400), "sterzo: %s" % ("non risponde" if bloccata else "risponde"), 22, ROSSO if bloccata else VERDE, true)
	# valvole del gruppo
	var molla: bool = acceso and i > 0 and ora[3] < righe[i - 1][3] - 0.001
	_scatola(Rect2(40, 430, 260, 110), Color("22303d"), ARANCIO if acceso else FERRO_SCURO)
	_scrivi(Vector2(170, 460), "Gruppo ABS" if acceso else "Gruppo ABS spento", 21, TESTO if acceso else TENUE, true)
	_scrivi(Vector2(170, 494), ("molla" if molla else "preme") if acceso else "passa tutto", 24, (ARIA if molla else ARANCIO) if acceso else TENUE, true)
	draw_rect(Rect2(60, 512, 220 * ora[3], 14), ARANCIO)
	draw_rect(Rect2(60, 512, 220, 14), FERRO, false, 2.0)
	# grafico
	var o := Vector2(400, 430)
	var tutto := maxf(r.tempo, 3.0)
	_scrivi(Vector2(400, 48), "Velocità dell'auto", 22, TESTO)
	_scrivi(Vector2(640, 48), "Velocità della ruota", 22, ARANCIO)
	_riga(o, o + Vector2(560, 0), FERRO_SCURO, 3.0)
	_riga(o, o - Vector2(0, 350), FERRO_SCURO, 3.0)
	for n in [20, 40, 60, 80]:
		_scrivi(Vector2(352, o.y - n * 4.2 + 7), str(n), 19, TENUE)
		_riga(Vector2(400, o.y - n * 4.2), Vector2(960, o.y - n * 4.2), Color(FERRO_SCURO, 0.4), 1.0)
	for w: Array in [[2, ARANCIO, 3.0], [1, TESTO, 4.0]]:
		var p := PackedVector2Array()
		for j in i + 1:
			p.append(Vector2(o.x + righe[j][0] / tutto * 555.0, o.y - righe[j][w[0]] * 4.2))
		if p.size() > 1:
			draw_polyline(p, w[1], w[2], true)
	_scrivi(Vector2(400, 470), "secondi: %s" % _num(ora[0], 1), 21, TENUE)
	if i == righe.size() - 1:
		_scrivi(Vector2(400, 520), "Ferma in %s metri, %s ABS" % [_num(r.metri), "con" if acceso else "senza"], 27, VERDE if acceso else ROSSO)



func _ruota_dentata(c: Vector2, r: float, denti: int, giro: float, colore: Color) -> void:
	var p := PackedVector2Array()
	for i in denti:
		for k: Array in [[-0.30, -4.5], [-0.16, 4.5], [0.16, 4.5], [0.30, -4.5]]:
			var a: float = giro + TAU * (i + k[0]) / denti
			p.append(c + Vector2(cos(a), sin(a)) * (r + k[1]))
	draw_colored_polygon(p, colore)
	p.append(p[0])
	draw_polyline(p, FERRO, 2.0, true)
	_cerchio(c, r * 0.28, Color("0d1218"), FERRO)
	_riga(c + Vector2(cos(giro), sin(giro)) * r * 0.32, c + Vector2(cos(giro), sin(giro)) * r * 0.85, ARANCIO, 5.0)


# --- sospensione ----------------------------------------------------------------------------------------------------

func _sospensione() -> void:
	var smorza := v("smorza", 0.3)
	var strada := _strada(fase)
	var alto: float = _sosp[0]
	# strada che scorre
	var p := PackedVector2Array()
	for i in 101:
		var x := i * 3.8
		p.append(Vector2(20 + x, 540 - _strada(fase + (x - 180.0) / 380.0)))
	draw_polyline(p, FERRO, 6.0, true)
	var ruota := Vector2(200, 462 - strada)
	_cerchio(ruota, 74, Color("1b1f24"), FERRO_SCURO, 5.0)
	_cerchio(ruota, 44, FERRO_SCURO, FERRO)
	var scocca := 210.0 - alto * 1.2
	# ammortizzatore dentro la molla
	_riga(Vector2(200, ruota.y - 20), Vector2(200, ruota.y - 120), FERRO, 26.0)
	_riga(Vector2(200, ruota.y - 100), Vector2(200, scocca), TESTO, 9.0)
	var molla := PackedVector2Array()
	var sotto := ruota.y - 96.0
	for i in 91:
		var t := i / 90.0
		molla.append(Vector2(200 + 46.0 * sin(t * TAU * 3.5), lerpf(sotto, scocca, t)))
	draw_polyline(molla, ARANCIO, 7.0, true)
	_pieno([Vector2(60, scocca), Vector2(360, scocca), Vector2(360, scocca - 60), Vector2(300, scocca - 110), Vector2(130, scocca - 110), Vector2(60, scocca - 60)], Color("3b6ea5"), FERRO)
	_scrivi(Vector2(210, scocca - 45), "Auto", 26, TESTO, true)
	_scrivi(Vector2(262, 320), "Molla: regge", 21, ARANCIO)
	_scrivi(Vector2(262, 348), "Ammortizzatore: frena", 21, TESTO)
	# traccia
	var o := Vector2(500, 300)
	_scrivi(Vector2(500, 110), "Quanto balla la scocca", 23)
	_riga(o, o + Vector2(460, 0), FERRO_SCURO, 2.0)
	var d := PackedVector2Array()
	for t in _traccia:
		d.append(Vector2(o.x + 460.0 - (fase - t.x) / 4.0 * 460.0, clampf(o.y - t.y * 1.6, 130.0, 470.0)))
	if d.size() > 1:
		draw_polyline(d, ARIA, 4.0, true)
	var dice := "Scarico: rimbalza a lungo" if smorza < 0.12 else "Buono: un colpo e si ferma" if smorza < 0.6 else "Troppo duro: ogni buca arriva in cabina"
	_scrivi(Vector2(500, 530), dice, 25, ROSSO if smorza < 0.12 else VERDE if smorza < 0.6 else ARANCIO)


## Il freno di stazionamento: quanto e' avanzata la madrevite (mm) e quanto spinge (0-1). Corsa a vuoto e rigidezza sono di esempio.
const A_VUOTO := 4.5  ## mm
static func stringe(giri: float, passo: float) -> Dictionary:
	var corsa := giri * passo
	var spinge := clampf((corsa - A_VUOTO) / 3.0, 0.0, 1.0)
	return {"corsa": minf(corsa, A_VUOTO), "spinge": spinge}


func _stazionamento() -> void:
	var giri := v("giri")
	var s := stringe(giri, q("alberino_freno_post", "passo_vite"))
	var k := 6.4  # punti per mm
	var asse := 300.0
	var avanza: float = s.corsa * k
	var spinge: float = s.spinge
	var ghisa := Color("3a4550")
	var c := 4.0 * clampf(spinge * 10.0, 0.0, 1.0)  # le pastiglie toccano il disco
	# pinza: dorso, cilindro, ponte e dita
	_pieno([Vector2(270, 175), Vector2(560, 175), Vector2(560, 120), Vector2(850, 120), Vector2(850, 440), Vector2(790 - c, 440), Vector2(790 - c, 170), Vector2(600, 170), Vector2(600, 215), Vector2(330, 215), Vector2(330, 385), Vector2(600, 385), Vector2(600, 425), Vector2(270, 425)], ghisa, FERRO)
	draw_rect(Rect2(330, 217, 270, 166), Color(OLIO, 0.16))
	# disco e pastiglie
	draw_rect(Rect2(690, 185, 46, 385), FERRO)
	_scrivi(Vector2(713, 594), "Disco", 21, TENUE, true)
	for x: float in [650.0 + c, 740.0 - c]:
		draw_rect(Rect2(x, 205, 36, 190), Color("a8743a"))
	draw_rect(Rect2(640 + c, 200, 11, 200), FERRO_SCURO)
	draw_rect(Rect2(776 - c, 200, 11, 200), FERRO_SCURO)
	# pistoncino, a tazza
	_pieno([Vector2(400, 220), Vector2(638 + c, 220), Vector2(638 + c, 380), Vector2(400, 380), Vector2(400, 358), Vector2(584, 358), Vector2(584, 242), Vector2(400, 242)], Color("9fb0bf"), TESTO)
	# alberino e madrevite
	draw_rect(Rect2(215, asse - 13, 355, 26), Color("c9d3dc"))
	for i in 32:
		var x := 345.0 + i * 7.0
		_riga(Vector2(x, asse - 13), Vector2(x + 4 * cos(giri * TAU), asse + 13), FERRO_SCURO, 2.0)
	var m := 414.0 + avanza
	_scatola(Rect2(m, asse - 44, 140, 31), ARANCIO, FONDO)
	_scatola(Rect2(m, asse + 13, 140, 31), ARANCIO, FONDO)
	# motorino con la sua ruota
	_scatola(Rect2(70, 170, 150, 260), Color("1c242c"), FERRO)
	_ruota_dentata(Vector2(145, asse), 56, 14, giri * TAU, ARANCIO if giri > 0.0 else FERRO)
	_scrivi(Vector2(145, 462), "Motorino", 22, TESTO, true)
	_scrivi(Vector2(145, 488), "%s giri" % _num(giri, 1), 21, ARANCIO, true)
	_scrivi(Vector2(455, 462), "Madrevite", 22, ARANCIO, true)
	_scrivi(Vector2(455, 488), "tocca il pistoncino" if s.corsa >= A_VUOTO else "avanti di %s mm" % _num(s.corsa, 1), 21, TESTO, true)
	_scrivi(Vector2(470, 100), "Pistoncino", 22, TENUE, true)
	_riga(Vector2(470, 108), Vector2(470, 222), Color(TENUE, 0.6), 2.0)
	if spinge > 0.0:
		_freccia(Vector2(596, asse), Vector2(630 + 14 * spinge, asse), ROSSO, 5.0 + 9.0 * spinge)
		_freccia(Vector2(846, asse), Vector2(806 - 14 * spinge, asse), ROSSO, 5.0 + 9.0 * spinge)
	_lancetta(Vector2(925, 230), 58, spinge, "Spinta", "forte" if spinge > 0.75 else "poca" if spinge > 0.0 else "zero", ROSSO if spinge > 0.75 else ARANCIO)
	_scrivi(Vector2(925, 400), "TIRATO" if spinge > 0.75 else "APERTO" if spinge == 0.0 else "STRINGE", 24, ROSSO if spinge > 0.75 else VERDE if spinge == 0.0 else ARANCIO, true)


# --- corrente -------------------------------------------------------------------------------------------------------

func _batteria(c: Vector2) -> void:
	_scatola(Rect2(c.x - 60, c.y - 55, 120, 110), Color("22303d"))
	draw_rect(Rect2(c.x - 42, c.y - 68, 22, 14), ROSSO)
	draw_rect(Rect2(c.x + 20, c.y - 68, 22, 14), FERRO)
	_scrivi(c + Vector2(-31, -20), "+", 30, ROSSO, true)
	_scrivi(c + Vector2(31, -20), "−", 30, FERRO, true)


func _corrente() -> void:
	var volt := v("volt", 12.0)
	var ohm := v("ohm", 6.0)
	var saltato := _saltato()
	var amp := 0.0 if saltato else volt / ohm
	var giro := [Vector2(160, 262), Vector2(160, 110), Vector2(740, 110), Vector2(740, 470), Vector2(222, 470), Vector2(222, 262)]
	_spezzata(giro, Color(CORRENTE, 0.25 + 0.05 * amp) if amp > 0.0 else FERRO_SCURO, 9.0)
	if amp > 0.0:
		_pallini(giro, _corre, CORRENTE, 7.0, 42.0)
	_batteria(Vector2(191, 320))
	_scrivi(Vector2(191, 352), "%s V" % _num(volt, 1), 26, TESTO, true)
	# fusibile
	_scatola(Rect2(330, 88, 110, 44), Color("0d1218"), ROSSO if saltato else FERRO)
	if saltato:
		_riga(Vector2(334, 110), Vector2(372, 104), ROSSO, 4.0)
		_riga(Vector2(400, 116), Vector2(436, 110), ROSSO, 4.0)
	else:
		_spezzata([Vector2(334, 110), Vector2(360, 100), Vector2(385, 120), Vector2(410, 100), Vector2(436, 110)], CORRENTE, 3.0)
	_scrivi(Vector2(385, 72), "Fusibile 10 A" + (": SALTATO" if saltato else ""), 22, ROSSO if saltato else TENUE, true)
	# lampada
	var watt := amp * volt if not saltato else 0.0
	var luce := clampf(watt / 60.0, 0.0, 1.0)
	for i in 4:
		_cerchio(Vector2(740, 290), 60 + i * 22, Color(CORRENTE, luce * 0.16))
	_cerchio(Vector2(740, 290), 52, Color(CORRENTE, 0.1 + 0.85 * luce), FERRO)
	_riga(Vector2(704, 254), Vector2(776, 326), FERRO, 4.0)
	_riga(Vector2(704, 326), Vector2(776, 254), FERRO, 4.0)
	_scrivi(Vector2(840, 285), "Lampada\n%s ohm" % _num(ohm, 1), 23, TENUE)
	_scrivi(Vector2(480, 508), "Massa: la lamiera dell'auto", 21, TENUE, true)
	_scrivi(Vector2(480, 268), "%s A" % _num(amp, 1), 50, CORRENTE, true)
	_scrivi(Vector2(480, 312), "%s volt : %s ohm" % [_num(volt, 1), _num(ohm, 1)], 25, TESTO, true)
	_scrivi(Vector2(480, 345), "%s watt" % _num(watt), 23, TENUE, true)


func _rele() -> void:
	var preme := v("comando") >= 0.5
	var poco := [Vector2(110, 440), Vector2(110, 130), Vector2(330, 130), Vector2(330, 230)]
	var poco2 := [Vector2(330, 370), Vector2(330, 530), Vector2(110, 530), Vector2(110, 440)]
	var tanto := [Vector2(500, 530), Vector2(500, 330)]
	var tanto2 := [Vector2(560, 215), Vector2(560, 130), Vector2(830, 130), Vector2(830, 530), Vector2(500, 530)]
	for p in [poco, poco2]:
		_spezzata(p, Color(ARIA, 0.9 if preme else 0.25), 5.0)
	for p in [tanto, tanto2]:
		_spezzata(p, Color(CORRENTE, 0.9 if preme else 0.25), 13.0)
	if preme:
		_pallini(poco, _corre * 0.5, TESTO, 3.5)
		_pallini(poco2, _corre * 0.5, TESTO, 3.5)
		_pallini(tanto, _corre * 1.6, TESTO, 6.0)
		_pallini(tanto2, _corre * 1.6, TESTO, 6.0)
	_scatola(Rect2(255, 185, 380, 220), Color(FERRO, 0.06), FERRO)
	_scrivi(Vector2(445, 172), "Relè", 25, TESTO, true)
	# bobina
	_scatola(Rect2(300, 230, 60, 140), Color(ARIA, 0.3 if preme else 0.05), FERRO)
	for i in 9:
		_riga(Vector2(300, 240 + i * 15), Vector2(360, 246 + i * 15), ARIA if preme else FERRO_SCURO, 4.0)
	if preme:
		for i in 3:
			draw_arc(Vector2(330, 300), 82 + i * 20 + 6 * sin(fase * 6.0), -0.9, 0.9, 20, Color(ARIA, 0.5), 2.5, true)
	_scrivi(Vector2(346, 396), "Bobina", 20, TENUE)
	# contatto
	_cerchio(Vector2(500, 330), 9, CORRENTE)
	_cerchio(Vector2(560, 215), 9, CORRENTE)
	_riga(Vector2(500, 330), Vector2(556, 222) if preme else Vector2(596, 262), TESTO, 9.0)
	_scrivi(Vector2(520, 396), "Contatto", 20, TENUE)
	# interruttore
	_cerchio(Vector2(110, 300), 7, ARIA)
	_cerchio(Vector2(110, 240), 7, ARIA)
	draw_rect(Rect2(104, 246, 12, 48), FONDO)
	_riga(Vector2(110, 300), Vector2(110, 240) if preme else Vector2(146, 252), TESTO, 7.0)
	_scrivi(Vector2(130, 330), "Comando", 21, ARIA)
	# ventola
	_cerchio(Vector2(830, 330), 62, Color("22303d"), FERRO)
	for i in 5:
		var b := (fase * 14.0 if preme else 0.4) + TAU * i / 5.0
		_riga(Vector2(830, 330), Vector2(830, 330) + Vector2(cos(b), sin(b)) * 52, TESTO if preme else FERRO_SCURO, 12.0)
	_scrivi(Vector2(700, 338), "Ventola: %s" % ("gira" if preme else "ferma"), 22, VERDE if preme else TENUE, true)
	_scrivi(Vector2(120, 80), "Poca corrente", 23, ARIA)
	_scrivi(Vector2(640, 80), "Tanta corrente", 23, CORRENTE)


