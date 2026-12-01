extends Node

signal traps_updated(trap_active: bool, target_zone_id: String)

@export var vent_use_threshold: int = 3


var vent_use_count: int = 0
var trap_active: bool = false
var last_vent_zone_id: String = ""

func register_vent_entry(zone_id: String = "") -> void:
	if zone_id != "":
		last_vent_zone_id = zone_id
		
	vent_use_count += 1
	print("Wejście do wentylacji (", last_vent_zone_id, ") nr: ", vent_use_count)
	
	if vent_use_count >= vent_use_threshold and not trap_active:
		activate_trap()

func activate_trap() -> void:
	trap_active = true
	print("Potwór zastawił pułapkę z mazi dla strefy: ", last_vent_zone_id)
	traps_updated.emit(true, last_vent_zone_id)

func reset_trap() -> void:
	# Pełne wyczyszczenie stanu (np. przy restarcie poziomu)
	trap_active = false
	vent_use_count = 0
	last_vent_zone_id = ""
	traps_updated.emit(false, "")

func consume_trap() -> void:
	# Wywoływane, gdy gracz wejdzie w maź i ją "zużyje"
	trap_active = false
	vent_use_count = 0
	last_vent_zone_id = ""
	traps_updated.emit(false, "")
