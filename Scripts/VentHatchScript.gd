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

func _ready() -> void:
	add_to_group("vent_hatches")
	_update_visual_and_collision()

# --- Wywoływane przez InteractionComponent gracza ---

func get_interaction_text(player: Node2D) -> String:
	if is_open:
		return ""
	if player.is_in_vent:
		return "Nie otworzysz od środka"
	if not can_interact(player):
		return "Potrzebny śrubokręt"
	return "Otwórz wentylację"

func can_interact(player: Node2D) -> bool:
	# Kluczowy warunek: gracz NIE może być w środku wentylacji (musi stać od strony pokoju)
	return not is_open and not player.is_in_vent \
		and player.get_node("InventoryComponent").has_item("srubokret")

func interact(_player: Node2D) -> void:
	open_hatch()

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
		body.get_node("InteractionComponent").add(self)


func _on_interact_area_2d_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").remove(self)
