extends CharacterBody2D
## AI potwora — maszyna stanów:
##   PATROL  — krąży po mapie bez celu, NIE wie gdzie jest gracz.
##   CHASE   — zobaczył/usłyszał gracza, goni go dopóki nie zabije albo nie zgubi.
##   SEARCH  — zgubił gracza, przeszukuje okolicę i chętnie sprawdza szafki.
## Po uspokojeniu (koniec czasu szukania) wraca do PATROL.
##
## Wymagania w scenie: NavigationAgent2D jako dziecko + NavigationRegion2D na mapie.
## Opcjonalnie: Marker2D w grupie "patrol_points" (jeśli ich nie ma, potwór losuje
## punkty z siatki nawigacji).

enum State { PATROL, CHASE, SEARCH }

## Emitowany przy każdej zmianie stanu — podepnij tu np. muzykę pościgu.
signal state_changed(new_state: State, old_state: State)
## Emitowany, gdy potwór znajdzie gracza w szafce.
signal player_found_in_locker(locker: Node2D)
## Emitowany, gdy potwór się budzi (otwarcie drzwi do Pracowni RTG).
signal woke_up
## Emitowany, gdy gracz zabrał lek i potwór rusza w jego stronę.
signal alarmed

## Potwora nie ma w grze, dopóki ktoś nie wywoła wake_up() (robią to drzwi do Pracowni RTG).
@export var starts_asleep: bool = false

@export_group("Prędkości")
@export var patrol_speed: float = 40.0
@export var chase_speed: float = 100.0   # gracz: chód 100, bieg 200, kucanie 50
@export var search_speed: float = 60.0

@export_group("Wzrok")
## Zasięg wzroku w pikselach.
@export var vision_range: float = 260.0
## Szerokość stożka widzenia w stopniach.
@export var vision_angle_deg: float = 110.0
## Z tak bliska potwór "czuje" gracza dookoła siebie (360°), nawet za plecami.
@export var close_sense_radius: float = 45.0
## Kucający gracz jest widoczny z mniejszej odległości.
@export var crouch_vision_multiplier: float = 0.6
## Włączona latarka zdradza gracza z większej odległości.
@export var flashlight_vision_multiplier: float = 1.5
## W trybie patrolu: ile sekund trzeba być w polu widzenia (na skraju zasięgu),
## żeby potwór "załapał". Bliżej = szybciej.
@export var detection_time: float = 0.8
## Warstwy fizyki, które zasłaniają widok (ściany, szafki...).
@export_flags_2d_physics var vision_collision_mask: int = 1

@export_group("Słuch")
## Mnożnik promienia wszystkich hałasów (większy = lepszy słuch).
@export var hearing_multiplier: float = 1.0
## Hałas zza ściany ma promień przemnożony przez tę wartość.
@export var wall_noise_dampening: float = 0.5

@export_group("Gonitwa")
## Przez tyle sekund po zniknięciu z oczu potwór wciąż "wie", gdzie gracz poszedł
## (żeby nie gubił go na każdym rogu).
@export var memory_time: float = 1.0
## Po tylu sekundach bez żadnej informacji (wzrok/słuch) poddaje się i zaczyna szukać.
@export var lose_time: float = 5.0
## Co ile sekund przeliczać ścieżkę w pogoni (optymalizacja).
@export var path_update_interval: float = 0.2

@export_group("Szukanie")
@export var search_duration: float = 15.0
@export var search_radius: float = 220.0
## Szansa, że potwór sprawdzi daną szafkę w obszarze szukania.
@export_range(0.0, 1.0) var search_locker_check_chance: float = 0.7
## Min/max czas rozglądania się w każdym punkcie.
@export var search_point_wait: Vector2 = Vector2(0.6, 1.6)

@export_group("Patrol")
@export var patrol_wait: Vector2 = Vector2(1.0, 3.0)
## Szansa na sprawdzenie szafki, obok której przechodzi podczas patrolu.
@export_range(0.0, 1.0) var patrol_locker_check_chance: float = 0.12
## Jak blisko szafki musi przejść, żeby rozważyć jej sprawdzenie.
@export var patrol_locker_notice_radius: float = 80.0
## Szansa, że następny punkt patrolu wypadnie w okolicy gracza ("przeczucie").
## Potwór nadal NIE wie, gdzie jest gracz — po prostu kręci się w pobliżu,
## co utrzymuje napięcie. 0 = czysto losowy patrol.
@export_range(0.0, 1.0) var patrol_player_bias: float = 0.4
@export var patrol_bias_radius: float = 450.0

