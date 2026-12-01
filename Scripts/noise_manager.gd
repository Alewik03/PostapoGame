extends Node
## Autoload "NoiseManager" — jedno miejsce, przez które przechodzi każdy hałas w grze.
## Każdy, kto robi hałas (gracz, kratka, szafka...), woła:
##     NoiseManager.make_noise(global_position, promien)
## a wszyscy wrogowie z grupy "enemies" dostają wywołanie hear_noise(pos, radius).

## Emitowany przy każdym hałasie (przydatne np. do efektów na UI / debugowania).
signal noise_made(position: Vector2, radius: float)

## Włącz, żeby widzieć w konsoli każdy hałas.
@export var debug_print: bool = false

func make_noise(position: Vector2, radius: float) -> void:
	if radius <= 0.0:
		return

	if debug_print:
		print("[Hałas] ", position, " promień: ", int(radius))

	noise_made.emit(position, radius)

	for enemy in get_tree().get_nodes_in_group("enemies"):
		if is_instance_valid(enemy) and enemy.has_method("hear_noise"):
			enemy.hear_noise(position, radius)


## Pomocnik do odtwarzania dźwięku w danym miejscu (np. gdy obiekt nie ma własnego
## AudioStreamPlayer2D). Jeśli stream jest pusty (brak assetu) — nic się nie dzieje.
func play_sound_at(stream: AudioStream, position: Vector2, volume_db: float = 0.0, pitch_jitter: float = 0.05) -> void:
	if stream == null:
		return
	var player := AudioStreamPlayer2D.new()
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = randf_range(1.0 - pitch_jitter, 1.0 + pitch_jitter)
	player.global_position = position
	var scene := get_tree().current_scene
	if scene == null:
		return
	scene.add_child(player)
	player.finished.connect(player.queue_free)
	player.play()
