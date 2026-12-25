shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Cemento vero vicino al pezzo, che sfuma nel pavimento della foto: cosi' non si vede dove finisce il modello.
uniform sampler2D t_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D foto : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D t_macchie : filter_linear_mipmap, repeat_enable;
uniform float giro = 0.0;
uniform float energia = 1.0;
uniform float sfoca = 2.5;
uniform float occhio = 1.6;
uniform vec3 tinta : source_color = vec3(0.8);
uniform float r0 = 1.2;
uniform float r1 = 3.8;
uniform vec3 contatto = vec3(0.0);  // x, z dell'impronta della gomma e forza dell'ombra
varying vec3 p;

void vertex() {
	p = VERTEX;
}

void fragment() {
	float k = smoothstep(r0, r1, length(p.xz));
	vec2 uv = p.xz / 1.7 + 0.31;
	vec3 c = texture(t_colore, uv).rgb * tinta;
	vec3 orm = texture(t_orm, uv).rgb;
	float olio = smoothstep(0.86, 0.97, texture(t_macchie, p.xz / 5.0 + 0.13).r * 0.75 + texture(t_macchie, p.xz / 2.6 + 0.5).r * 0.25);
	c *= 1.0 - 0.45 * olio;
	// Sotto la gomma la luce non arriva: gli effetti sullo schermo da soli non bastano.
	vec2 q = p.xz - contatto.xy;
	float buio = contatto.z * (0.70 * exp(-dot(q * q, vec2(90.0, 170.0))) + 0.28 * exp(-dot(q * q, vec2(14.0, 22.0))));
	c *= 1.0 - buio;
	vec3 d = normalize(p - vec3(0.0, occhio, 0.0));
	vec2 u = vec2(atan(d.x, -d.z) / TAU + 0.5 + giro, acos(clamp(d.y, -1.0, 1.0)) / PI);
	ALBEDO = c * (1.0 - k);
	EMISSION = textureLod(foto, u, sfoca).rgb * energia * k;
	NORMAL_MAP = texture(t_normale, uv).rgb;
	NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = mix(mix(orm.g, 0.3, olio * 0.8), 1.0, k);
	SPECULAR = 0.5 * (1.0 - k);
	AO = orm.r * (1.0 - buio);
	AO_LIGHT_AFFECT = 0.5;
}
