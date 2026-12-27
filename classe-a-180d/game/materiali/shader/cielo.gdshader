shader_type sky;
// L'officina fotografata: nitida per riflessi e luce, sfocata come sfondo per non rubare l'occhio al pezzo.
uniform sampler2D foto : source_color, filter_linear_mipmap, repeat_enable;
uniform float giro = 0.0;
uniform float energia = 1.0;
uniform float sfoca = 2.5;
uniform float sfondo = 0.6;
uniform float pannelli = 0.0;  // neon lunghi da carrozziere, solo nei riflessi: sulla vernice disegnano le forme

// Pannello luminoso orizzontale all'altezza h: centro x, mezza larghezza, mezza lunghezza (m).
float _neon(vec3 d, float h, float x, float largo, float lungo) {
	if (d.y < 0.02)
		return 0.0;
	vec2 p = d.xz / d.y * h;
	return smoothstep(largo * 1.25, largo * 0.85, abs(p.x - x)) * smoothstep(lungo * 1.1, lungo * 0.95, abs(p.y));
}

void sky() {
	vec2 uv = vec2(atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5 + giro, acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI);
	COLOR = AT_CUBEMAP_PASS ? textureLod(foto, uv, 0.0).rgb * energia : textureLod(foto, uv, sfoca).rgb * energia * sfondo;
	if (AT_CUBEMAP_PASS && pannelli > 0.0) {
		float k = _neon(EYEDIR, 2.4, -1.5, 0.22, 4.0) + _neon(EYEDIR, 2.4, 1.5, 0.22, 4.0) + _neon(EYEDIR.zyx, 2.4, 3.6, 0.28, 3.0) + _neon(EYEDIR.zyx, 2.4, -3.6, 0.28, 3.0);
		COLOR += vec3(0.94, 0.97, 1.0) * 7.0 * pannelli * k;
	}
}
