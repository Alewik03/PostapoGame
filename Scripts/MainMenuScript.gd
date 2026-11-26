extends Control

# Wpisz dokładną ścieżkę do swojej głównej sceny z mapą:
@export_file("*.tscn") var game_scene_path: String = "res://scenes/MainGame.tscn"

func _on_start_button_pressed() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(game_scene_path)

func _on_quit_button_pressed() -> void:
	get_tree().quit()
