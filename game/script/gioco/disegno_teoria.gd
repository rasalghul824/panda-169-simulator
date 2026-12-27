class_name DisegnoTeoria
extends Control
## I disegni che si muovono di «Come funziona»: uno per tipo, in un foglio di 1000 x 600 che si adatta allo schermo.
## Sono schemi, non modelli: contano i conti, che stanno in funzioni a parte e hanno le loro prove (solo_teoria.gd).
## Quote e rapporti dalle schede dei pezzi; quelli stimati li dice la pagina.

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
const TEMPI := ["Scoppio", "Scarico", "Aspirazione", "Compressione"]
const ORDINE := [1, 3, 4, 2]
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


## Quanto e' sceso il pistone (mm) a `gradi` di manovella dal punto morto superiore.
static func discesa(gradi: float) -> float:
	var r := q("albero_motore", "corsa") / 2.0
	var l := q("biella", "interasse")
	var a := deg_to_rad(gradi)
	return r + l - (r * cos(a) + sqrt(l * l - pow(r * sin(a), 2.0)))


## Alzata (mm) di una valvola col centro della camma a `centro` gradi; 0 = scoppio, un ciclo sono 720 gradi.
static func alzata(gradi: float, centro: float) -> float:
	var d := wrapf(gradi - centro, -360.0, 360.0)
	var mezza := q("albero_camme", "durata") / 2.0
	return 0.0 if absf(d) >= mezza else q("albero_camme", "alzata") * pow(cos(PI * d / (2.0 * mezza)), 2.0)


static func centro_aspirazione() -> float:
	return 360.0 + q("albero_camme", "centro_aspirazione")


static func centro_scarico() -> float:
	return 360.0 - q("albero_camme", "centro_scarico")


## 0 scoppio, 1 scarico, 2 aspirazione, 3 compressione.
static func tempo(gradi: float) -> int:
	return int(fposmod(gradi, 720.0) / 180.0)


## I gradi del cilindro `n` quando il primo e' a `gradi`: ognuno scoppia 180 gradi dopo quello che lo precede nell'ordine.
static func gradi_di(n: int, gradi: float) -> float:
	return fposmod(gradi - 180.0 * ORDINE.find(n), 720.0)


static func anticipo(giri: float) -> float:
	return lerpf(8.0, 28.0, clampf((giri - 820.0) / 2180.0, 0.0, 1.0))


static func termostato(gradi: float) -> float:
	return clampf((gradi - q("termostato", "temperatura")) / (q("termostato", "tutto_aperto") - q("termostato", "temperatura")), 0.0, 1.0)


## Pressione dell'olio (bar): sana e consumata come nella Diagnosi. Sopra il massimo si apre la valvola.
static func olio(giri: float, consumo: float) -> float:
	var sano: Array = Paziente.dati().sano.olio
	var finito := [0.25, 2.4]
	var t := maxf(0.0, (giri - 820.0) / 3180.0)
	return minf(lerpf(lerpf(sano[0], sano[1], t), lerpf(finito[0], finito[1], t), consumo), 5.0) if giri > 100.0 else 0.0


## [bar nel circuito, chili su una pastiglia davanti] con `piede` chili sul pedale e nessun aiuto.
static func frenata(piede: float, aiuto := 1.0) -> Array:
	var leva := q("pedale_freno", "braccio_lungo") / q("pedale_freno", "braccio_corto")
	var pompa := PI * pow(q("pompa_freni", "diametro_pistone") / 20.0, 2.0)  # cm2
	var pinza := PI * pow(q("pistoncino_freno_ant", "diametro") / 20.0, 2.0)
	var kg_cm2 := piede * leva * aiuto / pompa
	return [kg_cm2 * 0.981, kg_cm2 * pinza]


## Quanto stacca la frizione: 1 = presa tutta, 0 = staccata.
static func presa(pedale: float) -> float:
	return clampf(1.0 - (pedale - 0.35) / 0.3, 0.0, 1.0)


static func rapporto(marcia: int) -> float:
	return q("ingranaggio_" + ["prima", "seconda", "terza", "quarta", "quinta"][marcia - 1], "rapporto")


static func km_h(marcia: int, giri: float) -> float:
	return giri / (rapporto(marcia) * q("corona_differenziale", "rapporto")) * PI * q("pneumatico_ant", "diametro_esterno") / 1000.0 * 60.0 / 1000.0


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


## Gli ampere che l'alternatore puo' dare a quei giri del motore.
static func alternatore(giri: float) -> float:
	return q("alternatore", "corrente") * clampf(0.45 + (giri - 820.0) / 2600.0, 0.0, 1.0) if giri > 400.0 else 0.0


# --- il tempo che passa ---------------------------------------------------------------------------------------------

func _process(d: float) -> void:
	if visible and va and tipo:
		avanza(minf(d, 0.05) * lento)


func avanza(d: float) -> void:
	match tipo:
		"quattro_tempi", "distribuzione":
			fase = fposmod(fase + d * lerpf(40.0, 420.0, v("giri", 0.3)), 720.0)
		"accensione":
			fase = fposmod(fase + d * 0.35, 1.0)
		"corrente":
			_corre += d * minf(v("volt", 12.0) / v("ohm", 6.0), 12.0) * 14.0 if not _saltato() else 0.0
			fase += d
		"acqua":
			_giro[0] += d * (7.0 if v("gradi") >= 95.0 else 0.0)
			fase += d
			_corre += d * 70.0
		"clima":
			_corre += d * 70.0
		"frizione":
			var arriva := 6.0 * presa(v("pedale"))
			_vel = move_toward(_vel, arriva if presa(v("pedale")) > 0.0 else 0.0, d * (1.5 + 9.0 * presa(v("pedale"))))
			_giro = [_giro[0] + d * 6.0, _giro[1] + d * _vel]
			fase += d
		"cambio":
			_giro[0] += d * 3.0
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


# --- il motore ------------------------------------------------------------------------------------------------------

