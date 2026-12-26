// Superficie di un pezzo vero: materiale di base piu' usura, tutto in millimetri sul pezzo.
// Non usa le UV dei GLB: proietta le texture dai tre assi del pezzo, cosi' la grana ha sempre la misura giusta.
// Con LEGGERA definito usa una sola proiezione e salta smussi e rilievo della ruggine.

group_uniforms base;
uniform sampler2D t_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float passo_mm = 80.0;          // quanti mm copre una ripetizione
uniform vec3 tinta : source_color = vec3(1.0);
uniform float rilievo = 1.0;
uniform float ruvido_min = 0.0;
uniform float ruvido_max = 1.0;
uniform float metallo = 1.0;            // moltiplica la mappa
uniform float smusso : hint_range(0.0, 1.0) = 0.0;

group_uniforms tornitura;               // righe attorno all'asse Y del pezzo
uniform sampler2D t_tornito_normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_tornito_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tornitura = 0.0;
uniform float tornitura_passo_mm = 26.0;
uniform float anisotropia = 0.0;

group_uniforms lamelle;
uniform float lamelle_mm = 0.0;          // alette del radiatore: una lama ogni tanti mm lungo Y, buio in mezzo

group_uniforms pista;                   // solchi delle pastiglie
uniform sampler2D t_righe : filter_linear_mipmap, repeat_enable;
uniform float solchi = 0.0;
uniform float fasce = 0.0;

group_uniforms usura;
uniform sampler2D t_macchie : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_ruggine_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_ruggine_normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float ruggine : hint_range(0.0, 1.2) = 0.0;
uniform float ruggine_angoli = 0.35;    // quanto di piu' negli angoli interni
uniform float ruggine_spigoli = 0.0;    // quanto di piu' sugli spigoli (vernice scheggiata)
uniform float ruggine_viva : hint_range(0.0, 1.0) = 0.35;  // 0 bruna e vecchia, 1 arancio e fresca
uniform float polvere : hint_range(0.0, 1.0) = 0.0;
uniform vec3 polvere_colore : source_color = vec3(0.20, 0.175, 0.15);
uniform float sporco_angoli : hint_range(0.0, 1.0) = 0.0;
uniform float grasso : hint_range(0.0, 1.0) = 0.0;
uniform float calore : hint_range(0.0, 1.0) = 0.0;   // acciaio scaldato: paglia, viola, blu
uniform float olio : hint_range(0.0, 1.0) = 0.0;     // velo d'olio dentro il motore: il metallo resta metallo, ambrato e bagnato
uniform vec3 olio_colore : source_color = vec3(0.86, 0.74, 0.56);
uniform float carbone : hint_range(0.0, 1.0) = 0.0;  // incrostazione di combustione, opaca e ruvida
uniform float spigoli_lucidi : hint_range(0.0, 1.0) = 0.0;
uniform float macchia_mm = 47.0;         // misura delle macchie fini: piu' larga sui pezzi grandi, o si vede che si ripetono
uniform float chiazza_mm = 210.0;        // misura delle chiazze larghe
uniform vec3 seme = vec3(0.0);
uniform float colature : hint_range(0.0, 1.0) = 0.0;  // righe d'acqua e ruggine che scendono sulle pareti in piedi

group_uniforms campo;
uniform sampler3D t_campo : filter_linear, repeat_disable, hint_default_black;
uniform bool ha_campo = false;
uniform vec3 campo_min = vec3(0.0);     // mm
uniform vec3 campo_lati = vec3(1.0);    // mm
uniform float campo_raggio = 1.0;       // mm
uniform bool guscio = false;             // lamiera sottile: il campo tiene il verso in cui la superficie si chiude, e le due facce si leggono dalla normale

group_uniforms pneumatico;
uniform bool fianco = false;
uniform sampler2D t_fianco : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float mezzeria_mm = -35.0;

