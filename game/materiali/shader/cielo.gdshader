shader_type sky;
// L'officina fotografata: nitida per riflessi e luce, sfocata come sfondo per non rubare l'occhio al pezzo.
uniform sampler2D foto : source_color, filter_linear_mipmap, repeat_enable;
uniform float giro = 0.0;
uniform float energia = 1.0;
uniform float sfoca = 2.5;
uniform float sfondo = 0.6;

void sky() {
	vec2 uv = vec2(atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5 + giro, acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI);
	COLOR = AT_CUBEMAP_PASS ? textureLod(foto, uv, 0.0).rgb * energia : textureLod(foto, uv, sfoca).rgb * energia * sfondo;
}
