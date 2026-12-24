shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// The line of light a charge draws. The X axis of each instance runs from its start to its end.
// Custom data: how far it has come, half width in metres, how bright.
varying vec3 state;

void vertex() {
	state = INSTANCE_CUSTOM.xyz;
	vec3 from = MODEL_MATRIX[3].xyz;
	vec3 way = MODEL_MATRIX[0].xyz;
	vec3 at = from + way * UV.x * state.x;
	vec3 side = normalize(cross(way, CAMERA_POSITION_WORLD - at));
	at += side * (UV.y * 2.0 - 1.0) * state.y;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at, 1.0);
}

void fragment() {
	float off = abs(UV.y * 2.0 - 1.0);
	// Pointed at both ends, hottest at the head.
	float body = smoothstep(0.0, 0.12, UV.x) * smoothstep(1.0, 0.97, UV.x);
	float core = smoothstep(0.24 * body, 0.0, off);
	float halo = pow(max(0.0, 1.0 - off / max(body, 0.01)), 2.2);
	ALBEDO = mix(vec3(0.22, 0.5, 1.0), vec3(1.0), core);
	ALPHA = clamp((core + halo * 0.4) * state.z * mix(0.55, 1.0, UV.x), 0.0, 1.0);
}
