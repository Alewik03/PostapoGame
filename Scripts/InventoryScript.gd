extends Node
## Ekwipunek gracza: 10 przegródek. Klawisze 1–9 i 0 używają przedmiotu z danej przegródki.

## Krótki komunikat dla gracza (pokazuje go HUD).
signal message(text: String)

const SLOT_COUNT := 10
const ItemType = preload("res://Scripts/ItemScript.gd").ItemType

## Każda przegródka to słownik z danymi przedmiotu albo null, gdy jest pusta.
var slots: Array = []

@onready var player: Node2D = get_parent()

func _ready() -> void:
	slots.resize(SLOT_COUNT)

func has_free_slot() -> bool:
	return slots.has(null)

## Czy gracz ma przedmiot o takim item_id? Przyda się np. drzwiom na klucz.
func has_item(id: String) -> bool:
	for item in slots:
		if item != null and item.id == id:
			return true
	return false

## Wkłada przedmiot do pierwszej wolnej przegródki.
func add_item(item: Dictionary) -> void:
	message.emit("Podniesiono: " + item.name)
	if has_free_slot():
		slots[slots.find(null)] = item

func use_slot(index: int) -> void:
	var item = slots[index]
	if item == null:
		return

	match item.type:
		ItemType.BATERIA:
			if player.battery_level >= 100:
				message.emit("Bateria jest pełna")
				return
			player.add_battery(item.amount)
		ItemType.APTECZKA:
			var health := player.get_node("HealthComponent")
			if health.CurrentHealth >= health.MaxHealth:
				message.emit("Masz pełne zdrowie")
				return
			health.Heal(item.amount)
		_:
			# Kluczy, śrubokręta i kodów się nie zużywa — pokazujemy tylko, co to jest.
			message.emit(item.description if item.description != "" else item.name)
			return

	message.emit("Użyto: " + item.name)
	slots[index] = null

func _unhandled_input(event: InputEvent) -> void:
	if not player.alive or not event is InputEventKey or not event.pressed or event.echo:
		return
	if event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9:
		use_slot(event.physical_keycode - KEY_1)
	elif event.physical_keycode == KEY_0:
		use_slot(9)