@export_group("Szafki")
## Ile sekund potwór stoi przed szafką zanim ją otworzy (napięcie!).
@export var locker_open_time: float = 1.2
@export var locker_after_open_time: float = 0.8
## Nie sprawdza tej samej szafki częściej niż co tyle sekund.
@export var locker_recheck_cooldown: float = 20.0
## Każde użycie szafki przez gracza zwiększa szansę jej sprawdzenia o tyle.
@export var locker_use_suspicion: float = 0.05
## Jeśli potwór widział gracza w ciągu tylu sekund przed schowaniem się —
## wie, do której szafki wszedł.
@export var saw_hide_window: float = 0.6

@export_group("Atak")
@export var attack_damage: int = 20
## Tyle sekund po ciosie potwór stoi w miejscu — to chwila, w której gracz może uciec z kąta.
@export var attack_recovery: float = 0.9
## Tyle sekund po ciosie gracz i potwór przenikają przez siebie.
@export var no_collision_time: float = 1.5

@export_group("Zabranie leku")
## Z taką prędkością idzie do miejsca, z którego gracz zabrał lek.
@export var alarm_speed: float = 60.0
## Jeśli ma do leku dalej niż tyle pikseli drogi, przenosi się na trasę w tej odległości.
@export var alarm_distance: float = 900.0

@export_group("Wentylacja")
## false = potwór nie wchodzi do szybów; zatrzymuje się przy kratce.
@export var can_enter_vents: bool = false

@export_group("Dźwięki")
@export var alert_sound: AudioStream    # start pogoni (ryk)
@export var lost_sound: AudioStream     # zgubił gracza
@export var calm_sound: AudioStream     # wraca do patrolu
@export var sound_volume_db: float = 0.0

@export_group("Grafika")
## Obracaj Sprite2D w kierunku patrzenia.
@export var rotate_sprite: bool = false
## Przesunięcie kąta sprite'a (jeśli grafika patrzy np. w górę, ustaw 90).
@export var sprite_angle_offset_deg: float = 90.0

@export_group("Debug")
## Rysuje stożek widzenia, stan i ostatnią znaną pozycję gracza.
@export var debug_draw: bool = false
@export var debug_print: bool = false

@onready var nav_agent: NavigationAgent2D = $NavigationAgent2D
@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D

var state: State = State.PATROL
var player: CharacterBody2D = null
var targets_in_range: Array = []

# Percepcja
var facing: Vector2 = Vector2.DOWN
var detection: float = 0.0
var time_since_seen: float = 999.0
var time_since_info: float = 999.0        # wzrok LUB słuch
var last_known_pos: Vector2 = Vector2.ZERO
var last_known_vel: Vector2 = Vector2.ZERO

# Atak i alarm
var _recovery_timer: float = 0.0
var _no_collision_timer: float = 0.0
var _alarm: bool = false                  # idzie sprawdzić miejsce, z którego zniknął lek
var _player_was_hiding: bool = false
var _suspected_locker: Node2D = null

# Ruch
var _nav_ready: bool = false
var _has_dest: bool = false
var _dest: Vector2 = Vector2.ZERO
var _path_timer: float = 0.0
var _stuck_timer: float = 0.0
var _stuck_check_pos: Vector2 = Vector2.ZERO
var _stuck_count: int = 0
var _unstick_timer: float = 0.0
var _unstick_dir: Vector2 = Vector2.ZERO
var _wait_timer: float = 0.0
var _look_dir: Vector2 = Vector2.DOWN
var _look_timer: float = 0.0
var _last_patrol_point: Node2D = null

# Szukanie
var _search_time_left: float = 0.0
var _search_center: Vector2 = Vector2.ZERO
var _locker_queue: Array = []

# Sprawdzanie szafki
enum LockerPhase { NONE, WALK, OPEN, AFTER }
var _locker_target: Node2D = null
var _locker_phase: LockerPhase = LockerPhase.NONE
var _locker_timer: float = 0.0
var _locker_considered: Dictionary = {}   # instance_id -> msec ostatniego rzutu kością

var _audio: AudioStreamPlayer2D

func _ready() -> void:
	player = get_tree().get_first_node_in_group("player")
	_audio = AudioStreamPlayer2D.new()
	add_child(_audio)
	if starts_asleep:
		# Niewidoczny i całkiem wyłączony: nie rusza się, nie słyszy, nie atakuje.
		visible = false
		process_mode = Node.PROCESS_MODE_DISABLED
		return
	_setup_navigation.call_deferred()

