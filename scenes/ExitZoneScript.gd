extends Area2D

signal player_escaped

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		if body.get("has_objective") == true:
			player_escaped.emit()
		else:
			print("Wyjście zamknięte — najpierw znajdź cel!")
