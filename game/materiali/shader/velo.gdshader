shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
// Getto in trasparenza: quasi invisibile di fronte, si legge sui bordi come un vetro sottile.
uniform vec4 tinta : source_color = vec4(0.62, 0.72, 0.82, 1.0);
uniform float quanto : hint_range(0.0, 1.0) = 1.0;  // 0 = pieno, 1 = trasparente

uniform float lucido : hint_range(0.0, 1.0) = 0.35;  // riflessi: pochi sulle facce grandi e piane, o abbagliano
uniform float fondo : hint_range(0.0, 1.0) = 0.025;  // quanto si vede di fronte: di piu' se il colore dice qualcosa

void fragment() {
	float bordo = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.6);
	ALBEDO = tinta.rgb * mix(0.45, 1.0, bordo);
	ALPHA = mix(1.0, fondo + 0.26 * bordo, quanto);
	ROUGHNESS = 0.22;
	SPECULAR = lucido;
}