## Potwór pojawia się tam, gdzie stoi na mapie, i zaczyna patrolować.
func wake_up() -> void:
	woke_up.emit()
	if visible:
		return
	visible = true
	process_mode = Node.PROCESS_MODE_INHERIT
	_setup_navigation()

func _setup_navigation() -> void:
	# Czekamy, aż serwer nawigacji zsynchronizuje mapę (inaczej ścieżki są puste).
	var map := nav_agent.get_navigation_map()
	for i in 60:
		await get_tree().physics_frame
		if NavigationServer2D.map_get_iteration_id(map) > 0:
			break
	_nav_ready = true
	_enter_patrol()

# =====================================================================
#  GŁÓWNA PĘTLA
# =====================================================================

func _physics_process(delta: float) -> void:
	if not _nav_ready: #czekamy az siatka nawigacji bedzie gotowa
		return
	if player == null or not is_instance_valid(player):
		player = get_tree().get_first_node_in_group("player")

	if player == null or not player.alive:
		velocity = Vector2.ZERO
		move_and_slide()
		return

	_track_player_hiding() #sprawdza, czy gracz właśnie wszedł do szafki
	_update_perception(delta) #sprawdza, czy go widzi
	_update_player_collision(delta)

	if _recovery_timer > 0.0:
		# Tuż po ciosie stoi w miejscu i daje graczowi szansę uciec.
		_recovery_timer -= delta
		_stop()
		_stuck_timer = 0.0
		_stuck_check_pos = global_position
	else:
		match state:
			State.PATROL:
				_process_patrol(delta)
			State.CHASE:
				_process_chase(delta)
			State.SEARCH:
				_process_search(delta)

	if rotate_sprite and sprite:
		sprite.rotation = facing.angle() + deg_to_rad(sprite_angle_offset_deg)
	if debug_draw:
		queue_redraw()
	_update_animation()

func _update_animation() -> void:
	if sprite.animation == "atak" and sprite.is_playing():
		return  # atak ma się odegrać do końca
	if state == State.CHASE:
		# Pościg: opada na cztery łapy ("zryw") i pędzi galopem ("bieg").
		# Gdy na chwilę staje, zastyga na czterech łapach (speed_scale = 0).
		if sprite.animation == "chodzenie" or sprite.animation == "stanie":
			sprite.play("zryw")
		elif sprite.animation != "zryw" or not sprite.is_playing():
			sprite.play("bieg")
		sprite.speed_scale = velocity.length() / chase_speed
	elif velocity.length() > 5.0:
		sprite.play("chodzenie")
		sprite.speed_scale = velocity.length() / patrol_speed
	else:
		sprite.play("stanie")
		sprite.speed_scale = 1.0

# =====================================================================
#  PERCEPCJA — WZROK
# =====================================================================

func _update_perception(delta: float) -> void:
	time_since_seen += delta
	time_since_info += delta

	if _can_see_player():
		var dist := global_position.distance_to(player.global_position)
		if state == State.PATROL:
			# W patrolu potrzeba chwili, żeby "załapał". Im bliżej, tym szybciej.
			var t: float = clamp(dist / max(_effective_vision_range(), 1.0), 0.0, 1.0)
			if dist <= close_sense_radius:
				detection = 1.0
			else:
				detection += delta / max(detection_time * t, 0.05)
			# Podejrzliwie odwraca się w stronę gracza.
			_turn_towards(player.global_position - global_position, delta * 4.0)
			if detection >= 1.0:
				_on_player_spotted()
		else:
			# W pogoni i podczas szukania jest czujny — reaguje od razu.
			_on_player_spotted()
	else:
		detection = max(0.0, detection - delta * 0.5)

func _on_player_spotted() -> void:
	time_since_seen = 0.0
	time_since_info = 0.0
	_suspected_locker = null
	last_known_pos = player.global_position
	last_known_vel = player.velocity
	if state != State.CHASE:
		_enter_chase()

func _effective_vision_range() -> float:
	var r := vision_range
	if player.has_method("is_crouching") and player.is_crouching():
		r *= crouch_vision_multiplier
	if player.has_method("is_flashlight_on") and player.is_flashlight_on():
		r *= flashlight_vision_multiplier
	return r