## Un cilindro in sezione. `c` = centro della manovella, `k` = pixel per millimetro.
func _cilindro(c: Vector2, k: float, gradi: float, scarto := 0.0, tutto := true) -> void:
	var r := q("albero_motore", "corsa") / 2.0 * k
	var l := q("biella", "interasse") * k
	var mezza := q("pistone", "diametro") / 2.0 * k
	var su := c.y - r - l  # spinotto al punto morto superiore
	var spinotto := Vector2(c.x, su + discesa(gradi) * k)
	var cielo := spinotto.y - q("pistone", "altezza_compressione") * k
	var tetto := su - q("pistone", "altezza_compressione") * k - 9.0 * k
	var t := tempo(gradi)
	var x := fposmod(gradi, 180.0) / 180.0
	var dentro := [FUOCO.lerp(FUMO, x), FUMO, Color(ARIA, 0.55), Color(ARIA, 0.55).lerp(Color(BENZINA, 0.95), x)][t] as Color
	draw_rect(Rect2(c.x - mezza, tetto, mezza * 2, cielo - tetto), Color(dentro, dentro.a * 0.8))
	if t == 0 and x < 0.25:
		draw_circle(Vector2(c.x, tetto + 4), mezza * (0.3 + x * 2.6), Color(1, 0.85, 0.4, 0.75 * (1.0 - x * 3.0)))
	# canna
	var fondo := su + 2.0 * r + 24.0 * k
	for lato in [-1.0, 1.0]:
		draw_rect(Rect2(c.x + lato * (mezza + 4.0 * k) - 4.0 * k, tetto - 2.0 * k, 8.0 * k, fondo - tetto), FERRO_SCURO)
	# biella, manovella, pistone
	var bottone := c + Vector2(sin(deg_to_rad(gradi)), -cos(deg_to_rad(gradi))) * r
	_cerchio(c, r * 0.95, Color(FERRO_SCURO, 0.75))
	_riga(c, bottone, FERRO, 13.0 * k)
	_riga(bottone, spinotto, FERRO, 10.0 * k)
	_cerchio(c, 9.0 * k, FERRO_SCURO, TESTO, 2.0)
	_cerchio(bottone, 8.0 * k, FERRO, FERRO_SCURO, 2.0)
	draw_rect(Rect2(c.x - mezza + k, cielo, mezza * 2 - 2 * k, q("pistone", "altezza") * k), FERRO)
	for i in 3:
		draw_rect(Rect2(c.x - mezza, cielo + (6.0 + i * 5.0) * k, mezza * 2, 2.0 * k), Color("222b33"))
	_cerchio(spinotto, 8.0 * k, FERRO_SCURO)
	# valvole: aspirazione a sinistra, scarico a destra
	for w: Array in [[-1.0, centro_aspirazione(), "valvola_aspirazione", ARIA, t == 2], [1.0, centro_scarico(), "valvola_scarico", FUMO, t == 1]]:
		var giu := alzata(gradi - scarto, w[1]) * k * 1.6
		var px: float = c.x + w[0] * 18.0 * k
		var testa := q(w[2], "diametro_testa") / 2.0 * k
		if tutto:  # condotto
			draw_colored_polygon(PackedVector2Array([Vector2(px - 12 * k, tetto - 1), Vector2(px + 12 * k, tetto - 1), Vector2(px + 12 * k + w[0] * 20 * k, tetto - 30 * k), Vector2(px - 12 * k + w[0] * 20 * k, tetto - 30 * k)]), Color(w[3], 0.75 if giu > 1.0 else 0.15))
		_riga(Vector2(px, tetto - 40 * k + giu), Vector2(px, tetto + giu), TESTO, 4.0 * k)
		_pieno([Vector2(px - testa, tetto + giu + 2 * k), Vector2(px + testa, tetto + giu + 2 * k), Vector2(px + 4 * k, tetto + giu - 7 * k), Vector2(px - 4 * k, tetto + giu - 7 * k)], TESTO)
		if tutto:  # camma
			var cc := Vector2(px, tetto - 60 * k)
			var a := deg_to_rad(gradi - scarto - w[1]) / 2.0 + PI / 2.0
			var base := 16.0 * k
			var punta := cc + Vector2(cos(a), sin(a)) * (base + 13.0 * k)
			_cerchio(cc, base, FERRO)
			_pieno([cc + Vector2(cos(a + 1.35), sin(a + 1.35)) * base, punta + Vector2(cos(a + 1.57), sin(a + 1.57)) * 5 * k, punta + Vector2(cos(a - 1.57), sin(a - 1.57)) * 5 * k, cc + Vector2(cos(a - 1.35), sin(a - 1.35)) * base], FERRO)
			_cerchio(cc, 5.0 * k, FERRO_SCURO)
	if tutto:  # candela
		_riga(Vector2(c.x, tetto - 34 * k), Vector2(c.x, tetto + 2 * k), Color("d8dde2"), 7.0 * k)
		if t == 0 and x < 0.08 or t == 3 and x > 0.93:
			draw_circle(Vector2(c.x, tetto + 6 * k), 9.0 * k, CORRENTE)


func _quattro_tempi() -> void:
	if v("tutti") >= 0.5:
		for n in range(1, 5):
			var gr := gradi_di(n, fase)
			var c := Vector2(150 + (n - 1) * 233, 445)
			_cilindro(c, 1.25, gr, 0.0, false)
			_scrivi(Vector2(c.x, 60), "Cilindro %d" % n, 24, TESTO, true)
			_scrivi(Vector2(c.x, 92), TEMPI[tempo(gr)], 23, [FUOCO, FUMO, ARIA, BENZINA][tempo(gr)], true)
		_scrivi(Vector2(500, 570), "Scoppia uno ogni mezzo giro: 1 - 3 - 4 - 2", 26, ARANCIO, true)
		return
	_cilindro(Vector2(300, 480), 1.7, fase)
	var t := tempo(fase)
	for i in 4:
		var j: int = [2, 3, 0, 1][i]
		var r := Rect2(600, 70 + i * 82, 350, 68)
		_scatola(r, Color([FUOCO, FUMO, ARIA, BENZINA][j], 0.35 if j == t else 0.06), [FUOCO, FUMO, ARIA, BENZINA][j] if j == t else FERRO_SCURO)
		_scrivi(r.position + Vector2(18, 43), "%d. %s" % [i + 1, TEMPI[j]], 27, TESTO if j == t else TENUE)
	_scrivi(Vector2(600, 440), "Pistone: %s" % ("scende" if t in [0, 2] else "sale"), 24)
	_scrivi(Vector2(600, 474), "Aspirazione %s" % ("aperta" if alzata(fase, centro_aspirazione()) > 0.4 else "chiusa"), 24, ARIA)
	_scrivi(Vector2(600, 508), "Scarico %s" % ("aperto" if alzata(fase, centro_scarico()) > 0.4 else "chiuso"), 24, Color("cbbdb2"))
	_scrivi(Vector2(600, 552), "Giro %d di 2" % (1 if fposmod(fase - 360.0, 720.0) < 360.0 else 2), 24, ARANCIO)


## Un dente saltato sulla puleggia dell'albero motore, in gradi di manovella.
static func gradi_per_dente() -> float:
	return 360.0 / q("ingranaggio_albero_motore", "denti")