#ifdef CARROZZERIA
group_uniforms carrozzeria;              // qui +X del pezzo e' il basso dell'auto
uniform float lacca : hint_range(0.0, 1.0) = 0.0;       // trasparente lucido sopra il colore
uniform float uniforme : hint_range(0.0, 1.0) = 0.0;    // toglie le nuvole della texture: su un pannello di un metro si vedrebbero ripetute
uniform float scaglie : hint_range(0.0, 1.0) = 0.0;     // alluminio nel colore: chiaro di fronte, scuro di taglio
uniform float antirombo : hint_range(0.0, 1.0) = 0.0;   // vernice a buccia grossa sulle facce che prendono i sassi
uniform vec3 antirombo_verso = vec3(1.0, 0.0, 0.0);
uniform float sigillante : hint_range(0.0, 1.0) = 0.0;  // cordone di mastice negli angoli della lamiera
uniform float schizzi : hint_range(0.0, 1.0) = 0.0;     // fango della strada, da `schizzi_da` in giu' (mm)
uniform float schizzi_da = -350.0;
uniform float schizzi_a = 50.0;
uniform float ruggine_bassa : hint_range(0.0, 1.0) = 0.0; // quanta ruggine in piu' nella fascia degli schizzi
uniform bool ha_figura = false;           // disegno della targa: l'unica cosa che usa le UV del GLB
uniform sampler2D t_figura : source_color, filter_linear_mipmap_anisotropic;
#endif

#ifdef TRASPARENTE
uniform float opaco : hint_range(0.0, 1.0) = 0.5;  // plastica che lascia vedere il liquido
#endif
uniform bool riposo = false;             // pezzo che si piega: CUSTOM0 e CUSTOM1 tengono punto e normale di partenza

varying vec3 pos;    // mm, sistema del pezzo
varying vec3 nor;
varying vec3 alto;   // il verso del cielo visto dal pezzo
varying vec3 piegata;  // normale vera, dopo la piega

// Ruota v di quanto serve a portare a su b (versori).
vec3 _porta(vec3 v, vec3 a, vec3 b) {
	vec3 c = cross(a, b);
	float d = dot(a, b);
	return d < -0.999 ? -v : v * d + cross(c, v) + c * dot(c, v) / (1.0 + d);
}

void vertex() {
	pos = VERTEX * 1000.0;
	nor = NORMAL;
	alto = normalize(transpose(mat3(MODEL_MATRIX)) * vec3(0.0, 1.0, 0.0));
	piegata = NORMAL;
	if (riposo) {
		pos = CUSTOM0.xyz * 1000.0;
		nor = CUSTOM1.xyz;
		alto = _porta(alto, normalize(NORMAL), normalize(nor));
	}
}

vec3 _pesi(vec3 n) {
	vec3 a = abs(n);
#ifdef LEGGERA
	return a.y >= max(a.x, a.z) ? vec3(0.0, 1.0, 0.0) : a.x >= a.z ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0);
#else
	a = pow(a, vec3(6.0));
	a /= a.x + a.y + a.z;
	a = max(a - 0.04, 0.0);
	return a / (a.x + a.y + a.z);
#endif
}

// Le derivate si passano a mano: dentro gli if, e dove cambia la proiezione, quelle automatiche sono sbagliate.
// Due copie: Godot vuole che una funzione riceva sempre texture dello stesso tipo.
vec4 _tri(sampler2D t, vec3 p, vec3 dx, vec3 dy, vec3 w) {
	vec4 c = vec4(0.0);
	if (w.x > 0.0) c += w.x * textureGrad(t, p.zy, dx.zy, dy.zy);
	if (w.y > 0.0) c += w.y * textureGrad(t, p.xz, dx.xz, dy.xz);
	if (w.z > 0.0) c += w.z * textureGrad(t, p.xy, dx.xy, dy.xy);
	return c;
}

vec4 _tri_dati(sampler2D t, vec3 p, vec3 dx, vec3 dy, vec3 w) {
	vec4 c = vec4(0.0);
	if (w.x > 0.0) c += w.x * textureGrad(t, p.zy, dx.zy, dy.zy);
	if (w.y > 0.0) c += w.y * textureGrad(t, p.xz, dx.xz, dy.xz);
	if (w.z > 0.0) c += w.z * textureGrad(t, p.xy, dx.xy, dy.xy);
	return c;
}