func _can_see_player() -> bool: #zwraca true jesli gracz nie siedzi w szafce, nie jest w szybie, jest w zasiegu widzenia, nie zaslania go sciana
	if player.is_hiding:
		return false
	var to_player := player.global_position - global_position
	var dist := to_player.length()

	# Gracz w szybie wentylacyjnym jest niewidoczny, chyba że tuż obok.
	if player.is_in_vent and dist > close_sense_radius:
		return false
	if dist > _effective_vision_range():
		return false
	if dist > close_sense_radius:
		if abs(facing.angle_to(to_player)) > deg_to_rad(vision_angle_deg) * 0.5:
			return false
	return _line_clear(global_position, player.global_position, [get_rid(), player.get_rid()])

## true, jeśli między punktami nie ma przeszkody z vision_collision_mask.
## Trafienie bliżej niż `end_tolerance` od celu się nie liczy (np. sama szafka/kratka,
## która robi hałas).

#wysyła niewidzialny promień między dwoma punktami i sprawdza, czy po drodze jest ściana. Używa go i wzrok, i słuch
func _line_clear(from: Vector2, to: Vector2, exclude: Array[RID], end_tolerance: float = 0.0) -> bool:
	var space := get_world_2d().direct_space_state
	var query := PhysicsRayQueryParameters2D.create(from, to, vision_collision_mask, exclude)
	var hit := space.intersect_ray(query)
	if hit.is_empty():
		return true
	var hit_pos: Vector2 = hit["position"]
	return end_tolerance > 0.0 and hit_pos.distance_to(to) <= end_tolerance

func _track_player_hiding() -> void:
	var hiding: bool = player.is_hiding
	if hiding and not _player_was_hiding:
		# Gracz właśnie wszedł do szafki. Czy potwór to widział?
		if time_since_seen <= saw_hide_window and player.current_locker:
			_suspected_locker = player.current_locker
			last_known_pos = _suspected_locker.get_check_position()
			time_since_info = 0.0
			_log("Widziałem, jak wchodzisz do szafki...")
			if state != State.CHASE:
				_enter_chase()
	_player_was_hiding = hiding

# =====================================================================
#  PERCEPCJA — SŁUCH  (wołane przez NoiseManager)
# =====================================================================

func hear_noise(noise_pos: Vector2, radius: float) -> void:
	if not _nav_ready or player == null or not player.alive:
		return
	var r := radius * hearing_multiplier
	var dist := global_position.distance_to(noise_pos)
	if dist > r:
		return
	# Ściany tłumią dźwięk.
	if not _line_clear(global_position, noise_pos, [get_rid(), player.get_rid()], 24.0):
		r *= wall_noise_dampening
		if dist > r:
			return

	# Hałas tuż przy szafce (trzaśnięcie drzwiczek) = podejrzana szafka.
	var locker := _locker_near(noise_pos, 40.0)
	if locker and locker.has_player_inside():
		_suspected_locker = locker

	_log("Usłyszałem coś (dystans %d / promień %d)" % [int(dist), int(r)])
	time_since_info = 0.0
	if state == State.CHASE and time_since_seen <= memory_time:
		return  # i tak go widzi / pamięta — wzrok ważniejszy
	last_known_pos = noise_pos
	last_known_vel = Vector2.ZERO
	if state != State.CHASE:
		_enter_chase()

# =====================================================================
#  STANY
# =====================================================================

func _set_state(new_state: State) -> void:
	if new_state == state:
		return
	var old := state
	state = new_state
	_log("Stan: %s -> %s" % [State.keys()[old], State.keys()[new_state]])
	state_changed.emit(new_state, old)
	MusicManager.set_enemy_chasing(self, new_state == State.CHASE)

# ---------------- PATROL ----------------

func _enter_patrol() -> void:
	_set_state(State.PATROL)
	_cancel_locker_check()
	detection = 0.0
	_wait_timer = randf_range(patrol_wait.x, patrol_wait.y) * 0.5
	_has_dest = false

func _process_patrol(delta: float) -> void:
	var spd := patrol_speed
	if detection > 0.0:
		spd *= 0.4  # "coś tam jest?" — zwalnia

	if _locker_phase != LockerPhase.NONE:
		_process_locker_check(delta, spd)
		return

	if _has_dest:
		_move(delta, spd)
		_consider_nearby_lockers()
		if _arrived():
			_has_dest = false
			_wait_timer = randf_range(patrol_wait.x, patrol_wait.y)
	else:
		_stand_and_look(delta)
		_wait_timer -= delta
		if _wait_timer <= 0.0:
			_go_to(_pick_patrol_point())

