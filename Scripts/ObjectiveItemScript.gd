extends Area2D

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.has_objective = true
		print("Zebrano przedmiot celu! Idź do wyjścia.")
		queue_free()
