extends CharacterBody2D

signal battery_changed(new_value)

# Zmienne szybkości
var Initspeed = 70
var speed = Initspeed
var sprint = 140
var crouch = 50
var alive = true

# Zmienne latarki
var battery_level = 100
var drain_speed = 2

# Stamina (0-100). Sprint ją zużywa, a po wyczerpaniu trzeba złapać oddech.
@export_group("Stamina")
## Ile staminy na sekundę zabiera sprint (20 = 5 sekund biegu).
@export var stamina_drain: float = 15.0
## Ile staminy na sekundę wraca w marszu...
@export var stamina_regen: float = 12.0
## ...a ile, gdy gracz stoi, kuca albo siedzi w szafce.
@export var stamina_rest_regen: float = 20.0
## Tyle sekund po sprincie stamina zaczyna wracać.
@export var stamina_regen_delay: float = 1.0
## Po zmęczeniu się do zera można znów biec dopiero od tylu procent.
@export var stamina_to_sprint_again: float = 25.0
@export_group("")
var stamina: float = 100.0
var is_exhausted: bool = false
var _stamina_delay_timer: float = 0.0

var is_hiding: bool = false
var current_locker: Node2D = null
@onready var player_camera: Camera2D = $Camera2D

# Pozostałe zmienne
@export var rotation_speed = 10.0

@onready var torso_node: Node2D = $Torso_Node2D
@onready var legs_sprite: AnimatedSprite2D = $Legs_AnimatedSprite2D
@onready var flashlight_beam = $Torso_Node2D/FlashlightBeam

var is_in_vent: bool = false
var vent_speed_cap: float = 45.0
var trap_slow_timer: float = 0.0

var has_objective: bool = false

# Mechanika hałasu
@export var walk_step_interval: float = 0.55
@export var sprint_step_interval: float = 0.28
@export var vent_step_interval: float = 0.45

@export var crouch_step_interval: float = 0.75

@export var walk_noise_radius: float = 80.0
@export var sprint_noise_radius: float = 250.0
@export var crouch_noise_radius: float = 0.0
@export var vent_noise_radius: float = 110.0

# Dźwięki kroków. Każdy z tych plików .tres to zestaw kilku nagrań (AudioStreamRandomizer):
# przy każdym kroku losuje inne niż poprzednio i lekko zmienia mu wysokość i głośność.
# Można tu też przeciągnąć zwykły plik .wav/.ogg w Inspektorze.
# Puste pole = cisza (gra działa normalnie bez assetów).
@export_group("Dźwięki kroków")
@export var walk_step_sound: AudioStream = preload("res://music/Kroki/kroki_chod.tres")
@export var sprint_step_sound: AudioStream = preload("res://music/Kroki/kroki_sprint.tres")
@export var crouch_step_sound: AudioStream = preload("res://music/Kroki/kroki_kucanie.tres")
@export var vent_step_sound: AudioStream
@export var walk_step_volume_db: float = -8.0
@export var sprint_step_volume_db: float = -3.0
@export var crouch_step_volume_db: float = -16.0
@export var vent_step_volume_db: float = -4.0
@export_group("")

@export_group("Dźwięki latarki i wentylacji")
@export var flashlight_on_sound: AudioStream = preload("res://music/FlashlightON.wav")
@export var flashlight_off_sound: AudioStream = preload("res://music/FlashlightOFF.wav")
@export var flashlight_volume_db: float = -6.0
## Zapętlony dźwięk czołgania się — gra tylko, gdy gracz rusza się w szybie.
@export var vent_crawl_loop: AudioStream = preload("res://music/VentCrawling.mp3")
@export var vent_crawl_volume_db: float = -6.0
@export_group("")

var _step_timer: float = 0.0
var _left_foot: bool = false
var _footstep_audio: AudioStreamPlayer2D
var _flashlight_audio: AudioStreamPlayer2D
var _vent_audio: AudioStreamPlayer2D

func _ready() -> void:
	_footstep_audio = AudioStreamPlayer2D.new()
	_footstep_audio.name = "Footstep_AudioStreamPlayer2D"
	_footstep_audio.max_polyphony = 4  # nowy krok nie ucina pogłosu poprzedniego
	add_child(_footstep_audio)

	_flashlight_audio = AudioStreamPlayer2D.new()
	_flashlight_audio.name = "Flashlight_AudioStreamPlayer2D"
	add_child(_flashlight_audio)

	_vent_audio = AudioStreamPlayer2D.new()
	_vent_audio.name = "VentCrawl_AudioStreamPlayer2D"
	_vent_audio.volume_db = vent_crawl_volume_db
	if vent_crawl_loop:
		var loop_stream: AudioStream = vent_crawl_loop.duplicate()
		if "loop" in loop_stream:
			loop_stream.loop = true
		_vent_audio.stream = loop_stream
	add_child(_vent_audio)

