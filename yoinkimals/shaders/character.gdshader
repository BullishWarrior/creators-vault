shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Cheap toy shading: a light probe colour, one fake key light, a rim and a glossy highlight. No real lights needed.
uniform sampler2D grime : filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform vec3 probe = vec3(0.5);
uniform float open = 0.0;     // mouth: UV2.x holds how far each vertex drops
uniform float flash = 0.0;
uniform float emit = 0.0;
varying vec3 alb;
varying vec3 op;
varying float gloss;
varying float fur;
varying vec3 wn;
varying vec3 wp;
void vertex() {
	VERTEX.y += UV2.x * open;
	op = VERTEX;
	vec3 c = COLOR.rgb * COLOR.rgb;
	alb = mix(c, c * tint * UV.x, step(0.05, UV.x));
	gloss = COLOR.a;
	fur = UV.y;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(wn);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float f = texture(grime, vec2(op.x + op.z * 0.8, op.y * 0.8 + op.z * 0.35) * 1.9).b;
	vec3 a = alb * mix(1.0, 0.62 + 0.62 * f, fur * 0.8);
	float up = n.y * 0.5 + 0.5;
	float key = max(0.0, dot(n, vec3(0.32, 0.8, 0.5)) * 0.75 + 0.25);
	vec3 c = a * probe * (0.34 + 0.4 * up + 0.95 * key);
	float ndv = max(0.0, dot(n, v));
	c += a * probe * pow(1.0 - ndv, 3.0) * 0.8 * (1.0 - gloss);
	vec3 h = normalize(v + vec3(0.32, 0.8, 0.5));
	c += probe * gloss * (pow(max(0.0, dot(n, h)), 48.0) * 1.6 + pow(1.0 - ndv, 4.0) * 0.35);
	c += alb * emit;
	ALBEDO = mix(c, vec3(1.0, 0.9, 0.7), flash);
}
