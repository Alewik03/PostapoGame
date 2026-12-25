extends Node
## Pilnuje, z czym gracz może teraz wejść w interakcję, i obsługuje klawisz E.
## Szafki, kratki i przedmioty zgłaszają się przez add()/remove(), gdy gracz jest obok.
## Każdy taki obiekt ma trzy funkcje:
##   get_interaction_text(player) — tekst podpowiedzi ("" = nic nie pokazuj)
##   can_interact(player)         — czy E teraz zadziała
##   interact(player)             — co się dzieje po wciśnięciu E

var _nearby: Array[Node2D] = []

@onready var player: Node2D = get_parent()

func add(object: Node2D) -> void:
	if not _nearby.has(object):
		_nearby.append(object)

func remove(object: Node2D) -> void:
	_nearby.erase(object)

## Obiekt, którego dotyczy podpowiedź: najbliższy, a te, z którymi E zadziała, mają pierwszeństwo.
func get_current() -> Node2D:
	if not player.alive:
		return null
	if player.is_hiding:
		return player.current_locker

	var best: Node2D = null
	var best_score := INF
	for object in _nearby:
		if object.get_interaction_text(player) == "":
			continue
		var score := player.global_position.distance_to(object.global_position)
		if not object.can_interact(player):
			score += 10000.0
		if score < best_score:
			best = object
			best_score = score
	return best

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		var object := get_current()
		if object and object.can_interact(player):
			object.interact(player)
