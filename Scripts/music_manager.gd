extends Node
## Autoload "MusicManager" — muzyka w tle.
##   * Ambient gra w pętli od momentu uruchomienia gry (także w menu) i nie
##     urywa się przy zmianie sceny.
##   * Muzyka pościgu wchodzi, gdy jakikolwiek potwór przejdzie w stan CHASE,
##     i wycisza się, gdy wszystkie przestaną gonić. Ambient jest wtedy ściszany.
## Potwory zgłaszają się same przez set_enemy_chasing() (EnemyScript._set_state).

const AMBIENT_STREAM: AudioStream = preload("res://music/Ambient.wav")
const CHASE_STREAM: AudioStream = preload("res://music/ChaseMusic.mp3")

## Głośność ambientu normalnie i podczas pościgu.
var ambient_volume_db: float = -10.0
var ambient_ducked_volume_db: float = -22.0
## Głośność muzyki pościgu.
var chase_volume_db: float = -4.0
## Czasy przejść (sekundy).
var chase_fade_in: float = 0.4
var chase_fade_out: float = 3.0
var ambient_fade: float = 1.5

const SILENT_DB := -60.0

var _ambient: AudioStreamPlayer
var _chase: AudioStreamPlayer
var _ambient_tween: Tween
var _chase_tween: Tween
var _chasing: Dictionary = {}   # instance_id potwora -> true

func _ready() -> void:
	# Muzyka gra dalej także na zapauzowanym ekranie końca gry.
	process_mode = Node.PROCESS_MODE_ALWAYS

	_ambient = _make_player("Ambient_AudioStreamPlayer", AMBIENT_STREAM)
	_chase = _make_player("Chase_AudioStreamPlayer", CHASE_STREAM)

	_ambient.volume_db = ambient_volume_db
	_ambient.play()

func _exit_tree() -> void:
	# Zatrzymujemy odtwarzanie przy zamykaniu gry (inaczej Godot zgłasza wyciek).
	_kill(_ambient_tween)
	_kill(_chase_tween)
	for p in [_ambient, _chase]:
		if p.finished.is_connected(p.play):
			p.finished.disconnect(p.play)
		p.stop()
		p.stream = null

func _make_player(player_name: String, stream: AudioStream) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.name = player_name
	p.stream = _looping(stream)
	add_child(p)
	# Strumienie bez wbudowanej pętli (np. WAV) — po prostu zaczynamy od nowa.
	p.finished.connect(p.play)
	return p

## Kopia strumienia z włączoną pętlą (MP3/OGG zapętlają się bez przerwy).
func _looping(stream: AudioStream) -> AudioStream:
	if stream is AudioStreamMP3 or stream is AudioStreamOggVorbis:
		var copy: AudioStream = stream.duplicate()
		copy.loop = true
		return copy
	return stream

# =====================================================================
#  API
# =====================================================================

## Wołane przez potwora przy każdej zmianie stanu.
func set_enemy_chasing(enemy: Node, chasing: bool) -> void:
	var id := enemy.get_instance_id()
	if chasing:
		_chasing[id] = true
		if not enemy.tree_exiting.is_connected(_on_enemy_exiting):
			enemy.tree_exiting.connect(_on_enemy_exiting.bind(id))
	else:
		_chasing.erase(id)
	_update_chase()

## Koniec gry (śmierć / wygrana) — pościg cichnie, ambient wraca.
func on_game_end() -> void:
	_chasing.clear()
	_update_chase()

## Restart poziomu / powrót do menu — natychmiastowe wyczyszczenie pościgu.
func reset() -> void:
	_chasing.clear()
	_kill(_chase_tween)
	_chase.stop()
	_fade_ambient(ambient_volume_db, 0.5)

# =====================================================================
#  WEWNĘTRZNE
# =====================================================================

func _on_enemy_exiting(id: int) -> void:
	_chasing.erase(id)
	_update_chase()

func _update_chase() -> void:
	if _chasing.is_empty():
		_fade_out_chase()
		_fade_ambient(ambient_volume_db, ambient_fade)
	else:
		_fade_in_chase()
		_fade_ambient(ambient_ducked_volume_db, chase_fade_in)

func _fade_in_chase() -> void:
	_kill(_chase_tween)
	if not _chase.playing:
		_chase.volume_db = SILENT_DB
		_chase.play()
	_chase_tween = create_tween()
	_chase_tween.tween_property(_chase, "volume_db", chase_volume_db, chase_fade_in)

func _fade_out_chase() -> void:
	if not _chase.playing:
		return
	_kill(_chase_tween)
	_chase_tween = create_tween()
	_chase_tween.tween_property(_chase, "volume_db", SILENT_DB, chase_fade_out) \
		.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	_chase_tween.tween_callback(_chase.stop)

func _fade_ambient(target_db: float, duration: float) -> void:
	_kill(_ambient_tween)
	_ambient_tween = create_tween()
	_ambient_tween.tween_property(_ambient, "volume_db", target_db, duration)

func _kill(t: Tween) -> void:
	if t and t.is_valid():
		t.kill()
