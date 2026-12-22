shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// Warning seal on the ground. The disc fills up until the lightning falls.
uniform float fill = 0.0;

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = length(q);
	float a = atan(q.y, q.x);
	float rim = smoothstep(0.86, 0.9, r) * (1.0 - smoothstep(0.96, 1.0, r));
	float inner = smoothstep(0.66, 0.69, r) * (1.0 - smoothstep(0.71, 0.74, r));
	// Eight trigram strokes turn between the two rings.
	float turn = a / TAU * 8.0 + TIME * 0.35;
	float stroke = step(abs(fract(turn) - 0.5), 0.3) * step(0.76, r) * step(r, 0.84);
	float disc = (1.0 - smoothstep(fill * 0.9 - 0.04, fill * 0.9, r)) * 0.42;
	float edge = smoothstep(0.05, 0.0, abs(r - fill * 0.9)) * step(r, 0.92) * 0.8;
	ALBEDO = mix(vec3(1.0, 0.24, 0.05), vec3(1.0, 0.86, 0.3), max(rim, edge) * 0.7 + fill * 0.25) * 1.15;
	ALPHA = clamp(max(max(rim, inner * 0.7), max(stroke * 0.9, max(disc, edge))), 0.0, 1.0) * (1.0 - step(1.0, r));
}