func _pick_patrol_point() -> Vector2:
	var map := nav_agent.get_navigation_map()
	for attempt in 8:
		var p: Vector2
		if randf() < patrol_player_bias:
			p = player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(100.0, patrol_bias_radius)
			p = NavigationServer2D.map_get_closest_point(map, p)
		else:
			var points := get_tree().get_nodes_in_group("patrol_points")
			if points.size() > 1:
				var pick: Node2D = points.pick_random()
				if pick == _last_patrol_point:
					continue
				_last_patrol_point = pick
				p = pick.global_position
			elif points.size() == 1:
				p = points[0].global_position
			else:
				p = NavigationServer2D.map_get_random_point(map, nav_agent.navigation_layers, false)
		if p.distance_to(global_position) < 64.0 or _point_in_vent(p):
			continue
		return p
	return NavigationServer2D.map_get_random_point(map, nav_agent.navigation_layers, false)

func _consider_nearby_lockers() -> void:
	var now := Time.get_ticks_msec()
	for locker in get_tree().get_nodes_in_group("lockers"):
		if global_position.distance_to(locker.global_position) > patrol_locker_notice_radius:
			continue
		var id: int = locker.get_instance_id()
		if now - int(_locker_considered.get(id, -1000000)) < int(locker_recheck_cooldown * 1000.0):
			continue
		_locker_considered[id] = now
		var chance := patrol_locker_check_chance + locker_use_suspicion * float(locker.times_used)
		if randf() < min(chance, 0.6):
			_log("Hmm... sprawdzę tę szafkę.")
			_begin_locker_check(locker)
			return

# ---------------- CHASE ----------------

func _enter_chase() -> void:
	var was := state
	_set_state(State.CHASE)
	_cancel_locker_check()
	_path_timer = 0.0
	if was == State.PATROL:
		_play(alert_sound)

func _process_chase(delta: float) -> void:
	# Krótka "pamięć": tuż po zniknięciu z oczu wciąż wie, dokąd gracz poszedł.
	if time_since_seen <= memory_time and not player.is_hiding \
			and (can_enter_vents or not player.is_in_vent):
		last_known_pos = player.global_position
		last_known_vel = player.velocity

	_path_timer -= delta
	if _path_timer <= 0.0 or not _has_dest:
		_path_timer = path_update_interval
		_go_to(last_known_pos)

	_move(delta, chase_speed)

	if time_since_seen > memory_time:
		if _arrived() or time_since_info > lose_time:
			_log("Zgubiłem go...")
			_enter_search()

# ---------------- SEARCH ----------------

func _enter_search() -> void:
	_set_state(State.SEARCH)
	_alarm = false
	_cancel_locker_check()
	_play(lost_sound)
	_search_time_left = search_duration
	_search_center = last_known_pos
	_build_locker_queue()

	# Najpierw idzie tam, dokąd gracz prawdopodobnie uciekał.
	if _suspected_locker == null and last_known_vel.length() > 10.0:
		var predicted := last_known_pos + last_known_vel.normalized() * 90.0
		_go_to(NavigationServer2D.map_get_closest_point(nav_agent.get_navigation_map(), predicted))
	else:
		_has_dest = false
		_wait_timer = 0.3

func _build_locker_queue() -> void: #wybiera szafki w promieniu szukania, sortuje je od najbliższej, a podejrzaną stawia na początku
	_locker_queue.clear()
	var candidates: Array = []
	for locker in get_tree().get_nodes_in_group("lockers"):
		if locker == _suspected_locker:
			continue
		if locker.global_position.distance_to(_search_center) > search_radius:
			continue
		if locker.seconds_since_checked() < 3.0:
			continue
		var chance := search_locker_check_chance + locker_use_suspicion * float(locker.times_used)
		if randf() < chance:
			candidates.append(locker)
	candidates.sort_custom(_closer_to_search_center)
	if _suspected_locker:
		_locker_queue.append(_suspected_locker)  # podejrzana szafka zawsze pierwsza
	_locker_queue.append_array(candidates)

func _closer_to_search_center(a: Node2D, b: Node2D) -> bool:
	return a.global_position.distance_squared_to(_search_center) < b.global_position.distance_squared_to(_search_center)

