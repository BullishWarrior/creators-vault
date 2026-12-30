shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Cheap toy shading: a light probe colour, one fake key light, a rim and a glossy highlight. No real lights needed.
uniform sampler2D grime : filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform vec3 probe = vec3(0.5);
uniform float open = 0.0;     // mouth: UV2.x holds how far each vertex drops
uniform float flash = 0.0;
uniform float emit = 0.0;
uniform vec3 curl = vec3(0.0); // outer finger, inner finger, thumb: 0 straight, 1 closed
uniform float side = 1.0;      // -1 on the left hand
varying vec3 alb;
varying vec3 op;
varying float gloss;
varying float fur;
varying vec3 wn;
varying vec3 wp;
void bend(inout vec3 p, inout vec3 n, vec3 root, vec3 along, vec3 down, float len, float ang) {
	float d = dot(p - root, along);
	if (d <= 0.0 || ang < 0.01) return;
	float h = -dot(p - root, down);
	vec3 rest = p - root - along * d + down * h;
	float k = ang / len;
	float a = min(d, len * 1.25) * k;
	p = root + rest + along * (sin(a) / k + h * sin(a)) + down * ((1.0 - cos(a)) / k - h * cos(a));
	float na = dot(n, along); float nd = -dot(n, down);
	n = n - along * na + down * nd + along * (na * cos(a) + nd * sin(a)) - down * (nd * cos(a) - na * sin(a));
}
void vertex() {
	if (UV2.y > 0.5) {
		vec3 p = VERTEX * vec3(side, 1.0, 1.0); vec3 n = NORMAL * vec3(side, 1.0, 1.0);
		if (UV2.y < 1.5) bend(p, n, vec3(0.035, 0.0, -0.085), vec3(0.0, 0.0, -1.0), vec3(0.0, -1.0, 0.0), 0.19, curl.x * 3.6);
		else if (UV2.y < 2.5) bend(p, n, vec3(-0.031, 0.0, -0.085), vec3(0.0, 0.0, -1.0), vec3(0.0, -1.0, 0.0), 0.19, curl.y * 3.6);
		else bend(p, n, vec3(-0.055, -0.008, -0.025), normalize(vec3(-0.7, 0.0, -0.714)), normalize(vec3(0.5, -0.707, -0.5)), 0.13, curl.z * 2.3);
		VERTEX = p * vec3(side, 1.0, 1.0); NORMAL = n * vec3(side, 1.0, 1.0);
	}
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
