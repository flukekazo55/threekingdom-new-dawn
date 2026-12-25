shader_type spatial;

// Meadow, packed earth and the winding road. From world.gd: COLOR.r is relief shade, COLOR.g how wooded it is.
#include "wind.gdshaderinc"
uniform sampler2DArray surfaces : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool paved = true;
uniform float trampled = 0.0;
// Thin soil in the mountains: straw instead of meadow.
uniform float barren = 0.0;
// Whether the road runs on past the north and the south gate.
uniform vec2 roads = vec2(0.0);
varying vec3 spot;

void vertex() {
	spot = VERTEX;
}

void fragment() {
	vec2 p = spot.xz;
	vec3 rough = texture(noise, p * 0.19).rgb;
	float broad = texture(noise, p * 0.043).r;
	float away = abs(p.y);
	float middle = abs(p.x - 0.49 * sin((p.y - 2.0) * 0.54) - 15.0 * sign(p.y) * smoothstep(17.0, 58.0, away));
	float edge = middle + (rough.b - 0.5) * 1.1 + (rough.g - 0.5) * 0.7;
	float road = 1.0 - smoothstep(2.05, 2.5, edge);
	road *= 1.0 - smoothstep(10.5, 13.5, away) * (1.0 - (p.y < 0.0 ? roads.x : roads.y));
	// Boots wore the grass off the camp's fighting ring.
	road = max(road, trampled * (1.0 - smoothstep(6.0, 7.4, length(p * vec2(0.72, 1.0)) + (rough.r - 0.5) * 2.2)));
	vec3 turf = texture(surfaces, vec3(p * 0.62, 8.0)).rgb;
	vec3 grass = mix(vec3(0.36, 0.56, 0.2), vec3(0.6, 0.74, 0.29), smoothstep(0.3, 0.7, broad)) * turf;
	grass = mix(grass, vec3(0.66, 0.68, 0.36) * turf, 0.45 * smoothstep(0.56, 0.72, rough.r));
	// Wild land: leaf litter under the trees, drier and more varied on the open slopes.
	float wild = smoothstep(0.0, 9.0, max(abs(p.x) - 16.0, away - 12.0));
	grass *= mix(vec3(1.0), mix(vec3(0.8, 0.86, 0.78), vec3(1.14, 1.04, 0.82), smoothstep(0.25, 0.75, broad + (rough.g - 0.5) * 0.5)), wild);
	grass = mix(grass, vec3(0.25, 0.36, 0.15) * turf, 0.75 * smoothstep(0.1, 0.8, COLOR.g + (rough.r - 0.5) * 0.5));
	grass = mix(grass, mix(vec3(0.56, 0.47, 0.31), vec3(0.5, 0.5, 0.3), broad) * turf, 0.8 * barren);
	vec3 soil = texture(surfaces, vec3(p * 0.55, 9.0)).rgb;
	vec3 earth = mix(vec3(0.8, 0.63, 0.41), vec3(0.88, 0.73, 0.5), broad) * soil;
	earth *= mix(vec3(1.0), mix(vec3(0.86, 0.88, 0.94), vec3(0.62, 0.62, 0.7), smoothstep(0.35, 0.62, rough.b)), trampled);
	float wet = 0.0;
	if (away > 11.5 || (!paved && trampled < 0.5)) {
		// Cart wheels wore two ruts into the field track.
		float rut = abs(middle - 0.67 + (rough.g - 0.5) * 0.12);
		wet = 1.0 - smoothstep(0.05, 0.17, rut);
		earth *= 1.0 - 0.27 * wet;
		// Grass survives between the wheels.
		road *= 1.0 - 0.75 * (1.0 - smoothstep(0.1, 0.34, middle + (rough.b - 0.5) * 0.7));
	}
	ALBEDO = mix(grass, earth, road) * COLOR.r;
	// A darker fringe where turf meets the road.
	ALBEDO *= 1.0 - 0.24 * smoothstep(0.0, 0.5, road) * (1.0 - smoothstep(0.5, 1.0, road));
	NORMAL_MAP = mix(texture(relief, vec3(p * 0.62, 8.0)).rgb, texture(relief, vec3(p * 0.55, 9.0)).rgb, road);
	NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = 0.95;
	SPECULAR = 0.08;
}
