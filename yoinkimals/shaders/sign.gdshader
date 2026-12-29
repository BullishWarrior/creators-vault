shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap;
uniform vec2 flick = vec2(1.0);
void fragment() {
	vec3 l = COLOR.rgb * COLOR.rgb * 2.4 + UV2.x * 2.0 * flick.x * vec3(1.0, 0.12, 0.08) + UV2.y * 2.0 * flick.y;
	ALBEDO = texture(atlas, UV).rgb * (l + 0.05);
}