func _distribuzione() -> void:
	var denti := roundf(v("denti"))
	var scarto := denti * gradi_per_dente()
	var basso := Vector2(150, 470)
	var alto := Vector2(150, 150)
	var rb := 42.0
	var ra := rb * q("puleggia_camme", "denti") / q("ingranaggio_albero_motore", "denti")
	var g := deg_to_rad(fase)
	# cinghia: due rami e due archi
	var a := asin((ra - rb) / alto.distance_to(basso))
	for l in [-1.0, 1.0]:
		_riga(basso + Vector2(l * cos(a), -sin(a)) * rb, alto + Vector2(l * cos(a), -sin(a)) * ra, Color("5b6670"), 11.0)
	draw_arc(alto, ra, PI + a, TAU - a, 40, Color("5b6670"), 11.0, true)
	draw_arc(basso, rb, -a, PI + a, 40, Color("5b6670"), 11.0, true)
	for w: Array in [[basso, rb, g, 24], [alto, ra, (g - deg_to_rad(scarto)) / 2.0, 48]]:
		_cerchio(w[0], w[1] - 6, FERRO_SCURO, FERRO, 4.0)
		for i in w[3]:
			var b: float = w[2] + TAU * i / w[3]
			_riga(w[0] + Vector2(sin(b), -cos(b)) * (w[1] - 8), w[0] + Vector2(sin(b), -cos(b)) * (w[1] - 1), FERRO, 3.0)
		var u := Vector2(sin(w[2]), -cos(w[2]))
		_riga(w[0], w[0] + u * (w[1] - 14), ARANCIO, 5.0)
		_cerchio(w[0], 7, TESTO)
	_scrivi(Vector2(150, 560), "Albero motore: 2 giri", 21, TENUE, true)
	_scrivi(Vector2(150, 42), "Albero a camme: 1 giro", 21, TENUE, true)
	_cilindro(Vector2(400, 480), 1.45, fase, scarto)
	# alzate lungo il ciclo
	var o := Vector2(570, 400)
	var fx := func(gr: float) -> float: return o.x + gr / 720.0 * 390.0
	_scrivi(Vector2(570, 90), "Quanto si aprono le valvole", 22)
	_riga(o, o + Vector2(390, 0), FERRO_SCURO, 3.0)
	for i in 4:
		_riga(Vector2(fx.call(i * 180.0), o.y), Vector2(fx.call(i * 180.0), 120), Color(FERRO_SCURO, 0.5), 1.5)
		_scrivi(Vector2(fx.call(i * 180.0 + 90.0), o.y + 24), ["scoppio", "scarico", "aspiraz.", "compr."][i], 19, TENUE, true)
	for w: Array in [[centro_scarico(), Color("cbbdb2")], [centro_aspirazione(), ARIA]]:
		for s: Array in [[0.0, Color(FERRO, 0.35), 3.0], [scarto, w[1], 5.0]]:
			if s[1].a < 1.0 and denti == 0.0:
				continue
			var p := PackedVector2Array()
			for i in 181:
				p.append(Vector2(fx.call(i * 4.0), o.y - alzata(i * 4.0 - s[0], w[0]) * 26.0))
			draw_polyline(p, s[1], s[2], true)
	_riga(Vector2(fx.call(fase), o.y), Vector2(fx.call(fase), 120), ARANCIO, 3.0)
	_scrivi(Vector2(570, 480), "In passo" if denti == 0.0 else "Camma indietro di %d %s: %s gradi" % [denti, "dente" if denti == 1.0 else "denti", _num(scarto)], 25, VERDE if denti == 0.0 else ROSSO)
	if denti > 0.0:
		_scrivi(Vector2(570, 514), "In grigio: dove dovevano essere", 21, TENUE)


# --- aria, benzina, scintilla ---------------------------------------------------------------------------------------

func _iniezione() -> void:
	var gas := v("gas", 0.1)
	var apre := lerpf(deg_to_rad(82), deg_to_rad(8), gas)
	draw_rect(Rect2(40, 150, 620, 90), Color("0d1218"))
	_riga(Vector2(40, 150), Vector2(660, 150), FERRO, 6.0)
	_riga(Vector2(40, 240), Vector2(560, 240), FERRO, 6.0)
	# aria: tanta prima della farfalla, dopo secondo il gas
	for i in 60:
		var x := fposmod(i * 47.0 + fase * lerpf(40.0, 240.0, gas), 600.0)
		if x > 200.0 and i % 10 >= 2 + int(gas * 8.0):
			continue
		draw_circle(Vector2(50 + x, 163 + fposmod(i * 29.0, 66.0)), 4.0, Color(ARIA, 0.9))
	var f := Vector2(240, 195)
	_riga(f - Vector2(cos(apre), sin(apre)) * 42, f + Vector2(cos(apre), sin(apre)) * 42, TESTO, 7.0)
	_cerchio(f, 7, ARANCIO)
	_scrivi(Vector2(240, 275), "Farfalla", 21, TENUE, true)
	# sensore di pressione
	var mbar := lerpf(Paziente.COLLETTORE, 1000.0, pow(gas, 0.6))
	_scatola(Rect2(345, 92, 70, 44), FERRO_SCURO)
	_riga(Vector2(380, 136), Vector2(380, 152), FERRO, 6.0)
	_scrivi(Vector2(380, 80), "%s mbar" % _num(mbar), 22, ARIA, true)
	# iniettore
	var periodo := lerpf(0.9, 0.35, gas)
	var apre_ora := fposmod(fase, periodo) < periodo * lerpf(0.16, 0.6, gas)
	_pieno([Vector2(500, 92), Vector2(530, 82), Vector2(556, 146), Vector2(530, 156)], BENZINA if apre_ora else FERRO_SCURO, FERRO)
	if apre_ora:
		for i in 12:
			var s := fposmod(i * 0.21 + fase * 3.0, 1.0)
			draw_circle(Vector2(545, 155) + Vector2(0.55 + 0.12 * (i % 5 - 2), 1.0) * s * 90.0, 3.5, Color(BENZINA, 1.0 - s * 0.6))
	_scrivi(Vector2(528, 66), "Iniettore", 21, TENUE, true)
	# valvola e cilindro
	_scatola(Rect2(560, 240, 130, 150), Color(BENZINA, 0.12))
	draw_rect(Rect2(563, 340 + 30.0 * sin(fase * 5.0), 124, 50), FERRO)
	# scarico e sonda
	draw_rect(Rect2(690, 255, 280, 50), Color("0d1218"))
	_riga(Vector2(690, 255), Vector2(970, 255), FERRO, 5.0)
	_riga(Vector2(690, 305), Vector2(970, 305), FERRO, 5.0)
	for i in 14:
		draw_circle(Vector2(700 + fposmod(i * 41.0 + fase * lerpf(50.0, 220.0, gas), 260.0), 266 + fposmod(i * 17.0, 30.0)), 4.0, Color(FUMO, 0.8))
	_riga(Vector2(820, 215), Vector2(820, 275), TESTO, 12.0)
	var volt := 0.45 + 0.35 * tanh(4.0 * sin(fase * 5.0))
	_scrivi(Vector2(820, 200), "Sonda %s V" % _num(volt, 1), 22, VERDE, true)
	# centralina
	_scatola(Rect2(330, 440, 340, 100), Color("22303d"), ARANCIO)
	_scrivi(Vector2(500, 482), "Centralina", 26, TESTO, true)
	var mossa := fposmod(fase * 80.0, 34.0)
	for p: Array in [[Vector2(380, 152), Vector2(380, 440)], [Vector2(820, 305), Vector2(820, 330), Vector2(945, 330), Vector2(945, 490), Vector2(670, 490)], [Vector2(240, 285), Vector2(240, 490), Vector2(330, 490)]]:
		_spezzata(p, Color(VERDE, 0.4), 3.0)
		_pallini(p, mossa, VERDE, 5.0)
	var ordine := [Vector2(500, 440), Vector2(500, 330), Vector2(470, 300), Vector2(470, 110), Vector2(503, 100)]
	_spezzata(ordine, Color(ARANCIO, 0.4), 3.0)
	_pallini(ordine, mossa, ARANCIO, 5.0)
	_scrivi(Vector2(500, 518), "troppa benzina: tolgo" if volt > 0.45 else "poca benzina: aggiungo", 22, BENZINA if volt > 0.45 else ARIA, true)
	_scrivi(Vector2(40, 570), "Verde: i sensori dicono.  Arancio: la centralina ordina.", 21, TENUE)
	_scrivi(Vector2(700, 372), "Iniettore aperto", 20, TENUE)
	_scatola(Rect2(700, 384, 220, 18), Color("0d1218"), FERRO_SCURO, 2.0)
	draw_rect(Rect2(702, 386, 216 * lerpf(0.16, 0.6, gas), 14), BENZINA)