func _process_search(delta: float) -> void:
	_search_time_left -= delta

	if _alarm:
		if _has_dest:
			_move(delta, alarm_speed)
		elif global_position.distance_to(_search_center) > 60.0:
			_go_to(_search_center)  # coś go zatrzymało po drodze — idzie dalej
		if _search_time_left <= 0.0 or _arrived():
			# Doszedł na miejsce. Teraz przeszukuje okolicę jak zwykle.
			_alarm = false
			_has_dest = false
			_search_time_left = search_duration
			_wait_timer = 0.5
		return

	if _locker_phase != LockerPhase.NONE:
		_process_locker_check(delta, search_speed)
		return

	if _search_time_left <= 0.0:
		_log("Uspokoił się. Wracam do patrolu.")
		_play(calm_sound)
		_enter_patrol()
		return

	if _has_dest:
		_move(delta, search_speed)
		if _arrived():
			_has_dest = false
			_wait_timer = randf_range(search_point_wait.x, search_point_wait.y)
	else:
		_stand_and_look(delta)
		_wait_timer -= delta
		if _wait_timer <= 0.0:
			_next_search_action()

func _next_search_action() -> void:
	# Podejrzana szafka — bez wahania. Pozostałe — z pewną szansą.
	if not _locker_queue.is_empty():
		var first: Node2D = _locker_queue[0]
		if first == _suspected_locker or randf() < 0.6:
			_locker_queue.pop_front()
			if is_instance_valid(first):
				_begin_locker_check(first)
				return

	var map := nav_agent.get_navigation_map()
	for attempt in 6:
		var p := _search_center + Vector2.from_angle(randf() * TAU) * randf_range(40.0, search_radius)
		p = NavigationServer2D.map_get_closest_point(map, p)
		if not _point_in_vent(p) and p.distance_to(global_position) > 24.0:
			_go_to(p)
			return
	_wait_timer = 0.5

# =====================================================================
#  ZABRANIE LEKU
# =====================================================================

## Wywoływane przez ObjectiveItemScript. Potwór rzuca wszystko i idzie w to miejsce.
func go_to_objective(pos: Vector2) -> void:
	if not _nav_ready:
		return
	_jump_closer(pos)
	last_known_pos = pos
	last_known_vel = Vector2.ZERO
	_suspected_locker = null
	_enter_search()
	_search_time_left = 60.0  # zapas na dojście; po dojściu liczy się search_duration
	_alarm = true
	_has_dest = false
	_go_to(pos)
	alarmed.emit()

## Gdy jest daleko, przenosi się na swoją trasę, alarm_distance pikseli drogi od celu.
## Wciąż ma kawałek do przejścia, a gracz nie widzi, jak się pojawia.
func _jump_closer(pos: Vector2) -> void:
	var path := NavigationServer2D.map_get_path(nav_agent.get_navigation_map(), global_position, pos, true, nav_agent.navigation_layers)
	var left := alarm_distance
	for i in range(path.size() - 1, 0, -1):
		var step := path[i].distance_to(path[i - 1])
		if step >= left:
			var spot := path[i].move_toward(path[i - 1], left)
			if not _point_in_vent(spot):
				global_position = spot
			return
		left -= step

# =====================================================================
#  SPRAWDZANIE SZAFKI
# =====================================================================

func _begin_locker_check(locker: Node2D) -> void:
	_locker_target = locker
	_locker_phase = LockerPhase.WALK
	_go_to(locker.get_check_position())

func _cancel_locker_check() -> void:
	_locker_target = null
	_locker_phase = LockerPhase.NONE

func _process_locker_check(delta: float, spd: float) -> void:
	if not is_instance_valid(_locker_target):
		_cancel_locker_check()
		return

	match _locker_phase:
		LockerPhase.WALK:
			_move(delta, spd)
			var dist := global_position.distance_to(_locker_target.get_check_position())
			if dist < 12.0 or _arrived():
				if dist < 40.0:
					_has_dest = false
					_locker_phase = LockerPhase.OPEN
					_locker_timer = locker_open_time
				else:
					_cancel_locker_check()  # nie da się dojść (utknął / ścieżka urwana)
		LockerPhase.OPEN:
			_stop()
			_turn_towards(_locker_target.global_position - global_position, delta * 6.0)
			_locker_timer -= delta
			if _locker_timer <= 0.0:
				var victim: Node2D = _locker_target.monster_open()
				_locker_considered[_locker_target.get_instance_id()] = Time.get_ticks_msec()
				if victim:
					_log("MAM CIĘ!")
					player_found_in_locker.emit(_locker_target)
					_kill_player_in_locker(victim)
				else:
					_log("Pusto.")
				if _locker_target == _suspected_locker:
					_suspected_locker = null
				_locker_phase = LockerPhase.AFTER
				_locker_timer = locker_after_open_time
		LockerPhase.AFTER:
			_stop()
			_locker_timer -= delta
			if _locker_timer <= 0.0:
				_cancel_locker_check()
				_wait_timer = 0.0

