shader_type canvas_item;
render_mode unshaded, blend_add;
// Delikatna, pulsująca poświata pod przedmiotem. Widać ją także w ciemności.

uniform float moc = 0.3;

varying float faza;

void vertex() {
	faza = dot(MODEL_MATRIX[3].xy, vec2(0.013, 0.021));
}

void fragment() {
	float puls = 0.5 + 0.5 * sin(TIME * 3.0 + faza);
	COLOR.a *= moc * mix(0.55, 1.0, puls);
}
