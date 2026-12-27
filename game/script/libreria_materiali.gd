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

## id -> materiale del GLB -> [base, ritocchi da nuovo, ritocchi da usato, {variante: altri ritocchi}]
const PEZZI := {
	"disco_freno_ant": {
		"ghisa_tornita": ["tornito", {}, {}],
		"ghisa_ossidata": ["ghisa", {}, {"ruggine": 0.80, "ruggine_viva": 0.24, "polvere": 0.86, "sporco_angoli": 0.70, "smusso": 0.0}],
		"pista_frenante": ["tornito", {"tinta": Color(1.0, 0.985, 0.96), "tornitura": 0.45, "solchi": 0.05, "fasce": 0.06, "anisotropia": 0.6, "ruvido_min": 0.48, "ruvido_max": 0.58},
			{"tinta": Color(1.0, 0.975, 0.94), "tornitura": 0.35, "solchi": 0.42, "fasce": 0.60, "anisotropia": 0.75, "ruvido_min": 0.30, "ruvido_max": 0.42, "polvere": 0.06}]},
	"mozzo_ant": {
		"tornito": ["tornito", {}, {"ruggine": 0.72, "ruggine_viva": 0.62, "polvere": 0.40, "sporco_angoli": 0.6}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.55, "ruggine_viva": 0.5, "grasso": 0.3, "sporco_angoli": 0.5}]},
	"pinza_freno_ant": {
		"fusione": ["ghisa_zincata", {"sporco_angoli": 0.0}, {"tinta": Color(0.42, 0.41, 0.39), "ruggine": 0.50, "ruggine_angoli": 0.22, "ruggine_viva": 0.22, "polvere": 0.88, "sporco_angoli": 0.85, "grasso": 0.24}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.45, "ruggine_viva": 0.35, "polvere": 0.6, "sporco_angoli": 0.8}],
		"gomma": ["gomma", {}, {"polvere": 0.6, "sporco_angoli": 0.7}],
		"zinco": ["zincato", {}, {"ruggine": 0.45, "ruggine_viva": 0.5, "polvere": 0.4, "sporco_angoli": 0.7}]},
	"supporto_pinza_ant": {
		"fusione": ["ghisa", {}, {"tinta": Color(0.42, 0.40, 0.38), "ruggine": 0.62, "ruggine_viva": 0.30, "polvere": 0.80, "sporco_angoli": 0.85}],
		"lavorato": ["lavorato", {}, {"ruggine": 0.70, "ruggine_viva": 0.45, "polvere": 0.45, "sporco_angoli": 0.8}]},
	"pastiglia_freno_ant": {
		"vernice_nera": ["vernice", {"ruvido_min": 0.3, "ruvido_max": 0.7}, {"ruggine": 0.40, "ruggine_spigoli": 0.45, "ruggine_viva": 0.4, "polvere": 0.75, "sporco_angoli": 0.8}],
		"attrito": ["attrito", {}, {"tinta": Color(0.8, 0.76, 0.7), "polvere": 0.5}],
		"lamierino": ["fosfatato", {}, {"polvere": 0.7, "ruggine": 0.3, "sporco_angoli": 0.7}]},
	"pistoncino_freno_ant": {"cromo": ["cromo", {}, {"ruvido_max": 0.4, "ruggine": 0.22, "ruggine_viva": 0.4, "polvere": 0.35}]},
	"perno_guida_pinza_ant": {"zinco": ["zincato", {}, {"ruggine": 0.55, "ruggine_viva": 0.4, "polvere": 0.4, "grasso": 0.35, "sporco_angoli": 0.6}]},
	"perno_inferiore_pinza_ant": {"zinco": ["zincato", {}, {"ruggine": 0.72, "ruggine_viva": 0.45, "polvere": 0.4, "sporco_angoli": 0.6}]},
	"vite_supporto_ant": {"zinco": ["zincato", {"tinta": Color(0.86, 0.78, 0.56)}, {"ruggine": 0.6, "ruggine_viva": 0.45, "polvere": 0.45, "sporco_angoli": 0.6}]},
	"coppiglia_pinza_ant": {"acciaio": ["acciaio", {}, {"ruggine": 0.5, "ruggine_viva": 0.5, "polvere": 0.35}]},
	"cuscinetto_ruota_ant": {
		"acciaio": ["acciaio", {}, {"ruggine": 0.45, "ruggine_viva": 0.5, "grasso": 0.4, "polvere": 0.2}],
		"sfere": ["cromo", {}, {"grasso": 0.35}],
		"gomma": ["gomma", {}, {"polvere": 0.5}],
		"anello_magnetico": ["plastica", {"tinta": Color(0.10, 0.045, 0.03)}, {"polvere": 0.5}]},
	"vite_spina_disco_ant": {"fosfatato": ["fosfatato", {}, {"ruggine": 0.62, "ruggine_viva": 0.4, "polvere": 0.5, "sporco_angoli": 0.7}]},
	"vite_disco_ant": {"fosfatato": ["fosfatato", {}, {"ruggine": 0.62, "ruggine_viva": 0.4, "polvere": 0.5, "sporco_angoli": 0.7}]},
	"cerchio_ant": {
		"vernice": ["vernice", {}, {"ruvido_min": 0.30, "ruvido_max": 0.80, "ruggine": 0.17, "ruggine_angoli": 0.22, "ruggine_spigoli": 0.22, "ruggine_viva": 0.40, "polvere": 0.62, "sporco_angoli": 0.75, "spigoli_lucidi": 0.0}],
		"gomma": ["gomma", {}, {"polvere": 0.5}],
		"tappo": ["plastica", {}, {"polvere": 0.4}]},
	"pneumatico_ant": {
		"battistrada": ["gomma", {"smusso": 0.0}, {"smusso": 0.0, "polvere": 0.45, "sporco_angoli": 0.8, "tinta": Color(0.55, 0.54, 0.52)}],
		"fianco": ["gomma", {"fianco": true, "smusso": 0.0, "ruvido_min": 0.30, "ruvido_max": 0.85, "rilievo": 0.22}, {"fianco": true, "smusso": 0.0, "rilievo": 0.35, "polvere": 0.48, "polvere_colore": Color(0.17, 0.155, 0.135), "tinta": Color(0.60, 0.585, 0.56)}]},
	# --- Gruppo 1: avantreno
	"anello_cuscinetto_ant": {"acciaio_molle": ["fosfatato", {}, V_ACCIAIO]},
	"montante_ant": {"fusione": ["ghisa", {}, V_FUSIONE], "lavorato": ["lavorato", {}, {"ruggine": 0.68, "ruggine_viva": 0.42, "polvere": 0.40, "sporco_angoli": 0.7}]},
	"bullone_montante_ant": ZINCO, "dado_montante_ant": ZINCO,
	"ammortizzatore_ant": {
		"vernice": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"grasso": 0.72, "ruggine": 0.25}, "scarico": {"grasso": 0.35}}],
		"zinco": ["zincato", {}, V_ZINCO],
		"cromo": ["cromo", {}, {"ruvido_max": 0.32, "polvere": 0.20, "grasso": 0.25}]},
	"molla_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"piattello_superiore_ant": ZINCO,
	"cuscinetto_ammortizzatore_ant": {"acciaio": ["acciaio", {}, V_ACCIAIO], "sfere": ["cromo", {}, {"ruggine": 0.55, "ruggine_viva": 0.5, "grasso": 0.4}]},
	"supporto_ammortizzatore_ant": {"gomma": ["gomma", {}, V_GOMMA], "acciaio": ["zincato", {}, V_ZINCO]},
	"tampone_ant": {"poliuretano": ["schiuma", {}, {"tinta": Color(1.5, 1.15, 0.65), "polvere": 0.45, "sporco_angoli": 0.6}], "plastica": ["plastica", {}, V_PLASTICA]},
	"cuffia_ammortizzatore_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"dado_stelo_ant": ZINCO, "dado_duomo_ant": ZINCO,
	"scodellino_duomo_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"duomo_ant": SCOCCA, "culla_ant": SCOCCA,
	"braccio_ant": {
		"ghisa": ["ghisa", {"tinta": Color(0.34, 0.34, 0.35)}, V_FUSIONE],
		"canotti": ["zincato", {}, V_ZINCO],
		"gomma": ["gomma", {}, V_GOMMA],
		"perno": ["lavorato", {}, V_ACCIAIO],
		"cuffia": ["gomma", {}, V_GOMMA, {"usurato": {"grasso": 0.6}}]},
	"bullone_sfera_ant": ZINCO, "dado_sfera_ant": ZINCO, "bullone_braccio_ant": ZINCO, "bullone_braccio_ant_post": ZINCO,
	"bielletta_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA], "perno_alto": ["zincato", {}, V_ZINCO], "perno_basso": ["zincato", {}, V_ZINCO]},
	"dado_bielletta_ant": ZINCO,
	"barra_stabilizzatrice_ant": {"vernice": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"testina_sterzo_ant": {"fusione": ["ghisa", {"tinta": Color(0.40, 0.40, 0.42)}, V_FUSIONE], "perno": ["lavorato", {}, V_ACCIAIO], "cuffia": ["gomma", {}, V_GOMMA, {"usurata": {"grasso": 0.6}}]},
	"dado_testina_ant": ZINCO,
	"tirante_sterzo_ant": {"asta": ["acciaio", {}, V_ACCIAIO], "snodo": ["lavorato", {}, V_ACCIAIO], "zinco": ["zincato", {}, V_ZINCO]},
	"cuffia_sterzo_ant": {"soffietto": ["gomma", {}, V_GOMMA], "fascetta_scatola": ["zincato", {}, V_ZINCO], "fascetta_tirante": ["zincato", {}, V_ZINCO]},
	"scatola_sterzo_ant": {
		"alluminio": ["alluminio", {}, {"polvere": 0.72, "sporco_angoli": 0.85, "ruvido_max": 0.8, "grasso": 0.2}],
		"cremagliera": ["lavorato", {}, {"grasso": 0.55, "polvere": 0.2}],
		"pignone": ["lavorato", {}, V_ACCIAIO],
		"tappo": ["plastica", {}, V_PLASTICA]},
	"vite_scatola_sterzo": ZINCO,
	"traversa_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"semiasse_ant": {
		"giunto": ["lavorato", {"tinta": Color(0.72, 0.72, 0.74)}, {"ruggine": 0.66, "ruggine_viva": 0.38, "polvere": 0.45, "sporco_angoli": 0.7}, {"strappata": {"grasso": 0.4}}],
		"albero": ["vernice", SATINATA, V_VERNICE],
		"interno": ["lavorato", {"tinta": Color(0.72, 0.72, 0.74)}, {"ruggine": 0.60, "ruggine_viva": 0.35, "polvere": 0.45, "sporco_angoli": 0.7}],
		"gomma": ["gomma", {}, V_GOMMA, {"strappata": {"grasso": 0.62}}],
		"gomma_cambio": ["gomma", {}, V_GOMMA]},
	"dado_semiasse_ant": ZINCO,
	"sensore_abs_ant": {"plastica": ["plastica", {}, V_PLASTICA], "cavo": ["gomma", {}, V_GOMMA], "connettore": ["plastica", {}, V_PLASTICA], "limatura": ["ghisa", {}, {"ruggine": 0.3}]},
	"vite_sensore_ant": ZINCO,
	"tubo_freno_ant": {"gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"raccordo_tubo_freno_ant": {"zinco": ["zincato", {}, V_ZINCO], "tubo_rigido": ["fosfatato", {}, V_ZINCO]},
	# --- Gruppo 2: freno e assale posteriori
	"tamburo_post": {
		"ghisa": ["ghisa", {"tinta": Color(0.42, 0.42, 0.43)}, {"ruggine": 0.78, "ruggine_viva": 0.28, "polvere": 0.80, "sporco_angoli": 0.8}],
		"pista": ["tornito", {"tornitura": 0.6}, {"tornitura": 0.8, "ruvido_min": 0.32, "ruvido_max": 0.5, "polvere": 0.25, "polvere_colore": Color(0.115, 0.095, 0.080), "sporco_angoli": 0.7}]},
	"ganascia_post": {"vernice": ["vernice", SATINATA, V_TAMBURO], "attrito": ["attrito", {}, {"tinta": Color(0.72, 0.68, 0.62), "polvere": 0.45, "polvere_colore": Color(0.115, 0.095, 0.080)}]},
	"cilindretto_post": {
		"ghisa": ["ghisa", {}, V_TAMBURO, {"perde": {"grasso": 0.55}}],
		"pistoncini": ["acciaio", {}, {"ruggine": 0.3, "polvere": 0.3}],
		"gomma": ["gomma", {}, V_GOMMA, {"perde": {"grasso": 0.75}}],
		"zinco": ["zincato", {}, V_ZINCO]},
	"registro_post": {"zinco": ["zincato", {}, V_TAMBURO], "acciaio": ["acciaio", {}, V_TAMBURO]},
	"leva_freno_mano_post": TAMBURO_ZINCO,
	"cavo_freno_mano_post": {"fune": ["acciaio", {}, V_TAMBURO], "zinco": ["zincato", {}, V_TAMBURO], "molla": ["acciaio", {}, V_TAMBURO], "gomma": ["gomma", {}, V_GOMMA]},
	"molla_superiore_post": TAMBURO_ZINCO, "molla_inferiore_post": TAMBURO_ZINCO,
	"fermo_ganascia_post": {"perno": ["acciaio", {}, V_TAMBURO], "zinco": ["zincato", {}, V_TAMBURO], "molla": ["acciaio", {}, V_TAMBURO]},
	"piatto_post": {"vernice": ["vernice", SATINATA, {"ruvido_min": 0.4, "ruvido_max": 0.85, "ruggine": 0.36, "ruggine_spigoli": 0.1, "ruggine_viva": 0.25, "polvere": 0.78, "sporco_angoli": 0.85}], "zinco": ["zincato", {}, V_TAMBURO]},
	"mozzo_post": {
		"acciaio": ["lavorato", {}, {"ruggine": 0.60, "ruggine_viva": 0.38, "polvere": 0.45, "sporco_angoli": 0.7}],
		"anello": ["acciaio", {}, V_ACCIAIO],
		"gomma": ["gomma", {}, V_GOMMA],
		"magnete": ["plastica", {"tinta": Color(0.10, 0.045, 0.03)}, {"polvere": 0.5}]},
	"dado_mozzo_post": ZINCO, "coperchietto_post": ZINCO, "vite_cilindretto_post": ZINCO,
	"fuso_post": {"acciaio": ["lavorato", {}, {"grasso": 0.45, "ruggine": 0.35, "ruggine_viva": 0.35, "polvere": 0.3}]},
	"assale_post": {"vernice": ["vernice", SATINATA, V_VERNICE, {"arrugginito": {"ruggine": 0.32, "ruggine_spigoli": 0.0, "ruggine_viva": 0.25}}]},
	"molla_post": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"ammortizzatore_post": {
		"vernice": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"grasso": 0.72, "ruggine": 0.25}}],
		"vernice.001": ["vernice", SATINATA, V_VERNICE, {"trasudante": {"grasso": 0.72, "ruggine": 0.25}}],
		"parapolvere": ["plastica", {}, V_PLASTICA],
		"cromo": ["cromo", {}, {"ruvido_max": 0.32, "polvere": 0.20, "grasso": 0.25}],
		"gomma_basso": ["gomma", {}, V_GOMMA], "gomma_alto": ["gomma", {}, V_GOMMA],
		"canotto_basso": ["zincato", {}, V_ZINCO], "canotto_alto": ["zincato", {}, V_ZINCO]},
	"boccola_assale_post": {"canotto": ["zincato", {}, V_ZINCO], "anello": ["acciaio", {}, V_ACCIAIO], "gomma": ["gomma", {}, V_GOMMA]},
	"staffa_assale_post": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"tampone_post": {"poliuretano": ["schiuma", {}, {"tinta": Color(1.5, 1.15, 0.65), "polvere": 0.45, "sporco_angoli": 0.6}]},
	"piattello_molla_post": {"gomma": ["gomma", {}, V_GOMMA]},
	"vite_ammortizzatore_post": ZINCO, "bullone_ammortizzatore_post": ZINCO, "bullone_boccola_post": ZINCO, "dado_assale_post": ZINCO, "vite_staffa_assale_post": ZINCO,
	"scocca_post": SCOCCA,
	# --- Gruppo 3: sterzo, impianto freni, freno a mano
	"albero_sterzo": {
		"forcella_pignone": ["fosfatato", {}, V_DENTRO], "forcella_piantone": ["fosfatato", {}, V_DENTRO],
		"asta": ["acciaio", {}, V_DENTRO],
		"crociera_bassa": ["zincato", {}, V_DENTRO], "crociera_alta": ["zincato", {}, V_DENTRO]},
	"bullone_snodo_sterzo": DENTRO_ZINCO, "vite_volante": DENTRO_ZINCO,
	"piantone_sterzo": {
		"tubo": ["vernice", SATINATA, V_DENTRO],
		"albero": ["lavorato", {}, V_DENTRO],
		"riduttore": ["alluminio", {}, V_DENTRO],
		"motore": ["vernice", SATINATA, V_DENTRO],
		"centralina": ["plastica", {}, V_DENTRO],
		"staffa": ["zincato", {}, V_DENTRO]},
	"volante": {  # la corona usata e' lucida dove passano le mani
		"corona": ["plastica", {"passo_mm": 34.0, "rilievo": 1.1, "ruvido_min": 0.48, "ruvido_max": 0.78}, {"passo_mm": 34.0, "rilievo": 0.45, "ruvido_min": 0.22, "ruvido_max": 0.48, "sporco_angoli": 0.3}],
		"razze": ["plastica", {"tinta": Color(0.075, 0.075, 0.078), "ruvido_min": 0.40, "ruvido_max": 0.70}, V_DENTRO],
		"coperchio": ["plastica", {"passo_mm": 40.0, "rilievo": 1.0, "ruvido_min": 0.45, "ruvido_max": 0.75}, V_DENTRO]},
	"pedale_freno": {
		"braccio": ["vernice", SATINATA, V_DENTRO],
		"gomma": ["gomma", {}, {"ruvido_min": 0.25, "ruvido_max": 0.6, "polvere": 0.55, "sporco_angoli": 0.8}],
		"supporto": ["zincato", {}, V_DENTRO], "perno": ["acciaio", {}, V_DENTRO], "spinotto": ["zincato", {}, V_DENTRO]},
	"servofreno": {
		"guscio": ["vernice", SATINATA, V_VANO],
		"membrana": ["gomma", {}, {"polvere": 0.2}],
		"piatto": ["zincato", {"tinta": Color(0.98, 0.76, 0.34)}, {"polvere": 0.2}],
		"corpo_valvola": ["plastica", {"tinta": Color(0.52, 0.50, 0.44)}, {"polvere": 0.2}],
		"filtro": ["schiuma", {"tinta": Color(1.9, 1.8, 1.55)}, {"tinta": Color(0.9, 0.85, 0.7), "polvere": 0.4}],
		"piattello": ["gomma", {}, {}], "disco": ["gomma", {}, {}],
		"asta": ["acciaio", {}, {"grasso": 0.2}], "puntale": ["zincato", {}, V_DENTRO],
		"molla": ["acciaio", {}, {"ruggine": 0.2}]},
	"dado_servofreno": DENTRO_ZINCO, "dado_pompa_freni": VANO_ZINCO,
	"pompa_freni": {"alluminio": ["alluminio", {}, V_VANO, {"trafila": {"grasso": 0.4}}], "pistone_a": ["lavorato", {}, {}], "pistone_b": ["lavorato", {}, {}]},
	"serbatoio_freni": {
		"plastica": ["plastica", {"tinta": Color(0.80, 0.78, 0.66), "opaco": 0.24, "rilievo": 0.3}, {"tinta": Color(0.74, 0.62, 0.38), "opaco": 0.50, "rilievo": 0.3, "polvere": 0.35, "sporco_angoli": 0.5}],
		"liquido": ["plastica", {"tinta": Color(0.60, 0.44, 0.02), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}, {"tinta": Color(0.26, 0.13, 0.03), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}],
		"tappo": ["plastica", {}, V_VANO_PLASTICA], "gommino_a": ["gomma", {}, V_GOMMA], "gommino_b": ["gomma", {}, V_GOMMA]},
	"centralina_abs": {
		"alluminio": ["alluminio", {}, V_VANO], "motore": ["vernice", SATINATA, V_VANO],
		"centralina": ["plastica", {}, V_VANO_PLASTICA], "staffa": ["zincato", {}, V_VANO]},
	"fascetta_tubi_freno": {"plastica": PLASTICA_FUORI},
	"tubi_freno": {
		"mandata_a": TUBO_RIGIDO, "mandata_b": TUBO_RIGIDO, "ant_sx": TUBO_RIGIDO, "ant_dx": TUBO_RIGIDO, "post_sx": TUBO_RIGIDO, "post_dx": TUBO_RIGIDO,
		"raccordi": ["zincato", {}, V_ZINCO], "raccordi_pompa": ["zincato", {}, V_VANO]},
	"tubo_assale_post": {"tubo": TUBO_RIGIDO, "raccordo": ["zincato", {}, V_ZINCO]},
	"tubo_freno_post": {"gomma": ["gomma", {}, V_GOMMA], "zinco": ["zincato", {}, V_ZINCO]},
	"tubo_depressione": {
		"gomma": ["gomma", {}, V_GOMMA], "gommino": ["gomma", {}, V_GOMMA],
		"valvola": ["plastica", {"tinta": Color(0.16, 0.17, 0.18)}, V_VANO_PLASTICA], "attacco": ["plastica", {}, V_VANO_PLASTICA]},
	"leva_freno_mano": {
		"leva": ["vernice", SATINATA, V_DENTRO],
		"manico": ["plastica", {"passo_mm": 34.0, "rilievo": 1.0, "ruvido_min": 0.45, "ruvido_max": 0.75}, {"passo_mm": 34.0, "rilievo": 0.4, "ruvido_min": 0.22, "ruvido_max": 0.5, "sporco_angoli": 0.4}],
		"pulsante": ["plastica", {"tinta": Color(0.20, 0.20, 0.21)}, V_DENTRO],
		"supporto": ["zincato", {}, V_DENTRO], "perno": ["acciaio", {}, V_DENTRO], "tirante": ["zincato", {}, V_ZINCO], "spina": ["acciaio", {}, V_DENTRO],
		"bilanciere": ["zincato", {}, V_ZINCO], "registro": ["zincato", {}, V_ZINCO], "fermo_dx": ["zincato", {}, V_ZINCO], "fermo_sx": ["zincato", {}, V_ZINCO]},
	"cavo_freno_mano": {"guaina": ["plastica", {}, V_PLASTICA], "capo": ["zincato", {}, V_ZINCO], "fune": ["acciaio", {}, V_ACCIAIO], "fermacavo": ["zincato", {}, V_ZINCO]},
	"bottiglia_spurgo": {
		"vaso": ["plastica", {"tinta": Color(0.88, 0.90, 0.92), "opaco": 0.30, "rilievo": 0.2}, {"tinta": Color(0.88, 0.90, 0.92), "opaco": 0.36, "rilievo": 0.2, "polvere": 0.2}],
		"liquido": ["plastica", {"tinta": Color(0.42, 0.24, 0.06), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}, {"tinta": Color(0.30, 0.16, 0.04), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}],
		"tappo": ["plastica", {}, V_DENTRO]},
	# --- Gruppo 6: raffreddamento, aria e riscaldamento
	"radiatore": {  # davanti prende moscerini e terra
		"tubi": ["alluminio", {"tinta": Color(0.74, 0.74, 0.75)}, {"tinta": Color(0.50, 0.49, 0.47), "macchia_mm": 90.0, "polvere": 0.62, "sporco_angoli": 0.7}],
		"alette": ["alluminio", {"tinta": Color(0.86, 0.86, 0.87), "lamelle_mm": 1.25, "smusso": 0.0}, {"tinta": Color(0.52, 0.49, 0.45), "lamelle_mm": 1.25, "smusso": 0.0, "macchia_mm": 105.0, "polvere": 0.78}],
		"vaschette": ["plastica", GOFFRATA, V_GOFFRATA],
		"crosta": ["incrostazione", {"tinta": Color(0.85, 0.42, 0.46)}, {"tinta": Color(0.85, 0.42, 0.46)}]},
	"elettroventola": {
		"telaio": ["plastica", GOFFRATA, V_GOFFRATA], "girante": ["plastica", {}, V_VANO_PLASTICA],
		"motore": ["zincato", {}, V_VANO, {"bruciata": {"calore": 0.55, "ruggine": 0.40}}]},
	"gommino_radiatore": {"gomma": ["gomma", {}, V_GOMMA]},
	"manicotto_superiore": {"gomma": ["gomma", {}, V_MANICOTTO, {"gonfio": UNTO}]},
	"manicotto_inferiore": {"gomma": ["gomma", {}, V_MANICOTTO]},
	"manicotto_riscaldamento": {"gomma": ["gomma", {}, V_MANICOTTO, {"gonfio": UNTO}]},
	"manicotto_ritorno": {"gomma": ["gomma", {}, V_MANICOTTO]},
	"fascetta_grande": INOX, "fascetta_media": INOX, "fascetta_riscaldamento": INOX,
	"tubo_acqua": {"ferro": ["zincato", {}, V_VANO, {"arrugginito": {"ruggine": 0.80, "ruggine_viva": 0.45}}], "guarnizione": ["gomma", {}, V_GOMMA]},
	"tappo_vaschetta": {"tappo": ["plastica", {"tinta": Color(0.025, 0.09, 0.34)}, {"tinta": Color(0.07, 0.13, 0.30), "ruvido_min": 0.45, "ruvido_max": 0.85, "polvere": 0.5, "sporco_angoli": 0.75}], "guarnizione": ["gomma", {}, V_GOMMA], "valvola": ["plastica", {}, V_PLASTICA]},
	"vaschetta_acqua": {  # ingiallisce: da vecchia il livello si legge male
		"plastica": ["plastica", {"tinta": Color(0.80, 0.81, 0.78), "opaco": 0.20, "smusso": 0.0, "rilievo": 0.3}, {"tinta": Color(0.70, 0.56, 0.30), "opaco": 0.55, "smusso": 0.0, "rilievo": 0.4, "polvere": 0.40, "sporco_angoli": 0.55}],
		"liquido": ["plastica", ANTIGELO, {"tinta": Color(0.36, 0.12, 0.045), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}],
		"liquido_sotto": ["plastica", ANTIGELO, {"tinta": Color(0.36, 0.12, 0.045), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}]},
	"vite_ventola": VANO_ZINCO, "vite_tubo_acqua": ZINCO, "vite_filtro_aria": VANO_ZINCO, "vite_riscaldatore": DENTRO_ZINCO,
	"vite_spurgo_radiatore": {"zinco": ["plastica", {}, V_VANO_PLASTICA]},  # di plastica, il nome nel modello inganna
	"vite_spurgo_riscaldamento": {"plastica": ["plastica", {"tinta": Color(0.50, 0.025, 0.02)}, {"tinta": Color(0.42, 0.05, 0.035), "polvere": 0.45, "sporco_angoli": 0.6}]},
	"scatola_filtro": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA]},
	"coperchio_filtro": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA]},
	"presa_aria": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA]},
	"manicotto_aria": {"gomma": ["gomma", {"tinta": Color(0.50, 0.50, 0.50)}, V_MANICOTTO]},
	"filtro_aria": {
		"bordo": ["schiuma", {"tinta": Color(3.0, 1.45, 0.22), "passo_mm": 40.0, "rilievo": 0.3}, {"tinta": Color(1.6, 0.95, 0.28), "passo_mm": 40.0, "rilievo": 0.4, "polvere": 0.40, "sporco_angoli": 0.6}],
		"carta": ["smalto_chiaro", {"tinta": Color(0.86, 0.77, 0.56), "ruvido_min": 0.82, "ruvido_max": 1.0, "smusso": 0.0}, {"tinta": Color(0.30, 0.26, 0.20), "ruvido_min": 0.85, "ruvido_max": 1.0, "smusso": 0.0, "polvere": 0.85, "polvere_colore": Color(0.060, 0.052, 0.044), "sporco_angoli": 0.9}]},
	"gancio_filtro": {"acciaio": ["zincato", {}, V_VANO]},
	"guarnizione_farfalla": {"gomma": ["gomma", {}, V_GOMMA]},
	"tubo_vapori_olio": {"gomma": ["gomma", {}, V_MANICOTTO, {"tappato": UNTO}], "morchia": ["incrostazione", {}, {"tinta": Color(0.62, 0.48, 0.26), "ruvido_min": 0.15, "ruvido_max": 0.42}]},
	"tubi_riscaldamento": {"plastica": ["plastica", {}, V_VANO_PLASTICA]},
	"radiatore_riscaldamento": {"alette": ["alluminio", {"tinta": Color(0.80, 0.80, 0.81), "smusso": 0.0}, {"tinta": Color(0.52, 0.51, 0.49), "smusso": 0.0, "polvere": 0.62, "polvere_colore": POLVERE_CASA}, {"perde": {"tinta": Color(0.44, 0.52, 0.46)}}], "vaschetta": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"mezza_scatola_dx": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"mezza_scatola_sx": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"riparo_tubi": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"sportello_miscela": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"sportelli_aria": {"alto": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "piedi": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "ricircolo": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"guarnizione_paratia": {"spugna": ["schiuma", {"tinta": Color(0.30, 0.30, 0.31), "passo_mm": 16.0}, {"tinta": Color(0.50, 0.47, 0.42), "passo_mm": 16.0, "polvere": 0.5, "sporco_angoli": 0.6}]},
	"ventola_abitacolo": {"girante": ["plastica", {}, {"polvere": 0.72, "polvere_colore": POLVERE_CASA, "sporco_angoli": 0.9}], "corpo": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "motore": ["zincato", {}, V_DENTRO, {"bruciata": {"calore": 0.60}}]},
	"resistenza_ventola": {"plastica": ["plastica", {"tinta": Color(0.34, 0.30, 0.21), "ruvido_min": 0.4, "ruvido_max": 0.7}, {"tinta": Color(0.30, 0.26, 0.18), "ruvido_min": 0.4, "ruvido_max": 0.8, "carbone": 0.58, "polvere": 0.3}]},
	"comandi_clima": {
		"pannello": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO],
		"manopola_temperatura": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"manopola_ventola": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"manopola_aria": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"cursore": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"tasto_clima": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO],
		"fiocco": ["plastica", {"tinta": Color(0.82, 0.86, 0.92), "uniforme": 0.85}, {"tinta": Color(0.7, 0.72, 0.74), "uniforme": 0.7}],
		"spia": ["plastica", {"tinta": Color(0.75, 0.40, 0.03), "uniforme": 0.85}, {"tinta": Color(0.55, 0.32, 0.05), "uniforme": 0.7}]},
	"comandi_riscaldatore": {  # le manopole usate sono lucide
		"pannello": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO],
		"manopola_temperatura": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"manopola_ventola": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"manopola_aria": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}],
		"cursore": ["plastica", GOFFRATA, {"ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.3, "sporco_angoli": 0.45, "polvere_colore": POLVERE_CASA}]},
	"cavi_riscaldatore": {
		"miscela": ["plastica", {"tinta": Color(0.04, 0.17, 0.50)}, {"tinta": Color(0.06, 0.16, 0.38), "polvere": 0.4, "polvere_colore": POLVERE_CASA}],
		"direzione": ["plastica", {"tinta": Color(0.62, 0.42, 0.03)}, {"tinta": Color(0.50, 0.36, 0.06), "polvere": 0.4, "polvere_colore": POLVERE_CASA}],
		"ricircolo": ["plastica", {"tinta": Color(0.03, 0.26, 0.06)}, {"tinta": Color(0.05, 0.22, 0.07), "polvere": 0.4, "polvere_colore": POLVERE_CASA}]},
	# Dei gruppi 9 e 8, si vedono nella vista Aria
	"traversa_superiore_ant": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"batteria": {
		"cassa": ["plastica", {}, V_VANO_PLASTICA], "coperchio": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA],
		"spia": ["plastica", {"tinta": Color(0.02, 0.42, 0.06), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.12}, {"tinta": Color(0.01, 0.012, 0.01), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.2}],
		"polo_positivo": ["alluminio", {"tinta": Color(0.42, 0.43, 0.45)}, {"tinta": Color(0.34, 0.35, 0.36), "polvere": 0.4}], "polo_negativo": ["alluminio", {"tinta": Color(0.42, 0.43, 0.45)}, {"tinta": Color(0.34, 0.35, 0.36), "polvere": 0.4}]},
	# --- Gruppo 8: impianto elettrico. "tratto" vale per tratto_0, tratto_1...
	"cablaggio_motore": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_anteriore": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_plancia": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_posteriore": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_clima": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_fendinebbia": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_porte": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cablaggio_airbag": {"tratto": NASTRO, "spine": SPINA_GIALLA, "occhielli": OCCHIELLO},
	"cablaggio_frecce": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_VANO_PLASTICA], "occhielli": OCCHIELLO},
	"cavo_positivo": {"tratto": GUAINA_ROSSA, "occhielli": OCCHIELLO},
	"cavo_alternatore": {"tratto": GUAINA_ROSSA, "occhielli": OCCHIELLO},
	"cavo_massa": {"tratto": ["gomma", {}, V_GOMMA], "occhielli": ["zincato", {}, V_VANO, {"ossidato": {"ruggine": 0.62, "ruggine_viva": 0.4}}]},
	"morsetto_positivo": {"ottone": OTTONE, "vite": ["zincato", {}, V_VANO], "ossido": OSSIDO},
	"morsetto_negativo": {"ottone": OTTONE, "vite": ["zincato", {}, V_VANO], "ossido": OSSIDO},
	"vaschetta_batteria": {"lamiera": ["vernice", SATINATA, V_VERNICE, {"corrosa": {"ruggine": 0.66, "ruggine_viva": 0.45, "ruggine_angoli": 0.5}}]},
	"fusibile": {"corpo": ["plastica", {"tinta": Color(0.75, 0.62, 0.03), "opaco": 0.62, "rilievo": 0.1, "ruvido_min": 0.10, "ruvido_max": 0.25}, {"tinta": Color(0.62, 0.52, 0.05), "opaco": 0.72, "rilievo": 0.2, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.25}], "lame": STAGNATO, "filo": ["zincato", {}, {"carbone": 0.6}]},
	"maxifusibile": {"corpo": ["plastica", {"tinta": Color(0.75, 0.30, 0.02), "opaco": 0.62, "rilievo": 0.1, "ruvido_min": 0.10, "ruvido_max": 0.25}, {"tinta": Color(0.62, 0.27, 0.04), "opaco": 0.72, "rilievo": 0.2, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.25}], "lame": STAGNATO, "ponte": ["zincato", {}, {"carbone": 0.6}]},
	"rele": {"base": ["plastica", GRIGIA, V_VANO_PLASTICA], "cappa": ["plastica", {}, V_VANO_PLASTICA], "lame": STAGNATO},
	"centralina_vano_motore": {"scatola": ["plastica", GOFFRATA, V_GOFFRATA], "prese": ["plastica", GRIGIA, V_VANO_PLASTICA], "coperchio": ["plastica", GOFFRATA, V_GOFFRATA], "ossido": OSSIDO},
	"centralina_motore": {"cassa": ["alluminio", {}, V_VANO], "prese": ["plastica", {}, V_VANO_PLASTICA]},
	"body_computer": {"cassa": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "prese": ["plastica", GRIGIA, V_DENTRO], "targhetta": ["smalto_chiaro", {}, {"polvere": 0.4, "polvere_colore": POLVERE_CASA}]},
	"presa_diagnosi": {"corpo": ["plastica", {}, V_DENTRO], "lame": ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"tinta": Color(0.40, 0.58, 0.42), "ruvido_min": 0.5, "ruvido_max": 0.9}]},
	"quadro_strumenti": {
		"cassa": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "prese": ["plastica", GRIGIA, V_DENTRO], "cornice": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO],
		"fondo": ["plastica", {"tinta": Color(0.020, 0.020, 0.024), "rilievo": 0.2, "ruvido_min": 0.45, "ruvido_max": 0.6}, {"tinta": Color(0.024, 0.024, 0.027), "rilievo": 0.2, "ruvido_min": 0.45, "ruvido_max": 0.7, "polvere": 0.12, "polvere_colore": POLVERE_CASA}],
		"segni": ["smalto_chiaro", {"tinta": Color(0.92, 0.92, 0.90)}, {"tinta": Color(0.80, 0.80, 0.76)}],
		"lancette": ["plastica", {"tinta": Color(0.80, 0.09, 0.02), "rilievo": 0.0}, {"tinta": Color(0.68, 0.12, 0.04), "rilievo": 0.0}],
		"spie": ["plastica", {"tinta": Color(0.55, 0.05, 0.02), "rilievo": 0.0}, {"tinta": Color(0.42, 0.05, 0.03), "rilievo": 0.0}]},
	"blocchetto_accensione": {"zama": ["alluminio", {}, V_DENTRO], "chiave": ["plastica", {}, {"ruvido_min": 0.16, "ruvido_max": 0.42, "rilievo": 0.3}], "prese": ["plastica", {}, V_DENTRO]},
	"devioguida": {"corpo": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "spirale": ["plastica", GRIGIA, V_DENTRO], "prese": ["plastica", GRIGIA, V_DENTRO], "leve": ["plastica", GOFFRATA, TOCCATA]},
	"pulsantiera_plancia": {"corpo": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "fendinebbia": ["plastica", {"tinta": Color(0.12, 0.12, 0.125)}, TOCCATA], "tasti": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, TOCCATA], "segni": ["smalto_chiaro", {"tinta": Color(0.25, 0.75, 0.35)}, {"tinta": Color(0.24, 0.55, 0.30)}]},
	"interruttore_alzacristallo": {"corpo": ["plastica", GRIGIA, V_DENTRO], "cornice": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "tasto": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, TOCCATA]},
	"interruttore_freno_mano": {"pulsante": ["zincato", {}, V_DENTRO], "corpo": ["plastica", {}, V_DENTRO]},
	"interruttore_stop": {"pulsante": ["plastica", {"tinta": Color(0.70, 0.69, 0.64)}, {"tinta": Color(0.60, 0.55, 0.44), "polvere": 0.35, "polvere_colore": POLVERE_CASA}], "corpo": ["plastica", {}, V_DENTRO], "staffa": ["zincato", {}, V_DENTRO]},
	"interruttore_retromarcia": {"ottone": OTTONE, "plastica": ["plastica", {}, V_VANO_PLASTICA]},
	"attuatore_minimo": {"flangia": ["alluminio", {}, V_VANO], "corpo": ["plastica", {}, V_VANO_PLASTICA], "punta": ["plastica", GRIGIA, {"tinta": Color(0.20, 0.21, 0.22), "carbone": 0.72}]},
	"pressostato_olio": {"acciaio": ["zincato", {}, V_VANO, {"perde": {"grasso": 0.55}}], "plastica": ["plastica", {}, V_VANO_PLASTICA, {"perde": {"grasso": 0.55}}]},
	"sensore_abs_post": {"plastica": ["plastica", {}, V_PLASTICA]},
	"sensore_detonazione": {"plastica": ["plastica", {}, V_VANO_PLASTICA], "boccola": OTTONE, "vite": ["zincato", {}, V_VANO]},
	"sensore_farfalla": {"plastica": ["plastica", {}, V_VANO_PLASTICA], "viti": ["zincato", {}, V_VANO]},
	"sensore_pressione": {"plastica": ["plastica", {}, V_VANO_PLASTICA], "becco": ["plastica", GRIGIA, {"tinta": Color(0.20, 0.21, 0.22), "carbone": 0.62}], "vite": ["zincato", {}, V_VANO]},
	"sensore_temperatura": {"ottone": OTTONE, "plastica": ["plastica", {"tinta": Color(0.035, 0.20, 0.06)}, {"tinta": Color(0.05, 0.16, 0.06), "polvere": 0.5, "sporco_angoli": 0.7}]},
	"clacson": {"tromba": ["plastica", GOFFRATA, V_GOFFRATA], "presa": ["plastica", GRIGIA, V_VANO_PLASTICA], "staffa": ["zincato", {}, V_ZINCO]},
	"pompa_lavavetri": {"corpo": ["plastica", {}, V_VANO_PLASTICA], "bocca": ["gomma", {}, V_GOMMA]},
	"motorino_tergicristallo": {"motore": ["vernice", SATINATA, V_VANO], "cassa": ["alluminio", {}, V_VANO], "perno": ["acciaio", {}, V_VANO], "manovella": ["zincato", {}, V_ZINCO]},
	# Luci
	"faro_ant": {  # l'opaco e' il policarbonato bruciato dal sole
		"scatola": ["plastica", {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.76, "smusso": 0.15}, V_GOFFRATA],
		"vetro": ["plastica", VETRO, VETRO, {"opaco": {"tinta": Color(0.58, 0.53, 0.40), "opaco": 0.44, "ruvido_min": 0.45, "ruvido_max": 0.85, "rilievo": 0.4, "polvere": 0.2}}],
		"riflettore": PARABOLA, "maschera": ["cromo", {"tinta": Color(0.72, 0.73, 0.75), "ruvido_min": 0.18, "ruvido_max": 0.34}, {"tinta": Color(0.58, 0.58, 0.57), "ruvido_min": 0.25, "ruvido_max": 0.5, "polvere": 0.2}],
		"freccia": ["plastica", {"tinta": Color(0.85, 0.24, 0.01), "opaco": 0.72, "rilievo": 0.0, "ruvido_min": 0.08, "ruvido_max": 0.18}, {"tinta": Color(0.72, 0.28, 0.05), "opaco": 0.78, "rilievo": 0.1, "ruvido_min": 0.2, "ruvido_max": 0.4}]},
	"fendinebbia": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA], "riflettore": PARABOLA, "vetro": ["plastica", VETRO, {"tinta": Color(0.70, 0.72, 0.70), "opaco": 0.24, "rilievo": 0.1, "ruvido_min": 0.08, "ruvido_max": 0.35, "polvere": 0.45, "smusso": 0.0}]},
	"fanale_post": {
		"scatola": ["plastica", GRIGIA, V_VANO_PLASTICA],
		"stop": ["plastica", LENTE_ROSSA, V_LENTE_ROSSA], "nebbia": ["plastica", LENTE_ROSSA, V_LENTE_ROSSA],
		"freccia": ["plastica", {"tinta": Color(0.85, 0.26, 0.01), "opaco": 0.80, "rilievo": 0.0, "ruvido_min": 0.06, "ruvido_max": 0.14}, {"tinta": Color(0.66, 0.24, 0.03), "opaco": 0.84, "rilievo": 0.1, "ruvido_min": 0.18, "ruvido_max": 0.42, "polvere": 0.28}],
		"retro": ["plastica", {"tinta": Color(0.86, 0.87, 0.88), "opaco": 0.62, "rilievo": 0.0, "ruvido_min": 0.06, "ruvido_max": 0.14}, {"tinta": Color(0.72, 0.68, 0.58), "opaco": 0.70, "rilievo": 0.1, "ruvido_min": 0.18, "ruvido_max": 0.42, "polvere": 0.28}],
		"contatto": ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"tinta": Color(0.40, 0.58, 0.42), "ruvido_min": 0.5, "ruvido_max": 0.9}]},
	"freccia_laterale": {"lente": ["plastica", {"tinta": Color(0.92, 0.66, 0.36), "opaco": 0.45, "rilievo": 0.0, "ruvido_min": 0.06, "ruvido_max": 0.14}, {"tinta": Color(0.76, 0.52, 0.26), "opaco": 0.58, "rilievo": 0.1, "ruvido_min": 0.2, "ruvido_max": 0.45, "polvere": 0.3}], "corpo": ["plastica", GRIGIA, V_VANO_PLASTICA]},
	"terzo_stop": {"scatola": ["plastica", GOFFRATA, V_GOFFRATA], "lente": ["plastica", LENTE_ROSSA, V_LENTE_ROSSA]},
	"luce_targa": {"corpo": ["plastica", GRIGIA, V_PLASTICA], "lente": ["plastica", VETRO, {"tinta": Color(0.70, 0.66, 0.54), "opaco": 0.42, "rilievo": 0.1, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.35, "smusso": 0.0}]},
	"plafoniera_ant": {"corpo": ["plastica", GRIGIA, V_DENTRO], "lente": ["plastica", VETRO, {"tinta": Color(0.70, 0.66, 0.54), "opaco": 0.42, "rilievo": 0.1, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.35, "smusso": 0.0}]},
	"presa_accendisigari": {"corpo": ["plastica", GRIGIA, V_DENTRO], "bicchiere": ["zincato", {}, {"ruvido_max": 0.6, "polvere": 0.4, "polvere_colore": POLVERE_CASA, "sporco_angoli": 0.7, "ruggine": 0.16, "ruggine_viva": 0.3}], "contatto": OTTONE, "anello": ["plastica", {"tinta": Color(0.90, 0.30, 0.02), "opaco": 0.80, "rilievo": 0.1, "ruvido_min": 0.10, "ruvido_max": 0.30}, {"tinta": Color(0.62, 0.22, 0.03), "opaco": 0.84, "rilievo": 0.2, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.2}, {"spenta": {"tinta": Color(0.30, 0.11, 0.02)}}], "moneta": ["bronzo", {"tinta": Color(0.85, 0.46, 0.24)}, {"tinta": Color(0.70, 0.36, 0.18), "ruvido_max": 0.6}]},
	"accendisigari": {"pomello": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, TOCCATA], "corpo": ["zincato", {}, {"ruvido_max": 0.6, "polvere": 0.2, "sporco_angoli": 0.5}], "spirale": ["acciaio", {"calore": 0.35}, {"carbone": 0.7}]},
	"plafoniera_bagagliaio": {"corpo": ["plastica", GRIGIA, V_PLASTICA], "lente": ["plastica", VETRO, {"tinta": Color(0.70, 0.66, 0.54), "opaco": 0.42, "rilievo": 0.1, "ruvido_min": 0.2, "ruvido_max": 0.5, "polvere": 0.35, "smusso": 0.0}]},
	# Lampade: bruciata = filamento evaporato, vetro annerito
	"lampada_h4": {"base": ["zincato", {}, {"polvere": 0.2}], "lame": ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"polvere": 0.2}], "vetro": ["plastica", VETRO, V_AMPOLLA]},
	"lampada_p21w": {"base": ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"ruvido_max": 0.7}], "vetro": ["plastica", VETRO, V_AMPOLLA]},
	"lampada_py21w": {"base": ["bronzo", {"tinta": Color(0.92, 0.72, 0.34)}, {"ruvido_max": 0.7}], "vetro": ["plastica", AMBRA, V_AMBRA]},
	"lampada_wy5w": {"vetro": ["plastica", AMBRA, V_AMBRA]},
	"lampada_w5w": {"vetro": ["plastica", VETRO, V_AMPOLLA]},
	"lampada_c5w": {"capo_a": ["zincato", {}, {"ruggine": 0.3, "ruggine_viva": 0.3}], "capo_b": ["zincato", {}, {"ruggine": 0.3, "ruggine_viva": 0.3}], "vetro": ["plastica", VETRO, V_AMPOLLA]},
	# Dei gruppi 7 e 10, si vedono nella vista Elettrico
	"pompa_benzina": {
		"flangia": ["plastica", {}, V_PLASTICA], "cestello": ["plastica", {"tinta": Color(0.42, 0.42, 0.39)}, {"tinta": Color(0.40, 0.33, 0.20)}],
		"colonne": ["acciaio", {}, {}], "molle": ["acciaio", {}, {}], "motore": ["zincato", {}, {"ruvido_max": 0.65}],
		"filtro": ["smalto_chiaro", {"tinta": Color(0.74, 0.74, 0.68), "ruvido_min": 0.8, "ruvido_max": 1.0}, {"tinta": Color(0.32, 0.25, 0.15), "ruvido_min": 0.8, "ruvido_max": 1.0}],
		"tubetto": ["plastica", {}, {}], "leva": ["acciaio", {}, {}], "galleggiante": ["plastica", {}, {}]},
	"valvola_vapori": {"plastica": ["plastica", {}, V_VANO_PLASTICA], "morchia": ["incrostazione", {}, {}]},
	"interruttore_inerziale": {"scatola": ["plastica", {}, V_DENTRO], "pulsante": ["plastica", {"tinta": Color(0.62, 0.06, 0.02)}, {"tinta": Color(0.50, 0.07, 0.03), "polvere": 0.3, "polvere_colore": POLVERE_CASA}]},
	"serratura_porta": {"scatola": ["plastica", {}, V_DENTRO], "forchetta": ["zincato", {}, INGRASSATO], "asta": ["zincato", {}, V_DENTRO], "cavo": ["plastica", {}, V_DENTRO]},
	"serratura_portellone": {"scatola": ["plastica", {}, V_DENTRO], "forchetta": ["zincato", {}, INGRASSATO]},
	"alzacristallo_ant": {
		"guida": ["zincato", {}, INGRASSATO], "riduttore": ["plastica", {}, V_DENTRO], "motorino": ["zincato", {}, V_DENTRO], "guaina_alta": ["plastica", {}, V_DENTRO], "guaina_bassa": ["plastica", {}, V_DENTRO],
		"corsoio": ["plastica", {"tinta": Color(0.76, 0.75, 0.70)}, {"tinta": Color(0.66, 0.58, 0.42), "grasso": 0.3}], "cavetto": ["acciaio", {}, INGRASSATO]},
	"motorino_tergilunotto": {"cassa": ["alluminio", {}, V_DENTRO], "motore": ["vernice", SATINATA, V_DENTRO], "albero": ["acciaio", {}, V_DENTRO], "gommino": ["gomma", {}, V_GOMMA]},
	"maniglia_portellone": {"carrozzeria": VERNICE_AUTO, "interruttore": ["plastica", {}, V_DENTRO], "pulsante": ["gomma", {}, V_GOMMA]},
	"cablaggio_porta_ant": {"innesto": ["gomma", GRIGIA_GOMMA, V_GOMMA], "fili": NASTRO, "spina": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_DENTRO]},
	"cablaggio_porta_post": {"innesto": ["gomma", GRIGIA_GOMMA, V_GOMMA], "fili": NASTRO, "spina": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_DENTRO]},
	"cablaggio_portellone": {"innesto": ["gomma", GRIGIA_GOMMA, V_GOMMA], "fili": NASTRO, "spina": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_DENTRO]},
	"bullone_ruota": {"zinco": ["zincato", {}, {"ruggine": 0.62, "ruggine_viva": 0.42, "polvere": 0.50, "sporco_angoli": 0.65}]},
	# --- Gruppo 9: scocca e cellula
	"longherone_ant": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA]},
	"traversa_rinforzo_ant": {"vernice": ["vernice", SATINATA, V_VERNICE, {"arrugginita": {"ruggine": 0.56, "ruggine_viva": 0.42, "ruggine_angoli": 0.35}}]},
	"staffa_radiatore": {"vernice": ["vernice", SATINATA, V_VERNICE]},
	"supporto_batteria": {"vernice": ["vernice", SATINATA, V_VERNICE, {"corroso": {"ruggine": 0.62, "ruggine_viva": 0.45, "ruggine_angoli": 0.45}}]},
	"staffa_batteria": {"fascia": ["plastica", {}, V_VANO_PLASTICA]},
	"pianale": {"vernice_scocca": ["fondo_grigio", SOTTO, V_SOTTO, {"marcio": MARCIA}]},
	"vite_scocca_m6": ZINCO,
	"vite_scocca_m8": ZINCO,
	"vite_scocca_m10": ZINCO,
	"paratia": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA, {"marcia": MARCIA}]},
	"tunnel_pianale": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA]},
	"sottoporta": {"vernice_scocca": ["fondo_grigio", SOTTO, V_SOTTO, {"marcio": MARCIA}]},
	"passaruota_post": {"vernice_scocca": ["fondo_grigio", SOTTO, V_SOTTO]},
	"pannello_coda": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA, {"marcio": MARCIA}]},
	"fiancata": {"carrozzeria": ["vernice", TINTA_AUTO, V_TINTA_AUTO, {"arrugginita": {"ruggine": 0.16, "ruggine_bassa": 0.42, "ruggine_angoli": 0.20}}]},
	"tetto": {"carrozzeria": ["vernice", TINTA_AUTO, V_TINTA_AUTO]},
	# --- Gruppo 10: carrozzeria, porte e vetri
	"vite_autofilettante": ZINCO,
	"vite_paraurti": ZINCO,
	"vite_paraurti_post": ZINCO,
	"dado_tergilunotto": ZINCO,
	"perno_molla_gas": ZINCO,
	"vite_carrozzeria_m6": VANO_ZINCO,
	"vite_cerniera_m8": VANO_ZINCO,
	"dado_alzacristallo": DENTRO_ZINCO,
	"dado_portellone": DENTRO_ZINCO,
	"vite_cerniera_porta": DENTRO_ZINCO,
	"vite_cerniera_portellone": DENTRO_ZINCO,
	"vite_portellone": DENTRO_ZINCO,
	"vite_scontrino": DENTRO_ZINCO,
	"vite_scontrino_portellone": DENTRO_ZINCO,
	"vite_serratura_porta": DENTRO_ZINCO,
	"cofano_ant": {"carrozzeria": ["vernice", TINTA_AUTO, {"tinta": Color(0.15, 0.205, 0.27), "ruvido_min": 0.16, "ruvido_max": 0.40, "rilievo": 0.30, "lacca": 0.85, "scaglie": 0.7, "uniforme": 0.9, "smusso": 0.0, "chiazza_mm": 900.0, "macchia_mm": 210.0, "polvere": 0.26, "sporco_angoli": 0.55, "ruggine_viva": 0.45, "schizzi": 0.0}]},
	"parafango_ant": {"carrozzeria": VERNICE_AUTO},
	"paraurti_ant": {"carrozzeria": VERNICE_AUTO},
	"paraurti_post": {"carrozzeria": VERNICE_AUTO},
	"porta_ant": {"carrozzeria": ["vernice", TINTA_AUTO, V_TINTA_AUTO, {"marcia": RUGGINE_BASSA}]},
	"porta_post": {"carrozzeria": ["vernice", TINTA_AUTO, V_TINTA_AUTO, {"marcia": RUGGINE_BASSA}]},
	"portellone": {"carrozzeria": ["vernice", TINTA_AUTO, V_TINTA_AUTO, {"arrugginito": {"ruggine": 0.16, "ruggine_bassa": 0.42, "ruggine_angoli": 0.20, "schizzi_da": -860.0, "schizzi_a": -560.0}}]},
	"sportello_benzina": {"carrozzeria": VERNICE_AUTO},
	"ossatura_parafango": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA]},
	"passaruota_ant": {"plastica": PLASTICA_FUORI},
	"griglia_ant": {"plastica": PLASTICA_FUORI},
	"cornice_fendinebbia": {"plastica": PLASTICA_FUORI},
	"portatarga_ant": {"plastica": PLASTICA_FUORI},
	"griglia_parabrezza": {"plastica": PLASTICA_FUORI},
	"maniglia_porta": {"plastica": PLASTICA_FUORI},
	"specchio_est": {
		"plastica": PLASTICA_FUORI,
		"specchio": ["cromo", {"ruvido_min": 0.0, "ruvido_max": 0.02, "rilievo": 0.0, "tinta": Color(0.90, 0.93, 0.94)}, {"ruvido_min": 0.0, "ruvido_max": 0.10, "rilievo": 0.0, "tinta": Color(0.88, 0.91, 0.91), "polvere": 0.18}]},
	"targa_ant": {"targa": ["vernice", TARGA, V_TARGA]},
	"targa_post": {"targa": ["vernice", TARGA, V_TARGA]},
	"parabrezza": {"vetro": VETRO_AUTO},
	"vetro_porta_ant": {"vetro": VETRO_AUTO},
	"vetro_porta_post": {"vetro": VETRO_AUTO},
	"vetro_laterale": {"vetro": VETRO_AUTO},
	"lunotto": {"vetro": VETRO_AUTO, "resistenza": ["rame", {"tinta": Color(0.42, 0.24, 0.13)}, {"tinta": Color(0.36, 0.22, 0.14), "ruvido_max": 0.7}]},
	"guarnizione_porta_ant": {"gomma": ["gomma", {}, V_GOMMA]},
	"guarnizione_porta_post": {"gomma": ["gomma", {}, V_GOMMA]},
	"cilindretto_porta": {"testa": PLASTICA_FUORI, "corpo": ["zincato", {}, V_ZINCO], "molletta": ["zincato", {}, V_ZINCO], "asta": ["zincato", {}, V_ZINCO]},
	"tirante_porta": {"attacco": ["vernice", SATINATA, V_VERNICE], "braccio": ["zincato", {}, V_ZINCO, {"buono": {"grasso": 0.40}}], "guida": ["zincato", {}, V_ZINCO]},
	"tampone_portellone": {"gomma": ["gomma", {}, V_GOMMA]},
	"ugello_lavalunotto": {"plastica": PLASTICA_FUORI},
	"ugello_lavacristallo": {"plastica": PLASTICA_FUORI, "calcare": ["smalto_chiaro", {}, {}]},
	"tubo_lavacristallo": {"scocca": ["gomma", {}, V_GOMMA], "cofano": ["gomma", {}, V_GOMMA]},
	"serbatoio_lavavetri": {  # polietilene bianco, si vede il livello
		"plastica": ["plastica", {"tinta": Color(0.80, 0.81, 0.78), "opaco": 0.35, "smusso": 0.0, "rilievo": 0.3}, {"tinta": Color(0.62, 0.58, 0.47), "opaco": 0.65, "smusso": 0.0, "rilievo": 0.4, "polvere": 0.45, "sporco_angoli": 0.6}],
		"tappo": ["plastica", {"tinta": Color(0.025, 0.09, 0.34)}, {"tinta": Color(0.07, 0.13, 0.30), "ruvido_min": 0.45, "ruvido_max": 0.85, "polvere": 0.5, "sporco_angoli": 0.75}],
		"liquido": ["plastica", {"tinta": Color(0.16, 0.34, 0.62), "opaco": 0.35, "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}, {"tinta": Color(0.16, 0.34, 0.62), "opaco": 0.35, "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}]},
	"tiranteria_tergicristallo": {"telaio": ["zincato", {}, V_ZINCO], "leva_guida": ["zincato", {}, V_ZINCO], "asta_guida": ["vernice", SATINATA, V_VANO], "leva_pass": ["zincato", {}, V_ZINCO], "asta_pass": ["vernice", SATINATA, V_VANO]},
	"braccio_tergicristallo_guida": {"attacco": ["vernice", SATINATA, V_VERNICE], "braccio": ["vernice", SATINATA, V_VERNICE]},
	"braccio_tergicristallo_pass": {"attacco": ["vernice", SATINATA, V_VERNICE], "braccio": ["vernice", SATINATA, V_VERNICE]},
	"spazzola_tergicristallo_guida": {"telaio": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA]},
	"spazzola_tergicristallo_pass": {"telaio": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA]},
	"dado_tergicristallo": ZINCO,
	"vite_tergicristallo": VANO_ZINCO,
	"vite_lavavetri": VANO_ZINCO,
	"tubo_lavalunotto": {"scocca": ["gomma", {}, V_GOMMA], "portellone": ["gomma", {}, V_GOMMA]},
	"guarnizione_portellone": {"gomma": ["gomma", {}, V_GOMMA]},
	"tampone_cofano": {"gomma": ["gomma", {}, V_GOMMA]},
	"asta_cofano": {"acciaio": ["zincato", {}, V_VANO]},
	"cerniera_cofano": {"piede": ["zincato", {}, V_VANO, {"arrugginita": {"ruggine": 0.62, "ruggine_viva": 0.45}}], "braccio": ["zincato", {}, V_VANO, {"arrugginita": {"ruggine": 0.62, "ruggine_viva": 0.45}}]},
	"serratura_cofano": {"piastra": ["zincato", {}, V_ZINCO, {"secca": {"ruggine": 0.58}}], "forchetta": ["zincato", {}, INGRASSATO, {"secca": {"grasso": 0.0, "ruggine": 0.60, "ruggine_viva": 0.45}}], "sicura": ["plastica", {}, V_VANO_PLASTICA]},
	"cavo_cofano": {"guaina": ["plastica", {}, V_VANO_PLASTICA], "fune": ["acciaio", {}, V_ACCIAIO], "leva": ["plastica", GOFFRATA, TOCCATA]},
	"cerniera_porta": {"fissa": ["vernice", SATINATA, V_VERNICE], "mobile": ["zincato", {}, V_ZINCO, {"consumata": {"grasso": 0.40}}]},
	"cerniera_portellone": {"fissa": ["zincato", {}, V_DENTRO], "mobile": ["zincato", {}, V_ZINCO]},
	"scontrino_porta": {"acciaio": ["acciaio", {}, {"ruvido_max": 0.55, "grasso": 0.35, "ruggine": 0.36, "ruggine_viva": 0.4, "polvere": 0.25}]},
	"scontrino_portellone": {"acciaio": ["acciaio", {}, {"ruvido_max": 0.55, "grasso": 0.35, "ruggine": 0.36, "ruggine_viva": 0.4, "polvere": 0.25}]},
	"molla_gas_portellone": {"cilindro": ["vernice", SATINATA, V_VERNICE], "stelo": ["cromo", {}, {"ruvido_max": 0.32, "polvere": 0.15}, {"scarica": {"grasso": 0.55}}]},
	"braccio_tergilunotto": {"attacco": ["vernice", SATINATA, V_VERNICE], "braccio": ["vernice", SATINATA, V_VERNICE], "gomma": ["gomma", {}, V_GOMMA]},
	"maniglia_interna": {"vaschetta": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "leva": ["plastica", {"tinta": Color(0.42, 0.43, 0.45), "ruvido_min": 0.25, "ruvido_max": 0.45, "rilievo": 0.3}, {"tinta": Color(0.38, 0.385, 0.395), "ruvido_min": 0.16, "ruvido_max": 0.42, "rilievo": 0.3, "sporco_angoli": 0.5, "polvere_colore": POLVERE_CASA}]},
	"manovella_vetro": {"plastica": ["plastica", GOFFRATA, TOCCATA]},
	"pannello_portellone": {"plastica": ["plastica", {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.76, "macchia_mm": 90.0, "tinta": Color(0.115, 0.115, 0.120)}, {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.82, "macchia_mm": 170.0, "polvere": 0.26, "sporco_angoli": 0.7, "polvere_colore": POLVERE_CASA, "tinta": Color(0.125, 0.123, 0.120), "chiazza_mm": 600.0}]},
	"bottone_portellone": {"plastica": ["plastica", {"passo_mm": 34.0, "rilievo": 0.9, "ruvido_min": 0.42, "ruvido_max": 0.76, "macchia_mm": 90.0, "tinta": Color(0.115, 0.115, 0.120)}, V_GOFFRATA_DENTRO]},
	"alzacristallo_post": {
		"guida": ["zincato", {}, INGRASSATO], "tamburo": ["plastica", {}, V_DENTRO], "perno": ["zincato", {}, INGRASSATO], "guaina_alta": ["plastica", {}, V_DENTRO], "guaina_bassa": ["plastica", {}, V_DENTRO],
		"corsoio": ["plastica", {"tinta": Color(0.76, 0.75, 0.70)}, {"tinta": Color(0.66, 0.58, 0.42), "grasso": 0.3}], "cavetto": ["acciaio", {}, INGRASSATO]},
	# --- Gruppo 7: benzina e scarico
	"tubo_mandata": TUBO_VAPORI,
	"tubo_sfiato_serbatoio": TUBO_VAPORI,
	"tubo_vapori_aspirazione": TUBO_VAPORI,
	"tubo_vapori_motore": TUBO_VAPORI,
	"tubo_vapori_serbatoio": TUBO_VAPORI,
	"vite_canister": ZINCO,
	"vite_paracalore": ZINCO,
	"vite_serbatoio": ZINCO,
	"vite_staffa_scarico": ZINCO,
	"serbatoio_benzina": {  # polietilene soffiato: liscio, appena ondulato; sotto prende i sassi
		"plastica": ["plastica", {"tinta": Color(0.050, 0.050, 0.052), "passo_mm": 90.0, "rilievo": 0.5, "ruvido_min": 0.30, "ruvido_max": 0.55}, {"tinta": Color(0.075, 0.073, 0.070), "passo_mm": 90.0, "rilievo": 0.6, "ruvido_min": 0.42, "ruvido_max": 0.82, "macchia_mm": 120.0, "chiazza_mm": 420.0, "polvere": 0.55, "sporco_angoli": 0.7, "schizzi": 0.75, "schizzi_da": -160.0, "schizzi_a": 10.0}],
		"valvola": ["plastica", {}, V_PLASTICA],
		"benzina": ["plastica", {"tinta": Color(0.96, 0.66, 0.14), "opaco": 0.50, "rilievo": 0.0, "ruvido_min": 0.03, "ruvido_max": 0.06, "smusso": 0.0}, {"tinta": Color(0.84, 0.50, 0.09), "opaco": 0.60, "rilievo": 0.0, "ruvido_min": 0.03, "ruvido_max": 0.06, "smusso": 0.0}],
		"alone": ["olio", ALONE, ALONE]},
	"guarnizione_pompa": {"gomma": ["gomma", {}, V_GOMMA, {"gonfia": {"grasso": 0.55, "ruvido_max": 0.5}}]},
	"ghiera_pompa": {"plastica": ["plastica", {"tinta": Color(0.62, 0.62, 0.59)}, {"tinta": Color(0.55, 0.51, 0.42), "polvere": 0.45, "sporco_angoli": 0.7}]},
	"bocchettone_benzina": {"acciaio": ["vernice", SATINATA, V_VERNICE, {"arrugginito": {"ruggine": 0.60, "ruggine_viva": 0.42}}], "bocca": ["plastica", {}, V_PLASTICA]},
	"tappo_benzina": {"tappo": ["plastica", GOFFRATA, {"passo_mm": 34.0, "rilievo": 0.5, "ruvido_min": 0.28, "ruvido_max": 0.65, "polvere": 0.45, "sporco_angoli": 0.75}], "guarnizione": ["gomma", {}, V_GOMMA]},
	"manicotto_benzina": {"gomma": ["gomma", {}, V_MANICOTTO]},
	"fascetta_benzina": INOX,
	"canister": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA], "carboni": ["attrito", {"tinta": Color(0.16, 0.16, 0.165), "passo_mm": 24.0, "rilievo": 1.4}, {"tinta": Color(0.14, 0.135, 0.13), "passo_mm": 24.0, "rilievo": 1.4}], "alone": ["olio", ALONE, ALONE]},
	"tubo_scarico_centrale": {  # davanti e' piu' caldo: tinte piu' forti
		"davanti": ["zincato", ALLUMINATA, {"tinta": Color(0.62, 0.58, 0.54), "rilievo": 0.7, "ruvido_min": 0.36, "ruvido_max": 0.70, "macchia_mm": 95.0, "calore": 0.68, "ruggine": 0.50, "ruggine_viva": 0.25, "polvere": 0.35, "sporco_angoli": 0.6}],
		"tubo": ["zincato", ALLUMINATA, V_ALLUMINATA],
		"flessibile": ["acciaio", {"tinta": Color(0.80, 0.80, 0.80), "ruvido_min": 0.22, "ruvido_max": 0.50, "lamelle_mm": 2.4}, {"tinta": Color(0.58, 0.54, 0.49), "ruvido_min": 0.34, "ruvido_max": 0.70, "lamelle_mm": 2.4, "calore": 0.60, "ruggine": 0.35, "ruggine_viva": 0.25, "polvere": 0.45}]},
	"silenziatore_post": {
		"guscio": ["zincato", ALLUMINATA, V_ALLUMINATA, {"bucato": {"ruggine": 0.64, "ruggine_angoli": 0.35, "ruggine_viva": 0.40}}],
		"interno": ["zincato", ALLUMINATA, {"tinta": Color(0.55, 0.52, 0.48), "calore": 0.40, "carbone": 0.45, "ruggine": 0.30, "ruggine_viva": 0.2}],
		"lana": ["feltro", {"tinta": Color(3.2, 2.7, 1.45), "passo_mm": 60.0}, {"tinta": Color(1.5, 1.2, 0.75), "passo_mm": 60.0, "carbone": 0.50}]},
	"guarnizione_scarico": {"guarnizione": ["attrito", {"tinta": Color(0.62, 0.62, 0.64), "ruvido_min": 0.4, "ruvido_max": 0.8}, {"tinta": Color(0.48, 0.44, 0.40), "carbone": 0.45, "ruggine": 0.25}, {"bruciata": {"carbone": 0.80}}]},
	"dado_scarico": {"zinco": ["rame", {}, {"tinta": Color(0.62, 0.44, 0.36), "ruggine": 0.66, "ruggine_viva": 0.45, "calore": 0.4}]},
	"fascetta_scarico": {"staffa": ["zincato", {}, V_ZINCO, {"arrugginita": {"ruggine": 0.74}}], "sella": ["zincato", {}, V_ZINCO, {"arrugginita": {"ruggine": 0.74}}]},
	"fascetta_catalizzatore": {"staffa": ["zincato", {}, V_ZINCO, {"arrugginita": {"ruggine": 0.70, "calore": 0.35}}], "sella": ["zincato", {}, V_ZINCO, {"arrugginita": {"ruggine": 0.70, "calore": 0.35}}]},
	"gommino_scarico": {"gomma": ["gomma", {}, V_GOMMA]},
	"gancio_scarico": {"scocca": ["fosfatato", {}, V_ZINCO]},
	"paracalore_scarico": {"alluminio": FOGLIO_ALLUMINIO},
	"paracalore_pianale": {"alluminio": FOGLIO_ALLUMINIO},
	"staffa_catalizzatore": {"acciaio": ["forgiato", {"tinta": Color(0.62, 0.61, 0.60)}, {"tinta": Color(0.52, 0.48, 0.44), "calore": 0.45, "ruggine": 0.62, "ruggine_viva": 0.35, "polvere": 0.35}]},
	# --- Gruppo 11: plancia e interni
	"dado_piantone": DENTRO_ZINCO,
	"vite_cintura": DENTRO_ZINCO,
	"vite_plancia": DENTRO_ZINCO,
	"vite_sedile": DENTRO_ZINCO,
	"vite_traversa_plancia": DENTRO_ZINCO,
	"rivestimento_plancia": {"plastica": PLASTICA_NERA},
	"cornice_quadro": {"plastica": PLASTICA_GRIGIA},
	"vano_plancia": {"plastica": PLASTICA_GRIGIA},
	"autoradio": {"cassa": ["zincato", {}, V_DENTRO], "fronte": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "schermo": ["plastica", {"tinta": Color(0.10, 0.26, 0.36), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.12}, {"tinta": Color(0.03, 0.04, 0.05), "rilievo": 0.0, "ruvido_min": 0.10, "ruvido_max": 0.3}], "tasti": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, TOCCATA], "manopola": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, TOCCATA]},
	"altoparlante": {"cestello": ["vernice", SATINATA, V_DENTRO], "magnete": ["fosfatato", {}, V_DENTRO], "cono": ["feltro", {"tinta": Color(0.07, 0.07, 0.072)}, {"tinta": Color(0.10, 0.095, 0.085), "polvere": 0.3, "polvere_colore": POLVERE_CASA}]},
	"vite_altoparlante": DENTRO_ZINCO,
	"antenna": {"base": ["gomma", {}, V_GOMMA], "stelo": ["plastica", {}, V_PLASTICA], "codolo": ["zincato", {}, V_DENTRO, {"ossidata": {"tinta": Color(0.45, 0.62, 0.52), "ruvido_max": 0.9}}], "amplificatore": ["plastica", {}, V_DENTRO]},
	"dado_antenna": DENTRO_ZINCO,
	"cavo_antenna": {"tratto": NASTRO, "spine": ["plastica", {"tinta": Color(0.085, 0.085, 0.09)}, V_DENTRO], "occhielli": OCCHIELLO},
	"airbag_guida": {"scatola": ["zincato", {}, V_DENTRO], "generatore": ["acciaio", {}, V_DENTRO], "cuscino": ["tessuto", {"tinta": Color(0.80, 0.78, 0.72)}, {"tinta": Color(0.70, 0.66, 0.57), "polvere": 0.3, "polvere_colore": POLVERE_CASA}]},
	"airbag_passeggero": {"scatola": ["zincato", {}, V_DENTRO], "cuscino": ["tessuto", {"tinta": Color(0.80, 0.78, 0.72)}, {"tinta": Color(0.70, 0.66, 0.57), "polvere": 0.3, "polvere_colore": POLVERE_CASA}], "sportello": PLASTICA_GRIGIA},
	"staffa_airbag": {"vernice": ["vernice", SATINATA, V_DENTRO]},
	"vite_airbag": DENTRO_ZINCO,
	"centralina_airbag": {"cassa": ["alluminio", {}, V_DENTRO], "freccia": ["smalto_chiaro", {}, {"polvere": 0.4, "polvere_colore": POLVERE_CASA}], "prese": SPINA_GIALLA},
	"dado_airbag": DENTRO_ZINCO,
	"interruttore_airbag": {"corpo": ["plastica", GRIGIA, V_DENTRO], "rotore": ["zincato", {}, V_DENTRO]},
	"cassetto_plancia": {"vano": PLASTICA_NERA, "sportello": PLASTICA_GRIGIA},
	"bocchetta_plancia": {"ghiera": ["plastica", GOFFRATA, TOCCATA], "alette": PLASTICA_GRIGIA},
	"condotto_centrale": {"plastica": PLASTICA_CONDOTTO},
	"condotto_laterale": {"plastica": PLASTICA_CONDOTTO},
	"condotto_parabrezza": {"plastica": PLASTICA_CONDOTTO},
	"condotto_piedi": {"plastica": PLASTICA_CONDOTTO},
	"traversa_plancia": {"vernice": ["vernice", SATINATA, V_DENTRO, {"ruggine": {"ruggine": 0.55, "ruggine_viva": 0.42, "ruggine_angoli": 0.35}}]},
	"montante_plancia": {"vernice_scocca": ["fondo_grigio", LAMIERA, V_LAMIERA]},
	"mobiletto": {"plastica": PLASTICA_ANTRACITE},
	"mostrina_tunnel": {"plastica": PLASTICA_ANTRACITE},
	"pannello_porta_ant": {"plastica": PLASTICA_ANTRACITE},
	"pannello_porta_post": {"plastica": PLASTICA_ANTRACITE},
	"cielo_tetto": {"tessuto": ["tessuto", {"tinta": Color(0.78, 0.77, 0.74), "passo_mm": 36.0, "rilievo": 0.5, "smusso": 0.0}, {"tinta": Color(0.74, 0.70, 0.62), "passo_mm": 36.0, "rilievo": 0.5, "smusso": 0.0, "macchia_mm": 160.0, "chiazza_mm": 700.0, "polvere": 0.16, "polvere_colore": POLVERE_CASA}]},
	"mensola_bagagli": {"feltro": FELTRO},
	"tappeto_pavimento": {"moquette": ["feltro", {"tinta": Color(0.62, 0.62, 0.64), "passo_mm": 170.0, "smusso": 0.0}, {"tinta": Color(0.72, 0.70, 0.66), "passo_mm": 170.0, "smusso": 0.0, "macchia_mm": 160.0, "chiazza_mm": 600.0, "polvere": 0.22, "sporco_angoli": 0.6, "polvere_colore": POLVERE_CASA}, {"bagnato": {"tinta": Color(0.42, 0.41, 0.40), "ruvido_min": 0.22, "ruvido_max": 0.55, "polvere": 0.18, "olio": 0.55, "olio_colore": Color(0.86, 0.80, 0.70)}}]},
	"sedile_ant": {"tessuto": STOFFA, "telaio": ["vernice", SATINATA, V_DENTRO]},
	"sedile_post": {"tessuto": STOFFA},
	"schienale_post": {"tessuto": STOFFA},
	"poggiatesta": {"tessuto": STOFFA, "aste": ["cromo", {}, {"ruvido_max": 0.35, "polvere": 0.15, "polvere_colore": POLVERE_CASA}]},
	"guida_sedile": {"acciaio": ACCIAIO_BRUNO},
	"cintura_ant": {
		"arrotolatore": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "rinvio": ACCIAIO_BRUNO, "attacco": ACCIAIO_BRUNO,
		"nastro": NASTRO_CINTURA},
	"pannello_laterale_post": {"plastica": PLASTICA_ANTRACITE},
	"raccordo_soglia": {"plastica": PLASTICA_ANTRACITE},
	"rivestimento_montante_ant": {"plastica": PLASTICA_ANTRACITE},
	"rivestimento_montante_inf": {"plastica": PLASTICA_ANTRACITE},
	"rivestimento_montante_sup": {"plastica": PLASTICA_ANTRACITE},
	"rivestimento_quarto": {"plastica": PLASTICA_ANTRACITE},
	"soglia": {"plastica": PLASTICA_ANTRACITE},
	"maniglia_tetto": {"plastica": PLASTICA_ANTRACITE, "tappo": PLASTICA_ANTRACITE},
	"vite_cintura_post": DENTRO_ZINCO,
	"vite_rivestimento": DENTRO_ZINCO,
	"aletta_parasole": {"tavoletta": ["plastica", {"tinta": Color(0.60, 0.585, 0.55), "passo_mm": 30.0, "rilievo": 1.2, "ruvido_min": 0.50, "ruvido_max": 0.80}, {"tinta": Color(0.56, 0.53, 0.46), "passo_mm": 30.0, "rilievo": 0.9, "ruvido_min": 0.40, "ruvido_max": 0.76, "macchia_mm": 140.0, "polvere": 0.12, "sporco_angoli": 0.4, "polvere_colore": POLVERE_CASA}], "perno": PLASTICA_ANTRACITE, "gancio": PLASTICA_ANTRACITE},
	"cintura_post": {"arrotolatore": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "attacco": ACCIAIO_BRUNO, "nastro": NASTRO_CINTURA},
	"fibbia_post": {"attacco": ACCIAIO_BRUNO, "testa": ["plastica", GOFFRATA, TOCCATA], "tasto": ["plastica", {"tinta": Color(0.62, 0.035, 0.03), "ruvido_min": 0.2, "ruvido_max": 0.4, "rilievo": 0.3}, {"tinta": Color(0.50, 0.05, 0.04), "ruvido_min": 0.16, "ruvido_max": 0.42, "rilievo": 0.3, "sporco_angoli": 0.5, "polvere_colore": POLVERE_CASA}]},
	"specchietto_int": {
		"piastrina": ACCIAIO_BRUNO, "attacco": PLASTICA_ANTRACITE, "corpo": PLASTICA_ANTRACITE,
		"specchio": ["cromo", {"ruvido_min": 0.0, "ruvido_max": 0.02, "rilievo": 0.0, "tinta": Color(0.90, 0.93, 0.94)}, {"ruvido_min": 0.0, "ruvido_max": 0.10, "rilievo": 0.0, "tinta": Color(0.88, 0.91, 0.91), "polvere": 0.12, "polvere_colore": POLVERE_CASA}]},
	"rivestimento_bagagliaio": {"feltro": FELTRO},
	"ruota_scorta": {"gomma": ["gomma", {}, {"polvere": 0.35, "polvere_colore": POLVERE_CASA}], "cerchio": ["vernice", {}, V_DENTRO]},
	"fermo_ruota_scorta": {"perno": ["zincato", {}, V_DENTRO], "pomello": PLASTICA_FUORI},
	"contenitore_attrezzi": {"polistirolo": ["plastica", {"ruvido_min": 0.80, "ruvido_max": 0.98}, {"ruvido_min": 0.80, "ruvido_max": 0.98, "polvere": 0.4}], "chiave": ["zincato", {}, V_DENTRO], "manico": ["plastica", {"tinta": Color(0.02, 0.05, 0.22)}, {"polvere": 0.3}], "lama": ["zincato", {}, V_DENTRO], "gancio": ["zincato", {}, V_DENTRO]},
	"cric": {"vernice": ["vernice", SATINATA, V_DENTRO, {"bloccato": {"ruggine": 0.6, "ruggine_viva": 0.45}}], "vite": ["zincato", {}, V_DENTRO, {"bloccato": {"ruggine": 0.8, "ruggine_viva": 0.5}}]},
	"tappeto_bagagliaio": {"feltro": FELTRO},
	# --- Gruppo 4: motore. Basamento e manovellismo
	"blocco_motore": {
		"ghisa": ["ghisa", {"passo_mm": 80.0, "tinta": Color(0.40, 0.40, 0.41), "ruvido_min": 0.52, "ruvido_max": 0.85}, V_BLOCCO],
		"canne": ["lavorato", {"tinta": Color(0.78, 0.78, 0.80), "ruvido_min": 0.20, "ruvido_max": 0.42}, {"tinta": Color(0.72, 0.71, 0.70), "ruvido_min": 0.10, "ruvido_max": 0.34, "olio": 0.45}, {"rigato": {"carbone": 0.30}}],
		"piani": ["lavorato", {}, V_PIANO],
		"tappi": ["zincato", {"tinta": Color(0.92, 0.82, 0.56)}, V_VITE_MOTORE]},
	"cappello_banco": {"ghisa": ["ghisa", {"tinta": Color(0.40, 0.40, 0.41)}, {"tinta": Color(0.40, 0.40, 0.41), "olio": 0.85}]},
	"vite_banco": VITE_OLIO,
	"semicuscinetto_banco": {"acciaio": ["acciaio", {}, V_OLIO], "strisciamento": ["lavorato", {"tinta": Color(0.78, 0.78, 0.79), "ruvido_min": 0.24, "ruvido_max": 0.44}, {"olio": 0.4}, {"consumato": {"tinta": Color(0.86, 0.55, 0.38)}}]},
	"semicuscinetto_biella": {"acciaio": ["acciaio", {}, V_OLIO], "strisciamento": ["lavorato", {"tinta": Color(0.78, 0.78, 0.79), "ruvido_min": 0.24, "ruvido_max": 0.44}, {"olio": 0.4}, {"consumato": {"tinta": Color(0.86, 0.55, 0.38)}}]},
	"albero_motore": {
		"acciaio": ["forgiato", {}, V_OLIO],
		"perni_biella": ["acciaio", {"ruvido_max": 0.24}, {"olio": 0.5}, {"rigato": {"ruvido_min": 0.25, "ruvido_max": 0.60, "rilievo": 1.4, "calore": 0.35}}],
		"perni_banco": ["acciaio", {"ruvido_max": 0.24}, {"olio": 0.5}, {"rigato": {"ruvido_max": 0.40}}]},
	"biella": {"corpo": ["forgiato", {}, V_OLIO], "cappello": ["forgiato", {}, V_OLIO]},
	"vite_biella": VITE_OLIO,
	"pistone": {
		"alluminio": ["lavorato", {"tinta": Color(0.86, 0.87, 0.88)}, {"olio": 0.7, "carbone": 0.28}],
		"cielo": ["alluminio", {"tinta": Color(0.76, 0.76, 0.77)}, {"carbone": 0.82}],
		"mantello": ["fosfatato", {"tinta": Color(0.20, 0.20, 0.21)}, {"olio": 0.6}, {"bruciato": {"tinta": Color(0.42, 0.41, 0.41), "rilievo": 1.0}}],
		"spinotto": ["cromo", {}, {"olio": 0.5}]},
	"fasce_pistone": {"fascia_1": ["acciaio", {}, {"olio": 0.7, "carbone": 0.30}], "fascia_2": ["fosfatato", {}, {"olio": 0.7, "carbone": 0.35}], "raschiaolio": ["acciaio", {}, {"olio": 0.8, "carbone": 0.40}]},
	"pompa_olio": {
		"alluminio": ["alluminio", {}, V_OLIO], "piastra": ["acciaio", {}, V_OLIO],
		"rotore_interno": ["lavorato", {"tinta": Color(0.76, 0.76, 0.78)}, V_OLIO], "rotore_esterno": ["lavorato", {"tinta": Color(0.76, 0.76, 0.78)}, V_OLIO],
		"paraolio": ["gomma", {}, {"olio": 0.6}]},
	"vite_pompa_olio": VITE_OLIO,
	"valvola_olio": {"tappo": ["zincato", {}, V_VITE_MOTORE], "pistoncino": ["acciaio", {}, V_OLIO], "molla": ["acciaio", {}, V_OLIO]},
	"pescante_olio": {"acciaio": ["zincato", {}, V_OLIO], "retina": ["acciaio", {}, V_OLIO, {"intasato": {"carbone": 0.75}}]},
	"coppa_olio": {"lamiera": ["vernice", SATINATA, {"macchia_mm": 105.0, "ruvido_min": 0.32, "ruvido_max": 0.80, "ruggine": 0.34, "ruggine_angoli": 0.20, "ruggine_spigoli": 0.30, "ruggine_viva": 0.35, "polvere": 0.62, "sporco_angoli": 0.75, "grasso": 0.42}]},
	"vite_coppa": VITE_MOTORE,
	"tappo_coppa": {"acciaio": ["zincato", {}, V_VITE_MOTORE], "rame": ["rame", {}, {"olio": 0.5, "polvere": 0.3}]},
	"filtro_olio": {"lamiera": ["vernice", {"tinta": Color(0.10, 0.20, 0.42)}, {"tinta": Color(0.10, 0.18, 0.36), "ruvido_max": 0.70, "polvere": 0.62, "grasso": 0.40, "ruggine": 0.22, "ruggine_spigoli": 0.4, "sporco_angoli": 0.7}], "gomma": ["gomma", {}, {"olio": 0.6}]},
	"flangia_paraolio": {"alluminio": ["alluminio", {}, V_GETTO], "paraolio": ["gomma", {}, {"olio": 0.6}, {"perde": {"grasso": 0.6}}]},
	"volano": {
		"ghisa": ["ghisa", {}, {"ruggine": 0.52, "ruggine_viva": 0.3, "polvere": 0.5, "sporco_angoli": 0.6}],
		"faccia": ["tornito", {"tornitura": 0.6}, {"tornitura": 0.4, "ruvido_min": 0.30, "ruvido_max": 0.45, "polvere": 0.15}, {"bruciato": {"calore": 0.60}}],
		"corona": ["forgiato", {"tinta": Color(0.60, 0.60, 0.61)}, V_VITE_MOTORE]},
	"vite_volano": {"zinco": ["fosfatato", {}, V_VITE_MOTORE]},
	"astina_olio": {"acciaio": ["zincato", {}, V_VITE_MOTORE], "maniglia": ["plastica", {"tinta": Color(0.90, 0.66, 0.06)}, {"tinta": Color(0.78, 0.54, 0.08), "polvere": 0.40, "sporco_angoli": 0.6}], "astina": ["acciaio", {}, {"olio": 0.6}], "olio": ["olio", {"tinta": Color(0.50, 0.30, 0.07)}, {}]},
	# Testata
	"testata": {
		"alluminio": ["alluminio", {}, V_GETTO],
		"camere": ["alluminio", {"tinta": Color(0.70, 0.70, 0.70)}, {"carbone": 0.72}],
		"piani": ["lavorato", {"tinta": Color(0.90, 0.91, 0.92)}, V_PIANO],
		"sedi": ["acciaio", {}, {"calore": 0.4, "carbone": 0.35}],
		"guide": ["bronzo", {}, V_OLIO],
		"prigionieri": ["zincato", {}, {"ruggine": 0.62, "ruggine_viva": 0.4, "polvere": 0.3}]},
	"guarnizione_testata": {"acciaio": ["acciaio", {"ruvido_min": 0.25, "ruvido_max": 0.50, "smusso": 0.0}, {"smusso": 0.0, "olio": 0.4, "carbone": 0.30, "calore": 0.25}], "bruciatura": ["incrostazione", {}, {}]},
	"vite_testata": VITE_OLIO,
	"albero_camme": {"ghisa": ["forgiato", {"tinta": Color(0.44, 0.44, 0.46)}, V_OLIO], "lucido": ["acciaio", {"ruvido_max": 0.22}, {"olio": 0.5}, {"consumato": {"ruvido_max": 0.50, "calore": 0.3}}], "paraolio": ["gomma", {}, {"olio": 0.5}]},
	"cappello_camme": {"alluminio": ["alluminio", {}, V_OLIO]},
	"vite_camme": VITE_OLIO,
	"valvola_aspirazione": {"acciaio": ["acciaio", {"ruvido_max": 0.30}, {"olio": 0.5, "carbone": 0.35}], "incrostazione": ["incrostazione", {}, {}]},
	"valvola_scarico": {"acciaio": ["acciaio", {"ruvido_max": 0.30}, {"olio": 0.4, "calore": 0.3}], "fungo": ["acciaio", {"tinta": Color(0.72, 0.70, 0.68), "ruvido_min": 0.25, "ruvido_max": 0.5}, {"calore": 0.75, "carbone": 0.48}]},
	"molla_valvola": {"acciaio": ["acciaio", {"tinta": Color(0.42, 0.43, 0.47)}, {"tinta": Color(0.42, 0.43, 0.47), "olio": 0.85}]},
	"piattello_valvola": {"acciaio": ["forgiato", {}, V_OLIO], "semiconi": ["acciaio", {}, V_OLIO]},
	"paraolio_valvola": {"gomma": ["gomma", {"tinta": Color(0.42, 0.78, 0.46)}, {"tinta": Color(0.42, 0.55, 0.38), "olio": 0.7}], "mollina": ["acciaio", {}, V_OLIO]},
	"punteria": {"acciaio": ["acciaio", {"tinta": Color(0.66, 0.66, 0.68)}, V_OLIO], "pastiglia": ["cromo", {"ruvido_max": 0.22}, {"olio": 0.45}, {"segnata": {"ruvido_min": 0.15, "ruvido_max": 0.50, "rilievo": 0.6}}]},
	"coperchio_punterie": {
		"plastica": ["plastica", {}, V_PLASTICA_GRANDE, {"perde": {"grasso": 0.40}}],
		"gomma": ["gomma", {"tinta": Color(0.95, 0.42, 0.24)}, {"tinta": Color(0.55, 0.30, 0.20), "olio": 0.5}],
		"tappo": ["plastica", {}, V_PLASTICA],
		"olio": ["olio", {}, {}]},
	"vite_coperchio": VITE_MOTORE,
	# Distribuzione
	"cinghia_distribuzione": {"gomma": ["gomma", {"smusso": 0.0, "ruvido_min": 0.68}, {"smusso": 0.0, "tinta": Color(0.52, 0.51, 0.50), "ruvido_min": 0.52, "ruvido_max": 0.85, "polvere": 0.22}]},
	"tenditore": {"rullo": ["plastica", {}, {"ruvido_min": 0.15, "ruvido_max": 0.50, "polvere": 0.35}], "centro": ["acciaio", {}, V_VITE_MOTORE], "perno": ["zincato", {}, V_VITE_MOTORE]},
	"dado_tenditore": VITE_MOTORE,
	"pompa_acqua": {
		"alluminio": ["alluminio", {}, V_GETTO], "puleggia": ["forgiato", {"tinta": Color(0.62, 0.61, 0.60)}, {"ruggine": 0.35, "ruggine_viva": 0.3, "polvere": 0.35}],
		"girante": ["zincato", {}, {"ruggine": 0.70, "ruggine_viva": 0.5}], "colata": ["smalto_chiaro", {"tinta": Color(0.78, 0.40, 0.42)}, {"tinta": Color(0.70, 0.42, 0.40), "ruvido_min": 0.6, "ruvido_max": 0.95, "polvere": 0.25}]},
	"vite_pompa_acqua": VITE_MOTORE,
	"puleggia_camme": {"acciaio": ["forgiato", {"tinta": Color(0.62, 0.61, 0.60)}, {"ruggine": 0.30, "ruggine_viva": 0.25, "polvere": 0.35, "sporco_angoli": 0.5}], "tacca": TACCA},
	"vite_puleggia_camme": {"zinco": ["fosfatato", {}, {"ruggine": 0.3, "polvere": 0.35}]},
	"ingranaggio_albero_motore": {"acciaio": ["forgiato", {"tinta": Color(0.62, 0.61, 0.60)}, {"ruggine": 0.25, "polvere": 0.3, "olio": 0.3}], "tacca": TACCA},
	"vite_ingranaggio": {"zinco": ["fosfatato", {}, {"ruggine": 0.3, "polvere": 0.35}]},
	"carter_distribuzione": {"plastica": ["plastica", {}, V_PLASTICA_GRANDE]},
	"vite_carter": VITE_MOTORE,
	"puleggia_albero_motore": {
		"mozzo": ["fosfatato", {}, V_ACCIAIO], "corona": ["forgiato", {}, {"ruggine": 0.55, "ruggine_viva": 0.4, "polvere": 0.45, "sporco_angoli": 0.6}],
		"gomma": ["gomma", {}, V_GOMMA], "tacca": TACCA},
	"vite_puleggia": VITE_MOTORE,
	# Accessori
	"candela": {
		"acciaio": ["zincato", {"tinta": Color(0.92, 0.92, 0.92)}, {"tinta": Color(0.80, 0.79, 0.77), "calore": 0.12, "ruggine": 0.35, "ruggine_viva": 0.3}],
		"ceramica": ["ceramica", {}, {"polvere": 0.18, "sporco_angoli": 0.5}],
		"naso": ["ceramica", {"ruvido_min": 0.4, "ruvido_max": 0.6}, {"tinta": Color(0.72, 0.56, 0.42), "ruvido_min": 0.6, "ruvido_max": 0.9}, {"nera": {"carbone": 1.0}}],
		"elettrodo": ["acciaio", {}, {"calore": 0.25, "carbone": 0.15}, {"nera": {"carbone": 0.45}}]},
	"bobina_accensione": {"corpo": ["plastica", {}, V_PLASTICA], "cavi": ["gomma", {}, V_GOMMA], "staffa": ["zincato", {}, V_VITE_MOTORE]},
	"collettore_aspirazione": {"plastica": ["plastica", {}, V_PLASTICA_GRANDE]},
	"corpo_farfallato": {"alluminio": ["alluminio", {}, V_GETTO], "farfalla": ["bronzo", {}, {"olio": 0.6, "carbone": 0.35}], "morchia": ["incrostazione", {}, {}]},
	"rampa_iniettori": {"acciaio": ["zincato", {}, V_VITE_MOTORE, {"perde": {"olio": 0.6}}], "iniettori": ["plastica", {}, V_PLASTICA], "spine": ["plastica", {"tinta": Color(0.25, 0.25, 0.26)}, V_PLASTICA]},
	"collettore_scarico": {
		"acciaio": ["acciaio", {"tinta": Color(0.80, 0.78, 0.75), "ruvido_min": 0.22, "ruvido_max": 0.50}, {"macchia_mm": 80.0, "calore": 0.55, "ruggine": 0.46, "ruggine_viva": 0.35, "polvere": 0.35, "sporco_angoli": 0.5}],
		"bruno": ["acciaio", {"tinta": Color(0.78, 0.74, 0.70), "ruvido_min": 0.25, "ruvido_max": 0.55, "calore": 0.14}, {"calore": 0.80, "ruggine": 0.70, "ruggine_viva": 0.35, "polvere": 0.25, "sporco_angoli": 0.5}],
		"ceramica": ["attrito", {"tinta": Color(1.5, 1.35, 1.1)}, {"carbone": 0.5}]},
	"dado_collettore": {"zinco": ["rame", {}, {"tinta": Color(0.62, 0.44, 0.36), "ruggine": 0.66, "ruggine_viva": 0.45, "calore": 0.4}]},
	"sonda_lambda": {"acciaio": ["acciaio", {}, {"calore": 0.6, "ruggine": 0.40, "ruggine_viva": 0.3}], "punta": ["acciaio", {"tinta": Color(0.70, 0.68, 0.66)}, {"calore": 0.6, "carbone": 0.55}], "cavo": ["gomma", {}, V_GOMMA]},
	"sonda_valle": {"acciaio": ["acciaio", {}, {"calore": 0.6, "ruggine": 0.40, "ruggine_viva": 0.3}], "punta": ["acciaio", {"tinta": Color(0.70, 0.68, 0.66)}, {"calore": 0.6, "carbone": 0.55}], "presa": ["plastica", {}, V_PLASTICA], "cavo": ["gomma", {}, V_GOMMA]},
	"alternatore": {
		"alluminio": ["alluminio", {}, V_GETTO], "lamierini": ["forgiato", {}, {"ruggine": 0.68, "ruggine_viva": 0.4, "polvere": 0.4}],
		"puleggia": ["zincato", {}, V_VITE_MOTORE], "tacca": TACCA, "morsetti": ["plastica", {}, V_PLASTICA]},
	"cinghia_servizi": {"gomma": ["gomma", {"smusso": 0.0, "ruvido_min": 0.68}, {"smusso": 0.0, "tinta": Color(0.52, 0.51, 0.50), "ruvido_min": 0.52, "ruvido_max": 0.85, "polvere": 0.30}]},
	"motorino_avviamento": {"corpo": ["vernice", SATINATA, V_VERNICE], "contatti": ["rame", {}, {"tinta": Color(0.62, 0.42, 0.32), "polvere": 0.4}], "pignone": ["acciaio", {}, {"ruggine": 0.3, "polvere": 0.4, "grasso": 0.35}]},
	"termostato": {"alluminio": ["alluminio", {}, V_GETTO], "valvola": ["rame", {}, {"tinta": Color(0.66, 0.46, 0.34), "polvere": 0.2}]},
	"sensore_giri": {"plastica": ["plastica", {}, V_PLASTICA], "staffa": ["zincato", {}, V_VITE_MOTORE]},
	"sensore_fase": {"plastica": ["plastica", {}, V_PLASTICA]},
	"supporto_motore": {"alluminio": ["alluminio", {}, V_GETTO], "gomma": ["gomma", {}, V_GOMMA], "nucleo": ["zincato", {}, V_ZINCO]},
	"vite_accessori": VITE_MOTORE,
	# --- Gruppo 5: frizione, cambio e comandi. Frizione
	"disco_frizione": {
		"attrito": ["attrito", {"tinta": Color(0.92, 0.88, 0.80)}, {"tinta": Color(0.52, 0.48, 0.43), "ruvido_min": 0.42, "ruvido_max": 0.85, "polvere": 0.30, "polvere_colore": Color(0.13, 0.115, 0.10)}, {"consumato": {"calore": 0.4}}],
		"lamiera": ["fosfatato", {"tinta": Color(0.44, 0.44, 0.46)}, V_FRIZIONE],
		"molle": ["vernice", {"tinta": Color(0.12, 0.22, 0.46), "ruvido_min": 0.25}, {"tinta": Color(0.12, 0.19, 0.36), "ruvido_max": 0.75, "polvere": 0.45, "polvere_colore": Color(0.13, 0.115, 0.10), "ruggine": 0.2}],
		"mozzo": ["cementato", {}, {"ruggine": 0.30, "ruggine_viva": 0.35, "polvere": 0.35, "sporco_angoli": 0.6}]},
	"spingidisco": {
		"coperchio": ["fosfatato", {"tinta": Color(0.38, 0.38, 0.40)}, V_FRIZIONE],
		"fulcro": ["acciaio", {}, V_FRIZIONE],
		"piatto": ["tornito", {"tinta": Color(0.66, 0.66, 0.67), "tornitura": 0.7}, {"tinta": Color(0.62, 0.61, 0.60), "tornitura": 0.5, "ruvido_min": 0.28, "ruvido_max": 0.46, "calore": 0.35, "polvere": 0.18}],
		"diaframma": ["acciaio", {"tinta": Color(0.44, 0.45, 0.49), "ruvido_min": 0.22}, {"tinta": Color(0.42, 0.42, 0.44), "polvere": 0.35, "polvere_colore": Color(0.13, 0.115, 0.10), "ruggine": 0.25, "ruggine_viva": 0.3}]},
	"vite_spingidisco": {"zinco": ["fosfatato", {}, V_FRIZIONE]},
	"reggispinta": {"anello": ["cromo", {}, {"ruvido_max": 0.40, "grasso": 0.35, "polvere": 0.25}], "guida": ["plastica", {}, {"polvere": 0.45, "grasso": 0.40}]},
	"forcella_frizione": {"albero": ["zincato", {}, V_VITE_MOTORE], "forcella": ["forgiato", {}, V_FRIZIONE, {"secca": {"ruggine": 0.55}}]},
	# Involucro
	"campana_cambio": {"alluminio": ["alluminio", {}, V_GETTO, {"unta": {"grasso": 0.55}}], "lavorato": ["lavorato", {}, V_PIANO]},
	"scatola_cambio": {"alluminio": ["alluminio", {}, V_GETTO, {"crepata": {"grasso": 0.42}}], "lavorato": ["lavorato", {}, V_PIANO]},
	"coperchio_quinta": {"lamiera": ["vernice", SATINATA, V_VERNICE]},
	"supporto_cambio": {"alluminio": ["alluminio", {}, V_GETTO], "gomma": ["gomma", {}, V_GOMMA], "staffa": ["vernice", SATINATA, V_VERNICE]},
	"tappo_cambio": VITE_MOTORE,
	"tappo_scatto": VITE_MOTORE,
	"vite_cambio": VITE_MOTORE,
	"vite_campana": VITE_MOTORE,
	"vite_coperchio_quinta": VITE_MOTORE,
	"vite_staffa_cavi": VITE_MOTORE,
	"vite_supporto_cambio": VITE_MOTORE,
	"vite_corona": VITE_CAMBIO,
	"vite_telaio_forcelle": VITE_CAMBIO,
	"dado_quinta": VITE_CAMBIO,
	"paraolio_primario": {"gomma": ["gomma", {"tinta": Color(0.95, 0.42, 0.24)}, {"tinta": Color(0.55, 0.28, 0.18), "olio": 0.6}, {"perde": {"grasso": 0.45}}]},
	"paraolio_semiasse": {"gomma": ["gomma", {"tinta": Color(0.95, 0.42, 0.24)}, {"tinta": Color(0.55, 0.28, 0.18), "olio": 0.6}, {"perde": {"grasso": 0.45}}]},
	"sensore_velocita": {"ottone": ["ottone", {}, {"tinta": Color(0.66, 0.50, 0.28), "polvere": 0.45, "sporco_angoli": 0.7}, {"perde": {"grasso": 0.55}}], "punta": ["acciaio", {}, V_CAMBIO], "plastica": ["plastica", {}, V_PLASTICA]},
	# Alberi, ingranaggi, sincronizzatori
	"albero_primario": DENTI,
	"albero_secondario": {"acciaio": ["cementato", {}, V_CAMBIO], "piste": ["acciaio", {}, {"tinta": Color(0.62, 0.58, 0.54), "ruvido_min": 0.35, "ruvido_max": 0.75, "rilievo": 1.6, "calore": 0.35, "olio": 0.3}]},
	"ingranaggio_prima": DENTI,
	"ingranaggio_seconda": DENTI,
	"ingranaggio_terza": DENTI,
	"ingranaggio_quarta": DENTI,
	"ingranaggio_quinta": DENTI,
	"ingranaggio_retro": DENTI,
	"conduttore_quinta": DENTI,
	"corona_differenziale": DENTI,
	"planetario": DENTI,
	"satellite": DENTI,
	"manicotto_12": DENTI,
	"manicotto_sincronizzatore": DENTI,
	"mozzo_12": DENTI,
	"mozzo_34": DENTI,
	"mozzo_5": DENTI,
	"rullo_sincronizzatore": DENTI,
	"molla_sincronizzatore": DENTI,
	"cursore_sincronizzatore": {"corpo": ["cementato", {}, V_CAMBIO], "sfera": ["cementato", {}, V_CAMBIO]},
	"anello_sincronizzatore": {"ottone": ["ottone", {}, {"tinta": Color(0.74, 0.62, 0.40), "olio": 0.6}, {"consumato": {"ruvido_min": 0.10, "ruvido_max": 0.32}}]},
	"cuscinetto_primario": CUSCINETTO,
	"cuscinetto_secondario": CUSCINETTO,
	"cuscinetto_differenziale": CUSCINETTO,
	"scatola_differenziale": {"ghisa": ["ghisa", {"tinta": Color(0.42, 0.42, 0.43)}, {"tinta": Color(0.40, 0.40, 0.40), "olio": 0.75}], "lavorato": ["lavorato", {}, {"olio": 0.55}]},
	"perno_satelliti": {"acciaio": ["acciaio", {"ruvido_max": 0.24}, {"olio": 0.55}], "segni": ["acciaio", {}, {"tinta": Color(0.60, 0.55, 0.50), "ruvido_min": 0.35, "ruvido_max": 0.75, "rilievo": 1.6, "calore": 0.45}]},
	"perno_retro": {"acciaio": ["acciaio", {"ruvido_max": 0.24}, {"olio": 0.55}]},
	"anello_semiasse": {"acciaio": ["fosfatato", {}, {"olio": 0.5}]},
	# Forcelle e selezione
	"forcella_12": FORGIATO_CAMBIO,
	"forcella_34": FORGIATO_CAMBIO,
	"leva_retro": FORGIATO_CAMBIO,
	"telaio_forcelle": FORGIATO_CAMBIO,
	"forcella_5": {"acciaio": ["forgiato", {}, V_CAMBIO], "spina": ["acciaio", {}, V_CAMBIO]},
	"asta_5r": {"acciaio": ["acciaio", {}, V_CAMBIO]},
	"sfera_scatto": {"acciaio": ["cromo", {}, {"olio": 0.5}]},
	"molla_scatto": {"acciaio": ["acciaio", {"tinta": Color(0.50, 0.50, 0.53)}, V_CAMBIO]},
	"albero_comando": {
		"acciaio": ["acciaio", {}, V_CAMBIO], "collare": ["lavorato", {}, V_VITE_MOTORE],
		"leve": ["zincato", {}, V_VITE_MOTORE], "perni": ["acciaio", {}, {"ruggine": 0.35, "ruggine_viva": 0.35, "polvere": 0.35, "grasso": 0.30}]},
	"rinvio_selezione": {"leva": ["zincato", {}, V_VITE_MOTORE, {"duro": {"ruggine": 0.60}}], "perno": ["acciaio", {}, {"ruggine": 0.40, "ruggine_viva": 0.35, "polvere": 0.35, "grasso": 0.30}]},
	"staffa_cavi": VITE_MOTORE,
	# Comandi
	"pedale_frizione": {
		"braccio": ["vernice", SATINATA, V_DENTRO], "gomma": ["gomma", {}, {"ruvido_min": 0.25, "ruvido_max": 0.6, "polvere": 0.55, "sporco_angoli": 0.8}],
		"supporto": ["zincato", {}, V_DENTRO], "perno": ["acciaio", {}, V_DENTRO]},
	"cavo_frizione": {
		"guaina": ["plastica", {}, V_PLASTICA], "gommino": ["gomma", {}, V_GOMMA], "fune_pedale": ["acciaio", {}, V_ACCIAIO], "tirante": ["zincato", {}, V_VITE_MOTORE],
		"capo_cambio": ["plastica", {}, V_PLASTICA], "capo_pedale": ["zincato", {}, V_DENTRO]},
	"cavo_innesto": {
		"guaina": ["plastica", {}, V_PLASTICA], "gommino": ["gomma", {}, V_GOMMA],
		"capo_cambio": ["plastica", {}, V_PLASTICA], "terminale_cambio": ["plastica", {"tinta": Color(0.62, 0.60, 0.52)}, {"tinta": Color(0.54, 0.50, 0.41), "polvere": 0.45, "sporco_angoli": 0.7}], "stelo_cambio": ["acciaio", {}, V_VITE_MOTORE],
		"capo_leva": ["plastica", {}, V_DENTRO], "terminale_leva": ["plastica", {"tinta": Color(0.62, 0.60, 0.52)}, {"tinta": Color(0.56, 0.53, 0.45), "polvere": 0.25, "sporco_angoli": 0.4}], "stelo_leva": ["acciaio", {}, V_DENTRO]},
	"cavo_selezione": {
		"guaina": ["plastica", {}, V_PLASTICA], "gommino": ["gomma", {}, V_GOMMA],
		"capo_cambio": ["plastica", {}, V_PLASTICA], "terminale_cambio": ["plastica", {"tinta": Color(0.09, 0.13, 0.30)}, {"tinta": Color(0.09, 0.12, 0.25), "polvere": 0.45, "sporco_angoli": 0.7}], "stelo_cambio": ["acciaio", {}, V_VITE_MOTORE],
		"capo_leva": ["plastica", {}, V_DENTRO], "terminale_leva": ["plastica", {"tinta": Color(0.09, 0.13, 0.30)}, {"tinta": Color(0.09, 0.12, 0.25), "polvere": 0.25, "sporco_angoli": 0.4}], "stelo_leva": ["acciaio", {}, V_DENTRO]},
	"registro_frizione": {"bussola": ["plastica", {}, V_PLASTICA], "dado": ["zincato", {}, V_VITE_MOTORE]},
	"molletta_cavo": {"acciaio": ["acciaio", {}, V_VITE_MOTORE]},
	"leva_cambio": {
		"leva": ["zincato", {"tinta": Color(0.84, 0.84, 0.85)}, V_DENTRO], "squadretta": ["zincato", {}, V_DENTRO], "perno": ["acciaio", {}, V_DENTRO], "telaio": ["plastica", {}, V_DENTRO],
		"pomello": ["plastica", {"passo_mm": 34.0, "rilievo": 1.0, "ruvido_min": 0.42, "ruvido_max": 0.72}, {"passo_mm": 34.0, "rilievo": 0.4, "ruvido_min": 0.16, "ruvido_max": 0.42, "sporco_angoli": 0.35}]},
	# --- Gruppo 13: climatizzatore. "alluminio" lucido per i tubi, getto opaco per i corpi
	"compressore_clima": {
		"cassa_davanti": ["alluminio", {}, V_GETTO], "cassa_mezzo": ["alluminio", {}, V_GETTO], "cassa_dietro": ["alluminio", {}, V_GETTO], "viti": ["zincato", {}, V_VITE_MOTORE],
		"spirale_fissa": ["lavorato", {"tinta": Color(0.86, 0.87, 0.88)}, {"olio": 0.5, "carbone": 0.55}], "spirale_mobile": ["lavorato", {"tinta": Color(0.74, 0.76, 0.80)}, {"olio": 0.5, "carbone": 0.60}],
		"albero": ["acciaio", {}, V_OLIO], "etichetta": ["smalto_chiaro", {"ruvido_min": 0.3, "ruvido_max": 0.5}, {"tinta": Color(0.60, 0.57, 0.50), "polvere": 0.5}]},
	"puleggia_clima": {"acciaio": ["fosfatato", {}, V_VITE_MOTORE], "cuscinetto": ["acciaio", {}, {"ruggine": 0.55, "ruggine_viva": 0.4, "grasso": 0.35}]},
	"bobina_clima": {"acciaio": ["zincato", {}, V_VANO], "resina": ["plastica", {"tinta": Color(0.06, 0.055, 0.05)}, {"tinta": Color(0.05, 0.035, 0.025), "carbone": 0.7, "ruvido_max": 0.95}], "guida": ["plastica", {}, V_VANO_PLASTICA], "fili": ["plastica", {"tinta": Color(0.17, 0.09, 0.045)}, V_VANO_PLASTICA], "spina": ["plastica", {}, V_VANO_PLASTICA]},
	"seeger_clima": {"acciaio": ["fosfatato", {}, V_VITE_MOTORE]},
	"piattello_clima": {"disco": ["zincato", {}, {"calore": 0.75, "ruggine": 0.30, "ruggine_viva": 0.3, "polvere": 0.35}], "molla": ["acciaio", {}, V_VITE_MOTORE], "mozzo": ["fosfatato", {}, V_VITE_MOTORE], "chiodi": ["zincato", {}, V_VITE_MOTORE]},
	"staffa_clima": {"alluminio": ["alluminio", {}, V_GETTO]},
	"tenditore_clima": {"corpo": ["alluminio", {}, V_GETTO], "rullo": ["plastica", {}, V_VANO_PLASTICA], "cuscinetto": ["acciaio", {}, {"ruggine": 0.55, "ruggine_viva": 0.4, "grasso": 0.35}], "vite": ["zincato", {}, V_VITE_MOTORE]},
	"cinghia_clima": {"gomma": ["gomma", {}, V_GOMMA]},
	"puleggia_motore_clima": {"mozzo": ["fosfatato", {}, V_VITE_MOTORE], "gomma": ["gomma", {}, V_GOMMA], "corona": ["fosfatato", {}, V_VITE_MOTORE], "tacca": TACCA},
	"alternatore_clima": {"alluminio": ["alluminio", {}, V_GETTO], "lamierini": ["acciaio", {"tinta": Color(0.55, 0.55, 0.57), "lamelle_mm": 1.0}, V_VITE_MOTORE], "puleggia": ["fosfatato", {}, V_VITE_MOTORE], "morsetti": ["plastica", {}, V_VANO_PLASTICA]},
	"supporto_motore_clima": {"alluminio": ["alluminio", {}, V_GETTO], "gomma": ["gomma", {}, V_GOMMA], "nucleo": ["zincato", {}, V_VITE_MOTORE]},
	"radiatore_clima": {
		"tubi": ["alluminio", {"tinta": Color(0.74, 0.74, 0.75)}, V_GETTO], "alette": ["alluminio", {"tinta": Color(0.86, 0.86, 0.87), "lamelle_mm": 1.25, "smusso": 0.0}, V_GETTO], "vaschette": ["plastica", GOFFRATA, V_GOFFRATA]},
	"elettroventola_clima": {"telaio": ["plastica", GOFFRATA, V_GOFFRATA], "girante": ["plastica", {}, V_VANO_PLASTICA], "motore": ["zincato", {}, V_VANO, {"bruciata": {"calore": 0.55, "ruggine": 0.40}}]},
	"vaschetta_clima": {
		"plastica": ["plastica", {"tinta": Color(0.80, 0.81, 0.78), "opaco": 0.20, "smusso": 0.0, "rilievo": 0.3}, {"tinta": Color(0.70, 0.56, 0.30), "opaco": 0.55, "smusso": 0.0, "rilievo": 0.4, "polvere": 0.40, "sporco_angoli": 0.55}],
		"liquido": ["plastica", ANTIGELO, {"tinta": Color(0.36, 0.12, 0.045), "rilievo": 0.0, "ruvido_min": 0.05, "ruvido_max": 0.1, "smusso": 0.0}], "tappo": ["plastica", {"tinta": Color(0.025, 0.09, 0.34)}, V_VANO_PLASTICA]},
	"condensatore_clima": {
		"alluminio": ["alluminio", {"tinta": Color(0.80, 0.80, 0.81)}, {"tinta": Color(0.52, 0.51, 0.49), "macchia_mm": 90.0, "polvere": 0.62, "sporco_angoli": 0.7}],
		"alette": ["alluminio", {"tinta": Color(0.88, 0.88, 0.89), "lamelle_mm": 1.25, "smusso": 0.0}, {"tinta": Color(0.52, 0.49, 0.45), "lamelle_mm": 1.25, "smusso": 0.0, "macchia_mm": 105.0, "polvere": 0.72}],
		"olio": ["olio", {}, {"tinta": Color(0.09, 0.065, 0.03), "ruvido_min": 0.10, "ruvido_max": 0.35, "rilievo": 0.3, "lamelle_mm": 1.25}], "prigionieri": ["zincato", {}, V_VITE_MOTORE]},
	"filtro_disidratatore": {"alluminio": ["acciaio", TUBO_CLIMA, V_TUBO_CLIMA], "granuli": ["attrito", {"tinta": Color(1.5, 1.15, 0.7), "passo_mm": 14.0}, {"tinta": Color(0.62, 0.40, 0.22), "passo_mm": 14.0}], "guarnizione": OR_VERDE},
	"staffa_filtro_clima": {"zinco": ["zincato", {}, V_VANO]},
	"sensore_pressione_clima": {"corpo": OTTONE, "spina": ["plastica", {}, V_VANO_PLASTICA], "piedini": STAGNATO},
	"tubo_mandata_clima": {"alluminio": ["acciaio", TUBO_CLIMA, V_TUBO_CLIMA], "gomma": ["gomma", {}, V_MANICOTTO], "bussole": ["alluminio", {"tinta": Color(0.78, 0.78, 0.79)}, V_GETTO, {"unto": {"tinta": Color(0.30, 0.26, 0.20), "grasso": 0.85}}], "blocchi": ["alluminio", {"tinta": Color(0.72, 0.72, 0.73)}, V_GETTO]},
	"tubo_aspirazione_clima": {"alluminio": ["acciaio", TUBO_CLIMA, V_TUBO_CLIMA, {"corroso": {"tinta": Color(0.80, 0.80, 0.77), "ruvido_min": 0.6, "ruvido_max": 1.0, "rilievo": 1.6}}], "gomma": ["gomma", {}, V_MANICOTTO], "bussole": ["alluminio", {"tinta": Color(0.78, 0.78, 0.79)}, V_GETTO], "blocchi": ["alluminio", {"tinta": Color(0.72, 0.72, 0.73)}, V_GETTO]},
	"tubo_liquido_clima": {"alluminio": ["acciaio", TUBO_CLIMA, V_TUBO_CLIMA], "blocchi": ["alluminio", {"tinta": Color(0.72, 0.72, 0.73)}, V_GETTO]},
	"valvola_espansione": {"alluminio": ["lavorato", {"tinta": Color(0.88, 0.88, 0.89)}, V_GETTO], "testa": ["acciaio", {}, V_VITE_MOTORE], "registro": OTTONE, "prigioniero": ["zincato", {}, V_VITE_MOTORE], "brina": ["smalto_chiaro", {}, {"tinta": Color(0.92, 0.96, 1.0), "rilievo": 1.6, "ruvido_min": 0.5, "ruvido_max": 0.95}]},
	"evaporatore_clima": {
		"alluminio": ["alluminio", {"tinta": Color(0.82, 0.82, 0.83)}, {"tinta": Color(0.55, 0.54, 0.51), "polvere": 0.45, "polvere_colore": POLVERE_CASA}], "piastrina": ["lavorato", {}, V_GETTO],
		"alette": ["alluminio", {"tinta": Color(0.86, 0.86, 0.87), "lamelle_mm": 1.4, "smusso": 0.0}, {"tinta": Color(0.30, 0.29, 0.24), "lamelle_mm": 1.4, "smusso": 0.0, "polvere": 0.75, "polvere_colore": POLVERE_CASA}],
		"feltro": ["feltro", {}, {"tinta": Color(0.42, 0.40, 0.34), "passo_mm": 40.0}]},
	"termostato_clima": {"scatola": ["smalto_chiaro", {}, {"tinta": Color(0.70, 0.62, 0.46), "polvere": 0.4, "polvere_colore": POLVERE_CASA}], "piedini": STAGNATO, "filo": ["plastica", {}, V_DENTRO], "sonda": OTTONE},
	"filtro_abitacolo": {
		"telaio": ["feltro", {"tinta": Color(1.35, 1.35, 1.33), "passo_mm": 40.0}, {"tinta": Color(0.80, 0.77, 0.70), "passo_mm": 40.0}], "carta": ["feltro", {"tinta": Color(1.45, 1.45, 1.43), "passo_mm": 30.0}, {"tinta": Color(0.42, 0.39, 0.32), "passo_mm": 30.0, "polvere": 0.6, "polvere_colore": Color(0.12, 0.11, 0.09)}],
		"foglie": ["feltro", {}, {"tinta": Color(0.42, 0.24, 0.09), "passo_mm": 30.0}]},
	"scatola_clima": {"guscio_dx": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "guscio_sx": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO]},
	"vaschetta_condensa": {"plastica": ["plastica", GOFFRATA, V_GOFFRATA_DENTRO], "tappo": ["incrostazione", {}, {"tinta": Color(0.40, 0.27, 0.13)}]},
	"or_clima_grande": {"gomma": OR_VERDE},
	"or_clima_medio": {"gomma": OR_VERDE},
	"or_clima_piccolo": {"gomma": OR_VERDE},
	"tappo_alta_clima": {"plastica": ["plastica", {"tinta": Color(0.62, 0.02, 0.018)}, V_VANO_PLASTICA]},
	"tappo_bassa_clima": {"plastica": ["plastica", {"tinta": Color(0.02, 0.10, 0.55)}, V_VANO_PLASTICA]},
	"vite_clima_m10": VITE_MOTORE,
	"vite_staffa_clima": VITE_MOTORE,
	"vite_clima_m6": VITE_MOTORE,
	"vite_valvola_clima": VITE_MOTORE,
	"vite_piattello_clima": VITE_MOTORE,
	"vite_condensa_clima": DENTRO_ZINCO,
	"dado_clima_m6": VITE_MOTORE,
	"stazione_clima": {
		"cassa": SMALTO_ROSSO, "pannello": ["plastica", GOFFRATA, V_PLASTICA], "cornice": ["plastica", {}, V_PLASTICA],
		"schermo": ["plastica", {"tinta": Color(0.02, 0.05, 0.075), "rilievo": 0.0, "ruvido_min": 0.04, "ruvido_max": 0.08, "smusso": 0.0}, V_PLASTICA], "quadranti": ["smalto_chiaro", {"tinta": Color(0.92, 0.92, 0.90)}, V_PLASTICA], "ghiere": ["fosfatato", {}, V_PLASTICA],
		"lancetta": ["plastica", {"tinta": Color(0.55, 0.02, 0.02)}, V_PLASTICA], "tasti": ["plastica", {"tinta": Color(0.42, 0.44, 0.47), "uniforme": 0.85}, V_PLASTICA], "avvio": ["plastica", {"tinta": Color(0.02, 0.42, 0.07), "uniforme": 0.85}, V_PLASTICA], "stop": ["plastica", {"tinta": Color(0.62, 0.02, 0.02), "uniforme": 0.85}, V_PLASTICA],
		"bilancia": ["zincato", {}, V_PLASTICA], "bombola": ["vernice", {"tinta": Color(0.30, 0.52, 0.74), "ruvido_min": 0.20, "ruvido_max": 0.42, "uniforme": 0.75, "lacca": 0.4, "smusso": 0.0}, V_PLASTICA], "rubinetti": OTTONE, "pompa": SMALTO_BLU,
		"ampolle": ["plastica", VETRO, VETRO], "olio_nuovo": ["olio", {"tinta": Color(0.62, 0.45, 0.10)}, {}], "tracciante": ["olio", {"tinta": Color(0.42, 0.72, 0.03)}, {}], "olio_vecchio": ["olio", {}, {}], "tappi": ["plastica", {}, V_PLASTICA],
		"ruote": ["gomma", {}, V_GOMMA], "cerchi": ["plastica", GRIGIA, V_PLASTICA], "telaio": ["vernice", SATINATA, V_PLASTICA], "maniglia": ["gomma", {}, V_GOMMA],
		"tubo_alta": ["plastica", {"tinta": Color(0.60, 0.03, 0.025), "uniforme": 0.85, "ruvido_min": 0.35, "ruvido_max": 0.55}, V_GOMMA], "tubo_bassa": ["plastica", {"tinta": Color(0.02, 0.12, 0.52), "uniforme": 0.85, "ruvido_min": 0.35, "ruvido_max": 0.55}, V_GOMMA], "attacco": ["cromo", {"ruvido_max": 0.3}, V_PLASTICA],
		"pomello_alta": ["plastica", {"tinta": Color(0.62, 0.02, 0.018)}, V_PLASTICA], "pomello_bassa": ["plastica", {"tinta": Color(0.02, 0.10, 0.55)}, V_PLASTICA], "raccordi": OTTONE},
}
## Chi ha uno di questi valori usa lo shader della carrozzeria: vernice metallizzata, mastice, antirombo, fango, targa.
const CARROZZERIA := ["lacca", "antirombo", "sigillante", "schizzi", "uniforme", "ha_figura"]
## Inizio delle varianti che NON contano come pezzo vecchio. Il cerchio storto ha solo un difetto di forma.
const FRESCHE := ["nuov", "pront", "buon", "san", "storto", "destro", "sinistro", "carica", "attrezzo", "tappo", "sensore"]
## Viste con piu' pezzi rifatte per intero: usano l'officina. "usurati" li' invecchia tutto.
const VISTE := ["montati", "banco", "posteriore", "sospensione_post", "sterzo", "impianto_freni", "motore", "cambio", "comandi", "raffreddamento", "aria", "impianto_elettrico", "carrozzeria", "cassetta", "alimentazione", "scarico", "scocca", "cellula", "porte", "plancia", "interni", "tergi", "clima"]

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