func _accensione() -> void:
	var giri := v("giri_min", 820.0)
	var ant := anticipo(giri)
	# un giro va da 60 gradi prima a 60 dopo il punto morto superiore
	var gr := lerpf(-60.0, 60.0, fase)
	var scocca := -ant
	var carica := clampf((gr + 58.0) / (58.0 - ant), 0.0, 1.0) if gr < scocca else 0.0
	# batteria, bobina, interruttore elettronico, candela
	_scrivi(Vector2(60, 150), "12 V", 24, CORRENTE)
	_spezzata([Vector2(70, 165), Vector2(70, 200), Vector2(200, 200)], Color(CORRENTE, 0.4 + 0.6 * carica))
	_scrivi(Vector2(260, 60), "Bobina", 24, TESTO, true)
	for i in 5:
		draw_arc(Vector2(200, 212 + i * 24), 12, -PI / 2, PI / 2, 12, CORRENTE.lerp(FERRO, 1.0 - carica), 6.0, true)
	for i in 12:
		draw_arc(Vector2(320, 116 + i * 20), 10, PI / 2, PI * 1.5, 12, CORRENTE if gr >= scocca and gr < scocca + 6 else FERRO, 3.0, true)
	_scatola(Rect2(246, 100, 28, 250), Color(ARIA, 0.12 + 0.6 * carica), FERRO)
	for i in 3:
		draw_arc(Vector2(260, 225), 90 + i * 28, 0, TAU, 40, Color(ARIA, 0.5 * carica), 2.0, true)
	_spezzata([Vector2(200, 326), Vector2(200, 420)], Color(CORRENTE, 0.4 + 0.6 * carica))
	var chiuso := gr < scocca
	_riga(Vector2(200, 420), Vector2(200, 470) if chiuso else Vector2(232, 462), ARANCIO, 6.0)
	_riga(Vector2(200, 472), Vector2(200, 510), FERRO)
	_riga(Vector2(170, 510), Vector2(230, 510), FERRO, 6.0)
	_scrivi(Vector2(60, 548), "La centralina %s" % ("tiene chiuso" if chiuso else "apre"), 22, ARANCIO)
	_spezzata([Vector2(320, 106), Vector2(320, 70), Vector2(470, 70), Vector2(470, 118)], CORRENTE if gr >= scocca and gr < scocca + 6 else FERRO, 4.0)
	_riga(Vector2(470, 118), Vector2(470, 170), Color("d8dde2"), 14.0)
	_riga(Vector2(462, 188), Vector2(484, 188), FERRO, 5.0)
	if gr >= scocca and gr < scocca + 6:
		_cerchio(Vector2(471, 180), 18, Color(CORRENTE, 0.8))
	_riga(Vector2(484, 188), Vector2(484, 160), FERRO, 5.0)
	# pistone
	var sotto := discesa(gr) * 2.4
	if gr >= scocca:
		var arde := clampf((gr - scocca) / 40.0, 0.0, 1.0)  # la fiamma scende dalla candela
		draw_rect(Rect2(400, 166, 142, lerpf(6.0, 34.0 + sotto, arde)), Color(FUOCO, 0.75))
	draw_rect(Rect2(388, 138, 166, 28), FERRO_SCURO)
	draw_rect(Rect2(400, 200 + sotto, 142, 90), FERRO)
	for x in [388.0, 542.0]:
		draw_rect(Rect2(x, 165, 12, 260), FERRO_SCURO)
	_scrivi(Vector2(471, 460), "%s gradi" % _num(absf(gr)), 24, TESTO, true)
	_scrivi(Vector2(471, 490), "prima della cima" if gr < 0 else "dopo la cima", 20, TENUE, true)
	# tracce
	var o := Vector2(600, 250)
	var fx := func(a: float) -> float: return o.x + (a + 60.0) / 120.0 * 360.0
	_scrivi(Vector2(600, 105), "Corrente nella bobina", 21, CORRENTE)
	_riga(o, o + Vector2(360, 0), FERRO_SCURO, 2.0)
	_spezzata([Vector2(fx.call(-58.0), o.y), Vector2(fx.call(scocca), o.y - 110), Vector2(fx.call(scocca) + 2, o.y), Vector2(fx.call(60.0), o.y)], CORRENTE, 4.0)
	_scrivi(Vector2(600, 305), "Volt alla candela", 21, FUOCO)
	_riga(Vector2(600, 460), Vector2(960, 460), FERRO_SCURO, 2.0)
	_spezzata([Vector2(600, 460), Vector2(fx.call(scocca), 460), Vector2(fx.call(scocca) + 3, 325), Vector2(fx.call(scocca) + 8, 425), Vector2(fx.call(scocca + 14.0), 432), Vector2(fx.call(scocca + 15.0), 460), Vector2(960, 460)], FUOCO, 4.0)
	for y in [[120.0, 250.0], [320.0, 460.0]]:
		_riga(Vector2(fx.call(0.0), y[0]), Vector2(fx.call(0.0), y[1]), Color(TESTO, 0.35), 2.0)
		_riga(Vector2(fx.call(gr), y[0]), Vector2(fx.call(gr), y[1]), ARANCIO, 3.0)
	_scrivi(Vector2(fx.call(0.0), 490), "pistone in cima", 19, TENUE, true)
	_scrivi(Vector2(600, 548), "A %s giri scocca %s gradi prima" % [_num(giri), _num(ant)], 25, ARANCIO)


# --- acqua e olio ---------------------------------------------------------------------------------------------------

