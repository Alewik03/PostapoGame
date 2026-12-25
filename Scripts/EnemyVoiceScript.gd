extends AudioStreamPlayer2D
## Głos potwora. Sam wybiera dźwięk według tego, co potwór właśnie robi:
##   patrol i szukanie — charczenie co kilka sekund,
##   pościg            — krzyk na start i kolejne co parę sekund,
##   daleko od gracza  — bardzo rzadko krzyk z echem gdzieś z głębi szpitala.
## Każdą listę możesz podmienić własnymi nagraniami w Inspektorze.

@export_group("Charczenie")
@export var growl_sounds: Array[AudioStream]
## Losowa przerwa między charczeniami (min, max) w sekundach.
@export var growl_interval: Vector2 = Vector2(4.0, 9.0)
@export var growl_volume_db: float = -4.0
## Z ilu pikseli gracz słyszy charczenie.
@export var growl_distance: float = 480.0

@export_group("Krzyki w pościgu")
@export var chase_sounds: Array[AudioStream]
@export var chase_interval: Vector2 = Vector2(3.5, 6.5)
@export var chase_volume_db: float = -4.0
@export var chase_distance: float = 1200.0

@export_group("Krzyk w oddali")
@export var distant_sounds: Array[AudioStream]
## Tylko gdy potwór jest co najmniej tak daleko od gracza.
@export var distant_min_distance: float = 900.0
## Szansa na krzyk przy każdym losowaniu...
@export_range(0.0, 1.0) var distant_chance: float = 0.05
## ...a losowanie jest co tyle sekund.
@export var distant_roll_interval: float = 10.0
## Po krzyku przez tyle sekund następny jest niemożliwy.
@export var distant_cooldown: float = 180.0
@export var distant_volume_db: float = -8.0
## Po ilu sekundach (min, max) od otwarcia drzwi RTG słychać pierwszy krzyk.
@export var wake_scream_delay: Vector2 = Vector2(5.0, 10.0)

var _timer: float = 2.0
var _since_scream: float = 999.0
var _distant_timer: float = 60.0  # przez pierwszą minutę po pojawieniu się potwora cisza
var _wake_timer: float = 0.0
var _distant_audio: AudioStreamPlayer2D

@onready var enemy: CharacterBody2D = get_parent()

func _ready() -> void:
	# Osobny odtwarzacz: słychać go w całym szpitalu i wiadomo, z której strony.
	_distant_audio = AudioStreamPlayer2D.new()
	_distant_audio.max_distance = 20000.0
	add_child(_distant_audio)
	enemy.state_changed.connect(_on_enemy_state_changed)
	enemy.woke_up.connect(func(): _wake_timer = randf_range(wake_scream_delay.x, wake_scream_delay.y))
	enemy.alarmed.connect(_scream_from_afar)  # gracz zabrał lek

func _process(delta: float) -> void:
	_since_scream += delta
	if _wake_timer > 0.0:
		_wake_timer -= delta
		if _wake_timer <= 0.0:
			_scream_from_afar()
	if enemy.player == null or not enemy.player.alive:
		return
	_process_distant(delta)

	_timer -= delta
	if _timer > 0.0:
		return
	if enemy.state == enemy.State.CHASE:
		_scream()
	else:
		_growl()

func _on_enemy_state_changed(new_state: int, _old_state: int) -> void:
	if new_state == enemy.State.CHASE:
		# Gdy co chwilę gubi i znajduje gracza, nie krzyczy za każdym razem.
		if _since_scream > 2.5:
			_scream()
	else:
		_timer = randf_range(growl_interval.x, growl_interval.y)

func _scream() -> void:
	_since_scream = 0.0
	_timer = randf_range(chase_interval.x, chase_interval.y)
	_play_random(self, chase_sounds, chase_volume_db, chase_distance)

func _growl() -> void:
	_timer = randf_range(growl_interval.x, growl_interval.y)
	_play_random(self, growl_sounds, growl_volume_db, growl_distance)

func _process_distant(delta: float) -> void:
	_distant_timer -= delta
	if _distant_timer > 0.0:
		return
	_distant_timer = distant_roll_interval
	if enemy.state == enemy.State.CHASE:
		return
	if enemy.global_position.distance_to(enemy.player.global_position) < distant_min_distance:
		return
	if randf() < distant_chance:
		_scream_from_afar()

func _scream_from_afar() -> void:
	_distant_timer = distant_cooldown
	_play_random(_distant_audio, distant_sounds, distant_volume_db, _distant_audio.max_distance)

func _play_random(audio: AudioStreamPlayer2D, sounds: Array[AudioStream], volume: float, distance: float) -> void:
	if sounds.is_empty():
		return
	audio.stream = sounds.pick_random()
	audio.volume_db = volume
	audio.max_distance = distance
	audio.pitch_scale = randf_range(0.92, 1.08)
	audio.play()
