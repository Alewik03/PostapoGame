extends PointLight2D
## Zepsuta lampa: świeci normalnie, a co jakiś czas przez chwilę mruga.

enum Mode {
	STEADY,   ## świeci równo
	FLICKER,  ## co kilka sekund mruga
	PULSE,    ## powoli przygasa i rozjaśnia się (lampy awaryjne)
}

@export var mode: Mode = Mode.STEADY
## FLICKER: losowa przerwa między mrugnięciami (min, max) w sekundach.
@export var flicker_pause: Vector2 = Vector2(2.0, 8.0)
## FLICKER: ile sekund trwa jedno mruganie (min, max).
@export var flicker_length: Vector2 = Vector2(0.2, 0.9)
## PULSE: ile sekund trwa jeden cykl.
@export var pulse_time: float = 3.0

var _base_energy: float
var _pause_left: float
var _flicker_left: float = 0.0
var _next_change: float = 0.0
var _time: float = randf() * 10.0  # żeby lampy nie mrugały równocześnie

func _ready() -> void:
	_base_energy = energy
	_pause_left = randf_range(flicker_pause.x, flicker_pause.y)
	set_process(mode != Mode.STEADY)

func _process(delta: float) -> void:
	if mode == Mode.PULSE:
		_time += delta
		energy = _base_energy * (0.6 + 0.4 * sin(_time * TAU / pulse_time))
		return

	if _flicker_left > 0.0:
		_flicker_left -= delta
		_next_change -= delta
		if _next_change <= 0.0:
			_next_change = randf_range(0.03, 0.12)
			energy = _base_energy * randf_range(0.1, 1.0)
		if _flicker_left <= 0.0:
			energy = _base_energy
			_pause_left = randf_range(flicker_pause.x, flicker_pause.y)
	else:
		_pause_left -= delta
		if _pause_left <= 0.0:
			_flicker_left = randf_range(flicker_length.x, flicker_length.y)
