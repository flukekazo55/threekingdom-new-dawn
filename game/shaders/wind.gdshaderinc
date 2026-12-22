// One breeze crosses the whole map, so cloth, leaves and grass lean together.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
const vec3 WIND = vec3(0.86, 0.0, 0.51);

float gust(vec2 at) {
	return smoothstep(0.25, 0.75, textureLod(noise, at * 0.035 - WIND.xz * TIME * 0.055, 0.0).r);
}
