shader_type spatial;

#include "wind.gdshaderinc"
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 a = texture(noise, spot.xz * 0.9 + TIME * 0.05).rg - 0.5;
	vec2 b = texture(noise, spot.zx * 1.3 - TIME * 0.04).gb - 0.5;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((a.x + b.x) * 0.3, 0.0, (a.y + b.y) * 0.3, 0.0)).xyz);
	ALBEDO = mix(vec3(0.02, 0.2, 0.27), vec3(0.06, 0.33, 0.38), clamp(a.x + b.y + 0.5, 0.0, 1.0));
	ROUGHNESS = 0.12;
	SPECULAR = 0.7;
}
