extends CanvasLayer
## Wstęp po kliknięciu Start: menu ściemnia się, na czarnym ekranie pojawia się
## sterowanie, potem cel gry, a na końcu obraz rozjaśnia się już w grze.
## Teksty zmienisz w scenie wstep.tscn. Drugi ekran jest tam ukryty pod pierwszym:
## przełączaj je ikoną oka.

## Ile sekund menu przechodzi w czerń.
@export var fade_out_time: float = 0.8
## Ile sekund pojawia się (i potem znika) każdy ekran.
@export var text_fade_time: float = 0.8
## Ile sekund stoi ekran ze sterowaniem. Dowolny klawisz albo kliknięcie skraca czekanie.
@export var controls_time: float = 15.0
## Ile sekund stoi ekran z celem gry.
@export var text_time: float = 10.0
## Ile sekund rozjaśnia się gra.
@export var fade_in_time: float = 1.2

var _can_skip: bool = false

@onready var _black: ColorRect = $Czern_ColorRect
@onready var _controls: Control = $Sterowanie_CenterContainer
@onready var _text: Control = $Napis_CenterContainer

func _ready() -> void:
	_black.modulate.a = 0.0
	for page: Control in [_controls, _text]:
		page.visible = true
		page.modulate.a = 0.0

## Wstęp jest dodawany obok sceny, a nie do niej, dlatego przeżywa zmianę menu na grę.
func play(game_scene_path: String) -> void:
	# Gra wczytuje się w tle, kiedy gracz czyta.
	ResourceLoader.load_threaded_request(game_scene_path)
	await _fade(_black, 1.0, fade_out_time)
	await _show_page(_controls, controls_time)
	await _show_page(_text, text_time)

	get_tree().change_scene_to_packed(ResourceLoader.load_threaded_get(game_scene_path))
	await get_tree().scene_changed
	await _fade(_black, 0.0, fade_in_time)
	queue_free()

func _show_page(page: Control, time: float) -> void:
	_can_skip = true
	await _fade(page, 1.0, text_fade_time)
	var waited := 0.0
	while _can_skip and waited < time:
		await get_tree().process_frame
		waited += get_process_delta_time()
	_can_skip = false
	await _fade(page, 0.0, text_fade_time * 0.5)

func _input(event: InputEvent) -> void:
	var pressed: bool = (event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton) and event.is_pressed() and not event.is_echo()
	if pressed and _can_skip:
		get_viewport().set_input_as_handled()
		_can_skip = false

func _fade(node: CanvasItem, alpha: float, time: float) -> void:
	var tween := create_tween()
	tween.tween_property(node, "modulate:a", alpha, time)
	await tween.finished
