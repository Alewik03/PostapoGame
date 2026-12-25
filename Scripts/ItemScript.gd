extends Area2D
## Przedmiot leżący na mapie. Gracz podnosi go klawiszem E i trafia on do ekwipunku.

enum ItemType { ZWYKLY, BATERIA, APTECZKA }

## Po tym rozpoznajemy przedmiot w kodzie, np. drzwi pytają ekwipunek o "klucz_rtg".
@export var item_id: String = ""
## Nazwa, którą widzi gracz.
@export var item_name: String = ""
## Tekst po wciśnięciu numeru przegródki, np. "Kod do laboratorium: 4721". Puste = sama nazwa.
@export_multiline var description: String = ""
@export var type: ItemType = ItemType.ZWYKLY
## Ile procent baterii albo punktów życia przywraca (tylko BATERIA i APTECZKA).
@export var amount: float = 0.0
## Obrazek do ekwipunku. Puste = ten sam co na mapie.
@export var icon: Texture2D

func _ready() -> void:
	add_to_group("items")  # mgła gracza ukrywa itemy, których nie widać

# --- Wywoływane przez InteractionComponent gracza ---

func get_interaction_text(player: Node2D) -> String:
	return "Podnieś: " + item_name if can_interact(player) else "Ekwipunek pełny"

func can_interact(player: Node2D) -> bool:
	return player.get_node("InventoryComponent").has_free_slot()

func interact(player: Node2D) -> void:
	player.get_node("InventoryComponent").add_item({
		"id": item_id,
		"name": item_name,
		"description": description,
		"type": type,
		"amount": amount,
		"icon": icon if icon else $Sprite2D.texture,
	})
	player.get_node("InteractionComponent").remove(self)
	queue_free()

func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").add(self)

func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").remove(self)
