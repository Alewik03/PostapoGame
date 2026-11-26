extends CanvasLayer

@export_file("*.tscn") var main_menu_path: String = "res://scenes/MainMenu.tscn"

@onready var panel: Control = $Control
@onready var title_label: Label = $Control/VBoxContainer/TitleLabel
@onready var subtitle_label: Label = $Control/VBoxContainer/SubtitleLabel

func _ready() -> void:
	panel.visible = false

func show_game_over() -> void:
	title_label.text = "NIE ŻYJESZ"
	subtitle_label.text = "Potwór Cię dopadł."
	_open_screen()

func show_victory() -> void:
	title_label.text = "UCIECZKA UDANA"
	subtitle_label.text = "Zdobyłeś cel i wydostałeś się ze szpitala."
	_open_screen()

func _open_screen() -> void:
	panel.visible = true
	get_tree().paused = true

func _on_restart_button_pressed() -> void:
	get_tree().paused = false
	# Jeśli używasz Autoload VentManager, warto wyczyścić jego stan przy restarcie:
	if Engine.has_singleton("VentManager") or get_node_or_null("res://Scripts/vent_manager.gd"):
		VentManager.reset_trap()
	get_tree().reload_current_scene()

func _on_menu_button_pressed() -> void:
	get_tree().paused = false
	if get_node_or_null("res://Scripts/vent_manager.gd"):
		VentManager.reset_trap()
	get_tree().change_scene_to_file(main_menu_path)
