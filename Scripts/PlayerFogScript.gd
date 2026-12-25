extends Node2D
## Mgła gracza: postać widzi tylko to, co ma w stożku wzroku i czego nie zasłania ściana.
##   podłoga i meble — poza wzrokiem przyciemnione,
##   ściany, szyby   — zawsze takie same, żeby gracz się nie zgubił,
##   potwór i itemy  — poza wzrokiem całkiem znikają.
## Żeby wyłączyć mgłę, ukryj ten węzeł (ikona oka) na mapie.

## Kąt stożka wzroku w stopniach.
@export_range(30.0, 360.0) var view_angle: float = 130.0
## Tak blisko (w pikselach) postać widzi dookoła siebie, nawet za plecami.
@export var near_radius: float = 60.0
## Jasność podłogi i mebli poza wzrokiem: 1 = bez zmian, 0 = zupełna czerń.
@export_range(0.0, 1.0) var fog_brightness: float = 0.5
## Szerokość rozmytej krawędzi stożka w stopniach.
@export_range(1.0, 60.0) var edge_softness: float = 14.0
## W ile sekund potwór i itemy pojawiają się i znikają.
@export var fade_time: float = 0.12

@export_group("Węzły mapy")
@export var walls: TileMapLayer
@export var canvas_modulate: CanvasModulate
## Kafelki z tych obrazków zostają niezmienione poza wzrokiem.
@export var always_visible_tiles: Array[Texture2D]

@onready var fog: Polygon2D = $Mgla_Polygon2D
@onready var sight: PointLight2D = $Wzrok_PointLight2D

var player: CharacterBody2D = null
var eye: Vector2 = Vector2.ZERO
var look: Vector2 = Vector2.RIGHT

func _ready() -> void:
	player = get_tree().get_first_node_in_group("player")
	if not visible:
		set_process(false)
		return

	# Mgła przykrywa całą mapę.
	var area := Rect2(walls.get_used_rect())
	area = Rect2(area.position * 32.0, area.size * 32.0)
	fog.polygon = PackedVector2Array([area.position, Vector2(area.end.x, area.position.y), area.end, Vector2(area.position.x, area.end.y)])
	_copy_walls()

## Ściany są na tej samej warstwie co podłoga, więc rysujemy je drugi raz, już nad mgłą.
## To sam obrazek: bez kolizji, cieni i nawigacji.
func _copy_walls() -> void:
	var copy := TileMapLayer.new()
	copy.name = "Sciany_TileMapLayer"
	copy.collision_enabled = false
	copy.navigation_enabled = false
	copy.occlusion_enabled = false
	copy.tile_set = walls.tile_set
	for cell in walls.get_used_cells():
		var id := walls.get_cell_source_id(cell)
		var source := walls.tile_set.get_source(id) as TileSetAtlasSource
		if source and source.texture in always_visible_tiles:
			copy.set_cell(cell, id, walls.get_cell_atlas_coords(cell), walls.get_cell_alternative_tile(cell))
	add_child(copy)

func _process(delta: float) -> void:
	if player == null:
		return
	_update_eye()

	var ambient := canvas_modulate.color if canvas_modulate and canvas_modulate.visible else Color.WHITE
	var shader: ShaderMaterial = fog.material
	shader.set_shader_parameter("poza_wzrokiem", Vector3(fog_brightness / maxf(ambient.r, 0.01), fog_brightness / maxf(ambient.g, 0.01), fog_brightness / maxf(ambient.b, 0.01)))
	shader.set_shader_parameter("oko", eye)
	shader.set_shader_parameter("kierunek", look)
	shader.set_shader_parameter("pol_kata", deg_to_rad(view_angle * 0.5))
	shader.set_shader_parameter("miekkosc", deg_to_rad(edge_softness))
	shader.set_shader_parameter("blisko", near_radius)
	sight.global_position = eye
	sight.energy = 1.0 - fog_brightness

	for enemy in get_tree().get_nodes_in_group("enemies"):
		if enemy is CharacterBody2D:
			# Tylko obrazek. "visible" samego potwora znaczy, czy już się obudził.
			_fade(enemy.sprite, can_see_body(enemy.global_position), delta)
	for item in get_tree().get_nodes_in_group("items"):
		_fade(item, can_see(item.global_position), delta)

## Gracz patrzy tam, gdzie tułów z latarką. W szafce widzi to, co przed drzwiczkami.
func _update_eye() -> void:
	if player.is_hiding and player.current_locker:
		eye = player.current_locker.exit_marker.global_position
		look = player.current_locker.global_position.direction_to(eye)
	else:
		eye = player.global_position
		look = Vector2.from_angle(player.torso_node.global_rotation)

func _fade(node: CanvasItem, seen: bool, delta: float) -> void:
	node.modulate.a = move_toward(node.modulate.a, 1.0 if seen else 0.0, delta / maxf(fade_time, 0.001))
	node.visible = node.modulate.a > 0.01  # gasi też światło, np. przy leku

## Potwór jest duży: wystarczy, że widać jego środek albo któryś bok.
func can_see_body(pos: Vector2) -> bool:
	var side := eye.direction_to(pos).orthogonal() * 14.0
	return can_see(pos) or can_see(pos + side) or can_see(pos - side)

func can_see(pos: Vector2) -> bool:
	var to_pos := pos - eye
	if to_pos.length() > near_radius and absf(look.angle_to(to_pos)) > deg_to_rad(view_angle * 0.5):
		return false
	return _line_clear(pos)

## Zasłania tylko to, co rzuca cień: ściany i zamknięte drzwi. Ponad meblami widać.
func _line_clear(pos: Vector2) -> bool:
	var ignored: Array[RID] = [player.get_rid()]
	for i in 16:
		var query := PhysicsRayQueryParameters2D.create(eye, pos, 1, ignored)
		var hit := get_world_2d().direct_space_state.intersect_ray(query)
		if hit.is_empty():
			return true
		if hit.collider == walls or hit.collider.has_node("LightOccluder2D"):
			return false
		ignored.append(hit.rid)
	return true
