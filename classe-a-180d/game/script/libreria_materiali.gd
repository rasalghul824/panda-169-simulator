class_name LibreriaMateriali
extends RefCounted
## Materiali fisici comuni a tutti i pezzi. Il GLB dice solo il nome del materiale: qui si sceglie che cos'e'
## davvero (ghisa, zincato, gomma...) e quanto e' vecchio. Le texture stanno una volta sola in res://materiali/texture.
## Per estendere un altro gruppo basta aggiungere i suoi pezzi a PEZZI e, per sporco e smussi, a strumenti/campi.py.

const TEXTURE := "res://materiali/texture/%s_%s.jpg"
const CAMPI := "res://materiali/campi/"

## Materiali puliti: texture, misura della grana in mm, colore, ruvidita'.
const BASI := {
	"ghisa": {"t": "ghisa", "passo_mm": 60.0, "tinta": Color(0.60, 0.60, 0.61), "rilievo": 0.7, "ruvido_min": 0.40, "ruvido_max": 0.80, "metallo": 1.0, "smusso": 0.95},
	"ghisa_zincata": {"t": "ghisa", "passo_mm": 60.0, "tinta": Color(0.80, 0.79, 0.75), "rilievo": 0.6, "ruvido_min": 0.36, "ruvido_max": 0.68, "metallo": 1.0, "smusso": 0.95},
	"tornito": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(0.96, 0.96, 0.96), "rilievo": 0.3, "ruvido_min": 0.40, "ruvido_max": 0.52, "metallo": 1.0, "tornitura": 0.9, "anisotropia": 0.55},
	"lavorato": {"t": "tornito", "passo_mm": 45.0, "tinta": Color(0.95, 0.95, 0.96), "rilievo": 0.7, "ruvido_min": 0.16, "ruvido_max": 0.60, "metallo": 1.0, "smusso": 0.6},
	"zincato": {"t": "zincato", "passo_mm": 55.0, "tinta": Color(0.92, 0.90, 0.83), "rilievo": 1.0, "ruvido_min": 0.18, "ruvido_max": 0.52, "metallo": 1.0, "smusso": 0.9},
	"acciaio": {"t": "alluminio", "passo_mm": 70.0, "tinta": Color(0.85, 0.85, 0.87), "rilievo": 0.5, "ruvido_min": 0.08, "ruvido_max": 0.45, "metallo": 1.0, "smusso": 0.6},
	"cromo": {"t": "alluminio", "passo_mm": 90.0, "tinta": Color(1.0, 1.0, 1.0), "rilievo": 0.1, "ruvido_min": 0.02, "ruvido_max": 0.18, "metallo": 1.0},
	"fosfatato": {"t": "ghisa", "passo_mm": 34.0, "tinta": Color(0.30, 0.30, 0.32), "rilievo": 0.25, "ruvido_min": 0.38, "ruvido_max": 0.62, "metallo": 0.7, "smusso": 0.9},
	"vernice": {"t": "vernice", "passo_mm": 120.0, "tinta": Color(0.030, 0.030, 0.032), "rilievo": 0.7, "ruvido_min": 0.17, "ruvido_max": 0.43, "metallo": 0.0, "smusso": 0.0},
	"gomma": {"t": "gomma", "passo_mm": 60.0, "tinta": Color(0.42, 0.42, 0.42), "rilievo": 0.55, "ruvido_min": 0.42, "ruvido_max": 0.95, "metallo": 0.0, "smusso": 0.8},
	"plastica": {"t": "plastica", "passo_mm": 60.0, "tinta": Color(0.045, 0.045, 0.047), "rilievo": 0.6, "ruvido_min": 0.25, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
	"attrito": {"t": "attrito", "passo_mm": 42.0, "tinta": Color(1.0, 0.97, 0.92), "rilievo": 0.8, "ruvido_min": 0.6, "ruvido_max": 1.0, "metallo": 0.0, "smusso": 0.5},
	"alluminio": {"t": "ghisa", "passo_mm": 48.0, "tinta": Color(0.60, 0.60, 0.61), "rilievo": 0.45, "ruvido_min": 0.38, "ruvido_max": 0.68, "metallo": 1.0, "smusso": 0.95},
	"schiuma": {"t": "gomma", "passo_mm": 26.0, "tinta": Color(2.6, 2.2, 1.35), "rilievo": 0.9, "ruvido_min": 0.8, "ruvido_max": 1.0, "metallo": 0.0, "smusso": 0.6},
	"fondo_grigio": {"t": "vernice", "passo_mm": 120.0, "tinta": Color(0.30, 0.31, 0.32), "rilievo": 0.6, "ruvido_min": 0.34, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
	"ceramica": {"t": "vernice", "passo_mm": 60.0, "tinta": Color(0.93, 0.92, 0.89), "rilievo": 0.15, "ruvido_min": 0.07, "ruvido_max": 0.20, "metallo": 0.0},
	"rame": {"t": "alluminio", "passo_mm": 60.0, "tinta": Color(0.90, 0.56, 0.40), "rilievo": 0.4, "ruvido_min": 0.16, "ruvido_max": 0.46, "metallo": 1.0, "smusso": 0.7},
	"bronzo": {"t": "alluminio", "passo_mm": 60.0, "tinta": Color(0.80, 0.62, 0.36), "rilievo": 0.4, "ruvido_min": 0.20, "ruvido_max": 0.48, "metallo": 1.0, "smusso": 0.7},
	"forgiato": {"t": "ghisa", "passo_mm": 40.0, "tinta": Color(0.50, 0.50, 0.52), "rilievo": 0.45, "ruvido_min": 0.34, "ruvido_max": 0.64, "metallo": 1.0, "smusso": 0.9},
	"ottone": {"t": "alluminio", "passo_mm": 60.0, "tinta": Color(0.86, 0.73, 0.47), "rilievo": 0.4, "ruvido_min": 0.18, "ruvido_max": 0.44, "metallo": 1.0, "smusso": 0.7},
	"cementato": {"t": "alluminio", "passo_mm": 46.0, "tinta": Color(0.68, 0.68, 0.70), "rilievo": 0.7, "ruvido_min": 0.24, "ruvido_max": 0.50, "metallo": 1.0, "smusso": 0.8},
	"smalto_chiaro": {"t": "vernice", "passo_mm": 60.0, "tinta": Color(0.86, 0.86, 0.82), "rilievo": 0.4, "ruvido_min": 0.35, "ruvido_max": 0.60, "metallo": 0.0},
	"incrostazione": {"t": "attrito", "passo_mm": 22.0, "tinta": Color(0.22, 0.17, 0.13), "rilievo": 1.0, "ruvido_min": 0.75, "ruvido_max": 1.0, "metallo": 0.0},
	"olio": {"t": "vernice", "passo_mm": 60.0, "tinta": Color(0.20, 0.10, 0.03), "rilievo": 0.05, "ruvido_min": 0.05, "ruvido_max": 0.12, "metallo": 0.0},
	"legno": {"t": "legno", "passo_mm": 130.0, "tinta": Color(1.0, 0.95, 0.88), "rilievo": 0.8, "ruvido_min": 0.30, "ruvido_max": 0.62, "metallo": 0.0, "smusso": 0.8},
	"tessuto": {"t": "tessuto", "passo_mm": 70.0, "tinta": Color(0.62, 0.62, 0.64), "rilievo": 1.0, "ruvido_min": 0.65, "ruvido_max": 1.0, "metallo": 0.0},
	"feltro": {"t": "feltro", "passo_mm": 90.0, "tinta": Color(0.80, 0.80, 0.81), "rilievo": 1.0, "ruvido_min": 0.75, "ruvido_max": 1.0, "metallo": 0.0},
}

const POLVERE := Color(0.205, 0.180, 0.155)  ## Polvere dei freni con lo sporco della strada: grigio-bruna, non rossa.

## Invecchiamenti comuni, per non ripeterli a ogni pezzo.
const V_ZINCO := {"ruggine": 0.60, "ruggine_viva": 0.42, "polvere": 0.50, "sporco_angoli": 0.65}
const V_GOMMA := {"polvere": 0.62, "sporco_angoli": 0.75, "tinta": Color(0.50, 0.49, 0.47)}
const V_FUSIONE := {"tinta": Color(0.42, 0.40, 0.38), "ruggine": 0.64, "ruggine_viva": 0.30, "polvere": 0.78, "sporco_angoli": 0.85}
const V_VERNICE := {"ruvido_min": 0.32, "ruvido_max": 0.80, "ruggine": 0.30, "ruggine_angoli": 0.25, "ruggine_spigoli": 0.22, "ruggine_viva": 0.38, "polvere": 0.70, "sporco_angoli": 0.80}
const V_ACCIAIO := {"ruggine": 0.55, "ruggine_viva": 0.40, "polvere": 0.45, "sporco_angoli": 0.6}
const V_PLASTICA := {"polvere": 0.60, "sporco_angoli": 0.7}
## Motore: fuori calore, polvere e trasudi; dentro niente polvere di strada, solo olio invecchiato.
const V_BLOCCO := {"tinta": Color(0.36, 0.35, 0.34), "ruvido_min": 0.52, "ruvido_max": 0.88, "macchia_mm": 105.0, "ruggine": 0.46, "ruggine_viva": 0.22, "polvere": 0.55, "sporco_angoli": 0.80, "grasso": 0.36}
const V_GETTO := {"macchia_mm": 90.0, "tinta": Color(0.50, 0.49, 0.47), "ruvido_max": 0.80, "polvere": 0.58, "sporco_angoli": 0.80, "grasso": 0.26}
const V_VITE_MOTORE := {"tinta": Color(0.60, 0.57, 0.50), "ruggine": 0.44, "ruggine_viva": 0.34, "polvere": 0.45, "sporco_angoli": 0.65}
const V_PLASTICA_GRANDE := {"polvere": 0.46, "sporco_angoli": 0.7, "macchia_mm": 120.0}
const V_PIANO := {"olio": 0.45, "ruvido_max": 0.66}
const V_OLIO := {"olio": 0.85}
const VITE_MOTORE := {"zinco": ["zincato", {}, V_VITE_MOTORE]}
const VITE_OLIO := {"zinco": ["fosfatato", {}, V_OLIO]}  ## Viti ad alta resistenza, brunite.
## Cambio: l'olio non brucia, quindi resta chiaro. I denti lavorano lucidi, senza ruggine ne' polvere.
const V_CAMBIO := {"tinta": Color(0.62, 0.62, 0.63), "olio": 0.62, "olio_colore": Color(0.90, 0.80, 0.62)}
const V_FRIZIONE := {"polvere": 0.62, "polvere_colore": Color(0.13, 0.115, 0.10), "sporco_angoli": 0.8, "ruggine": 0.25, "ruggine_viva": 0.3}  ## Polvere del disco, nera e asciutta.
const DENTI := {"acciaio": ["cementato", {}, V_CAMBIO, {"consumato": {"ruvido_min": 0.12, "ruvido_max": 0.36}, "rovinata": {"ruvido_max": 0.70, "rilievo": 1.3}}]}
const FORGIATO_CAMBIO := {"acciaio": ["forgiato", {}, V_CAMBIO]}
const VITE_CAMBIO := {"zinco": ["fosfatato", {}, {"olio": 0.6}]}
const CUSCINETTO := {"anello_esterno": ["acciaio", {}, {"olio": 0.55}, {"rumoroso": {"ruvido_max": 0.6}}], "anello_interno": ["acciaio", {}, {"olio": 0.55}], "rulli": ["cromo", {}, {"olio": 0.5}, {"rumoroso": {"ruvido_max": 0.45, "calore": 0.3}}]}
const TACCA := ["smalto_chiaro", {}, {"olio": 0.4, "polvere": 0.45}]
const POLVERE_CASA := Color(0.36, 0.34, 0.31)  ## Polvere dell'abitacolo: chiara, di stoffa.
const V_DENTRO := {"polvere": 0.42, "sporco_angoli": 0.5, "polvere_colore": POLVERE_CASA, "ruggine": 0.12, "ruggine_viva": 0.3}
const V_VANO := {"polvere": 0.62, "sporco_angoli": 0.75, "grasso": 0.22, "ruggine": 0.22, "ruggine_viva": 0.35}  ## Vano motore: polvere impastata d'olio.
const V_VANO_PLASTICA := {"polvere": 0.62, "sporco_angoli": 0.75, "ruvido_max": 0.8}
const V_TAMBURO := {"polvere": 0.80, "polvere_colore": Color(0.115, 0.095, 0.080), "sporco_angoli": 0.85, "ruggine": 0.42, "ruggine_viva": 0.35}  ## Dentro il tamburo la polvere delle ganasce resta.
## Plastica nera goffrata delle scatole: grana fitta e opaca.
const GOFFRATA := {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.76, "macchia_mm": 90.0}
const V_GOFFRATA := {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.82, "macchia_mm": 130.0, "polvere": 0.42, "sporco_angoli": 0.75}
const V_GOFFRATA_DENTRO := {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.82, "macchia_mm": 170.0, "polvere": 0.26, "sporco_angoli": 0.7, "polvere_colore": POLVERE_CASA}
## Manicotti: da vecchi la gomma schiarisce e si opacizza; vicino all'olio si gonfia e luccica.
const V_MANICOTTO := {"polvere": 0.52, "sporco_angoli": 0.75, "tinta": Color(0.55, 0.54, 0.52), "macchia_mm": 90.0}
const UNTO := {"grasso": 0.50, "ruvido_max": 0.6}
const INOX := {"acciaio": ["acciaio", {}, {"ruggine": 0.24, "ruggine_viva": 0.35, "polvere": 0.45, "sporco_angoli": 0.7}]}
const TUBO_CLIMA := {"tinta": Color(0.86, 0.87, 0.88), "ruvido_min": 0.22, "ruvido_max": 0.48}
const V_TUBO_CLIMA := {"tinta": Color(0.60, 0.60, 0.58), "ruvido_min": 0.40, "ruvido_max": 0.78, "polvere": 0.50, "sporco_angoli": 0.7, "grasso": 0.15}
const OR_VERDE := ["gomma", {"tinta": Color(0.05, 0.75, 0.22), "ruvido_max": 0.6}, {"tinta": Color(0.06, 0.36, 0.14)}]
const ANTIGELO := {"tinta": Color(0.56, 0.008, 0.035), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}
const SATINATA := {"ruvido_min": 0.30, "ruvido_max": 0.60}  ## Vernice a polvere: meno lucida di quella dei cerchi.
const SCOCCA := {"vernice_scocca": ["fondo_grigio", {}, {"polvere": 0.72, "sporco_angoli": 0.8, "ruggine": 0.24, "ruggine_spigoli": 0.08, "ruggine_viva": 0.4}]}
const TAMBURO_ZINCO := {"zinco": ["zincato", {}, V_TAMBURO]}
const VANO_ZINCO := {"zinco": ["zincato", {}, V_VANO]}
const DENTRO_ZINCO := {"zinco": ["zincato", {}, V_DENTRO]}
const TUBO_RIGIDO := ["fosfatato", {"tinta": Color(0.17, 0.21, 0.185)}, {"tinta": Color(0.22, 0.24, 0.21), "ruggine": 0.55, "ruggine_viva": 0.35, "polvere": 0.6}]
const ZINCO := {"zinco": ["zincato", {}, V_ZINCO]}

## Impianto elettrico. Fasci: nastro di tela nero, opaco. Lenti e vetri: la plastica trasparente dello shader.
const NASTRO := ["gomma", {"passo_mm": 24.0, "tinta": Color(0.40, 0.40, 0.41), "rilievo": 0.8, "ruvido_min": 0.45, "ruvido_max": 0.85}, {"passo_mm": 24.0, "tinta": Color(0.50, 0.49, 0.47), "rilievo": 0.7, "ruvido_min": 0.55, "ruvido_max": 0.95, "polvere": 0.45}]
const GUAINA_ROSSA := ["plastica", {"tinta": Color(0.46, 0.014, 0.012), "rilievo": 0.3}, {"tinta": Color(0.32, 0.035, 0.028), "ruvido_min": 0.45, "ruvido_max": 0.85, "polvere": 0.5}]
const OCCHIELLO := ["zincato", {}, V_VANO]
const STAGNATO := ["zincato", {"tinta": Color(0.90, 0.90, 0.90)}, {"tinta": Color(0.66, 0.65, 0.62), "ruvido_max": 0.7}]
const OTTONE := ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"tinta": Color(0.58, 0.44, 0.22), "ruvido_min": 0.35, "ruvido_max": 0.8, "polvere": 0.4, "sporco_angoli": 0.6}]
const OSSIDO := ["smalto_chiaro", {"tinta": Color(0.60, 0.80, 0.74), "rilievo": 1.0, "ruvido_min": 0.85, "ruvido_max": 1.0}, {"tinta": Color(0.60, 0.80, 0.74), "rilievo": 1.0, "ruvido_min": 0.85, "ruvido_max": 1.0}]
const SPINA_GIALLA := ["plastica", {"tinta": Color(0.86, 0.60, 0.02)}, {"tinta": Color(0.68, 0.48, 0.06), "polvere": 0.4, "polvere_colore": POLVERE_CASA}]  ## Il giallo dell'airbag.
const GRIGIA := {"tinta": Color(0.20, 0.21, 0.22)}
const GRIGIA_GOMMA := {"tinta": Color(0.70, 0.71, 0.73)}
const TOCCATA := {"ruvido_min": 0.14, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}  ## Lucida dove passano le dita.
const INGRASSATO := {"grasso": 0.45, "polvere": 0.3, "polvere_colore": POLVERE_CASA, "ruggine": 0.15}
const PARABOLA := ["cromo", {}, {"ruvido_min": 0.08, "ruvido_max": 0.30, "tinta": Color(0.86, 0.84, 0.78), "polvere": 0.10}]
const VETRO := {"tinta": Color(0.86, 0.89, 0.91), "opaco": 0.08, "rilievo": 0.0, "ruvido_min": 0.03, "ruvido_max": 0.07, "smusso": 0.0}
const V_AMPOLLA := {"tinta": Color(0.16, 0.15, 0.14), "opaco": 0.55, "rilievo": 0.0, "ruvido_min": 0.06, "ruvido_max": 0.25, "smusso": 0.0}
const AMBRA := {"tinta": Color(0.90, 0.36, 0.02), "opaco": 0.42, "rilievo": 0.0, "ruvido_min": 0.03, "ruvido_max": 0.08, "smusso": 0.0}
const V_AMBRA := {"tinta": Color(0.34, 0.16, 0.05), "opaco": 0.66, "rilievo": 0.0, "ruvido_min": 0.06, "ruvido_max": 0.25, "smusso": 0.0}
const LENTE_ROSSA := {"tinta": Color(0.50, 0.006, 0.008), "opaco": 0.84, "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.12}
const V_LENTE_ROSSA := {"tinta": Color(0.38, 0.018, 0.016), "opaco": 0.88, "rilievo": 0.1, "ruvido_min": 0.18, "ruvido_max": 0.42, "polvere": 0.28}
## Colore dell'auto, da confermare con le foto: un posto solo per tutta la carrozzeria.
const TINTA_AUTO := {"tinta": Color(0.14, 0.20, 0.27), "ruvido_min": 0.05, "ruvido_max": 0.16, "rilievo": 0.12, "lacca": 1.0, "scaglie": 0.8, "uniforme": 1.0, "smusso": 0.0}
const V_TINTA_AUTO := {"tinta": Color(0.15, 0.205, 0.27), "ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.30, "lacca": 0.85, "scaglie": 0.7, "uniforme": 0.9, "smusso": 0.0, "chiazza_mm": 900.0, "macchia_mm": 210.0, "polvere": 0.26, "sporco_angoli": 0.55, "schizzi": 0.75, "ruggine_viva": 0.45}
const VERNICE_AUTO := ["vernice", TINTA_AUTO, V_TINTA_AUTO]
const RUGGINE_BASSA := {"ruggine": 0.16, "ruggine_bassa": 0.42, "ruggine_angoli": 0.20}
## Vetri dell'auto: atermici, appena verdi. Da vecchi righe del tergi, calcare e polvere.
const VETRO_AUTO := ["plastica", {"tinta": Color(0.28, 0.40, 0.37), "opaco": 0.10, "rilievo": 0.0, "ruvido_min": 0.02, "ruvido_max": 0.05, "smusso": 0.0}, {"tinta": Color(0.40, 0.46, 0.42), "opaco": 0.17, "rilievo": 0.0, "ruvido_min": 0.03, "ruvido_max": 0.22, "smusso": 0.0, "polvere": 0.30, "macchia_mm": 160.0}]
## Plastica nera di fuori: il sole la schiarisce, il fango la copre dal basso.
const V_PLASTICA_FUORI := {"tinta": Color(0.105, 0.103, 0.100), "passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.50, "ruvido_max": 0.88, "chiazza_mm": 500.0, "macchia_mm": 150.0, "polvere": 0.40, "sporco_angoli": 0.75, "schizzi": 0.8}
const PLASTICA_FUORI := ["plastica", GOFFRATA, V_PLASTICA_FUORI]
## Targa: pellicola riflettente, col disegno che sta nel GLB.
const TARGA := {"ha_figura": true, "tinta": Color(0.93, 0.93, 0.93), "rilievo": 0.0, "ruvido_min": 0.22, "ruvido_max": 0.34, "smusso": 0.0, "lacca": 0.35}
const V_TARGA := {"ha_figura": true, "tinta": Color(0.86, 0.85, 0.81), "rilievo": 0.0, "ruvido_min": 0.35, "ruvido_max": 0.65, "smusso": 0.0, "polvere": 0.30, "sporco_angoli": 0.5, "schizzi": 0.6}
## Lamiere della scocca: fondo grigio, mastice nelle giunte, antirombo sulle facce che guardano la strada.
const LAMIERA := {"uniforme": 0.75, "chiazza_mm": 900.0, "macchia_mm": 210.0, "sigillante": 0.9, "smusso": 0.0}
const V_LAMIERA := {"uniforme": 0.75, "chiazza_mm": 900.0, "macchia_mm": 210.0, "sigillante": 0.75, "smusso": 0.0, "polvere": 0.62, "sporco_angoli": 0.7, "ruggine": 0.20, "ruggine_angoli": 0.22, "ruggine_viva": 0.4}
const SOTTO := {"uniforme": 0.75, "chiazza_mm": 900.0, "macchia_mm": 210.0, "sigillante": 0.9, "smusso": 0.0, "antirombo": 1.0}
const V_SOTTO := {"uniforme": 0.75, "chiazza_mm": 900.0, "macchia_mm": 210.0, "sigillante": 0.75, "smusso": 0.0, "antirombo": 0.95, "polvere": 0.62, "sporco_angoli": 0.7, "ruggine": 0.22, "ruggine_angoli": 0.25, "ruggine_viva": 0.4}
const MARCIA := {"ruggine": 0.46, "ruggine_angoli": 0.40, "ruggine_viva": 0.5}

## Scarico: lamiera alluminata, che col calore ingiallisce, si macchia di blu vicino al motore e poi arrugginisce dalle saldature.
const ALLUMINATA := {"tinta": Color(0.82, 0.82, 0.80), "rilievo": 0.7, "ruvido_min": 0.26, "ruvido_max": 0.50, "macchia_mm": 95.0}
const V_ALLUMINATA := {"tinta": Color(0.62, 0.59, 0.55), "rilievo": 0.7, "ruvido_min": 0.38, "ruvido_max": 0.72, "macchia_mm": 95.0, "calore": 0.38, "ruggine": 0.44, "ruggine_viva": 0.28, "polvere": 0.50, "sporco_angoli": 0.6}
const FOGLIO_ALLUMINIO := ["zincato", {"tinta": Color(0.95, 0.955, 0.96), "rilievo": 1.0, "ruvido_min": 0.32, "ruvido_max": 0.52, "smusso": 0.0}, {"tinta": Color(0.70, 0.69, 0.66), "rilievo": 1.0, "ruvido_min": 0.34, "ruvido_max": 0.66, "smusso": 0.0, "macchia_mm": 90.0, "calore": 0.15, "polvere": 0.55, "sporco_angoli": 0.6}]
const TUBO_NYLON := ["plastica", {"tinta": Color(0.060, 0.060, 0.063), "rilievo": 0.2, "ruvido_min": 0.20, "ruvido_max": 0.42}, {"tinta": Color(0.085, 0.082, 0.078), "rilievo": 0.3, "ruvido_min": 0.34, "ruvido_max": 0.76, "polvere": 0.52, "sporco_angoli": 0.6}]
const RACCORDO := ["plastica", {"tinta": Color(0.17, 0.17, 0.18)}, {"tinta": Color(0.18, 0.175, 0.17), "ruvido_max": 0.8, "polvere": 0.50, "sporco_angoli": 0.7}]
const TUBO_VAPORI := {"tubo": TUBO_NYLON, "raccordi": RACCORDO}
const ALONE := {"tinta": Color(0.30, 0.19, 0.07), "rilievo": 0.05, "ruvido_min": 0.08, "ruvido_max": 0.22}

## Abitacolo. Plastiche goffrate in tre toni; tessuto a trama fitta; moquette. Da usati: polvere di casa, lucido dove si tocca, stoffa stinta.
const PLASTICA_NERA := ["plastica", {"passo_mm": 34.0, "rilievo": 1.0, "ruvido_min": 0.46, "ruvido_max": 0.78, "macchia_mm": 90.0, "tinta": Color(0.066, 0.066, 0.069)}, {"passo_mm": 34.0, "rilievo": 0.7, "ruvido_min": 0.34, "ruvido_max": 0.74, "macchia_mm": 260.0, "chiazza_mm": 600.0, "polvere": 0.11, "sporco_angoli": 0.35, "polvere_colore": POLVERE_CASA, "tinta": Color(0.080, 0.079, 0.078)}]
const PLASTICA_GRIGIA := ["plastica", {"passo_mm": 34.0, "rilievo": 1.0, "ruvido_min": 0.44, "ruvido_max": 0.76, "macchia_mm": 90.0, "tinta": Color(0.235, 0.240, 0.250)}, {"passo_mm": 34.0, "rilievo": 0.7, "ruvido_min": 0.32, "ruvido_max": 0.72, "macchia_mm": 260.0, "chiazza_mm": 600.0, "polvere": 0.11, "sporco_angoli": 0.35, "polvere_colore": POLVERE_CASA, "tinta": Color(0.235, 0.236, 0.238)}]
const PLASTICA_ANTRACITE := ["plastica", {"passo_mm": 34.0, "rilievo": 1.0, "ruvido_min": 0.44, "ruvido_max": 0.76, "macchia_mm": 90.0, "tinta": Color(0.135, 0.139, 0.145)}, {"passo_mm": 34.0, "rilievo": 0.7, "ruvido_min": 0.30, "ruvido_max": 0.72, "macchia_mm": 260.0, "chiazza_mm": 600.0, "polvere": 0.11, "sporco_angoli": 0.35, "polvere_colore": POLVERE_CASA, "tinta": Color(0.145, 0.146, 0.148)}]
const PLASTICA_CONDOTTO := ["plastica", {"tinta": Color(0.10, 0.105, 0.112), "ruvido_min": 0.30, "ruvido_max": 0.52}, {"tinta": Color(0.11, 0.11, 0.112), "ruvido_min": 0.40, "ruvido_max": 0.76, "polvere": 0.55, "sporco_angoli": 0.7, "polvere_colore": POLVERE_CASA}]
const STOFFA := ["tessuto", {"tinta": Color(0.27, 0.30, 0.37), "passo_mm": 62.0, "smusso": 0.0}, {"tinta": Color(0.30, 0.315, 0.355), "passo_mm": 62.0, "smusso": 0.0, "macchia_mm": 140.0, "chiazza_mm": 420.0, "polvere": 0.15, "sporco_angoli": 0.30, "polvere_colore": POLVERE_CASA, "grasso": 0.16}, {"consumato": {"tinta": Color(0.37, 0.375, 0.395), "rilievo": 0.45, "ruvido_min": 0.5, "ruvido_max": 0.8, "grasso": 0.26}}]
const NASTRO_CINTURA := ["tessuto", {"tinta": Color(0.42, 0.42, 0.43), "passo_mm": 26.0, "ruvido_min": 0.40, "ruvido_max": 0.75, "smusso": 0.0}, {"tinta": Color(0.48, 0.46, 0.43), "passo_mm": 26.0, "ruvido_min": 0.45, "ruvido_max": 0.85, "smusso": 0.0, "polvere": 0.22, "polvere_colore": POLVERE_CASA, "grasso": 0.20}]
const FELTRO := ["feltro", {"tinta": Color(0.58, 0.58, 0.59), "passo_mm": 150.0, "rilievo": 0.6, "smusso": 0.0}, {"tinta": Color(0.68, 0.66, 0.62), "passo_mm": 150.0, "rilievo": 0.6, "smusso": 0.0, "chiazza_mm": 500.0, "polvere": 0.26, "polvere_colore": POLVERE_CASA}, {"bagnato": {"tinta": Color(0.40, 0.39, 0.37), "ruvido_min": 0.22, "ruvido_max": 0.55, "polvere": 0.12, "olio": 0.55, "olio_colore": Color(0.86, 0.80, 0.70)}}]
const ACCIAIO_BRUNO := ["fosfatato", {}, V_DENTRO, {"arrugginita": {"ruggine": 0.60, "ruggine_viva": 0.42}}]

## Attrezzi (attrezzi.glb): un modello solo per tutti, quindi una ricetta per colore. Da usati: graffi, unto delle mani, cromo opaco.
const UNTO_MANI := {"grasso": 0.22, "sporco_angoli": 0.55, "polvere": 0.12, "polvere_colore": Color(0.12, 0.11, 0.10)}
const SMALTO_ROSSO := ["vernice", {"tinta": Color(0.54, 0.030, 0.024), "ruvido_min": 0.10, "ruvido_max": 0.24, "rilievo": 0.25, "lacca": 0.8, "uniforme": 0.8, "smusso": 0.6}, {"tinta": Color(0.46, 0.040, 0.032), "ruvido_min": 0.22, "ruvido_max": 0.50, "rilievo": 0.5, "lacca": 0.5, "uniforme": 0.6, "smusso": 0.6, "macchia_mm": 110.0, "chiazza_mm": 500.0, "polvere": 0.20, "sporco_angoli": 0.6}]
const SMALTO_BLU := ["vernice", {"tinta": Color(0.03, 0.16, 0.48), "ruvido_min": 0.10, "ruvido_max": 0.24, "rilievo": 0.25, "lacca": 0.8, "uniforme": 0.8, "smusso": 0.6}, {"tinta": Color(0.04, 0.14, 0.38), "ruvido_min": 0.22, "ruvido_max": 0.50, "rilievo": 0.5, "lacca": 0.5, "uniforme": 0.6, "smusso": 0.6, "macchia_mm": 110.0, "chiazza_mm": 500.0, "polvere": 0.20, "sporco_angoli": 0.6}]
const BRUNITO := ["fosfatato", {"tinta": Color(0.22, 0.22, 0.235), "ruvido_min": 0.30, "ruvido_max": 0.55}, {"tinta": Color(0.26, 0.255, 0.25), "ruvido_min": 0.28, "ruvido_max": 0.60, "ruggine": 0.24, "ruggine_viva": 0.3, "spigoli_lucidi": 0.15, "sporco_angoli": 0.5}]
const NERA := ["plastica", GOFFRATA, {"passo_mm": 34.0, "rilievo": 0.6, "ruvido_min": 0.28, "ruvido_max": 0.62, "polvere": 0.20, "sporco_angoli": 0.6}]
const ATTREZZI := {
	"cromo": ["acciaio", {"tinta": Color(0.96, 0.965, 0.98), "rilievo": 0.25, "ruvido_min": 0.10, "ruvido_max": 0.26, "smusso": 0.9}, {"tinta": Color(0.88, 0.88, 0.88), "rilievo": 0.9, "ruvido_min": 0.14, "ruvido_max": 0.50, "smusso": 0.9, "grasso": 0.20, "sporco_angoli": 0.60, "polvere": 0.10, "polvere_colore": Color(0.12, 0.11, 0.10), "ruggine": 0.10, "ruggine_viva": 0.3}],
	"acciaio": ["zincato", {}, {"ruvido_max": 0.65, "grasso": 0.22, "sporco_angoli": 0.6, "ruggine": 0.24, "ruggine_viva": 0.35}],
	"nero": BRUNITO,
	"rosso": ["plastica", {"tinta": Color(0.58, 0.035, 0.025), "rilievo": 0.4, "ruvido_min": 0.22, "ruvido_max": 0.42}, {"tinta": Color(0.48, 0.045, 0.032), "rilievo": 0.6, "ruvido_min": 0.24, "ruvido_max": 0.55, "grasso": 0.24, "sporco_angoli": 0.6, "polvere": 0.12}],
	"blu": ["plastica", {"tinta": Color(0.03, 0.14, 0.44), "rilievo": 0.4, "ruvido_min": 0.22, "ruvido_max": 0.42}, {"tinta": Color(0.04, 0.13, 0.36), "rilievo": 0.6, "ruvido_min": 0.24, "ruvido_max": 0.55, "grasso": 0.24, "sporco_angoli": 0.6, "polvere": 0.12}],
	"giallo": ["plastica", {"tinta": Color(0.88, 0.58, 0.035), "rilievo": 0.4, "ruvido_min": 0.25, "ruvido_max": 0.45}, {"tinta": Color(0.74, 0.50, 0.06), "rilievo": 0.6, "ruvido_min": 0.26, "ruvido_max": 0.58, "grasso": 0.24, "sporco_angoli": 0.65, "polvere": 0.15}],
	"gomma": ["gomma", {"passo_mm": 40.0}, {"passo_mm": 40.0, "ruvido_min": 0.30, "ruvido_max": 0.75, "grasso": 0.20, "polvere": 0.20, "sporco_angoli": 0.6}],
	"arancio": ["gomma", {"tinta": Color(3.6, 0.95, 0.10), "passo_mm": 34.0, "ruvido_min": 0.45, "ruvido_max": 0.80}, {"tinta": Color(3.1, 0.86, 0.12), "passo_mm": 34.0, "ruvido_min": 0.38, "ruvido_max": 0.78, "grasso": 0.16, "sporco_angoli": 0.6, "polvere": 0.10}],
	"grigio": ["plastica", {"tinta": Color(0.30, 0.31, 0.33), "rilievo": 0.5}, {"tinta": Color(0.27, 0.275, 0.285), "rilievo": 0.6, "grasso": 0.12, "sporco_angoli": 0.6, "polvere": 0.12}],
	"schermo": ["plastica", {"tinta": Color(0.008, 0.010, 0.013), "rilievo": 0.05, "ruvido_min": 0.03, "ruvido_max": 0.08, "smusso": 0.0}, {"tinta": Color(0.010, 0.012, 0.015), "rilievo": 0.08, "ruvido_min": 0.05, "ruvido_max": 0.16, "smusso": 0.0}],
	"bianco": ["smalto_chiaro", {}, {"tinta": Color(0.76, 0.75, 0.69), "polvere": 0.15, "sporco_angoli": 0.5}],
	"legno": ["legno", {}, {"tinta": Color(0.70, 0.60, 0.50), "ruvido_min": 0.24, "ruvido_max": 0.55, "grasso": 0.26, "polvere": 0.12}],
	"ottone": ["ottone", {}, {"tinta": Color(0.70, 0.55, 0.30), "sporco_angoli": 0.5}],
	"trasparente": ["plastica", {"tinta": Color(0.80, 0.88, 0.92), "opaco": 0.22, "rilievo": 0.2, "ruvido_min": 0.08, "ruvido_max": 0.22}, {"tinta": Color(0.76, 0.78, 0.72), "opaco": 0.34, "rilievo": 0.3, "ruvido_min": 0.14, "ruvido_max": 0.40, "polvere": 0.15}],
}
## Lo stesso colore, ma un'altra materia: "inizio del nome materiale".
const ATTREZZI_DIVERSI := {
	"carrello rosso": SMALTO_ROSSO, "cric rosso": SMALTO_ROSSO, "cavalletti rosso": SMALTO_ROSSO, "compressore_molle rosso": SMALTO_ROSSO, "gru blu": SMALTO_BLU, "cric_cambio blu": SMALTO_BLU,
	"carrello nero": ["vernice", SATINATA, {"ruvido_min": 0.32, "ruvido_max": 0.70, "polvere": 0.22, "sporco_angoli": 0.6, "macchia_mm": 110.0}], "pannello_forato nero": ["vernice", SATINATA, {"ruvido_min": 0.32, "ruvido_max": 0.70, "polvere": 0.22}],
	"pannello_forato acciaio": ["fondo_grigio", {"tinta": Color(0.40, 0.41, 0.42), "uniforme": 0.8, "smusso": 0.0}, {"tinta": Color(0.36, 0.365, 0.37), "uniforme": 0.5, "smusso": 0.0, "macchia_mm": 160.0, "chiazza_mm": 700.0, "polvere": 0.25}],
	"cric nero": ["vernice", SATINATA, V_VERNICE], "cric_cambio nero": ["vernice", SATINATA, V_VERNICE], "gru nero": ["vernice", SATINATA, V_VERNICE],
	"avvitatore nero": NERA, "centradisco nero": NERA, "tester nero": NERA, "multimetro nero": NERA, "oscilloscopio nero": NERA, "scanner nero": NERA, "pinza_amperometrica nero": NERA,
	"oscilloscopio blu": ["gomma", {"tinta": Color(0.14, 0.62, 2.1), "passo_mm": 34.0}, {"tinta": Color(0.15, 0.56, 1.8), "passo_mm": 34.0, "ruvido_max": 0.78, "grasso": 0.14, "sporco_angoli": 0.6, "polvere": 0.10}], "scanner rosso": ["gomma", {"tinta": Color(2.7, 0.14, 0.09), "passo_mm": 34.0}, {"tinta": Color(2.3, 0.16, 0.10), "passo_mm": 34.0, "ruvido_max": 0.78, "grasso": 0.14, "sporco_angoli": 0.6, "polvere": 0.10}],
	 "vaschetta nero": ["plastica", {"smusso": 0.0, "ruvido_min": 0.35, "ruvido_max": 0.65}, {"smusso": 0.0, "ruvido_min": 0.30, "ruvido_max": 0.70, "grasso": 0.42, "polvere": 0.20}], "goniometro nero": NERA, "dinamo nero": NERA, "cacciaspine nero": BRUNITO,
}

const V_FRENO := {"tinta": Color(0.44, 0.42, 0.40), "ruggine": 0.44, "ruggine_viva": 0.22, "polvere": 0.82, "sporco_angoli": 0.85}  ## Anni di strada, non decenni: ruggine a chiazze sotto la polvere.
const SATINATA_BLU := {"tinta": Color(0.03, 0.12, 0.34), "ruvido_min": 0.30, "ruvido_max": 0.60}
const PASTIGLIA := {"piastra": ["vernice", SATINATA, V_VERNICE], "attrito": ["attrito", {}, {"tinta": Color(0.80, 0.76, 0.72), "ruvido_min": 0.42, "ruvido_max": 0.8, "polvere": 0.4}], "lamierino": ["fosfatato", {}, {"polvere": 0.7, "sporco_angoli": 0.8, "ruggine": 0.3, "ruggine_viva": 0.3}]}
## id -> materiale del GLB -> [base, ritocchi da nuovo, ritocchi da usato, {variante: altri ritocchi}]
const PEZZI := {
	"cerchio_ant": {
		"vernice": ["vernice", {"tinta": Color(0.50, 0.51, 0.525), "metallo": 0.55, "ruvido_min": 0.46, "ruvido_max": 0.58, "rilievo": 0.20, "lacca": 0.10, "scaglie": 0.6, "uniforme": 1.0},
			{"tinta": Color(0.36, 0.355, 0.35), "metallo": 0.45, "ruvido_min": 0.52, "ruvido_max": 0.74, "rilievo": 0.25, "lacca": 0.0, "scaglie": 0.3, "uniforme": 0.8, "macchia_mm": 190.0, "chiazza_mm": 500.0, "polvere": 0.44, "polvere_colore": Color(0.060, 0.047, 0.038), "sporco_angoli": 0.95}],
		"tappo": ["plastica", {}, {"polvere": 0.5}]},
	"pneumatico_ant": {
		"battistrada": ["gomma", {"smusso": 0.0}, {"smusso": 0.0, "polvere": 0.45, "sporco_angoli": 0.8, "tinta": Color(0.55, 0.54, 0.52)}],
		"fianco": ["gomma", {"fianco": true, "smusso": 0.0, "ruvido_min": 0.30, "ruvido_max": 0.85, "rilievo": 0.22}, {"fianco": true, "smusso": 0.0, "rilievo": 0.35, "polvere": 0.48, "polvere_colore": Color(0.17, 0.155, 0.135), "tinta": Color(0.60, 0.585, 0.56)}]},
	"bullone_ruota": {"zinco": ["fosfatato", {"tinta": Color(0.20, 0.20, 0.21)}, {"tinta": Color(0.30, 0.27, 0.24), "ruggine": 0.55, "ruggine_viva": 0.42, "polvere": 0.45, "sporco_angoli": 0.65}]},
	"valvola_ruota": {"alluminio": ["alluminio", {}, {"tinta": Color(0.62, 0.62, 0.60), "ruvido_min": 0.55, "ruvido_max": 0.95, "polvere": 0.45, "polvere_colore": Color(0.62, 0.62, 0.58), "sporco_angoli": 0.8}], "gomma": ["gomma", {}, V_GOMMA], "tappo": ["plastica", {}, {"polvere": 0.5}], "plastica": ["plastica", {}, V_PLASTICA]},
	"disco_freno_ant": {
		"ghisa_grezza": ["ghisa", {"tinta": Color(0.17, 0.165, 0.16), "ruvido_min": 0.65, "ruvido_max": 0.95, "smusso": 0.0}, {"tinta": Color(0.16, 0.12, 0.10), "ruvido_min": 0.7, "ruvido_max": 1.0, "ruggine": 0.70, "polvere": 0.7, "smusso": 0.0}],
		"ghisa_tornita": ["tornito", {}, {}],
		"ghisa_ossidata": ["ghisa", {}, {"ruggine": 0.80, "ruggine_viva": 0.24, "polvere": 0.86, "sporco_angoli": 0.70, "smusso": 0.0}],
		"pista_frenante": ["tornito", {"tinta": Color(1.0, 0.985, 0.96), "tornitura": 0.45, "solchi": 0.05, "fasce": 0.06, "anisotropia": 0.6, "ruvido_min": 0.48, "ruvido_max": 0.58},
			{"tinta": Color(1.0, 0.975, 0.94), "tornitura": 0.35, "solchi": 0.42, "fasce": 0.60, "anisotropia": 0.75, "ruvido_min": 0.30, "ruvido_max": 0.42, "polvere": 0.06}]},
	"pastiglia_int_ant": PASTIGLIA,
	"pastiglia_est_ant": PASTIGLIA,
	"pastiglia_freno_post": PASTIGLIA,
	"pinza_freno_ant": {"fusione": ["ghisa_zincata", {}, V_FRENO], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"pistoncino_freno_ant": {"cromo": ["cromo", {}, {"ruvido_min": 0.10, "ruvido_max": 0.5, "ruggine": 0.42, "ruggine_viva": 0.5, "polvere": 0.25, "sporco_angoli": 0.5}]},
	"disco_freno_post": {
		"ghisa_tornita": ["tornito", {}, {}],
		"ghisa_ossidata": ["ghisa", {}, {"ruggine": 0.80, "ruggine_viva": 0.24, "polvere": 0.86, "sporco_angoli": 0.70, "smusso": 0.0}],
		"pista_frenante": ["tornito", {"tinta": Color(1.0, 0.985, 0.96), "tornitura": 0.45, "solchi": 0.05, "fasce": 0.06, "anisotropia": 0.6, "ruvido_min": 0.48, "ruvido_max": 0.58},
			{"tinta": Color(1.0, 0.975, 0.94), "tornitura": 0.35, "solchi": 0.42, "fasce": 0.60, "anisotropia": 0.75, "ruvido_min": 0.30, "ruvido_max": 0.42, "polvere": 0.06}]},
	"pinza_freno_post": {"fusione": ["ghisa_zincata", {}, V_FRENO], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO], "ruggine": ["ghisa", {}, {"tinta": Color(0.40, 0.17, 0.07), "ruggine": 0.9, "ruggine_viva": 0.6, "ruvido_min": 0.75, "ruvido_max": 1.0}]},
	"pistoncino_freno_post": {"cromo": ["cromo", {}, {"ruvido_min": 0.10, "ruvido_max": 0.5, "ruggine": 0.42, "ruggine_viva": 0.5, "polvere": 0.25, "sporco_angoli": 0.5}]},
	"madrevite_freno_post": {"acciaio": ["cementato", {}, {"grasso": 0.5, "sporco_angoli": 0.6, "ruggine": 0.3, "ruggine_viva": 0.3}]},
	"motorino_freno_post": {"plastica": ["plastica", GOFFRATA, V_PLASTICA_FUORI], "zinco": ["zincato", {}, V_ZINCO], "gomma": ["gomma", {}, V_GOMMA], "ossido": OSSIDO, "contatti": ["ottone", {}, {"polvere": 0.2}]},
	"alberino_freno_post": {"acciaio": ["cementato", {}, {"grasso": 0.5, "sporco_angoli": 0.6, "ruggine": 0.3, "ruggine_viva": 0.3}]},
	"vite_motorino_post": ZINCO,
	"supporto_pinza_post": {"fusione": ["ghisa", {}, V_FRENO], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "inox": ["acciaio", {}, {"ruggine": 0.24, "ruggine_viva": 0.35, "polvere": 0.6, "sporco_angoli": 0.7}]},
	"mozzo_post": {"tornito": ["tornito", {}, {"ruggine": 0.46, "ruggine_viva": 0.35, "polvere": 0.45, "sporco_angoli": 0.6}], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "forgiato": ["forgiato", {}, {"ruggine": 0.48, "ruggine_viva": 0.3, "polvere": 0.6, "sporco_angoli": 0.8}], "gomma": ["gomma", {}, V_GOMMA], "sfere": ["cromo", {}, {}], "gabbia": ["plastica", {"tinta": Color(0.34, 0.26, 0.12)}, {}], "colatura": ["olio", {}, {"tinta": Color(0.16, 0.055, 0.02), "ruvido_min": 0.12, "ruvido_max": 0.5}], "taglio": ["vernice", {"tinta": Color(0.62, 0.035, 0.025), "ruvido_min": 0.35, "ruvido_max": 0.6}, {}], "plastica": ["plastica", {}, V_PLASTICA], "zinco": ["zincato", {}, V_ZINCO]},
	"parapolvere_post": {"vernice": ["vernice", SATINATA, {"ruvido_min": 0.36, "ruvido_max": 0.82, "ruggine": 0.42, "ruggine_angoli": 0.3, "ruggine_spigoli": 0.45, "ruggine_viva": 0.38, "polvere": 0.72, "sporco_angoli": 0.8}]},
	"tubo_freno_post": {"gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"attacco_post": {"fusione": ["vernice", SATINATA, V_VERNICE], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55}], "taglio": ["vernice", {"tinta": Color(0.50, 0.03, 0.02)}, {"tinta": Color(0.50, 0.03, 0.02)}], "zinco": ["zincato", {}, V_ZINCO], "vernice": ["vernice", {}, V_VERNICE]},
	"gancio_pinza_post": {"acciaio": ["zincato", {}, {}]},
	"vite_pinza_post": ZINCO,
	"vite_supporto_post": ZINCO,
	"supporto_pinza_ant": {"fusione": ["ghisa", {}, V_FRENO], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "inox": ["acciaio", {}, {"ruggine": 0.24, "ruggine_viva": 0.35, "polvere": 0.6, "sporco_angoli": 0.7}]},
	"perno_guida_ant": {"zinco": ["zincato", {}, {"ruggine": 0.72, "ruggine_viva": 0.5, "polvere": 0.4, "sporco_angoli": 0.7, "grasso": 0.3}]},
	"cuffia_perno_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"mozzo_ant": {"tornito": ["tornito", {}, {"ruggine": 0.46, "ruggine_viva": 0.35, "polvere": 0.45, "sporco_angoli": 0.6}], "lavorato": ["lavorato", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruggine": 0.42, "ruggine_viva": 0.4, "polvere": 0.55, "sporco_angoli": 0.7}], "forgiato": ["forgiato", {}, {"ruggine": 0.48, "ruggine_viva": 0.3, "polvere": 0.6, "sporco_angoli": 0.8}], "gomma": ["gomma", {}, V_GOMMA], "sfere": ["cromo", {}, {}], "gabbia": ["plastica", {"tinta": Color(0.34, 0.26, 0.12)}, {}], "colatura": ["olio", {}, {"tinta": Color(0.16, 0.055, 0.02), "ruvido_min": 0.12, "ruvido_max": 0.5}], "taglio": ["vernice", {"tinta": Color(0.62, 0.035, 0.025), "ruvido_min": 0.35, "ruvido_max": 0.6}, {}]},
	"montante_ant": {"fusione": ["alluminio", {}, V_GETTO], "lavorato": ["lavorato", {}, {"tinta": Color(0.70, 0.70, 0.69), "polvere": 0.5, "sporco_angoli": 0.7}]},
	"braccio_ant": {"fusione": ["alluminio", {}, V_GETTO], "lavorato": ["lavorato", {}, {"tinta": Color(0.70, 0.70, 0.69), "polvere": 0.5, "sporco_angoli": 0.7}], "gomma": ["gomma", {}, V_GOMMA], "acciaio": ["zincato", {}, V_ZINCO], "staffa": ["alluminio", {}, V_GETTO], "perno": ["acciaio", {}, V_ACCIAIO], "cuffia": ["gomma", {}, V_GOMMA, {"sfera_lenta": {"grasso": 0.6}}]},
	"bussola_sfera_ant": ZINCO, "dado_sfera_ant": ZINCO, "dado_bielletta_ant": ZINCO, "vite_braccio_ant": ZINCO, "vite_staffa_braccio_ant": ZINCO, "vite_barra_ant": ZINCO,
	"telaietto_ant": {"vernice": ["vernice", SATINATA, {"ruvido_min": 0.32, "ruvido_max": 0.80, "ruggine": 0.13, "ruggine_angoli": 0.20, "ruggine_spigoli": 0.10, "ruggine_viva": 0.30, "polvere": 0.70, "sporco_angoli": 0.80}], "zinco": ["zincato", {}, V_ZINCO]},
	"longherone_ant": SCOCCA,
	"barra_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"bielletta_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "perno_alto": ["zincato", {}, V_ZINCO], "perno_basso": ["zincato", {}, V_ZINCO], "cuffia_alta": ["gomma", {}, V_GOMMA, {"consumata": {"grasso": 0.6}}], "cuffia_bassa": ["gomma", {}, V_GOMMA]},
	"gancio_pinza": {"acciaio": ["zincato", {}, {}]},
	"ammortizzatore_ant": {"vernice": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"olio": 0.55, "ruggine": 0.22}}], "cappello": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"olio": 0.7, "ruvido_max": 0.4}}], "cromo": ["cromo", {}, {"ruvido_min": 0.08, "ruvido_max": 0.35, "tinta": Color(0.80, 0.74, 0.62), "polvere": 0.2, "olio": 0.5}]},
	"molla_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"supporto_ammortizzatore_ant": {"fusione": ["alluminio", {}, V_GETTO], "lavorato": ["lavorato", {}, {"tinta": Color(0.70, 0.70, 0.69), "polvere": 0.5, "sporco_angoli": 0.7}], "acciaio": ["zincato", {}, V_ZINCO], "gomma": ["gomma", {}, V_GOMMA]},
	"cuscinetto_ammortizzatore_ant": {"plastica": ["plastica", {}, V_PLASTICA], "plastica_chiara": ["plastica", {"tinta": Color(0.30, 0.30, 0.31)}, {"tinta": Color(0.30, 0.28, 0.25), "polvere": 0.6, "sporco_angoli": 0.8}]},
	"tampone_ant": {"poliuretano": ["feltro", {"tinta": Color(1.25, 1.05, 0.55), "passo_mm": 60.0, "smusso": 0.0}, {"tinta": Color(0.75, 0.58, 0.32), "passo_mm": 60.0, "smusso": 0.0, "polvere": 0.45, "sporco_angoli": 0.6}]},
	"cuffia_ammortizzatore_ant": {"plastica": ["gomma", {}, V_GOMMA]},
	"dado_stelo_ant": ZINCO,
	"vite_duomo_ant": ZINCO,
	"vite_morsetto_ant": ZINCO,
	"staffa_tubo_ant": ZINCO,
	"duomo_ant": SCOCCA,
	"vite_pinza_ant": ZINCO,
	"vite_supporto_ant": ZINCO,
	"vite_mozzo_ant": ZINCO, "vite_mozzo_post": ZINCO,
	"vite_semiasse_ant": ZINCO,
	"semiasse_ant": {"giunto": ["lavorato", {"tinta": Color(0.72, 0.72, 0.73)}, {"tinta": Color(0.50, 0.46, 0.43), "ruggine": 0.50, "ruggine_viva": 0.35, "polvere": 0.5, "sporco_angoli": 0.7}, {"scatta": {"ruggine": 0.72, "ruggine_viva": 0.5}}], "albero": ["vernice", SATINATA, V_VERNICE],
		"interno": ["forgiato", {"tinta": Color(0.40, 0.40, 0.42)}, {"tinta": Color(0.40, 0.37, 0.35), "ruggine": 0.48, "ruggine_viva": 0.3, "polvere": 0.6, "sporco_angoli": 0.8}],
		"cuffia_ruota": ["gomma", {}, V_GOMMA, {"strappata": {"grasso": 0.75, "ruvido_max": 0.55}}], "cuffia_cambio": ["gomma", {}, V_GOMMA],
		"fascetta_giunto": ["zincato", {}, V_ZINCO], "fascetta_albero": ["zincato", {}, V_ZINCO], "fascetta_interno": ["zincato", {}, V_ZINCO]},
	"vite_disco_ant": ZINCO,
	"vite_tubo_ant": ZINCO,
	"vite_sensore_ant": ZINCO,
	"vite_parapolvere_ant": ZINCO,
	"tubo_freno_ant": {"gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"rondella_tubo_ant": {"rame": ["rame", {}, {"tinta": Color(0.50, 0.32, 0.24), "ruvido_max": 0.7, "polvere": 0.3, "sporco_angoli": 0.6}]},
	"raccordo_tubo_ant": {"zinco": ["zincato", {}, V_ZINCO], "tubo_rigido": ["fosfatato", {}, V_ZINCO]},
	"sensore_giri_ant": {"plastica": ["plastica", {}, V_PLASTICA], "zinco": ["zincato", {}, V_ZINCO], "contatti": ["ottone", {}, {"polvere": 0.2}], "tenuta": ["gomma", {"tinta": Color(0.10, 1.35, 0.72)}, {"tinta": Color(0.12, 0.95, 0.55), "polvere": 0.4}], "limatura": ["ghisa", {}, {"ruggine": 0.3}]},
	"sensore_giri_post": {"plastica": ["plastica", {}, V_PLASTICA], "zinco": ["zincato", {}, V_ZINCO], "contatti": ["ottone", {}, {"polvere": 0.2}], "tenuta": ["gomma", {"tinta": Color(3.4, 1.5, 0.12)}, {"tinta": Color(2.4, 1.1, 0.16), "polvere": 0.3}], "ossido": OSSIDO},
	"parapolvere_ant": {"vernice": ["vernice", SATINATA, {"ruvido_min": 0.36, "ruvido_max": 0.82, "ruggine": 0.42, "ruggine_angoli": 0.3, "ruggine_spigoli": 0.45, "ruggine_viva": 0.38, "polvere": 0.72, "sporco_angoli": 0.8}, {"piegato": {"ruggine": 0.30}}]},
	"spia_pastiglie_ant": {"sonda": ["plastica", {"tinta": Color(0.55, 0.40, 0.17)}, {"tinta": Color(0.38, 0.29, 0.15), "polvere": 0.45}], "connettore": ["plastica", {}, V_PLASTICA], "filo": ["gomma", {"tinta": Color(0.75, 0.42, 0.20)}, {"tinta": Color(0.50, 0.33, 0.20), "polvere": 0.5}], "rame": ["rame", {}, {}]},
}
## Chi ha uno di questi valori usa lo shader della carrozzeria: vernice metallizzata, mastice, antirombo, fango, targa.
const CARROZZERIA := ["lacca", "antirombo", "sigillante", "schizzi", "uniforme", "ha_figura"]
## Inizio delle varianti che NON contano come pezzo vecchio. Il cerchio storto ha solo un difetto di forma.
const FRESCHE := ["nuov", "pront", "buon", "san", "storto", "destro", "sinistro", "carica", "attrezzo", "tappo", "sensore", "spaccato"]
## Viste con piu' pezzi rifatte per intero: usano l'officina. "usurati" li' invecchia tutto.
const VISTE := ["freno_anteriore", "freno_posteriore", "motorino_posteriore", "pinza_posteriore", "sospensione_anteriore", "braccio_anteriore", "semiasse_anteriore", "mozzo_anteriore", "mozzo_posteriore", "gamba_ant", "cassetta"]

