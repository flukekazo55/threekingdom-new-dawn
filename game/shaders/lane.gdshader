shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// The lane of a charge. It fills up from the rider's side; when it is full, he comes. UV.y runs away from him.
uniform float fill = 0.0;

void fragment() {
	float side = abs(UV.x * 2.0 - 1.0);
	float rim = smoothstep(0.86, 0.92, side);
	// Arrowheads run ahead of him.
	float arrow = fract(UV.y * 8.0 + side * 0.55 - TIME * 1.6);
	float chevron = smoothstep(0.62, 0.66, arrow) * (1.0 - smoothstep(0.9, 0.94, arrow)) * step(side, 0.72);
	float inside = step(UV.y, fill) * 0.34;
	float front = smoothstep(0.03, 0.0, abs(UV.y - fill)) * 0.8;
	ALBEDO = mix(vec3(1.0, 0.18, 0.05), vec3(1.0, 0.8, 0.3), max(front, chevron * 0.5)) * 1.15;
	ALPHA = clamp(max(max(rim * 0.85, chevron * 0.7), max(inside, front)), 0.0, 1.0) * smoothstep(0.0, 0.04, UV.y) * (1.0 - smoothstep(0.9, 1.0, UV.y));
}