func _process(delta: float) -> void:
	if not alive or is_hiding:
		return
		
	# Obracamy TYLKO tułów (i podpiętą do niego latarkę) w stronę myszki
	var mouse_pos = get_global_mouse_position()
	var target_angle = (mouse_pos - global_position).angle()
	torso_node.rotation = lerp_angle(torso_node.rotation, target_angle, rotation_speed * delta)

func _input(event: InputEvent) -> void:
	if not alive or is_hiding:
		return
	if event.is_action_pressed("Flashlight"):
		flashlight_beam.visible = !flashlight_beam.visible
		_play_flashlight_click(flashlight_beam.visible)

func _physics_process(delta: float) -> void:
	if not alive:
		return

	# Blokujemy cały ruch i fizykę na samym początku funkcji, gdy gracz jest w szafce
	if is_hiding:
		velocity = Vector2.ZERO
		_step_timer = 0.0
		_update_vent_audio()
		_update_stamina(delta, false)
		return
		
	# Sprawdzanie trybu ruchu
	if Input.is_action_pressed("crouch"):
		speed = crouch
	elif Input.is_action_pressed("sprint") and not is_exhausted and not is_in_vent:
		speed = sprint
	else:
		speed = Initspeed

	# Obsługa baterii latarki
	if flashlight_beam.visible:
		battery_level -= drain_speed * delta
		battery_changed.emit(battery_level)
		if battery_level < 25:
			flashlight_beam.enabled = (randf() <= 0.92)
		else:
			flashlight_beam.enabled = true
	else:
		flashlight_beam.enabled = false
		
	battery_level = clamp(battery_level, 0, 100)
	if battery_level <= 0:
		flashlight_beam.enabled = false
		# Bateria padła — latarka gaśnie z kliknięciem.
		if flashlight_beam.visible:
			flashlight_beam.visible = false
			_play_flashlight_click(false)

	# Ruch i animacja nóg
	var direction = Input.get_vector("left", "right", "up", "down")
	velocity = direction * speed

	# Spowolnienie z pułapki (maź)
	if trap_slow_timer > 0.0:
		trap_slow_timer -= delta
		velocity *= 0.5

	# Twarde ograniczenie prędkości w szybie — ignoruje sprinta
	if is_in_vent:
		var current_len = velocity.length()
		if current_len > vent_speed_cap:
			velocity = velocity.normalized() * vent_speed_cap

	move_and_slide()
	
	_update_stamina(delta, speed == sprint and direction != Vector2.ZERO)
	_update_legs(direction)
	_handle_footstep_noise(delta)
	_update_vent_audio()

func _update_stamina(delta: float, sprinting: bool) -> void:
	if sprinting:
		stamina -= stamina_drain * delta
		_stamina_delay_timer = stamina_regen_delay
		if stamina <= 0.0:
			is_exhausted = true
	elif _stamina_delay_timer > 0.0:
		_stamina_delay_timer -= delta
	else:
		var resting := is_hiding or speed == crouch or velocity.length() < 10.0
		stamina += (stamina_rest_regen if resting else stamina_regen) * delta
		if stamina >= stamina_to_sprint_again:
			is_exhausted = false
	stamina = clampf(stamina, 0.0, 100.0)

func _play_flashlight_click(turned_on: bool) -> void:
	var sound: AudioStream = flashlight_on_sound if turned_on else flashlight_off_sound
	if sound == null or _flashlight_audio == null:
		return
	_flashlight_audio.stream = sound
	_flashlight_audio.volume_db = flashlight_volume_db
	_flashlight_audio.play()

## Czołganie gra tylko w ruchu w szybie; po zatrzymaniu pauzuje i wznawia się
## od tego samego miejsca.
func _update_vent_audio() -> void:
	if _vent_audio == null or _vent_audio.stream == null:
		return
	var crawling := alive and is_in_vent and not is_hiding and velocity.length() > 10.0
	if crawling:
		if _vent_audio.stream_paused:
			_vent_audio.stream_paused = false
		if not _vent_audio.playing:
			_vent_audio.play()
	elif _vent_audio.playing and not _vent_audio.stream_paused:
		_vent_audio.stream_paused = true

func set_in_vent(in_vent: bool, max_speed: float) -> void:
	is_in_vent = in_vent
	if max_speed > 0.0:
		vent_speed_cap = max_speed

func apply_trap_slow(duration: float) -> void:
	trap_slow_timer = max(trap_slow_timer, duration)

func _update_legs(direction: Vector2) -> void:
	if direction != Vector2.ZERO:
		legs_sprite.rotation = direction.angle()
		legs_sprite.play("walk")  # tempo nóg ustawia _take_step(), żeby zgadzało się z tupnięciami
	else:
		legs_sprite.play("idle")