func _acqua() -> void:
	var gradi := v("gradi", 20.0)
	var apre := termostato(gradi)
	var cal := FREDDA.lerp(CALDA, clampf((gradi - 20.0) / 85.0, 0.0, 1.0))
	var dal_radiatore := FREDDA.lerp(cal, 0.45)
	# motore
	_scatola(Rect2(90, 180, 230, 260), FERRO_SCURO, FERRO)
	for i in 4:
		_cerchio(Vector2(125 + i * 53, 250), 20, Color(FUOCO, 0.75), cal, 7.0)
	_scrivi(Vector2(205, 350), "Motore", 25, TESTO, true)
	_scrivi(Vector2(205, 385), "%s °C" % _num(gradi), 30, cal, true)
	# strade
	var su := [Vector2(205, 180), Vector2(205, 110), Vector2(420, 110)]
	var corto := [Vector2(420, 110), Vector2(420, 500), Vector2(205, 500), Vector2(205, 440)]
	var lungo_a := [Vector2(420, 110), Vector2(800, 110), Vector2(800, 150)]
	var lungo_b := [Vector2(800, 460), Vector2(800, 545), Vector2(205, 545), Vector2(205, 500)]
	_spezzata(su, Color(cal, 0.55), 18.0)
	_spezzata(corto, Color(cal, 0.55), 12.0)
	_spezzata(lungo_a, Color(cal, 0.2 + 0.45 * apre), 18.0)
	_spezzata(lungo_b, Color(dal_radiatore, 0.2 + 0.45 * apre), 18.0)
	_pallini(su, _corre, TESTO, 4.0)
	_pallini(corto, _corre * lerpf(1.0, 0.5, apre), TESTO, 3.5)
	if apre > 0.0:
		_pallini(lungo_a, _corre * apre, TESTO, 4.5)
		_pallini(lungo_b, _corre * apre, TESTO, 4.5)
	# riscaldamento sul giro corto
	_scatola(Rect2(370, 270, 100, 80), Color("22303d"), FERRO)
	for i in 4:
		_riga(Vector2(384 + i * 24, 280), Vector2(384 + i * 24, 340), cal, 5.0)
	_scrivi(Vector2(482, 305), "Riscaldamento", 21, TENUE)
	_scrivi(Vector2(482, 330), "in abitacolo", 21, TENUE)
	# pompa
	_cerchio(Vector2(205, 470), 26, FERRO_SCURO, FERRO)
	for i in 5:
		var b := fase * 6.0 + TAU * i / 5.0
		_riga(Vector2(205, 470), Vector2(205, 470) + Vector2(cos(b), sin(b)) * 20, TESTO, 4.0)
	_scrivi(Vector2(60, 478), "Pompa", 21, TENUE)
	# termostato
	_cerchio(Vector2(420, 110), 30, Color("0d1218"), ARANCIO, 4.0)
	var a := lerpf(PI / 2, 0.0, apre)
	_riga(Vector2(420, 110) - Vector2(cos(a), sin(a)) * 24, Vector2(420, 110) + Vector2(cos(a), sin(a)) * 24, ARANCIO, 7.0)
	_scrivi(Vector2(420, 62), "Termostato: %s" % ("chiuso" if apre == 0.0 else "aperto" if apre == 1.0 else "aperto a metà" if apre > 0.3 else "si apre"), 22, ARANCIO, true)
	# radiatore e ventola
	_scatola(Rect2(735, 150, 130, 310), Color("22303d"), FERRO)
	for i in 14:
		_riga(Vector2(742, 166 + i * 21), Vector2(858, 166 + i * 21), Color(cal.lerp(dal_radiatore, i / 14.0), 0.25 + 0.75 * apre), 7.0)
	_scrivi(Vector2(824, 498), "Radiatore", 21, TENUE)
	var gira := gradi >= 95.0
	for i in 5:
		var b: float = _giro[0] * 2.0 + TAU * i / 5.0
		var u := Vector2(cos(b) * 0.28, sin(b))
		_pieno([Vector2(915, 305), Vector2(915, 305) + u * 100 + Vector2(6, 10), Vector2(915, 305) + u * 100 - Vector2(6, 10)], FERRO if gira else FERRO_SCURO)
	_cerchio(Vector2(915, 305), 14, FERRO_SCURO, FERRO)
	if gira:
		for i in 3:
			_freccia(Vector2(725, 220 + i * 85), Vector2(680 - 12.0 * sin(fase * 8.0 + i), 220 + i * 85), ARIA, 4.0)
	_scrivi(Vector2(915, 175), "Ventola\n%s" % ("gira" if gira else "ferma"), 21, VERDE if gira else TENUE, true)
	if gradi > 105.0:
		_scrivi(Vector2(205, 415), "TROPPO!", 24, ROSSO, true)


func _olio() -> void:
	var giri := v("giri_min", 820.0)
	var consumo := v("consumo")
	var bar := olio(giri, consumo)
	var strada := [Vector2(250, 490), Vector2(250, 400), Vector2(330, 400), Vector2(330, 330), Vector2(330, 160), Vector2(790, 160)]
	# coppa
	_pieno([Vector2(80, 440), Vector2(800, 440), Vector2(740, 560), Vector2(140, 560)], Color("1c2530"), FERRO)
	_pieno([Vector2(97, 474), Vector2(783, 474), Vector2(740, 556), Vector2(140, 556)], Color(OLIO, 0.65))
	_scrivi(Vector2(560, 530), "Coppa", 24, Color("2a1c05"), true)
	_spezzata(strada, Color(OLIO, 0.45), 16.0)
	if giri > 100.0:
		_pallini(strada, _corre * lerpf(0.4, 2.0, giri / 4000.0), OLIO.lightened(0.45), 5.0)
	# pescante e pompa
	_riga(Vector2(220, 500), Vector2(280, 500), FERRO, 9.0)
	_cerchio(Vector2(290, 400), 38, FERRO_SCURO, FERRO)
	for i in 2:
		var b := fase * (0.0 if giri < 100.0 else 5.0) * (1.0 if i == 0 else -1.0)
		var c := Vector2(280 + i * 20, 400)
		for j in 6:
			_riga(c, c + Vector2(cos(b + TAU * j / 6.0), sin(b + TAU * j / 6.0)) * (15 - consumo * 4), TESTO if i == 0 else FERRO, 3.0)
	_scrivi(Vector2(110, 408), "Pompa", 23, TENUE)
	# valvola
	var sfoga := bar > 4.3
	_spezzata([Vector2(330, 350), Vector2(440, 350), Vector2(440, 470)], Color(OLIO, 0.75 if sfoga else 0.15), 9.0)
	_scatola(Rect2(368, 332, 50, 36), Color("22303d"), VERDE if sfoga else FERRO)
	if sfoga:
		_pallini([Vector2(418, 350), Vector2(440, 350), Vector2(440, 470)], _corre * 1.5, OLIO.lightened(0.45), 4.0, 24.0)
	_scrivi(Vector2(460, 362), "Valvola: %s" % ("scarica il troppo" if sfoga else "chiusa"), 21, VERDE if sfoga else TENUE)
	# filtro
	_scatola(Rect2(300, 205, 60, 80), Color("22303d"), FERRO)
	for i in 5:
		_riga(Vector2(306 + i * 12, 212), Vector2(306 + i * 12, 278), Color(OLIO, 0.7), 3.0)
	_scrivi(Vector2(215, 250), "Filtro", 23, TENUE)
	# perni di banco: l'albero galleggia
	for i in 4:
		var c := Vector2(430 + i * 115, 240)
		_riga(Vector2(c.x, 160), Vector2(c.x, 206), Color(OLIO, 0.6), 7.0)
		_cerchio(c, 38, FERRO_SCURO, FERRO)
		_cerchio(c, 32, Color(OLIO, 0.9) if bar > 0.1 else Color("0d1218"))
		_cerchio(c + Vector2(0, 5.0 * clampf(1.0 - bar / 1.0, 0.0, 1.0)), 26, FERRO, FERRO_SCURO, 2.0)
		if bar < 0.7 and giri > 100.0:
			_cerchio(c + Vector2(0, 31), 7.0 + 2.0 * sin(fase * 20.0 + i), Color(ROSSO, 0.8))
	_scrivi(Vector2(600, 125), "Perni dell'albero motore: galleggiano sull'olio", 22, TENUE, true)
	_lancetta(Vector2(890, 330), 80, bar / 6.0, "Pressione", "%s bar" % _num(bar, 1), VERDE if bar >= 0.7 else ROSSO)
	var spia := bar < 0.5
	_cerchio(Vector2(890, 490), 24, ROSSO if spia else Color("3a2020"), FERRO_SCURO, 3.0)
	_scrivi(Vector2(890, 545), "Spia %s" % ("ACCESA" if spia else "spenta"), 21, ROSSO if spia else TENUE, true)


# --- freni ----------------------------------------------------------------------------------------------------------

