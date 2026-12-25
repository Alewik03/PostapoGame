shader_type canvas_item;
// Mgła gracza: przyciemnia wszystko, na co postać nie patrzy.
// Kładzie się na mapę mnożeniem, więc 1.0 = bez zmian, a mniej = ciemniej.
// Światło "Wzrok" daje tu tylko informację, czego nie zasłaniają ściany.

render_mode blend_mul;

uniform vec3 poza_wzrokiem = vec3(1.0);  // jasność poza stożkiem, podzielona przez CanvasModulate
uniform vec2 oko;
uniform vec2 kierunek = vec2(1.0, 0.0);
uniform float pol_kata = 1.05;           // połowa kąta stożka w radianach
uniform float miekkosc = 0.2;            // szerokość rozmytej krawędzi w radianach
uniform float blisko = 60.0;             // tak blisko postać widzi dookoła siebie

varying vec2 punkt;

void vertex() {
	punkt = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	COLOR = vec4(poza_wzrokiem, 1.0);
}

void light() {
	vec2 d = punkt - oko;
	float odleglosc = length(d);
	float kat = acos(clamp(dot(d / max(odleglosc, 0.001), kierunek), -1.0, 1.0));
	float stozek = 1.0 - smoothstep(pol_kata - miekkosc * 0.5, pol_kata + miekkosc * 0.5, kat);
	float kolo = 1.0 - smoothstep(blisko * 0.7, blisko * 1.3, odleglosc);
	LIGHT = vec4(vec3(max(stozek, kolo) * LIGHT_ENERGY), 1.0);
}
