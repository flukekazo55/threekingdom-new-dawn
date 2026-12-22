shader_type spatial;
render_mode cull_disabled;

// UV2 comes from art/townsfolk.py: x is how freely the cloth moves, y marks polished metal.
uniform sampler2D pattern : source_color, filter_linear_mipmap;
uniform float phase = 0.0;
// Struck bandits light up for a moment.
uniform float flash = 0.0;

void vertex() {
	float wave = sin(phase + VERTEX.y * 11.0 + VERTEX.x * 7.0) + 0.45 * sin(phase * 1.7 + VERTEX.z * 13.0 - VERTEX.y * 6.0);
	// Loose ends fly far, hems only stir. The bias keeps cloth outside the body.
	VERTEX += NORMAL * (0.016 * UV2.x + 0.045 * UV2.x * UV2.x * UV2.x) * (wave + 0.6);
	// glTF colours are linear, but the Compatibility renderer shades in sRGB.
	if (OUTPUT_IS_SRGB) {
		COLOR.rgb = mix(1.055 * pow(COLOR.rgb, vec3(1.0 / 2.4)) - 0.055, COLOR.rgb * 12.92, lessThan(COLOR.rgb, vec3(0.0031308)));
	}
}

void fragment() {
	ALBEDO = COLOR.rgb * texture(pattern, UV).rgb;
	// A little fill keeps faces friendly under awnings and eaves.
	EMISSION = ALBEDO * 0.15 + vec3(1.0, 0.86, 0.6) * flash;
	METALLIC = UV2.y * 0.6;
	ROUGHNESS = mix(0.82, 0.38, UV2.y);
}