func _freni() -> void:
	var piede := v("piede", 0.0)
	var servo := v("servo", 1.0) >= 0.5
	var aria := v("aria", 0.0)
	var passa := clampf(1.0 - aria, 0.0, 1.0)
	var f := frenata(piede, 3.0 if servo else 1.0)
	var bar: float = f[0] * passa
	var chili: float = f[1] * passa
	var premuto := clampf(piede / 40.0, 0.0, 1.0)
	var corsa := premuto * 26.0 + aria * premuto * 40.0
	# pedale
	var perno := Vector2(95, 130)
	var a := 0.12 + corsa / 230.0
	var punta := perno + Vector2(sin(a), cos(a)) * 330.0
	_riga(perno, punta, FERRO, 12.0)
	_cerchio(perno, 9, TESTO)
	_riga(punta + Vector2(-6, -26), punta + Vector2(10, 22), TESTO, 16.0)
	if piede > 0.0:
		_freccia(punta + Vector2(-75, -6), punta + Vector2(-14, -4), ARANCIO, 7.0)
	_scrivi(Vector2(20, 520), "Piede: %s kg" % _num(piede), 24, ARANCIO)
	var spinta := perno + Vector2(sin(a), cos(a)) * 82.0
	# servofreno
	_riga(spinta, Vector2(250 + corsa * 0.3, 212), FERRO, 7.0)
	_scatola(Rect2(170, 140, 90, 144), Color(ARIA, 0.05), FERRO)
	var membrana := 200.0 + corsa * 0.5
	draw_rect(Rect2(membrana, 143, 257 - membrana, 138), Color(ARIA, 0.35) if servo else Color(ARIA, 0.05))
	_riga(Vector2(membrana, 142), Vector2(membrana, 282), ARANCIO if servo else FERRO_SCURO, 6.0)
	_scrivi(Vector2(215, 122), "Servofreno", 21, TENUE, true)
	_scrivi(Vector2(215, 310), "aiuta" if servo and piede > 0.0 else "pronto" if servo else "senza vuoto", 20, VERDE if servo else ROSSO, true)
	# pompa
	_scatola(Rect2(262, 184, 150, 56), Color("0d1218"), FERRO)
	var liquido := Color(BENZINA.lerp(CALDA, clampf(bar / 120.0, 0.0, 1.0)), 0.8)
	draw_rect(Rect2(280 + corsa * 0.7, 188, 128 - corsa * 0.7, 48), liquido)
	draw_rect(Rect2(266 + corsa * 0.7, 187, 18, 50), TESTO)
	_scrivi(Vector2(340, 172), "Pompa", 21, TENUE, true)
	# tubo
	var tubo := [Vector2(412, 212), Vector2(520, 212), Vector2(520, 400), Vector2(640, 400)]
	_spezzata(tubo, FERRO_SCURO, 18.0)
	_spezzata(tubo, liquido, 10.0)
	if aria > 0.05:
		for i in 3:
			_cerchio(Vector2(520, 262 + i * 42), (4.0 + 9.0 * aria) * lerpf(1.0, 0.55, premuto), Color(ARIA, 0.95), TESTO, 1.5)
	_scrivi(Vector2(540, 250), "%s bar\nuguali dappertutto" % _num(bar), 23, liquido.lightened(0.3))
	# pinza e disco
	var stringe := clampf(bar / 25.0, 0.0, 1.0) * 7.0
	_pieno([Vector2(640, 330), Vector2(900, 330), Vector2(900, 480), Vector2(862, 480), Vector2(862, 368), Vector2(745, 368), Vector2(745, 480), Vector2(640, 480)], FERRO_SCURO, FERRO)
	draw_rect(Rect2(660, 372, 85 + stringe, 88), TESTO.darkened(0.15))
	draw_rect(Rect2(650, 374, 14, 84), liquido)
	draw_rect(Rect2(745 + stringe, 372, 12, 94), FERRO)
	draw_rect(Rect2(757 + stringe, 372, 20, 94), Color("8a5a3c"))
	draw_rect(Rect2(850 - stringe, 372, 12, 94), FERRO)
	draw_rect(Rect2(830 - stringe, 372, 20, 94), Color("8a5a3c"))
	draw_rect(Rect2(790, 240, 27, 330), FERRO.lerp(FUOCO, clampf(chili / 2500.0, 0.0, 0.7)))
	_scrivi(Vector2(803, 222), "Disco", 21, TENUE, true)
	_scrivi(Vector2(700, 316), "Pinza", 21, TENUE, true)
	_scrivi(Vector2(520, 594), "Sulla pastiglia: %s kg" % _num(chili), 25, ARANCIO if chili > 1.0 else TENUE)
	if aria > 0.05 and piede > 0.0:
		_scrivi(Vector2(40, 60), "L'aria si schiaccia: il pedale va giù e la forza non arriva", 24, ROSSO)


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


# --- frizione e cambio ----------------------------------------------------------------------------------------------

func _frizione() -> void:
	var ped := v("pedale")
	var tiene := presa(ped)
	var stacco := (1.0 - tiene) * 9.0
	var y := 280.0
	var riga := func(x: float, da: float, a: float, giro: float, colore: Color) -> void:  # tacche che scorrono: la cosa gira
		for j in 8:
			var s := sin(giro + TAU * j / 8.0)
			if cos(giro + TAU * j / 8.0) > 0.0:
				_riga(Vector2(x, y + s * a), Vector2(x + da, y + s * a), Color(colore, 0.8), 3.0)
	# volano
	draw_rect(Rect2(40, y - 16, 120, 32), FERRO)
	draw_rect(Rect2(160, y - 170, 44, 340), FERRO_SCURO)
	riga.call(162, 40.0, 165.0, _giro[0], TESTO)
	_scrivi(Vector2(182, y - 186), "Volano", 21, TENUE, true)
	# disco, sull'albero del cambio
	var xd := 208.0 + stacco
	draw_rect(Rect2(xd, y - 140, 22, 280), Color("8a5a3c"))
	riga.call(xd + 2, 18.0, 135.0, _giro[1], Color("f0c8a0"))
	draw_rect(Rect2(xd - 4, y - 24, 32, 48), FERRO)
	draw_rect(Rect2(230, y - 12, 350, 24), FERRO)
	riga.call(420, 120.0, 11.0, _giro[1], Color("22303d"))
	_scrivi(Vector2(228, y + 198), "Disco", 21, Color("f0c8a0"), true)
	# spingidisco
	var xp := 234.0 + stacco * 2.0
	for s in [-1.0, 1.0]:
		draw_rect(Rect2(xp, y + (70.0 if s > 0 else -142.0), 28, 72), FERRO_SCURO.lightened(0.1))
		_spezzata([Vector2(204, y + s * 168), Vector2(330, y + s * 168), Vector2(330, y + s * 110)], FERRO, 6.0)
		# molla a diaframma: fulcro sul coperchio
		var dentro := Vector2(350 - ped * 34.0, y + s * 34)
		_riga(Vector2(xp + 30, y + s * 136), Vector2(318, y + s * 112), ARANCIO, 7.0)
		_riga(Vector2(318, y + s * 112), dentro, ARANCIO, 7.0)
		_cerchio(Vector2(318, y + s * 112), 6, TESTO)
		# reggispinta
		draw_rect(Rect2(dentro.x + 3, y + s * 34 - 14, 26, 28), VERDE.darkened(0.35))
		_cerchio(Vector2(dentro.x + 16, y + s * 34), 8, TESTO)
	_scrivi(Vector2(310, 78), "Spingidisco", 21, TENUE, true)
	_scrivi(Vector2(395, y + 112), "Molla a diaframma", 21, ARANCIO)
	_scrivi(Vector2(395, y - 62), "Reggispinta", 21, VERDE)
	# forcella e pedale
	var xf := 382.0 - ped * 34.0
	if ped > 0.02:
		_freccia(Vector2(xf + 80, y - 38), Vector2(xf + 8, y - 38), VERDE, 6.0)
	_scrivi(Vector2(395, y + 60), "Albero del cambio", 20, TENUE)
	# quanto passa
	for w: Array in [[Vector2(690, 200), _giro[0], "Motore", 6.0], [Vector2(880, 200), _giro[1], "Cambio", _vel]]:
		_cerchio(w[0], 78, FERRO_SCURO, FERRO)
		for j in 3:
			var b: float = w[1] + TAU * j / 3.0
			_riga(w[0], w[0] + Vector2(cos(b), sin(b)) * 70, TESTO if j == 0 else FERRO, 7.0)
		_scrivi(w[0] + Vector2(0, 112), w[2], 23, TESTO, true)
	_scatola(Rect2(620, 370, 330, 26), Color("0d1218"), FERRO_SCURO)
	draw_rect(Rect2(623, 373, 324 * tiene, 20), VERDE if tiene > 0.98 else ARANCIO)
	_scrivi(Vector2(785, 430), "Il disco %s" % ("è stretto: gira tutto insieme" if tiene > 0.98 else "è libero: il motore gira da solo" if tiene < 0.02 else "striscia: qui si consuma"), 22, VERDE if tiene > 0.98 else ARIA if tiene < 0.02 else ARANCIO, true)
	_scrivi(Vector2(785, 480), "Pedale %s" % ("su" if ped < 0.05 else "a fondo" if ped > 0.95 else "a %s per cento" % _num(ped * 100.0)), 24, TESTO, true)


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


