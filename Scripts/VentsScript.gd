extends Area2D

@export var vent_max_speed: float = 45.0
@export var zone_id: String = "vent_1"

func _ready() -> void:
	add_to_group("vent_zones")

## Czy punkt (w globalnych współrzędnych) leży wewnątrz tego szybu.
## Używane przez potwora, żeby nie próbował wchodzić do wentylacji.
func contains_point(point: Vector2) -> bool:
	for child in get_children():
		if child is CollisionShape2D and not child.disabled and child.shape is RectangleShape2D:
			var local: Vector2 = child.global_transform.affine_inverse() * point
			var half: Vector2 = child.shape.size * 0.5
			if abs(local.x) <= half.x and abs(local.y) <= half.y:
				return true
	return false

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player") and body.has_method("set_in_vent"):
		body.set_in_vent(true, vent_max_speed)
		VentManager.register_vent_entry(zone_id)

func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group("player") and body.has_method("set_in_vent"):
		body.set_in_vent(false, 0.0)
