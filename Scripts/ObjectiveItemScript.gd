extends "res://Scripts/ItemScript.gd"
## Lek, czyli cel gry. Zwykły przedmiot, który dodatkowo odblokowuje wyjście.

# Lek można zabrać zawsze, nawet z pełnym ekwipunkiem — inaczej gracz mógłby utknąć.
func can_interact(_player: Node2D) -> bool:
	return true

func interact(player: Node2D) -> void:
	player.has_objective = true
	# Potwór od razu rusza w to miejsce, cokolwiek teraz robi.
	get_tree().call_group("enemies", "go_to_objective", global_position)
	super(player)
