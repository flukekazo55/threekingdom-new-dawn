shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled, depth_draw_always;

// A shape made of light, like cut glass lit from above.
varying vec4 tint;
varying float top;

void vertex() {
	tint = COLOR;
	top = normalize(MODEL_NORMAL_MATRIX * NORMAL).y * 0.5 + 0.5;
}

void fragment() {
	float rim = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALBEDO = mix(tint.rgb * mix(0.45, 1.25, top), vec3(0.9, 0.97, 1.0), rim * rim * 0.7);
	ALPHA = tint.a * (0.62 + 0.38 * rim);
}
