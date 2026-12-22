shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled, depth_draw_never;

// Painted sky: gradient, sun, drifting clouds and ranges of mountains sinking into mist.
#include "wind.gdshaderinc"
uniform vec3 zenith : source_color = vec3(0.2, 0.5, 0.86);
uniform vec3 horizon : source_color = vec3(0.86, 0.93, 0.95);
uniform vec3 peaks : source_color = vec3(0.35, 0.56, 0.62);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.985, 0.95);
uniform vec3 cloud_shade : source_color = vec3(0.68, 0.79, 0.9);
uniform vec3 sun_glow : source_color = vec3(1.0, 0.9, 0.66);
uniform vec3 sun = vec3(0.67, 0.62, 0.42);
uniform float strength = 1.12;
varying vec3 ray;

void vertex() {
	ray = VERTEX;
}

float puff(vec2 at) {
	return texture(noise, at).r * 0.62 + texture(noise, at * 2.3 + 0.3).g * 0.27 + texture(noise, at * 5.1).b * 0.14;
}

float ridge(float turn, float scale, float seed) {
	float a = textureLod(noise, vec2(turn * scale, seed), 0.0).r;
	float b = textureLod(noise, vec2(turn * scale * 3.0, seed + 0.37), 0.0).g;
	float c = textureLod(noise, vec2(turn * scale * 8.0, seed + 0.71), 0.0).b;
	return pow(clamp(a * 1.25 - 0.18, 0.0, 1.0), 1.5) + b * 0.24 + c * 0.05;
}

void fragment() {
	vec3 d = normalize(ray);
	float up = max(d.y, 0.0);
	vec3 paint = mix(horizon, zenith, 1.0 - pow(1.0 - min(up * 1.5, 1.0), 2.6));
	float near_sun = max(dot(d, normalize(sun)), 0.0);
	paint += sun_glow * (0.22 * pow(near_sun, 5.0) + 0.5 * pow(near_sun, 60.0));
	paint = mix(paint, vec3(1.0, 0.98, 0.9), smoothstep(0.9987, 0.9992, near_sun));
	// Clouds lie on a high flat sheet.
	vec2 sheet = d.xz / (d.y + 0.16) * 0.105 + WIND.xz * TIME * 0.0011;
	float mass = puff(sheet);
	float cover = smoothstep(0.525, 0.63, mass) * smoothstep(0.03, 0.17, d.y);
	float side = puff(sheet + normalize(sun).xz * 0.022);
	vec3 white = mix(cloud_shade, cloud_lit, clamp(0.62 + (mass - side) * 7.0, 0.0, 1.0));
	paint = mix(paint, white, cover * 0.95);
	// Three mountain ranges, palest in the distance. The turn wraps because scales are whole numbers.
	float turn = atan(d.x, d.z) / TAU;
	for (int i = 0; i < 3; i++) {
		float n = float(i);
		float top = 0.02 + ridge(turn, 2.0 + n, 0.13 + n * 0.29) * (0.3 - 0.075 * n);
		float rise = clamp(d.y / max(top, 0.01), 0.0, 1.0);
		float mask = 1.0 - smoothstep(top - 0.0025, top + 0.0025, d.y);
		vec3 rock = mix(horizon, peaks, 0.34 + 0.24 * n);
		float face = textureLod(noise, vec2(turn * (22.0 + n * 6.0), d.y * 3.5 + n), 0.0).g;
		rock *= 0.93 + 0.2 * face;
		paint = mix(paint, mix(horizon, rock, 0.22 + 0.78 * smoothstep(0.0, 0.85, rise)), mask);
	}
	ALBEDO = paint * strength;
}