## Mesh che portano con se' punto e normale di partenza: vedi a_riposo.
const FORMATO_RIPOSO := (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)

static var _indice := {}
static var _pronti := {}


static func conosce(id: String) -> bool:
	return PEZZI.has(id) or id in VISTE


## Per i materiali messi in material_overlay: gonfiati di 0,3 mm, altrimenti in OpenGL lo strato di sotto li buca a macchie.
static func strato(m: StandardMaterial3D) -> StandardMaterial3D:
	m.grow = true
	m.grow_amount = 0.0003
	return m


## Ricetta di un materiale del GLB. Se il nome intero non c'e' vale l'inizio: "tratto" per tratto_0, tratto_1...
static func ricetta(id: String, nome: String) -> Array:
	if id.begins_with("attrezzo "):
		var chi := id.trim_prefix("attrezzo ")
		for k: String in ATTREZZI_DIVERSI:
			if k.ends_with(" " + nome) and chi.begins_with(k.trim_suffix(" " + nome)):
				return ATTREZZI_DIVERSI[k]
		return ATTREZZI.get(nome, [])
	return PEZZI[id].get(nome, PEZZI[id].get(nome.get_slice("_", 0), []))


static func e_vecchia(variante: String) -> bool:
	return not FRESCHE.any(func(f: String) -> bool: return variante.begins_with(f))


