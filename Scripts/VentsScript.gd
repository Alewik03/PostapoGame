extends Area2D

@export var vent_max_speed: float = 45.0
@export var zone_id: String = "vent_1"

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player") and body.has_method("set_in_vent"):
		body.set_in_vent(true, vent_max_speed)
		VentManager.register_vent_entry(zone_id)

func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group("player") and body.has_method("set_in_vent"):
		body.set_in_vent(false, 0.0)