func _cambio() -> void:
	var m := clampi(roundi(v("marcia", 1.0)), 1, 5)
	var giri := v("giri_min", 3000.0)
	var k := rapporto(m)
	var interasse := 215.0
	var ra := interasse / (1.0 + k)
	var rb := interasse - ra
	var za := maxi(10, roundi(ra / 5.0))
	var zb := roundi(za * k)
	var a := Vector2(230, 145)
	var b := a + Vector2(0, interasse)
	var g: float = _giro[0]
	_ruota_dentata(b, rb, zb, -g * za / zb + PI / 2.0 + (PI / zb), Color("33424f"))
	_ruota_dentata(a, ra, za, g + PI / 2.0, Color("4a5c6b"))
	_scrivi(Vector2(60, 138), "Dal\nmotore", 22, TENUE, true)
	_scrivi(Vector2(436, 352), "Alle\nruote", 22, TENUE, true)
	for i in 5:
		var r := Rect2(480 + i * 96, 60, 82, 82)
		_scatola(r, Color(ARANCIO, 0.35) if i + 1 == m else Color("1c2530"), ARANCIO if i + 1 == m else FERRO_SCURO)
		_scrivi(r.position + Vector2(41, 54), str(i + 1), 34, TESTO if i + 1 == m else TENUE, true)
	var fin := q("corona_differenziale", "rapporto")
	_scrivi(Vector2(480, 200), "%s giri del motore = 1 giro in uscita" % _num(k, 2), 25)
	_scrivi(Vector2(480, 240), "poi il differenziale: altri %s" % _num(fin, 2), 23, TENUE)
	for w: Array in [["Forza alle ruote", k * fin / (rapporto(1) * fin), "%s volte" % _num(k * fin, 1), FUOCO], ["Velocità a %s giri" % _num(giri), km_h(m, giri) / km_h(5, 6000.0), "%s km/h" % _num(km_h(m, giri)), ARIA]]:
		var y := 330.0 if w[3] == FUOCO else 450.0
		_scrivi(Vector2(480, y - 14), w[0], 22, w[3])
		_scatola(Rect2(480, y, 470, 30), Color("0d1218"), FERRO_SCURO)
		draw_rect(Rect2(483, y + 3, 464 * clampf(w[1], 0.0, 1.0), 24), w[3])
		_scrivi(Vector2(480, y + 62), w[2], 26, TESTO)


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


func _ricarica() -> void:
	var giri := v("giri_min", 820.0)
	var chiede := v("carichi", 15.0)
	var puo := alternatore(giri)
	var basta := puo >= chiede
	var da_batteria := maxf(0.0, chiede - puo)
	var verso_batteria := minf(puo - chiede, 12.0) if basta else 0.0
	var volt := 14.2 if basta else maxf(11.5, 12.6 - da_batteria * 0.015)
	var alt := Vector2(190, 260)
	var bat := Vector2(500, 420)
	_spezzata([alt + Vector2(70, 0), Vector2(500, 260), Vector2(790, 260)], Color(CORRENTE, 0.35), 11.0)
	_spezzata([Vector2(469, 260), Vector2(469, 352)], Color(CORRENTE, 0.35), 11.0)
	if puo > 0.0:
		_pallini([alt + Vector2(70, 0), Vector2(469, 260)], _corre * puo / 40.0, CORRENTE, 6.0)
	_pallini([Vector2(469, 260), Vector2(790, 260)], _corre * chiede / 40.0, CORRENTE, 6.0)
	if verso_batteria > 0.5:
		_pallini([Vector2(469, 260), Vector2(469, 352)], _corre * 0.5, VERDE, 6.0, 26.0)
	elif da_batteria > 0.0:
		_pallini([Vector2(469, 352), Vector2(469, 260)], _corre * 0.8, ROSSO, 6.0, 26.0)
	_cerchio(alt, 74, FERRO_SCURO, FERRO)
	for i in 6:
		var b := fase * (giri / 250.0) + TAU * i / 6.0
		_riga(alt + Vector2(cos(b), sin(b)) * 20, alt + Vector2(cos(b), sin(b)) * 60, FERRO, 9.0)
	_cerchio(alt, 16, TESTO)
	_scrivi(alt + Vector2(0, -92), "Alternatore", 24, TESTO, true)
	_scrivi(alt + Vector2(0, 112), "può dare %s A" % _num(puo), 23, CORRENTE, true)
	_batteria(bat)
	_scrivi(bat + Vector2(0, 32), "%s V" % _num(volt, 1), 26, VERDE if basta else ROSSO, true)
	_scrivi(bat + Vector2(0, 92), "si carica" if verso_batteria > 0.5 else "si scarica: %s A" % _num(da_batteria) if da_batteria > 0.0 else "in pari", 24, VERDE if basta else ROSSO, true)
	_scatola(Rect2(790, 185, 170, 150), Color("22303d"))
	_scrivi(Vector2(875, 225), "Fari, ventola,\nlunotto, radio", 20, TENUE, true)
	_scrivi(Vector2(875, 305), "%s A" % _num(chiede), 32, CORRENTE, true)
	_cerchio(Vector2(830, 440), 22, ROSSO if puo <= 0.0 else Color("3a2020"), FERRO_SCURO, 3.0)
	_scrivi(Vector2(866, 448), "Spia", 22, TENUE)


