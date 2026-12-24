shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;

// The shape he leaves behind: solid, so his face and spear stay readable, and it crumbles into sparks from the feet up.
varying vec3 place;
varying float left;
varying float top;

void vertex() {
	place = VERTEX;
	left = COLOR.a;
	top = normalize(MODEL_NORMAL_MATRIX * NORMAL).y * 0.5 + 0.5;
}

void fragment() {
	vec3 cell = floor(place * 34.0);
	float grain = fract(sin(dot(cell, vec3(12.99, 78.23, 37.72))) * 43758.55);
	float keep = left * 1.6 - (1.0 - clamp(place.y / 1.7, 0.0, 1.0)) * 0.3 - grain * 0.3;
	if (keep <= 0.0) {
		discard;
	}
	float rim = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	vec3 body = mix(vec3(0.08, 0.24, 0.68), vec3(0.36, 0.7, 1.0), smoothstep(0.2, 0.95, top));
	ALBEDO = mix(body, vec3(0.85, 0.95, 1.0), max(smoothstep(0.5, 0.95, rim), 1.0 - smoothstep(0.0, 0.12, keep)));
}
