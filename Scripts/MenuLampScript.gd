extends TextureRect
## Tło menu: ciemny korytarz i zepsuta czerwona lampa.
## Obrazek ma 16 klatek tego samego korytarza: od zgaszonej lampy (0) do pełnego światła (15).
## Skrypt losuje, kiedy lampa mruga, więc animacja nigdy się nie zapętla.

const FRAMES := 16
const FRAME_SIZE := Vector2(320, 180)

## Ile sekund (min, max) lampa jest zgaszona między mrugnięciami.
@export var dark_time: Vector2 = Vector2(2.5, 6.0)
## Ile razy (min, max) mrugnie, zanim zgaśnie albo na chwilę się zapali.
@export var blinks: Vector2i = Vector2i(1, 3)
## Szansa, że po mruganiu lampa na chwilę zaświeci normalnie...
@export_range(0.0, 1.0) var stay_on_chance: float = 0.5
## ...i na ile sekund (min, max).
@export var stay_on_time: Vector2 = Vector2(0.8, 2.2)

var _light: float = 0.0   # teraz
var _target: float = 0.0  # do tylu dąży
var _steps: Array[Vector2] = [Vector2(0.0, 1.0)]  # kolejne kroki: (jasność, ile sekund)
var _step_left: float = 0.0

func _process(delta: float) -> void:
	_step_left -= delta
	if _step_left <= 0.0:
		if _steps.is_empty():
			_plan_next()
		var step: Vector2 = _steps.pop_front()
		_target = step.x
		_step_left = step.y

	# Zapala się od razu, a gaśnie wolniej, jak stygnący żarnik.
	var speed := 14.0 if _target > _light else 3.5
	_light = move_toward(_light, _target, speed * delta)
	# W trakcie świecenia lekko drży.
	var shown := _light * randf_range(0.93, 1.0) if _light > 0.5 else _light
	_show_frame(roundi(shown * (FRAMES - 1)))

func _plan_next() -> void:
	# Przerwy są na tyle długie, żeby nie było więcej niż 3 błyski na sekundę:
	# szybsze miganie, zwłaszcza czerwone, może szkodzić osobom z epilepsją.
	for i in randi_range(blinks.x, blinks.y):
		_steps.append(Vector2(randf_range(0.45, 1.0), randf_range(0.06, 0.16)))
		_steps.append(Vector2(randf_range(0.0, 0.15), randf_range(0.32, 0.6)))
	if randf() < stay_on_chance:
		_steps.append(Vector2(1.0, randf_range(stay_on_time.x, stay_on_time.y)))
	_steps.append(Vector2(0.0, randf_range(dark_time.x, dark_time.y)))

func _show_frame(frame: int) -> void:
	var atlas: AtlasTexture = texture
	atlas.region = Rect2(Vector2(frame % 4, frame / 4) * FRAME_SIZE, FRAME_SIZE)