## Il circuito del freddo: a sinistra la parte alta, a destra la bassa. Con `curva` a 1, la pressione a cui bolle l'R134a. I conti sono di ClimaGas.
func _clima() -> void:
	var t := v("fuori", 25.0)
	if v("curva") > 0.5:
		_curva_del_gas(t)
		return
	var x := ClimaGas.SANO.duplicate()
	for k: String in ["gas", "aria", "valvola"]:
		x[k] = v(k, x[k])
	x.ventola = v("ventola", 1.0) > 0.5
	var perche := ClimaGas.stato(x, t)
	var va_ora := v("acceso") > 0.5 and perche != "poco gas"
	var r := ClimaGas.regime(x, false, t)
	var fermo := maxf(ClimaGas.fermo(x, t), 0.0)
	var alta: float = r.alta if va_ora else fermo
	var bassa: float = r.bassa if va_ora else fermo
	var caldo := CALDA if va_ora else FERRO
	var liquido := ARANCIO if va_ora else FERRO
	var freddo := FREDDA if va_ora else FERRO
	var mandata := [Vector2(430, 470), Vector2(180, 470), Vector2(180, 380)]
	var tubo := [Vector2(180, 170), Vector2(180, 95), Vector2(470, 95)]
	var dopo := [Vector2(530, 95), Vector2(820, 95), Vector2(820, 170)]
	var ritorno := [Vector2(820, 380), Vector2(820, 470), Vector2(570, 470)]
	for y: Array in [[mandata, caldo, 16.0], [tubo, liquido, 9.0], [dopo, freddo, 9.0], [ritorno, freddo, 20.0]]:
		_spezzata(y[0], Color(y[1], 0.5), y[2])
		if va_ora:
			_pallini(y[0], _corre, y[1].lightened(0.4), 5.0 if y[2] > 10.0 else 3.5, 34.0 if y[2] > 10.0 else 14.0)
	# condensatore ed evaporatore, a serpentina
	for y: Array in [[Vector2(100, 170), caldo, liquido], [Vector2(740, 170), freddo, freddo]]:
		var o: Vector2 = y[0]
		_scatola(Rect2(o, Vector2(160, 210)), Color("22303d"), FERRO)
		for i in 7:
			_riga(o + Vector2(14, 22 + i * 28), o + Vector2(146, 22 + i * 28), (y[2] as Color).lerp(y[1], i / 6.0), 8.0)
	_scrivi(Vector2(278, 215), "Condensatore", 24)
	_scrivi(Vector2(278, 243), "cede calore fuori", 20, TENUE)
	_scrivi(Vector2(540, 345), "Evaporatore", 24)
	_scrivi(Vector2(540, 373), "ruba calore dentro", 20, TENUE)
	if va_ora:
		for i in 3:
			var d := 14.0 * fposmod(fase * 1.5 + i * 0.3, 1.0)
			if x.ventola:
				_freccia(Vector2(92, 215 + i * 60), Vector2(48 - d, 215 + i * 60), CALDA, 4.0)
			_freccia(Vector2(908, 215 + i * 60), Vector2(950 + d, 215 + i * 60), FREDDA, 4.0)
	_scrivi(Vector2(60, 415), "Ventola %s" % ("gira" if x.ventola else "FERMA"), 20, VERDE if x.ventola else ROSSO, true)
	# valvola
	_pieno([Vector2(470, 65), Vector2(500, 95), Vector2(470, 125)], FERRO, TESTO)
	_pieno([Vector2(530, 65), Vector2(500, 95), Vector2(530, 125)], FERRO, TESTO)
	_scrivi(Vector2(500, 48), "Valvola di espansione%s" % (": quasi chiusa" if x.valvola < 0.5 else ""), 22, ARANCIO, true)
	if x.valvola < 0.5 and va_ora:
		for i in 9:
			_cerchio(Vector2(500, 95) + Vector2.from_angle(TAU * i / 9.0) * 40.0, 6.0, Color(0.9, 0.96, 1.0, 0.8))
	# compressore
	_cerchio(Vector2(500, 470), 62, FERRO_SCURO, FERRO, 5.0)
	for i in 3:
		var a := (fase * 5.0 if va_ora else 0.0) + TAU * i / 3.0
		_riga(Vector2(500, 470), Vector2(500, 470) + Vector2.from_angle(a) * 44.0, TESTO, 6.0)
	_scrivi(Vector2(500, 565), "Compressore%s" % ("" if va_ora else ": fermo, poco gas" if v("acceso") > 0.5 else ": spento"), 22, TESTO, true)
	# manometri
	_lancetta(Vector2(385, 315), 62, clampf(alta / 35.0, 0.0, 1.0), "ALTA", "%s bar" % _num(alta, 1), CALDA)
	_lancetta(Vector2(650, 200), 62, clampf((bassa + 1.0) / 11.0, 0.0, 1.0), "BASSA", "%s bar" % _num(bassa, 1), FREDDA)
	if va_ora:
		_scrivi(Vector2(300, 508), "%d °C" % roundi(r.mandata), 24, CALDA, true)
		_scrivi(Vector2(300, 78), "%d °C, liquido" % roundi(r.liquido), 22, ARANCIO, true)
		_scrivi(Vector2(700, 508), "%d °C" % roundi(r.ritorno), 24, FREDDA, true)
	_scrivi(Vector2(912, 440), "Aria: %d °C" % roundi(r.bocchette if va_ora else t), 24, FREDDA if va_ora and r.bocchette < 10.0 else TESTO, true)
	if perche == "troppa pressione" and v("acceso") > 0.5:
		_scrivi(Vector2(500, 402), "OLTRE 28 BAR: STACCA", 24, ROSSO, true)


func _curva_del_gas(t: float) -> void:
	var o := Vector2(130, 520)
	var px := 7.4
	var py := 15.5
	_riga(o, o + Vector2(780, 0), FERRO, 3.0)
	_riga(o, o - Vector2(0, 450), FERRO, 3.0)
	for g in range(-20, 81, 20):
		_scrivi(o + Vector2((g + 20) * px, 32), "%d°" % g, 20, TENUE, true)
	for b in range(0, 26, 5):
		_riga(o - Vector2(0, b * py), o + Vector2(750, -b * py), Color(FERRO, 0.18), 1.5)
		_scrivi(o + Vector2(-38, 7 - b * py), str(b), 20, TENUE, true)
	_scrivi(Vector2(120, 45), "bar al manometro", 20, TENUE)
	var c := []
	for g in range(-20, 81, 2):
		c.append(o + Vector2((g + 20) * px, -(ClimaGas.p_sat(g) - ClimaGas.ATMOSFERA) * py))
	_spezzata(c, ARANCIO, 5.0)
	var p := ClimaGas.p_sat(t) - ClimaGas.ATMOSFERA
	var qui := o + Vector2((t + 20) * px, -p * py)
	_riga(Vector2(qui.x, o.y), qui, FREDDA, 2.0)
	_riga(Vector2(o.x, qui.y), qui, FREDDA, 2.0)
	_cerchio(qui, 11, FREDDA, TESTO, 3.0)
	_scrivi(Vector2(330, 130), "A %d °C bolle a %s bar" % [roundi(t), _num(p, 1)], 32)
	_scrivi(Vector2(330, 170), "Sotto la curva: gas. Sopra: liquido.", 21, TENUE)
