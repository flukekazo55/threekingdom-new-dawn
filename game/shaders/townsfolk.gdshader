shader_type spatial;
render_mode cull_disabled;

// UV2 comes from art/townsfolk.py: x is how freely the cloth moves, y marks polished metal.
uniform sampler2D pattern : source_color, filter_linear_mipmap;
uniform float phase = 0.0;
// Struck bandits light up for a moment.
uniform float flash = 0.0;
// How much of him is left out, for a boss who stands between the camera and the hero.
uniform float veil = 0.0;

// Set by drape.gd: how far the cloth trails behind the body, how far it lags in a turn, how hard it flaps, and where the body is.
uniform vec3 drift;
uniform float twist = 0.0;
uniform float gust = 1.0;
uniform vec3 centre;

float ripple(vec3 p) {
	return sin(p.y * 13.0 + p.x * 4.0 + phase) + 0.55 * sin(p.y * 8.0 + p.x * 12.0 - p.z * 10.0 + phase * 1.7);
}

void vertex() {
	float loose = UV2.x;
	if (loose > 0.01) {
		vec3 away = VERTEX - centre;
		vec3 side = vec3(away.x, 0.0, away.z) / max(length(away.xz), 0.02);
		float reach = loose * (0.7 + 0.3 * loose);
		// Everything moves out from the body together, so a hem and its trim stay one piece.
		vec3 pull = (drift + vec3(away.z, 0.0, -away.x) * twist) * reach;
		pull -= side * min(dot(pull, side), 0.0) * 0.9;
		float size = gust * 0.068 * loose;
		float wave = ripple(VERTEX);
		vec3 slope = vec3(ripple(VERTEX + vec3(0.02, 0.0, 0.0)), ripple(VERTEX + vec3(0.0, 0.02, 0.0)), ripple(VERTEX + vec3(0.0, 0.0, 0.02))) - wave;
		slope *= size / 0.02;
		NORMAL = normalize(NORMAL - (slope - NORMAL * dot(slope, NORMAL)) * dot(side, NORMAL));
		VERTEX += side * size * (wave + 0.9) + pull;
	}
	// glTF colours are linear, but the Compatibility renderer shades in sRGB.
	if (OUTPUT_IS_SRGB) {
		COLOR.rgb = mix(1.055 * pow(COLOR.rgb, vec3(1.0 / 2.4)) - 0.055, COLOR.rgb * 12.92, lessThan(COLOR.rgb, vec3(0.0031308)));
	}
}

void fragment() {
	// Leaves out single dots, so he needs no sorting and no shader of his own.
	if (fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) < veil) {
		discard;
	}
	ALBEDO = COLOR.rgb * texture(pattern, UV).rgb;
	// A little fill keeps faces friendly under awnings and eaves.
	EMISSION = ALBEDO * 0.15 + vec3(1.0, 0.86, 0.6) * flash;
	METALLIC = UV2.y * 0.6;
	ROUGHNESS = mix(0.82, 0.38, UV2.y);
}