func _kill_player_in_locker(victim: Node2D) -> void:
	if victim.has_method("unhide_from_locker"):
		victim.unhide_from_locker()
	var health := victim.get_node_or_null("HealthComponent")
	if health:
		health.TakeDamage(health.CurrentHealth + 9999)

func _locker_near(pos: Vector2, max_dist: float) -> Node2D:
	for locker in get_tree().get_nodes_in_group("lockers"):
		if locker.global_position.distance_to(pos) <= max_dist:
			return locker
	return null

# =====================================================================
#  RUCH
# =====================================================================

func _go_to(target: Vector2) -> void:
	if not can_enter_vents and _point_in_vent(target):
		target = _nearest_hatch_position(target)
	if _has_dest and target.distance_to(_dest) < 4.0:
		return
	_dest = target
	_has_dest = true
	nav_agent.target_position = target
	_stuck_timer = 0.0
	_stuck_count = 0
	_stuck_check_pos = global_position

func _arrived() -> bool:
	return not _has_dest or nav_agent.is_navigation_finished()

func _move(delta: float, spd: float) -> void:
	if not _has_dest or nav_agent.is_navigation_finished():
		_stop()
		return

	var next := nav_agent.get_next_path_position()
	if not can_enter_vents and _point_in_vent(next):
		# Ścieżka prowadzi do szybu — dalej nie idzie, "nasłuchuje" przy wejściu.
		_has_dest = false
		_stop()
		return

	if _unstick_timer > 0.0:
		# Krótki odskok wzdłuż przeszkody, potem wraca na ścieżkę.
		_unstick_timer -= delta
		velocity = _unstick_dir * spd
		move_and_slide()
		return

	var dir := global_position.direction_to(next)
	velocity = dir * spd
	move_and_slide()
	_turn_towards(dir, delta * 8.0)
	_check_stuck(delta, spd)

func _stop() -> void:
	velocity = Vector2.ZERO
	move_and_slide()

func _check_stuck(delta: float, spd: float) -> void:
	const WINDOW := 0.5
	_stuck_timer += delta
	if _stuck_timer < WINDOW:
		return
	var moved := global_position.distance_to(_stuck_check_pos)
	_stuck_timer = 0.0
	_stuck_check_pos = global_position
	if moved >= max(spd * WINDOW * 0.25, 3.0):
		_stuck_count = 0
		return

	_stuck_count += 1
	if _stuck_count < 3:
		# Zahaczył o róg/mebel: odsuń się wzdłuż przeszkody i przelicz ścieżkę.
		var col := get_last_slide_collision()
		var normal := col.get_normal() if col else Vector2.from_angle(randf() * TAU)
		var side := 1.0 if randf() < 0.5 else -1.0
		_unstick_dir = (normal + normal.orthogonal() * side).normalized()
		_unstick_timer = 0.3
		nav_agent.target_position = _dest
		return

	_log("Utknąłem — zmieniam cel.")
	_stuck_count = 0
	_has_dest = false  # stany same wybiorą nowy cel
	if state == State.CHASE and time_since_seen > memory_time:
		_enter_search()

func _turn_towards(dir: Vector2, weight: float) -> void:
	if dir.length_squared() < 0.001:
		return
	facing = facing.slerp(dir.normalized(), clamp(weight, 0.0, 1.0)).normalized()

func _stand_and_look(delta: float) -> void:
	_stop()
	_look_timer -= delta
	if _look_timer <= 0.0:
		_look_timer = randf_range(0.6, 1.4)
		_look_dir = facing.rotated(randf_range(-PI * 0.6, PI * 0.6))
	_turn_towards(_look_dir, delta * 3.0)

func _point_in_vent(p: Vector2) -> bool:
	for zone in get_tree().get_nodes_in_group("vent_zones"):
		if zone.has_method("contains_point") and zone.contains_point(p):
			return true
	return false

func _nearest_hatch_position(p: Vector2) -> Vector2:
	var best := global_position
	var best_d := INF
	for hatch in get_tree().get_nodes_in_group("vent_hatches"):
		var d: float = hatch.global_position.distance_squared_to(p)
		if d < best_d:
			best_d = d
			best = hatch.global_position
	return best

# =====================================================================
#  ATAK (kontakt z graczem)
# =====================================================================

