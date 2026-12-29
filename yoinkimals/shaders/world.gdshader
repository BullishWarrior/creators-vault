shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Lighting is baked into COLOR (stored as sqrt) and UV2 (red / white flicker groups).
uniform sampler2D grime : filter_linear_mipmap, repeat_enable;
uniform vec2 flick = vec2(1.0);
uniform vec3 fog_color = vec3(0.012, 0.045, 0.05);
varying vec3 lit;
varying float fog;
void vertex() {
	lit = COLOR.rgb * COLOR.rgb * 2.0 + UV2.x * 2.0 * flick.x * vec3(1.0, 0.1, 0.06) + UV2.y * 2.0 * flick.y * vec3(0.6, 0.92, 1.0);
	fog = clamp((length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) - 5.0) * 0.028, 0.0, 0.62);
}
void fragment() {
	vec3 t = texture(grime, UV).rgb;
	vec3 c = lit * t.r * 1.18;
	c = mix(c, vec3(dot(c, vec3(0.33))) * vec3(0.72, 0.62, 0.52), t.g * 0.75);
	ALBEDO = mix(c, fog_color, fog);
}
