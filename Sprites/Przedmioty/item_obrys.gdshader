shader_type canvas_item;
// Pulsujący obrys i przebiegający błysk, żeby przedmiot było widać na tle wystroju.

uniform vec4 kolor : source_color = vec4(1.0, 0.93, 0.62, 1.0);
uniform float obrys_min = 0.35;
uniform float obrys_max = 1.0;

varying float faza;
varying float krycie;  // modulate.a, żeby przedmiot mógł płynnie znikać

void vertex() {
	// Powiększamy obrazek o 1 px z każdej strony, żeby obrys miał gdzie się zmieścić.
	vec2 rozmiar = 1.0 / TEXTURE_PIXEL_SIZE;
	VERTEX += (UV * 2.0 - 1.0);
	UV = (UV - 0.5) * (rozmiar + 2.0) / rozmiar + 0.5;
	// Każdy przedmiot pulsuje w swoim rytmie.
	faza = dot(MODEL_MATRIX[3].xy, vec2(0.013, 0.021));
	krycie = COLOR.a;
}

// 1, gdy w tym miejscu obrazka jest nieprzezroczysty piksel (poza obrazkiem zawsze 0).
#define W_SRODKU(uv) (step(0.0, uv.x) * step(0.0, uv.y) * step(uv.x, 1.0) * step(uv.y, 1.0))
#define PELNY(uv) (step(0.9, texture(TEXTURE, uv).a) * W_SRODKU(uv))

void fragment() {
	vec2 p = TEXTURE_PIXEL_SIZE;
	vec2 lewo = UV - vec2(p.x, 0.0);
	vec2 prawo = UV + vec2(p.x, 0.0);
	vec2 gora = UV - vec2(0.0, p.y);
	vec2 dol = UV + vec2(0.0, p.y);
	float srodek = PELNY(UV);
	float obok = max(max(PELNY(lewo), PELNY(prawo)), max(PELNY(gora), PELNY(dol)));
	vec4 c = texture(TEXTURE, UV) * W_SRODKU(UV);

	if (srodek < 0.5 && obok > 0.5) {
		float puls = 0.5 + 0.5 * sin(TIME * 3.0 + faza);
		c = vec4(kolor.rgb, mix(obrys_min, obrys_max, puls));
	} else if (srodek > 0.5) {
		// Ukośny błysk co około 3 sekundy.
		float pas = floor((UV.x + UV.y) / p.x) * p.x * 0.5;
		float gdzie = fract(TIME * 0.33 + faza) * 4.0;
		c.rgb += vec3(0.45) * step(abs(pas - gdzie), 0.07);
	}
	COLOR = vec4(c.rgb, c.a * krycie);
}
