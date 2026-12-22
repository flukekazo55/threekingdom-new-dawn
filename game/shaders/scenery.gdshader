shader_type spatial;
render_mode world_vertex_coords, cull_disabled;

// Vertex data comes from art/scenery_kit.py: UV2.x = layer + glow / 2, UV2.y = wind mode + weight,
// COLOR = linear tint with baked occlusion in alpha.
#include "wind.gdshaderinc"
uniform sampler2DArray surfaces : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float glow = 1.0;
varying flat float layer;
varying flat float lit;
varying flat float mode;

float flutter(vec3 p, float strength) {
	float along = dot(p, vec3(2.9, 3.4, 2.3));
	return strength * (0.75 * sin(along - TIME * 4.6) + 0.35 * sin(along * 2.1 + p.y * 3.0 - TIME * 7.3) + 0.4);
}

void vertex() {
	mode = floor(UV2.y + 0.004);
	float w = clamp((UV2.y - mode) / 0.98, 0.0, 1.0);
	layer = floor(UV2.x + 0.004);
	lit = clamp((UV2.x - layer) * 2.0, 0.0, 1.0);
	vec3 root = MODEL_MATRIX[3].xyz;
	if (mode == 1.0) {
		float force = 0.45 + 0.75 * gust(VERTEX.xz);
		vec3 across = normalize(cross(vec3(0.0, 1.0, 0.02), NORMAL));
		vec3 down = cross(NORMAL, across);
		float h = flutter(VERTEX, force);
		float a = flutter(VERTEX + across * 0.05, force) - h;
		float b = flutter(VERTEX + down * 0.05, force) - h;
		float reach = 0.085 * w;
		VERTEX += NORMAL * h * reach + WIND * force * 0.05 * w * w;
		NORMAL = normalize(NORMAL - (across * a + down * b) * reach / 0.05);
	} else if (mode == 2.0) {
		float force = gust(root.xz + VERTEX.xz * 0.3);
		float beat = sin(TIME * 1.7 + root.x * 0.7 + root.z * 0.9);
		VERTEX += WIND * w * w * (0.34 * force + 0.05 * beat);
		VERTEX += vec3(sin(TIME * 3.7 + VERTEX.y * 5.0 + VERTEX.z * 4.0), 0.5 * sin(TIME * 4.9 + VERTEX.x * 6.0), cos(TIME * 3.1 + VERTEX.x * 5.0)) * 0.022 * w * (0.5 + force);
	} else if (mode == 3.0) {
		float swing = (0.09 + 0.16 * gust(root.xz)) * sin(TIME * 2.2 + root.x * 1.9 + root.z * 1.3) + 0.05;
		vec3 axis = vec3(WIND.z, 0.0, -WIND.x);
		mat3 turn = mat3(cos(swing)) + (1.0 - cos(swing)) * outerProduct(axis, axis)
			+ sin(swing) * mat3(vec3(0.0, axis.z, -axis.y), vec3(-axis.z, 0.0, axis.x), vec3(axis.y, -axis.x, 0.0));
		VERTEX = root + turn * (VERTEX - root);
		NORMAL = turn * NORMAL;
	}
	if (OUTPUT_IS_SRGB) {
		COLOR.rgb = mix(1.055 * pow(COLOR.rgb, vec3(1.0 / 2.4)) - 0.055, COLOR.rgb * 12.92, lessThan(COLOR.rgb, vec3(0.0031308)));
	}
}

void fragment() {
	vec3 tint = COLOR.rgb * texture(surfaces, vec3(UV, layer)).rgb;
	// Leaves shade as one crown, whichever way they face.
	if (mode == 2.0 && !FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	if (mode != 2.0) {
		NORMAL_MAP = texture(relief, vec3(UV, layer)).rgb;
		NORMAL_MAP_DEPTH = 0.85;
	}
	ALBEDO = tint;
	bool polished = layer == 7.0;
	ROUGHNESS = polished ? 0.42 : layer == 4.0 ? 0.6 : 0.9;
	METALLIC = polished ? 0.25 : 0.0;
	SPECULAR = polished ? 0.5 : layer == 4.0 ? 0.35 : 0.12;
	AO = COLOR.a;
	AO_LIGHT_AFFECT = 0.45;
	EMISSION = tint * lit * lit * glow;
	// Sunlight filters through leaves and silk.
	if (mode == 2.0 || mode == 1.0) {
		BACKLIGHT = tint * (mode == 2.0 ? 0.55 : 0.35);
	}
}
