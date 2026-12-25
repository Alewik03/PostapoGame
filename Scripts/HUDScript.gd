extends CanvasLayer
# Process > Mode = Always, bo śmierć pauzuje grę, a pasek ma jeszcze zdążyć spaść do 0%.

## Gdzie pojawia się podpowiedź "E", licząc od środka postaci gracza.
@export var prompt_offset: Vector2 = Vector2(18, -34)
## To samo, gdy obiekt jest nad graczem — wtedy podpowiedź idzie pod spód, żeby go nie zasłaniać.
@export var prompt_offset_below: Vector2 = Vector2(18, 12)
## Od ilu procent pasek zaczyna pulsować na czerwono.
@export var low_health_percent: float = 30.0
@export var low_battery_percent: float = 25.0  # poniżej tylu latarka zaczyna migać

@onready var health_bar: TextureProgressBar = $Paski_Control/Zdrowie_TextureProgressBar
@onready var health_label: Label = $Paski_Control/Zdrowie_TextureProgressBar/Procent_Label
@onready var stamina_bar: TextureProgressBar = $Paski_Control/Stamina_TextureProgressBar
@onready var stamina_label: Label = $Paski_Control/Stamina_TextureProgressBar/Procent_Label
@onready var battery_bar: TextureProgressBar = $Paski_Control/Bateria_TextureProgressBar
@onready var battery_label: Label = $Paski_Control/Bateria_TextureProgressBar/Procent_Label
@onready var slot_icons: Array[Node] = $Ekwipunek_TextureRect/Ikony_Control.get_children()
@onready var message_label: Label = $Komunikat_Label
@onready var prompt: PanelContainer = $Podpowiedz_PanelContainer
@onready var prompt_key: TextureRect = $Podpowiedz_PanelContainer/HBoxContainer/KlawiszE_TextureRect
@onready var prompt_label: Label = $Podpowiedz_PanelContainer/HBoxContainer/Tekst_Label

var _message_tween: Tween
var _prompt_offset: Vector2

func _ready() -> void:
	var player := get_tree().get_first_node_in_group("player")
	if player:
		player.get_node("InventoryComponent").message.connect(show_message)

func _process(delta: float) -> void:
	var player := get_tree().get_first_node_in_group("player")
	if player == null:
		return

	# Wartości czytamy w każdej klatce prosto z gracza, więc paski są zawsze aktualne.
	var health := player.get_node("HealthComponent")
	_update_bar(health_bar, health_label, 100.0 * health.CurrentHealth / health.MaxHealth, low_health_percent)
	# Pulsuje, dopóki gracz jest zmęczony i nie może sprintować.
	_update_bar(stamina_bar, stamina_label, player.stamina, 101.0 if player.is_exhausted else 0.0)
	_update_bar(battery_bar, battery_label, player.battery_level, low_battery_percent)
	_update_inventory(player.get_node("InventoryComponent"))
	_update_prompt(player, delta)

func _update_bar(bar: TextureProgressBar, label: Label, percent: float, low_percent: float) -> void:
	percent = clampf(percent, 0.0, 100.0)
	bar.value = percent
	label.text = "%d%%" % ceili(snappedf(percent, 0.1))  # w górę, żeby 0% znaczyło naprawdę zero

	# Mało? Pasek pulsuje na czerwono.
	var color := Color.WHITE
	if percent < low_percent:
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
		color = Color(1.0, 0.35, 0.3).lerp(Color.WHITE, pulse)
	bar.tint_progress = color
	label.modulate = color

func _update_inventory(inventory: Node) -> void:
	for i in slot_icons.size():
		var item = inventory.slots[i]
		slot_icons[i].texture = item.icon if item != null else null

## Podpowiedź przy graczu, np. [E] Otwórz wentylację. Pojawia się i znika płynnie.
func _update_prompt(player: Node2D, delta: float) -> void:
	var interaction := player.get_node("InteractionComponent")
	var object: Node2D = null if get_tree().paused else interaction.get_current()
	if object:
		prompt_label.text = object.get_interaction_text(player)
		prompt_key.visible = object.can_interact(player)  # E tylko wtedy, gdy zadziała
		prompt.reset_size()
		var object_above := object.global_position.y < player.global_position.y - 8.0
		_prompt_offset = prompt_offset_below if object_above else prompt_offset
	prompt.modulate.a = move_toward(prompt.modulate.a, 1.0 if object else 0.0, delta * 8.0)
	prompt.position = (player.get_global_transform_with_canvas().origin + _prompt_offset).round()

func show_message(text: String) -> void:
	message_label.text = text
	message_label.modulate.a = 1.0
	if _message_tween:
		_message_tween.kill()
	_message_tween = create_tween()
	_message_tween.tween_interval(2.0)
	_message_tween.tween_property(message_label, "modulate:a", 0.0, 0.5)
