shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform vec2 flick = vec2(1.0);
void fragment() {
	float f = UV2.x < 0.5 ? 1.0 : (UV2.x < 1.5 ? flick.x : flick.y);
	ALBEDO = COLOR.rgb * COLOR.rgb * (0.12 + 1.3 * f);
}