// Pendenza della superficie nel sistema del pezzo. Il verde guarda in alto nell'immagine, cioe' verso -v.
vec3 _tri_nor(sampler2D t, vec3 p, vec3 dx, vec3 dy, vec3 w) {
	vec3 s = vec3(0.0);
	if (w.x > 0.0) { vec2 a = textureGrad(t, p.zy, dx.zy, dy.zy).xy * 2.0 - 1.0; s += w.x * vec3(0.0, -a.y, a.x); }
	if (w.y > 0.0) { vec2 a = textureGrad(t, p.xz, dx.xz, dy.xz).xy * 2.0 - 1.0; s += w.y * vec3(a.x, 0.0, -a.y); }
	if (w.z > 0.0) { vec2 a = textureGrad(t, p.xy, dx.xy, dy.xy).xy * 2.0 - 1.0; s += w.z * vec3(a.x, -a.y, 0.0); }
	return s;
}

// Pendenza di un rialzo di h millimetri, dalle differenze fra pixel vicini: da' un bordo vero a scaglie e croste.
vec3 _rialzo(float h, vec3 dx, vec3 dy, vec3 n) {
	vec3 a = cross(dy, n), b = cross(n, dx);
	float d = dot(dx, a);
	vec3 g = (a * dFdx(h) + b * dFdy(h)) * sign(d) / max(abs(d), 1e-7);
	return -g / max(1.0, length(g) / 0.9);
}