func _handle_footstep_noise(delta: float) -> void:
	if is_hiding or velocity.length() < 10.0:
		_step_timer = 0.0
		return

	var interval: float = walk_step_interval
	var radius: float = walk_noise_radius
	var sound: AudioStream = walk_step_sound
	var volume: float = walk_step_volume_db

	if is_in_vent:
		interval = vent_step_interval
		radius = vent_noise_radius
		sound = vent_step_sound
		volume = vent_step_volume_db
	elif speed == sprint:
		interval = sprint_step_interval
		radius = sprint_noise_radius
		sound = sprint_step_sound
		volume = sprint_step_volume_db
	elif speed == crouch:
		interval = crouch_step_interval
		radius = crouch_noise_radius
		sound = crouch_step_sound
		volume = crouch_step_volume_db

	_step_timer = minf(_step_timer, interval * 1.05) - delta  # po starcie sprintu nie czeka na stary, wolny krok
	if _step_timer <= 0.0:
		_step_timer = interval * randf_range(0.95, 1.05)  # nikt nie chodzi równo jak zegarek
		_take_step(_step_timer)
		_play_footstep(sound, volume)
		# Kucanie z promieniem 0 = gracz słyszy swoje kroki, potwór nie.
		emit_noise(global_position, radius)

## Stawia drugą nogę dokładnie w chwili tupnięcia. Animacja "walk" ma 4 klatki:
## 1 = jedna noga z przodu, 3 = druga, więc na krok przypadają dwie klatki.
func _take_step(step_time: float) -> void:
	_left_foot = not _left_foot
	if legs_sprite.animation != &"walk":
		return
	legs_sprite.set_frame_and_progress(1 if _left_foot else 3, 0.0)
	legs_sprite.speed_scale = 2.0 / (step_time * legs_sprite.sprite_frames.get_animation_speed("walk"))

func _play_footstep(sound: AudioStream, volume_db: float) -> void:
	if sound == null or _footstep_audio == null:
		return
	if _footstep_audio.stream != sound:  # ponowne ustawienie ucięłoby poprzedni krok
		_footstep_audio.stream = sound
	_footstep_audio.volume_db = volume_db
	_footstep_audio.pitch_scale = randf_range(0.97, 1.03)
	_footstep_audio.play()

func emit_noise(source_pos: Vector2, radius: float) -> void:
	NoiseManager.make_noise(source_pos, radius)

# --- Pomocnicze funkcje dla AI potwora ---

func is_crouching() -> bool:
	return speed == crouch and not is_in_vent

func is_sprinting() -> bool:
	return speed == sprint and velocity.length() > 10.0

func is_flashlight_on() -> bool:
	return flashlight_beam.visible and flashlight_beam.enabled

func add_battery(amount: float) -> void:
	battery_level = clamp(battery_level + amount, 0, 100)
	battery_changed.emit(battery_level)
	print("Podniesiono baterie!")

func _on_health_component_died() -> void:
	alive = false
	if _vent_audio:
		_vent_audio.stop()
	if has_node("AnimationPlayer"):
		$AnimationPlayer.play("death")
		var end_ui = get_tree().current_scene.get_node_or_null("EndGameUI_CanvasLayer")
		if end_ui and end_ui.has_method("show_game_over"):
			end_ui.show_game_over()
		else:
			print("UWAGA: Nie znaleziono węzła EndGameUI w głównej scenie!")

func hide_in_locker(locker_node: Node2D, exit_pos: Vector2, locker_cam: Camera2D) -> void:
	is_hiding = true
	current_locker = locker_node
	velocity = Vector2.ZERO
	_step_timer = 0.0
	
	# Gasimy latarkę w szafce, żeby snop światła nie zdradzał pozycji
	if flashlight_beam.visible:
		_play_flashlight_click(false)
	flashlight_beam.visible = false
	flashlight_beam.enabled = false
	
	# Ukrywamy wszystkie części gracza i wyłączamy kolizję
	$Torso_Node2D/Torso_Sprite2D.visible = false
	$Legs_AnimatedSprite2D.visible = false
	$SphericalPlayerView.visible = false
	$CollisionShape2D.disabled = true
	
	# Przenosimy gracza fizycznie do środka szafki
	global_position = locker_node.global_position
	
	# Przełączamy kamery
	player_camera.enabled = false
	locker_cam.enabled = true
	
	print("Gracz wszedł do szafki")

func unhide_from_locker() -> void:
	if not is_hiding:
		return
		
	# Wyłączamy kamerę szafki i wracamy do kamery gracza
	if current_locker:
		var locker_cam = current_locker.get_node("Camera2D")
		if locker_cam:
			locker_cam.enabled = false
		global_position = current_locker.exit_marker.global_position
		
	player_camera.enabled = true
	
	# Przywracamy widoczność wszystkich węzłów gracza oraz kolizję
	$Torso_Node2D/Torso_Sprite2D.visible = true
	$Legs_AnimatedSprite2D.visible = true
	$SphericalPlayerView.visible = true
	$CollisionShape2D.disabled = false
	
	is_hiding = false
	current_locker = null
	
	print("Gracz wyszedł z szafki")

func _on_objective_item_area_2d_body_entered(body: Node2D) -> void:
	pass # Replace with function body.
