extends StaticBody2D

@onready var exit_marker: Marker2D = $Exit_Marker2D
@onready var locker_camera: Camera2D = $Camera2D

## Dźwięk drzwiczek przy wchodzeniu/wychodzeniu gracza (puste = cisza).
@export var door_sound: AudioStream
@export var door_sound_volume_db: float = -6.0
## Dźwięk gwałtownego otwarcia szafki przez potwora.
@export var monster_open_sound: AudioStream
@export var monster_open_volume_db: float = 2.0
## Jak daleko słychać trzaśnięcie drzwiczek. Mały promień = potwór usłyszy
## tylko, jeśli jest blisko (wtedy prawdopodobnie sprawdzi tę szafkę!). 0 = cisza.
@export var door_noise_radius: float = 70.0

var player_node: Node2D = null

## Ile razy gracz użył tej szafki (do ewentualnej "kary" za częste chowanie się).
var times_used: int = 0
## Czas (Time.get_ticks_msec) ostatniego sprawdzenia przez potwora.
var last_checked_msec: int = -100000

func _ready() -> void:
	add_to_group("lockers")

# --- Wywoływane przez InteractionComponent gracza ---

func get_interaction_text(player: Node2D) -> String:
	return "Wyjdź z szafki" if player.is_hiding else "Wejdź do szafki"

func can_interact(_player: Node2D) -> bool:
	return true

func interact(player: Node2D) -> void:
	player_node = player
	if player.is_hiding:
		exit_locker()
	else:
		enter_locker()

func enter_locker() -> void:
	times_used += 1
	player_node.hide_in_locker(self, exit_marker.global_position, locker_camera)
	_door_noise()  # po schowaniu — potwór, który to usłyszy, wie że ktoś jest w środku

func exit_locker() -> void:
	player_node.unhide_from_locker()
	_door_noise()

func _door_noise() -> void:
	NoiseManager.play_sound_at(door_sound, global_position, door_sound_volume_db)
	NoiseManager.make_noise(global_position, door_noise_radius)

# --- API dla potwora ---

## Miejsce, w którym potwór staje, żeby otworzyć szafkę.
func get_check_position() -> Vector2:
	return exit_marker.global_position

## Czy w tej szafce siedzi teraz gracz.
func has_player_inside() -> bool:
	var player := get_tree().get_first_node_in_group("player")
	return player != null and player.get("is_hiding") == true and player.get("current_locker") == self

## Potwór otwiera szafkę. Zwraca gracza, jeśli był w środku (null, jeśli pusta).
func monster_open() -> Node2D:
	last_checked_msec = Time.get_ticks_msec()
	NoiseManager.play_sound_at(monster_open_sound, global_position, monster_open_volume_db)
	if has_player_inside():
		return get_tree().get_first_node_in_group("player")
	return null

func seconds_since_checked() -> float:
	return (Time.get_ticks_msec() - last_checked_msec) / 1000.0

func _on_interaction_area_2d_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").add(self)

func _on_interaction_area_2d_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		if not body.is_hiding:
			body.get_node("InteractionComponent").remove(self)
