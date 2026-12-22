shader_type spatial;
render_mode cull_disabled;

// UV2 comes from art/guan_yu.py: x runs across the cloak, y from the collar to the hem.
uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform float roughness = 0.8;
uniform float metallic = 0.0;
uniform float phase = 0.0;
uniform float gust = 1.0;
uniform vec3 pull_right;
uniform vec3 pull_middle;
uniform vec3 pull_left;

float ripple(float side, float down) {
	float roll = 0.036 * sin(down * 6.8 - phase + side * 1.5);
	float flap = 0.021 * sin(side * 6.5 + down * 4.0 - phase * 1.7);
	// The free edges flutter faster than the middle.
	float rim = 0.036 * side * side * sin(down * 9.5 - phase * 2.3 + side);
	return gust * pow(down, 1.25) * (roll + flap + rim + 0.022);
}

void vertex() {
	float side = UV2.x * 2.0 - 1.0;
	float down = clamp(UV2.y, 0.0, 1.0);
	vec3 pull = mix(pull_middle, side < 0.0 ? pull_right : pull_left, abs(side));
	vec3 out_dir = normalize(NORMAL);
	vec3 fall = normalize(vec3(0.0, -1.0, 0.0) + out_dir * out_dir.y);
	vec3 across = cross(fall, out_dir);
	float h = ripple(side, down);
	float slope_side = (ripple(side + 0.02, down) - h) / 0.011;
	float slope_down = (ripple(side, down + 0.02) - h) / 0.0145;
	VERTEX += out_dir * h + pull * pow(down, 1.5);
	VERTEX.y = max(VERTEX.y, 0.02);
	NORMAL = normalize(out_dir - across * slope_side - fall * slope_down);
}

void fragment() {
	ALBEDO = texture(skin, UV).rgb;
	ROUGHNESS = roughness;
	METALLIC = metallic;
}
