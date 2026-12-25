shader_type spatial;
// It makes its own light: lit water would need a new shader, and a hitch, each time a flame comes near.
render_mode unshaded, shadows_disabled;

// The Yangtze at night. Two layers of ripples break up the moon and the light of burning ships.
#include "wind.gdshaderinc"
uniform vec3 deep : source_color = vec3(0.02, 0.07, 0.13);
uniform vec3 shine : source_color = vec3(0.17, 0.2, 0.34);
uniform vec3 blaze : source_color = vec3(1.0, 0.36, 0.1);
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = spot.xz;
	vec2 a = texture(noise, p * 0.045 + WIND.xz * TIME * 0.012).rg - 0.5;
	vec2 b = texture(noise, p.yx * 0.13 - WIND.zx * TIME * 0.02).gb - 0.5;
	vec2 c = texture(noise, p * 0.41 + vec2(0.03, -0.02) * TIME).rb - 0.5;
	vec2 slope = a * 0.55 + b * 0.4 + c * 0.22;
	vec3 up = normalize(vec3(slope.x, 1.0, slope.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	float graze = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 paint = mix(deep, shine, clamp(graze + slope.x * 0.5, 0.0, 1.0));
	// Fire on the horizon stretches towards the viewer as broken streaks.
	float streak = smoothstep(0.1, 0.34, slope.x + slope.y * 0.6) * smoothstep(6.0, 40.0, length(p));
	ALBEDO = paint + blaze * streak * 0.5 + shine * graze * 0.25;
}
