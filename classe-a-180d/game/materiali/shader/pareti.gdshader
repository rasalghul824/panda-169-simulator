shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// L'officina fotografata, vista dal punto in cui e' stata scattata e proiettata sulla cupola.
uniform sampler2D foto : source_color, filter_linear_mipmap, repeat_enable;
uniform float giro = 0.0;
uniform float energia = 1.0;
uniform float sfoca = 2.5;
varying vec3 p;

void vertex() {
	p = VERTEX;
}

void fragment() {
	vec3 d = normalize(p);
	ALBEDO = textureLod(foto, vec2(atan(d.x, -d.z) / TAU + 0.5 + giro, acos(clamp(d.y, -1.0, 1.0)) / PI), sfoca).rgb * energia;
}