func _on_attack_zone_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		if not body in targets_in_range:
			targets_in_range.append(body)
		var timer = get_node_or_null("AttackTimer")
		if timer and timer.is_stopped():
			timer.start()
			_deal_damage_to_all()

func _on_attack_zone_body_exited(body: Node2D) -> void:
	# Timer sam się zatrzyma. Gdyby zatrzymać go tutaj, szybkie wyjście i wejście
	# w zasięg dawałoby dwa ciosy naraz.
	targets_in_range.erase(body)

func _on_attack_timer_timeout() -> void:
	_deal_damage_to_all()

func _on_attack_cooldown_timeout() -> void:
	_deal_damage_to_all()

func _deal_damage_to_all() -> void:
	if targets_in_range.is_empty():
		$AttackTimer.stop()
		return
	for target in targets_in_range:
		var health = target.get_node_or_null("HealthComponent")
		if health:
			health.TakeDamage(attack_damage)
			sprite.speed_scale = 1.0
			sprite.play("atak")
			_recovery_timer = attack_recovery
			_disable_player_collision(target)

## Wyjątek trzeba dodać po OBU stronach: gracz też ma własną kolizję i to on
## odbijał się od potwora, nawet gdy potwór go już "nie widział".
func _disable_player_collision(target: PhysicsBody2D) -> void:
	_no_collision_timer = no_collision_time
	add_collision_exception_with(target)
	target.add_collision_exception_with(self)

## Kolizja wraca dopiero, gdy minie czas i gracz nie stoi już w potworze.
func _update_player_collision(delta: float) -> void:
	if _no_collision_timer <= 0.0:
		return
	_no_collision_timer -= delta
	if _no_collision_timer > 0.0:
		return
	if global_position.distance_to(player.global_position) < 32.0:
		_no_collision_timer = 0.1  # wciąż na siebie zachodzą, sprawdzi za chwilę
		return
	remove_collision_exception_with(player)
	player.remove_collision_exception_with(self)

# =====================================================================
#  DŹWIĘK / DEBUG
# =====================================================================

func _play(stream: AudioStream) -> void:
	if stream == null:
		return
	_audio.stream = stream
	_audio.volume_db = sound_volume_db
	_audio.play()

func _log(msg: String) -> void:
	if debug_print:
		print("[Potwór] ", msg)

func _draw() -> void:
	if not debug_draw:
		return
	var col: Color
	match state:
		State.PATROL:
			col = Color(0.3, 1.0, 0.3, 0.18).lerp(Color(1.0, 0.8, 0.2, 0.3), clamp(detection, 0.0, 1.0))
		State.CHASE:
			col = Color(1.0, 0.15, 0.15, 0.28)
		State.SEARCH:
			col = Color(1.0, 0.6, 0.1, 0.22)

	# Stożek widzenia (przy zasięgu bez modyfikatorów).
	var half := deg_to_rad(vision_angle_deg) * 0.5
	var pts := PackedVector2Array([Vector2.ZERO])
	var steps := 16
	for i in steps + 1:
		var a := facing.angle() - half + (2.0 * half) * float(i) / float(steps)
		pts.append(Vector2.from_angle(a) * vision_range)
	draw_colored_polygon(pts, col)
	draw_arc(Vector2.ZERO, close_sense_radius, 0.0, TAU, 24, Color(col, 0.6), 1.0)

	if state != State.PATROL:
		draw_circle(to_local(last_known_pos), 4.0, Color(1, 0, 0, 0.8))
	if state == State.SEARCH:
		draw_arc(to_local(_search_center), search_radius, 0.0, TAU, 48, Color(1, 0.6, 0.1, 0.35), 1.0)
	if _locker_target and is_instance_valid(_locker_target):
		draw_line(Vector2.ZERO, to_local(_locker_target.global_position), Color(0.6, 0.6, 1.0, 0.8), 1.0)

	var label: String = State.keys()[state]
	if state == State.SEARCH:
		label += " %.0fs" % _search_time_left
	if _locker_phase != LockerPhase.NONE:
		label += " [szafka]"
	draw_string(ThemeDB.fallback_font, Vector2(-30, -22), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color.WHITE)
	if state == State.PATROL and detection > 0.0:
		draw_rect(Rect2(-15, -18, 30, 3), Color(0, 0, 0, 0.6))
		draw_rect(Rect2(-15, -18, 30.0 * clamp(detection, 0.0, 1.0), 3), Color(1, 0.8, 0.2))
