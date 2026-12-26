extends Control

# Wpisz dokładną ścieżkę do swojej głównej sceny z mapą:
@export_file("*.tscn") var game_scene_path: String = "res://scenes/MainGame.tscn"
## Czarny ekran z celem gry, pokazywany po kliknięciu Start.
@export var intro_scene: PackedScene = preload("res://scenes/wstep.tscn")

var _starting: bool = false

func _on_start_button_pressed() -> void:
	if _starting:  # drugie kliknięcie w trakcie ściemniania
		return
	_starting = true
	get_tree().paused = false
	var intro := intro_scene.instantiate()
	get_tree().root.add_child(intro)
	intro.play(game_scene_path)

func _on_quit_button_pressed() -> void:
	get_tree().quit()
