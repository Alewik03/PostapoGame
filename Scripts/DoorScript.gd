extends StaticBody2D
## Zamknięte drzwi. Otwiera je przedmiot o podanym item_id (klucz albo kartka z kodem).

## Emitowany po otwarciu. W MainGame drzwi do Pracowni RTG budzą tak potwora.
signal opened

## item_id przedmiotu, który otwiera drzwi. Puste = otwiera się bez niczego.
@export var required_item: String = ""
## Podpowiedź, gdy gracz nie ma tego przedmiotu.
@export var locked_text: String = "Zamknięte"
## Podpowiedź, gdy gracz może otworzyć.
@export var open_text: String = "Otwórz drzwi"

var is_open: bool = false

# --- Wywoływane przez InteractionComponent gracza ---

func get_interaction_text(player: Node2D) -> String:
	if is_open:
		return ""
	return open_text if can_interact(player) else locked_text

func can_interact(player: Node2D) -> bool:
	return not is_open and (required_item == "" or player.get_node("InventoryComponent").has_item(required_item))

func interact(_player: Node2D) -> void:
	is_open = true
	$CollisionShape2D.set_deferred("disabled", true)  # można przejść, a potwór widzi na wylot
	$LightOccluder2D.visible = false                  # światło latarki też przechodzi
	$NavigationLink2D.enabled = true                  # potwór umie teraz tędy chodzić

	var tween := create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property($Lewe_Sprite2D, "rotation_degrees", 90.0, 0.6)
	tween.tween_property($Prawe_Sprite2D, "rotation_degrees", -90.0, 0.6)
	# Otwarte skrzydła przylegają do ściany, zamiast na nią zachodzić.
	tween.tween_property($Lewe_Sprite2D, "position:x", -26.0, 0.6)
	tween.tween_property($Prawe_Sprite2D, "position:x", 26.0, 0.6)
	opened.emit()

func _on_interact_area_2d_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").add(self)

func _on_interact_area_2d_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		body.get_node("InteractionComponent").remove(self)