## Copia della mesh che ricorda dov'era ogni punto prima di piegarsi: senza, texture e ruggine scivolano su cuffie, tubi e molle.
static func a_riposo(mesh: Mesh) -> ArrayMesh:
	if mesh.has_meta("riposo"):
		return mesh
	var out := ArrayMesh.new()
	for i in mesh.get_blend_shape_count():
		out.add_blend_shape((mesh as ArrayMesh).get_blend_shape_name(i))
	out.blend_shape_mode = (mesh as ArrayMesh).blend_shape_mode
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		a[Mesh.ARRAY_CUSTOM0] = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).to_byte_array().to_float32_array()
		a[Mesh.ARRAY_CUSTOM1] = (a[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array().to_float32_array()
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, mesh.surface_get_blend_shape_arrays(s), {}, FORMATO_RIPOSO)
		out.surface_set_material(s, mesh.surface_get_material(s))
	out.set_meta("riposo", true)
	return out


## Veste i pezzi conosciuti sotto `radice`; gli altri restano com'erano. `vecchio` invecchia anche i pezzi che hanno un solo modello.
static func vesti(radice: Node3D, leggera := false, vecchio := false) -> int:
	var quanti := 0
	for n: Node in [radice] + radice.find_children("*", "Node3D", true, false):
		if not n.has_meta("pezzo") or not PEZZI.has(n.get_meta("pezzo")[0]):
			continue
		var p: Array = n.get_meta("pezzo")
		for m: MeshInstance3D in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
			var molle: bool = m.skin != null or m.mesh.get_blend_shape_count() > 0 or m.mesh.has_meta("riposo")
			if molle:
				m.mesh = a_riposo(m.mesh)
			for i in m.mesh.get_surface_count():
				var nome := m.mesh.surface_get_material(i).resource_name
				if not ricetta(p[0], nome).is_empty():
					var mat := materiale(p[0], nome, p[2], vecchio or e_vecchia(p[1]), leggera, quanti % 4, molle)
					if mat.get_shader_parameter("ha_figura"):  # il disegno della targa sta nel GLB
						mat.set_shader_parameter("t_figura", (m.mesh.surface_get_material(i) as BaseMaterial3D).albedo_texture)
					m.set_surface_override_material(i, mat)
		quanti += 1
	return quanti


## Un attrezzo di attrezzi.glb: `id` e' il nome del suo nodo.
static func vesti_attrezzo(m: MeshInstance3D, id: String, leggera := false, vecchio := false) -> void:
	for i in m.mesh.get_surface_count():
		m.set_surface_override_material(i, materiale("attrezzo " + id, m.mesh.surface_get_material(i).resource_name, "attrezzo_" + id, vecchio, leggera))


## Uno per pezzo, materiale e stato. `copia` sposta le macchie: quattro bulloni uguali non devono avere la stessa ruggine.
static func materiale(id: String, nome: String, modello: String, vecchio: bool, leggera: bool, copia := 0, molle := false) -> ShaderMaterial:
	var chiave := "%s|%s|%s|%s|%s|%d|%s" % [id, nome, modello, vecchio, leggera, copia, molle]
	if _pronti.has(chiave):
		return _pronti[chiave]
	var r := ricetta(id, nome)
	var v: Dictionary = BASI[r[0]].duplicate()
	v.merge(r[2 if vecchio else 1], true)
	if r.size() > 3:
		v.merge(r[3].get(modello.trim_prefix(id + "_").trim_suffix("_sx"), {}), true)
	var m := _fai(v, leggera)
	m.resource_name = nome
	m.set_shader_parameter("riposo", molle)
	m.set_shader_parameter("seme", Vector3(37.0, 11.0, 23.0) * copia + Vector3(id.hash() % 200, 0, id.hash() % 170))
	_metti_campo(m, modello)
	_pronti[chiave] = m
	return m


## Un materiale pulito con le sue modifiche, per oggetti di scena che non sono ricambi (il banco).
static func di_base(base: String, modifiche: Dictionary, leggera: bool, seme: Vector3) -> ShaderMaterial:
	var v: Dictionary = BASI[base].duplicate()
	v.merge(modifiche, true)
	var m := _fai(v, leggera)
	m.set_shader_parameter("seme", seme)
	return m


static func _fai(v: Dictionary, leggera: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	var tipo := "_trasparente" if v.has("opaco") else "_carrozzeria" if CARROZZERIA.any(func(k: String) -> bool: return v.has(k)) else ""
	m.shader = load("res://materiali/shader/superficie%s%s.gdshader" % [tipo, "_leggera" if leggera else ""])
	for t in ["colore", "orm", "normale"]:
		m.set_shader_parameter("t_" + t, load(TEXTURE % [v.t, t]))
	m.set_shader_parameter("t_tornito_normale", load(TEXTURE % ["tornito", "normale"]))
	m.set_shader_parameter("t_tornito_orm", load(TEXTURE % ["tornito", "orm"]))
	m.set_shader_parameter("t_ruggine_colore", load(TEXTURE % ["ruggine", "colore"]))
	m.set_shader_parameter("t_ruggine_normale", load(TEXTURE % ["ruggine", "normale"]))
	m.set_shader_parameter("t_macchie", load(TEXTURE % ["macchie", "dati"]))
	if v.get("solchi", 0.0) + v.get("fasce", 0.0) > 0.0:
		m.set_shader_parameter("t_righe", load("res://materiali/texture/righe_dati.png"))
	if v.get("fianco", false):
		m.set_shader_parameter("t_fianco", load(TEXTURE % ["fianco", "dati"]))
	if not v.has("polvere_colore"):
		v.polvere_colore = POLVERE
	if not v.has("colature"):  # dove c'e' ruggine l'acqua la porta giu'
		v.colature = 0.7 * smoothstep(0.35, 0.8, v.get("ruggine", 0.0))
	v.erase("t")
	for k in v:
		m.set_shader_parameter(k, v[k])
	return m


static func _metti_campo(m: ShaderMaterial, modello: String) -> void:
	if _indice.is_empty():
		_indice = JSON.parse_string(FileAccess.get_file_as_string(CAMPI + "indice.json"))
	if not _indice.has(modello):
		return
	var c: Dictionary = _indice[modello]
	m.set_shader_parameter("ha_campo", true)
	m.set_shader_parameter("t_campo", load(CAMPI + c.file + ".png"))
	m.set_shader_parameter("campo_min", Vector3(c.min_mm[0], c.min_mm[1], c.min_mm[2]))
	m.set_shader_parameter("campo_lati", Vector3(c.lati_mm[0], c.lati_mm[1], c.lati_mm[2]))
	m.set_shader_parameter("campo_raggio", c.raggio_mm)
	m.set_shader_parameter("guscio", c.get("guscio", false))
