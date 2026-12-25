shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

// One patch of planking. INSTANCE_CUSTOM: x how close it is to catching fire (0..1), y how much it burns, z how charred it is, w a seed.
#include "wind.gdshaderinc"
varying flat vec4 state;

void vertex() {
	state = INSTANCE_CUSTOM;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float ragged = texture(noise, UV * 0.33 + state.w).r - 0.5;
	float r = length(q) + ragged * 0.35;
	float disc = 1.0 - smoothstep(0.82, 0.95, r);
	// The warning: a ring that closes on the middle while the planks begin to glow.
	float ring = (1.0 - smoothstep(0.03, 0.09, abs(length(q) - 0.93))) * step(0.001, state.x);
	float closing = 1.0 - smoothstep(0.0, 0.07, abs(length(q) - (1.0 - state.x) * 0.9));
	float crack = 1.0 - smoothstep(0.0, 0.1, abs(texture(noise, UV * 0.9 + state.w * 2.0).g - 0.5));
	float pulse = 0.75 + 0.25 * sin(TIME * 9.0 + state.w * 40.0);
	float heat = max(max(ring, closing * step(0.001, state.x)) * pulse, disc * max(state.x * (0.25 + crack * 0.6), state.y * (0.45 + crack * 0.55)));
	vec3 soot = vec3(0.035, 0.025, 0.025);
	ALBEDO = mix(soot, mix(vec3(1.0, 0.2, 0.03), vec3(1.0, 0.72, 0.25), heat * 0.7), clamp(heat, 0.0, 1.0));
	ALPHA = clamp(max(heat, disc * state.z * 0.62), 0.0, 1.0);
}
