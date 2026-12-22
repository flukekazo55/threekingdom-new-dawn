shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

// Steam, chimney smoke and falling petals. INSTANCE_CUSTOM: x phase, y speed, z kind (0 puff, 1 petal), w size.
#include "wind.gdshaderinc"
uniform vec3 petal : source_color = vec3(1.0, 0.76, 0.82);
varying flat float kind;
varying float fade;
varying flat float seed;

void vertex() {
	kind = INSTANCE_CUSTOM.z;
	seed = INSTANCE_CUSTOM.x;
	float age = fract(TIME * INSTANCE_CUSTOM.y + seed);
	vec3 local = VERTEX * INSTANCE_CUSTOM.w;
	vec3 offset;
	if (kind < 0.5) {
		offset = vec3(0.0, 1.5 * age, 0.0) * INSTANCE_CUSTOM.w * 4.0 + WIND * age * age * INSTANCE_CUSTOM.w * 5.0;
		local *= 0.35 + 1.2 * age;
		fade = smoothstep(0.0, 0.2, age) * (1.0 - smoothstep(0.35, 1.0, age));
		VERTEX = (inverse(MODELVIEW_MATRIX) * vec4((MODELVIEW_MATRIX * vec4(offset, 1.0)).xyz + local, 1.0)).xyz;
	} else {
		float spin = TIME * 2.6 + seed * 40.0;
		local = vec3(local.x * cos(spin), local.x * sin(spin) * 0.7 + local.y * sin(spin * 0.7), local.y * cos(spin * 0.7));
		offset = WIND * age * 4.2 + vec3(0.35 * sin(TIME * 1.3 + seed * 30.0), -2.9 * age, 0.35 * cos(TIME * 1.1 + seed * 50.0));
		fade = smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(0.92, 1.0, age));
		VERTEX = local * fade + offset;
	}
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	if (kind < 0.5) {
		float soft = 1.0 - smoothstep(0.15, 1.0, length(q) + (texture(noise, UV * 0.35 + seed * 3.0 + TIME * 0.02).r - 0.5) * 0.8);
		ALBEDO = vec3(1.0, 0.98, 0.95);
		ALPHA = soft * fade * 0.42;
	} else {
		ALBEDO = petal * (0.86 + 0.2 * UV.y);
		ALPHA = step(length(vec2(q.x * 1.5, q.y)), 0.95);
	}
}
