shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

// Opens from the spear outwards; the core cools to dark stone.
uniform float reach = 0.0;
uniform float heat = 1.0;
varying float away;

void vertex() {
	away = length(VERTEX.xz);
	// Drawn a little nearer than it lies, so that uneven ground does not swallow it.
	vec4 at = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	at.xyz *= 1.0 - 0.05 / length(at.xyz);
	POSITION = PROJECTION_MATRIX * at;
}

void fragment() {
	if (away > reach) {
		discard;
	}
	// White-hot where the split is running.
	float tip = smoothstep(reach - 0.5, reach, away) * step(reach, 4.0);
	ALBEDO = mix(vec3(0.03, 0.015, 0.016), COLOR.rgb * (1.5 + tip), clamp(heat, 0.0, 1.0));
}
