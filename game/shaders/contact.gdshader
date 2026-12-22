shader_type spatial;
render_mode unshaded, blend_mul, shadows_disabled, fog_disabled, depth_draw_never;

// Soft shade where buildings meet the ground. Instance scale is the footprint plus this margin.
const float MARGIN = 0.55;
varying vec2 extent;
varying vec2 at;

void vertex() {
	extent = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz)) * 0.5;
	at = VERTEX.xz * 2.0 * extent;
}

void fragment() {
	vec2 beyond = max(abs(at) - extent + MARGIN, 0.0);
	float shade = 1.0 - smoothstep(0.0, MARGIN, length(beyond));
	ALBEDO = mix(vec3(1.0), COLOR.rgb, shade * shade);
}
