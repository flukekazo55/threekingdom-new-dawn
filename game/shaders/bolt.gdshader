shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// Forked lightning on a tall card that turns to the camera. age runs from 0 to 1.
#include "wind.gdshaderinc"
uniform float age = 0.0;
uniform float seed = 0.0;

void vertex() {
	vec3 side = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	VERTEX = (inverse(MODEL_MATRIX) * vec4(MODEL_MATRIX[3].xyz + side * VERTEX.x + vec3(0.0, VERTEX.y, 0.0), 1.0)).xyz;
}

float wander(float y, float s) {
	return (texture(noise, vec2(y * 0.55 + s, s * 1.7)).r - 0.5) * 1.1 + (texture(noise, vec2(y * 2.1 - s, s)).g - 0.5) * 0.42;
}

void fragment() {
	float x = UV.x * 2.0 - 1.0;
	float up = 1.0 - UV.y;
	float s = seed + floor(age * 5.0) * 0.23;
	float rooted = smoothstep(0.0, 0.2, up);
	float main = abs(x - wander(up, s) * rooted);
	float fork = abs(x - (wander(up, s) + (wander(up * 1.6, s + 0.4) + 0.5) * max(up - 0.35, 0.0) * 0.9) * rooted);
	float light = 0.035 / (main + 0.012) + 0.014 / (fork + 0.02) * step(0.35, up);
	light *= (1.0 - smoothstep(0.7, 1.0, abs(x))) * (1.0 - smoothstep(0.35, 1.0, age));
	ALBEDO = mix(vec3(1.0, 0.72, 0.22), vec3(1.0, 0.98, 0.88), smoothstep(0.6, 2.0, light));
	ALPHA = clamp(light, 0.0, 1.0);
}
