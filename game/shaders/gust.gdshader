shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

// Dust and the rings of the shout, all in one draw. Custom data: how hollow the disc is, then a seed.
varying vec2 kind;

void vertex() {
	kind = INSTANCE_CUSTOM.xy;
	float size = length(MODEL_MATRIX[0].xyz);
	vec4 at = VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	at.xy += VERTEX.xy * size;
	VERTEX = at.xyz;
	POSITION = PROJECTION_MATRIX * at;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float turn = atan(p.y, p.x);
	float lumps = sin(turn * 5.0 + kind.y * 40.0) * 0.5 + sin(turn * 9.0 - kind.y * 71.0) * 0.3;
	float r = length(p) * (1.0 + lumps * mix(0.13, 0.022, kind.x));
	float puff = smoothstep(0.86, 0.3, r);
	float band = smoothstep(0.7, 0.86, r) * smoothstep(0.93, 0.89, r);
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * mix(puff, band, kind.x);
}
