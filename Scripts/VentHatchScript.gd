extends StaticBody2D

@export var is_open: bool = false
@export var open_sprite: Texture2D
@export var closed_sprite: Texture2D

## Dźwięk odkręcania / otwierania kratki (puste = cisza).
@export var open_sound: AudioStream = preload("res://music/VentOpening.mp3")
@export var open_sound_volume_db: float = 0.0
## Jak daleko potwór usłyszy otwieranie kratki. 0 = bezgłośnie.
@export var open_noise_radius: float = 220.0

@onready var sprite: Sprite2D = $Sprite2D
@onready var blocker_collision: CollisionShape2D = $CollisionShape2D

var player_in_range: Node2D = null

func _ready() -> void:
	add_to_group("vent_hatches")
	_update_visual_and_collision()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and player_in_range:
		# Kluczowy warunek: gracz NIE może być w środku wentylacji (musi stać od strony pokoju)
		if player_in_range.get("is_in_vent") == true:
			print("Nie możesz otworzyć kratki będąc w szybie!")
			return
		
		if not is_open:
			if player_in_range.get("has_screwdriver") == true:
				open_hatch()
			else:
				print("Potrzebujesz śrubokręta, aby otworzyć kratkę.")

func open_hatch() -> void:
	is_open = true
	_update_visual_and_collision()
	NoiseManager.play_sound_at(open_sound, global_position, open_sound_volume_db)
	NoiseManager.make_noise(global_position, open_noise_radius)
	print("Kratka wentylacyjna otwarta!")

func _update_visual_and_collision() -> void:
	blocker_collision.set_deferred("disabled", is_open)
	if sprite:
		if is_open and open_sprite:
			sprite.texture = open_sprite
		elif not is_open and closed_sprite:
			sprite.texture = closed_sprite


func _on_interact_area_2d_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		player_in_range = body


func _on_interact_area_2d_body_exited(body: Node2D) -> void:
	if body == player_in_range:
		player_in_range = null
