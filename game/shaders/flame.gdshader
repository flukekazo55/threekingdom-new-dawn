shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// A tongue of fire on a card that turns to the camera around its own foot. INSTANCE_CUSTOM.x or phase shifts the flicker.
#include "wind.gdshaderinc"
uniform float phase = 0.0;
varying flat float seed;

void vertex() {
	seed = INSTANCE_CUSTOM.x + phase;
	vec3 side = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	float wide = length(MODEL_MATRIX[0].xyz);
	float tall = length(MODEL_MATRIX[1].xyz);
	vec3 at = MODEL_MATRIX[3].xyz + side * VERTEX.x * wide + vec3(0.0, VERTEX.y * tall, 0.0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(at, 1.0)).xyz;
}

void fragment() {
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float lick = texture(noise, vec2(q.x * 0.22 + seed * 3.7, q.y * 0.3 - TIME * 0.62 + seed)).r - 0.5;
	float fine = texture(noise, vec2(q.x * 0.5 - seed, q.y * 0.7 - TIME * 1.1)).g - 0.5;
	q.x += (lick * 1.5 + fine * 0.5) * q.y;
	float body = 0.62 * pow(max(1.0 - q.y, 0.0), 0.75) * smoothstep(-0.05, 0.2, q.y + 0.1);
	float heat = 1.0 - smoothstep(0.0, max(body, 0.001), abs(q.x));
	heat *= (1.0 - smoothstep(0.62, 1.0, q.y)) * smoothstep(0.0, 0.16, q.y + abs(fine) * 0.1);
	ALBEDO = mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.82, 0.32), smoothstep(0.25, 0.85, heat)) * 1.25;
	ALPHA = smoothstep(0.02, 0.45, heat);
}
