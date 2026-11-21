extends Area2D

@export var zone_id: String = "vent_1"
@export var damage_amount: int = 15
@export var slow_duration: float = 2.0

func _ready() -> void:
	var is_for_this_zone = VentManager.trap_active and VentManager.last_vent_zone_id == zone_id
	_set_trap_state(is_for_this_zone)
	VentManager.traps_updated.connect(_on_traps_updated)

func _on_traps_updated(active: bool, target_zone_id: String) -> void:
	var should_enable = active and target_zone_id == zone_id
	_set_trap_state(should_enable)

func _set_trap_state(active: bool) -> void:
	visible = active
	set_deferred("monitoring", active)

func _on_body_entered(body: Node2D) -> void:
	if not monitoring:
		return
	if body.is_in_group("player"):
		var health = body.get_node_or_null("HealthComponent")
		if health and health.has_method("TakeDamage"):
			health.TakeDamage(damage_amount)
		if body.has_method("apply_trap_slow"):
			body.apply_trap_slow(slow_duration)
			
		print("Gracz wszedł w maź w strefie ", zone_id, " — maź znika!")
		_set_trap_state(false)
		VentManager.consume_trap()