void fragment() {
	vec3 n = normalize(nor);
	vec3 dx = dFdx(pos), dy = dFdy(pos);
	vec3 w = _pesi(n);
	float r = length(pos.xz);
	vec3 radiale = r > 0.01 ? vec3(pos.x, 0.0, pos.z) / r : vec3(1.0, 0.0, 0.0);
	vec3 giro = vec3(-radiale.z, 0.0, radiale.x);

	// Forma locale: angoli interni, spigoli, e la normale arrotondata sullo spigolo.
	float cavo = 0.0, spigolo = 0.0;
	if (ha_campo && guscio) {
		float piega = dot(n, texture(t_campo, (pos - campo_min) / campo_lati).rgb * 2.0 - 1.0);
		cavo = smoothstep(0.10, 0.34, piega);
		// Gli spigoli no: con due lamiere vicine la seconda sposta la media, e sulla pelle si disegnerebbe l'ossatura.
	} else if (ha_campo) {
		vec3 c = (pos - campo_min) / campo_lati;
		vec2 f = texture(t_campo, c).rg;
		cavo = smoothstep(0.52, 0.74, f.g);
		spigolo = smoothstep(0.44, 0.24, f.r);
#ifndef LEGGERA
		if (smusso > 0.0) {
			vec3 e = vec3(campo_raggio) / campo_lati;
			vec3 g = vec3(
				texture(t_campo, c + vec3(e.x, 0.0, 0.0)).r - texture(t_campo, c - vec3(e.x, 0.0, 0.0)).r,
				texture(t_campo, c + vec3(0.0, e.y, 0.0)).r - texture(t_campo, c - vec3(0.0, e.y, 0.0)).r,
				texture(t_campo, c + vec3(0.0, 0.0, e.z)).r - texture(t_campo, c - vec3(0.0, 0.0, e.z)).r);
			float forza = length(g);
			if (forza > 0.12)
				n = normalize(mix(n, -g / forza, smusso * smoothstep(0.12, 0.3, forza) * smoothstep(0.47, 0.36, f.r)));
		}
#endif
	}

	// Rumore: chiazze larghe e macchie fini.
	vec3 ps = pos + seme;
	vec4 m1 = _tri_dati(t_macchie, ps / chiazza_mm, dx / chiazza_mm, dy / chiazza_mm, w);
#ifdef CARROZZERIA
	vec3 pm = ps + (_tri_dati(t_macchie, ps / 1700.0 + 0.61, dx / 1700.0, dy / 1700.0, w).rgb - 0.5) * 420.0;  // storce la griglia: le macchie non si ripetono in fila
#else
	vec3 pm = ps;
#endif
	vec4 m2 = _tri_dati(t_macchie, pm / macchia_mm + 0.37, dx / macchia_mm, dy / macchia_mm, w);

	// Materiale di base.
	vec3 q = ps / passo_mm, qx = dx / passo_mm, qy = dy / passo_mm;
	vec3 colore = _tri(t_colore, q, qx, qy, w).rgb * tinta;
	vec3 orm = _tri_dati(t_orm, q, qx, qy, w).rgb;
	vec3 pend = _tri_nor(t_normale, q, qx, qy, w) * rilievo;
#ifndef LEGGERA
	// Da vicino la stessa grana, cinque volte piu' fine: una texture sola a pochi centimetri sembra sfocata.
	float mm_pixel = max(length(dx), length(dy));
	float vicino_grana = 1.0 - smoothstep(0.06, 0.22, mm_pixel);
	if (vicino_grana > 0.0 && rilievo > 0.0)
		pend += _tri_nor(t_normale, q * 4.7 + 0.17, qx * 4.7, qy * 4.7, w) * rilievo * 0.45 * vicino_grana;
	float rialzo = 0.0;
#endif
	float ruv = mix(ruvido_min, ruvido_max, orm.g);
	float met = orm.b * metallo;
	float ao = orm.r;
	float aniso = anisotropia;

#ifdef CARROZZERIA
	float scoperta = 1.0;  // quanta vernice resta pulita e lucida
	float basso = smoothstep(schizzi_da, schizzi_a, pos.x + 190.0 * (m1.r - 0.5) + 60.0 * (m2.g - 0.5));
	colore = mix(colore, tinta * 0.71, uniforme);
	ruv = mix(ruv, mix(ruvido_min, ruvido_max, 0.5), uniforme);
	if (ha_figura)
		colore = texture(t_figura, UV).rgb * tinta;
	if (scaglie > 0.0) {
		// Ogni scaglia guarda da una parte sua; quando sono piu' piccole di un pixel resta solo la media.
		float vicino = 1.0 - smoothstep(0.25, 0.8, length(dx) + length(dy));
		vec3 h = fract(sin(vec3(dot(floor(pos / 0.45), vec3(127.1, 311.7, 74.7)), dot(floor(pos / 0.45), vec3(269.5, 183.3, 246.1)), dot(floor(pos / 0.45), vec3(113.5, 271.9, 124.6)))) * 43758.5453) - 0.5;
		pend += h * 0.42 * scaglie * vicino;
		float fronte = clamp(dot(normalize(mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * nor), VIEW), 0.0, 1.0);
		colore *= mix(1.0, mix(0.50, 1.20, fronte) * (1.0 + h.x * 0.5 * vicino), scaglie);
		met = mix(met, 0.62, scaglie);
		ruv = mix(ruv, 0.32, scaglie);
	}
	if (antirombo > 0.0) {
		float k = antirombo * smoothstep(0.05, 0.45, dot(n, antirombo_verso) + 0.35 * (m2.g - 0.5));
		colore = mix(colore, vec3(0.115, 0.113, 0.108) * (0.8 + 0.4 * m2.r), k);
		ruv = mix(ruv, 0.80, k);
		met *= 1.0 - k;
		pend = mix(pend, _tri_nor(t_ruggine_normale, ps / 70.0, dx / 70.0, dy / 70.0, w) * 0.9, k);
		scoperta *= 1.0 - k;
	}
	if (sigillante > 0.0) {
		float k = sigillante * smoothstep(0.45, 0.75, cavo + 0.25 * (m2.g - 0.5));
		colore = mix(colore, vec3(0.42, 0.40, 0.34) * (0.85 + 0.3 * m2.r), k);
		ruv = mix(ruv, 0.62, k);
		met *= 1.0 - k;
		pend = mix(pend, _tri_nor(t_normale, ps / 40.0, dx / 40.0, dy / 40.0, w) * 0.6, k);
		scoperta *= 1.0 - k;
	}
#endif

	// Coordinate da tornio: lungo il giro e lungo il profilo.
	float piano = step(0.6, abs(n.y));
	vec3 lungo = mix(vec3(0.0, 1.0, 0.0), radiale, piano);
	float s = mix(pos.y, r, piano);
	float sx = mix(dx.y, dot(dx, radiale), piano), sy = mix(dy.y, dot(dy, radiale), piano);
	float ang = atan(pos.z, pos.x) / TAU;
	float ax = dot(dx, giro) / max(r, 1.0) / TAU, ay = dot(dy, giro) / max(r, 1.0) / TAU;
	if (tornitura > 0.0) {
		vec2 uv = vec2(ang * 3.0, s / tornitura_passo_mm);
		vec2 ux = vec2(ax * 3.0, sx / tornitura_passo_mm), uy = vec2(ay * 3.0, sy / tornitura_passo_mm);
		vec2 a = textureGrad(t_tornito_normale, uv, ux, uy).xy * 2.0 - 1.0;
		pend += lungo * -a.y * tornitura;
		float segno = textureGrad(t_tornito_orm, uv, ux, uy).g;
		ruv = clamp(ruv + (segno - 0.4) * 0.55 * min(tornitura, 1.0), 0.05, 1.0);
	}
	if (solchi + fasce > 0.0) {
		vec4 a = textureGrad(t_righe, vec2(r / 38.0, 0.5), vec2(sx / 38.0, 0.0), vec2(sy / 38.0, 0.0));
		pend += radiale * -(a.r * 2.0 - 1.0) * solchi;
		float f = smoothstep(0.15, 0.95, a.g);
		colore *= mix(1.0, 0.72 + 0.42 * f, fasce);
		ruv = clamp(ruv + fasce * (0.28 * (1.0 - f) + 0.25 * a.b), 0.05, 1.0);
	}

	float lama = 1.0;
	if (lamelle_mm > 0.0) {
		float y = pos.y / lamelle_mm + 0.5 * (m1.r - 0.5) + 0.16 * (m2.g - 0.5);  // qualche aletta storta
		float fw = (abs(dx.y) + abs(dy.y)) / lamelle_mm;
		lama = smoothstep(0.42 - fw, 0.78 + fw, abs(fract(y) - 0.5) * 2.0);
		lama = mix(lama, 0.40, smoothstep(0.35, 0.9, fw));  // da lontano diventa un grigio medio, senza sfarfallio
		colore *= mix(0.035, 1.0, lama);
		ruv = mix(0.8, ruv, lama);
	}

	float schiarita = 0.0;
	if (fianco) {
		bool fuori = pos.y > mezzeria_mm;
		float verso = fuori ? 1.0 : -1.0;
		vec2 uv = vec2(ang * verso, (290.0 - r) / 125.0);
		vec2 ux = vec2(ax * verso, -dot(dx, radiale) / 125.0), uy = vec2(ay * verso, -dot(dy, radiale) / 125.0);
		vec3 a = textureGrad(t_fianco, uv, ux, uy).rgb;
		float dentro = smoothstep(168.0, 172.0, r) * smoothstep(284.0, 279.0, r);
		vec2 d = (a.xy * 2.0 - 1.0) * dentro;
		pend += giro * d.x * verso + radiale * d.y;
		schiarita = a.b * dentro;
	}

	// Spigoli consumati: sotto si vede il metallo.
	float nudo = spigoli_lucidi * spigolo * smoothstep(0.35, 0.75, m2.g + spigolo * 0.25);
	colore = mix(colore, vec3(0.56, 0.55, 0.54), nudo);
	met = mix(met, 1.0, nudo);
	ruv = mix(ruv, 0.33, nudo);
	pend *= 1.0 - 0.6 * nudo;

	// Tinte da calore: seguono chiazze larghe, dalla paglia al blu.
	if (calore > 0.0) {
		float x = clamp(calore * (0.35 + 1.15 * m1.r) + 0.12 * (m2.g - 0.5), 0.0, 1.0);
		vec3 t = mix(vec3(1.0), vec3(0.92, 0.70, 0.40), smoothstep(0.05, 0.35, x));
		t = mix(t, vec3(0.56, 0.36, 0.38), smoothstep(0.38, 0.62, x));
		t = mix(t, vec3(0.32, 0.38, 0.52), smoothstep(0.64, 0.88, x));
		colore *= t;
		ruv = mix(ruv, max(ruv, 0.42), calore * 0.6);
	}

	// Ruggine: a chiazze, di piu' dove ristagna l'acqua.
	if (ruggine > 0.0) {
		float x = m1.r * 0.55 + m2.g * 0.45 + ruggine_angoli * cavo + ruggine_spigoli * spigolo;
		x += 0.10 * (m2.b - 0.5);
#ifdef CARROZZERIA
		x += ruggine_bassa * basso;
#endif
		float soglia = 1.0 - ruggine;
		float k = smoothstep(soglia - 0.10, soglia + 0.13, x);
		float velo = smoothstep(soglia - 0.38, soglia + 0.10, x) * min(ruggine * 1.5, 1.0);  // alone attorno alle chiazze
		vec3 t = _tri(t_ruggine_colore, pm / 150.0, dx / 150.0, dy / 150.0, w).rgb;
		float g = dot(t, vec3(0.45, 0.45, 0.1));
		vec3 vecchia = mix(vec3(0.030, 0.021, 0.017), vec3(0.150, 0.098, 0.070), smoothstep(0.03, 0.20, g));
		vec3 viva = mix(vec3(g), t, 0.85) * vec3(1.18, 0.98, 0.84);
		float fresca = clamp(ruggine_viva * (0.35 + 1.3 * smoothstep(0.35, 0.9, m2.r)), 0.0, 1.0);
		vec3 cr = mix(vecchia, viva, fresca) * (0.75 + 0.5 * m2.b);
		colore = mix(colore, colore * vec3(0.72, 0.58, 0.48), velo * 0.6 * (1.0 - k));
		ruv = mix(ruv, max(ruv, 0.7), velo * 0.7);
		colore = mix(colore, cr, k);
		met = mix(met * (1.0 - 0.35 * velo), 0.0, k);
		ruv = mix(ruv, 0.88 + 0.1 * m2.b, k);
		aniso *= 1.0 - k;
#ifdef CARROZZERIA
		scoperta *= (1.0 - k) * (1.0 - 0.6 * velo);
#endif
#ifndef LEGGERA
		pend = mix(pend, pend * 0.45 + _tri_nor(t_ruggine_normale, ps / 150.0, dx / 150.0, dy / 150.0, w) * 1.4
			+ _tri_nor(t_normale, ps / 23.0, dx / 23.0, dy / 23.0, w) * 0.35 * step(0.01, rilievo), k);
		// Scaglie: strati che si alzano dal metallo, col bordo in luce e il fondo piu' scuro.
		if (mm_pixel < 0.5) {
			vec3 f = _tri_dati(t_macchie, pm / 19.0 + 0.53, dx / 19.0, dy / 19.0, w).rgb;
			float strati = 0.5 * smoothstep(0.50, 0.56, f.g) + 0.5 * smoothstep(0.58, 0.63, f.r);
			float molta = smoothstep(0.45, 0.75, ruggine);
			rialzo += (0.10 * k + 0.16 * strati * k * molta) * (1.0 - smoothstep(0.25, 0.5, mm_pixel));
			colore *= mix(1.0, 0.72 + 0.42 * strati, k * molta);
		}
#endif
	}

	// Incrostazione: nero-bruna, a croste, piu' spessa negli angoli.
	if (carbone > 0.0) {
		float x = m1.g * 0.45 + m2.r * 0.35 + m2.b * 0.20 + 0.25 * cavo;
		float k = smoothstep(0.92 - carbone, 1.22 - carbone, x);
		vec3 c = mix(vec3(0.010, 0.009, 0.008), vec3(0.045, 0.035, 0.028), smoothstep(0.35, 0.85, m2.g));
		colore = mix(colore, c, k * 0.96);
		met *= 1.0 - k;
		ruv = mix(ruv, 0.86 + 0.12 * m2.b, k);
		aniso *= 1.0 - k;
#ifndef LEGGERA
		pend = mix(pend, _tri_nor(t_ruggine_normale, ps / 60.0, dx / 60.0, dy / 60.0, w) * 1.1, k);
#endif
	}

	// Velo d'olio: non copre, bagna. Si raccoglie negli angoli.
	if (olio > 0.0) {
		float k = clamp(olio * (0.45 + 0.75 * m1.g + 0.5 * cavo), 0.0, 1.0);
		colore *= mix(vec3(1.0), olio_colore, k);
		ruv = mix(ruv, 0.13 + 0.16 * m2.g, k * 0.75);
		pend *= 1.0 - 0.45 * k;
		aniso *= 1.0 - 0.5 * k;
	}

#ifndef LEGGERA
	// Colature: macchie stirate lungo la verticale, solo sulle pareti in piedi.
	if (colature > 0.0) {
		float parete = 1.0 - smoothstep(0.35, 0.85, abs(dot(n, alto)));
		vec3 st = ps - alto * dot(ps, alto) * 0.93, sdx = dx - alto * dot(dx, alto) * 0.93, sdy = dy - alto * dot(dy, alto) * 0.93;
		vec3 c = _tri_dati(t_macchie, st / 34.0 + 0.29, sdx / 34.0, sdy / 34.0, w).rgb;
		float k = colature * parete * smoothstep(0.52, 0.72, c.g * 0.7 + m1.r * 0.3);
		colore = mix(colore, colore * vec3(0.46, 0.33, 0.25), k);
		ruv = mix(ruv, clamp(ruv + 0.12, 0.0, 0.95), k);
		met *= 1.0 - 0.6 * k;
	}
#endif

	// Grasso e olio, scuri e lucidi, dove la polvere si impasta.
	if (grasso > 0.0) {
		float k = smoothstep(1.0 - grasso, 1.15 - grasso, m1.g * 0.6 + cavo * 0.75);
		colore = mix(colore, vec3(0.012, 0.010, 0.008), k * 0.88);
		met = mix(met, 0.0, k * 0.9);
		ruv = mix(ruv, 0.24 + 0.25 * m2.g, k);
		pend *= 1.0 - 0.65 * k;
	}

#ifdef CARROZZERIA
	// Fango: velo e gocce, piu' fitto in basso.
	if (schizzi > 0.0) {
		float k = schizzi * basso * clamp(0.30 + 0.9 * smoothstep(0.35, 0.75, m2.g * 0.6 + m2.b * 0.4), 0.0, 1.0);
		colore = mix(colore, polvere_colore * (0.75 + 0.5 * m2.r), k);
		met *= 1.0 - k;
		ruv = mix(ruv, 0.92, k);
		pend *= 1.0 - 0.3 * k;
		scoperta *= 1.0 - k;
	}
#endif

	// Polvere dei freni: velo dappertutto, di piu' in alto e negli angoli.
	if (polvere + sporco_angoli > 0.0) {
		float su = dot(n, alto) * 0.5 + 0.5;
		float k = polvere * clamp(0.25 + 0.55 * su * su + 0.55 * (m1.g - 0.35) + 0.25 * (m2.r - 0.5), 0.0, 1.0);
		k = max(k, sporco_angoli * cavo * (0.55 + 0.6 * m2.r));
		k *= 1.0 - 0.6 * spigolo - 0.35 * schiarita;
		k = clamp(k, 0.0, 0.94) * mix(0.35, 1.0, lama);
		colore = mix(colore, polvere_colore * (0.6 + 0.55 * m2.g), k);
		met *= 1.0 - k;
		ruv = mix(ruv, 0.94, k);
		aniso *= 1.0 - k;
		pend *= 1.0 - 0.35 * k;
#ifdef CARROZZERIA
		scoperta *= 1.0 - k;
#endif
	}
	colore *= 1.0 + 0.35 * schiarita;
	ruv *= 1.0 - 0.14 * schiarita;

#ifndef LEGGERA
	if (ruggine > 0.0)
		pend += _rialzo(rialzo, dx, dy, normalize(nor));
#endif
	n = normalize(n + pend - nor * dot(pend, normalize(nor)));
	vec3 partenza = normalize(nor), arrivo = normalize(piegata);
	if (riposo)
		n = normalize(_porta(n, partenza, arrivo));
	mat3 alla_vista = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX);
	NORMAL = normalize(alla_vista * n);
	ALBEDO = colore;
#ifdef TRASPARENTE
	float bordo = 1.0 - abs(dot(NORMAL, VIEW));
	ALPHA = clamp(opaco + (1.0 - opaco) * 0.75 * bordo * bordo, 0.0, 1.0);  // di taglio la parete e' piu' spessa
#endif
	METALLIC = met;
	ROUGHNESS = clamp(ruv, 0.06, 1.0);
	AO = ao * (1.0 - 0.55 * cavo);
	AO_LIGHT_AFFECT = 0.25;
#ifdef CARROZZERIA
	CLEARCOAT = lacca * scoperta;
	CLEARCOAT_ROUGHNESS = mix(0.30, 0.09, scoperta) + 0.25 * ruvido_min;
#endif
#ifndef LEGGERA
	// La direzione delle righe deve stare sulla superficie; dove il giro la attraversa se ne prende un'altra.
	if (riposo)
		giro = _porta(giro, partenza, arrivo);
	vec3 riga = abs(dot(n, giro)) < 0.9 ? giro : vec3(0.0, 1.0, 0.0);
	TANGENT = normalize(alla_vista * (riga - n * dot(n, riga)));
	BINORMAL = normalize(cross(NORMAL, TANGENT));
	ANISOTROPY = aniso;
#endif
}
