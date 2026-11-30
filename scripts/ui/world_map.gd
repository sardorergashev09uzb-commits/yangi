class_name WorldMap
extends CanvasLayer
## 11-Bosqich: HUD Minimap, Interaktiv Dunyo Xaritasi [M], Fog of War va Tosh Balbal Fast Travel.

signal region_discovered(region_id: String, region_name: String)
signal fast_traveled(dest_id: String, dest_pos: Vector3)

const WORLD_MIN := Vector2(-145.0, -140.0)
const WORLD_MAX := Vector2(125.0, 135.0)

const REGIONS := [
	{"id": "boysun_ovuli", "name": "Boysun Ovuli", "pos": Vector3(18, 0, 16), "radius": 32.0, "color": Color(0.28, 0.56, 0.30, 0.35)},
	{"id": "chorsu_bozori", "name": "Chorsu Bozori", "pos": Vector3(28, 0, 8), "radius": 24.0, "color": Color(0.75, 0.52, 0.22, 0.35)},
	{"id": "surxayil_arenasi", "name": "Surxayil Maydoni", "pos": Vector3(0, 0, -90), "radius": 30.0, "color": Color(0.65, 0.22, 0.18, 0.35)},
	{"id": "qalmoq_qalasi", "name": "Qalmoq Qal'asi", "pos": Vector3(0, 0, -115), "radius": 32.0, "color": Color(0.55, 0.14, 0.16, 0.40)},
	{"id": "qaroqchi_istehkomi", "name": "Qaroqchi Istehkomi", "pos": Vector3(76, 0, 50), "radius": 28.0, "color": Color(0.68, 0.40, 0.18, 0.35)},
	{"id": "qora_ajdaho_uyasi", "name": "Qora Ajdaho Uyasi", "pos": Vector3(-115, 0, 75), "radius": 34.0, "color": Color(0.35, 0.12, 0.22, 0.40)},
	{"id": "shomon_qoyasi", "name": "Shomon Qoyasi", "pos": Vector3(-75, 0, 58), "radius": 28.0, "color": Color(0.32, 0.16, 0.48, 0.35)},
	{"id": "tosh_koloss_vodiysi", "name": "Tosh Koloss Vodiysi", "pos": Vector3(75, 0, 110), "radius": 34.0, "color": Color(0.45, 0.42, 0.36, 0.38)},
]

const FAST_TRAVEL_POINTS := [
	{"id": "boysun_camp", "name": "Boysun Ovuli (Asosiy)", "pos": Vector3(14.0, 0.2, 14.0), "always_unlocked": true},
	{"id": "balbal_north", "name": "Shimoliy Tosh Balbal", "pos": Vector3(-25.0, 0.2, -71.0), "always_unlocked": false},
	{"id": "balbal_east", "name": "Sharqiy Tosh Balbal", "pos": Vector3(78.0, 0.2, 15.0), "always_unlocked": false},
	{"id": "balbal_south", "name": "Janubiy Tosh Balbal", "pos": Vector3(20.0, 0.2, 76.0), "always_unlocked": false},
	{"id": "balbal_west", "name": "G'arbiy Tosh Balbal", "pos": Vector3(-61.0, 0.2, 20.0), "always_unlocked": false},
]

var is_open := false
var discovered_regions: Array[String] = ["boysun_ovuli"]

var _minimap_panel: Control
var _minimap_canvas: Control
var _region_label: Label
var _full_overlay: Control
var _full_map_canvas: Control
var _travel_list: VBoxContainer
var _discovery_timer := 0.0
var _current_region_name := "Boysun Ovuli"


func _ready() -> void:
	layer = 12
	add_to_group("world_map")
	_build_minimap()
	_build_full_map()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("world_map"):
		toggle_map()
		get_viewport().set_input_as_handled()
	elif is_open and event.is_action_pressed("pause"):
		close_map()
		get_viewport().set_input_as_handled()


func toggle_map() -> void:
	if is_open:
		close_map()
	else:
		open_map()


func open_map() -> void:
	is_open = true
	_full_overlay.visible = true
	_minimap_panel.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_rebuild_travel_buttons()
	_full_map_canvas.queue_redraw()


func close_map() -> void:
	is_open = false
	_full_overlay.visible = false
	_minimap_panel.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	_discovery_timer += delta
	if _discovery_timer >= 0.35:
		_discovery_timer = 0.0
		_check_region_discovery()

	if _minimap_panel.visible:
		_minimap_canvas.queue_redraw()
	elif is_open:
		_full_map_canvas.queue_redraw()


func _check_region_discovery() -> void:
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		return
	var ppos := player.global_position
	var nearest_name := "Boysun Dashti"
	for r in REGIONS:
		var rpos: Vector3 = r.pos
		var dist := Vector2(ppos.x - rpos.x, ppos.z - rpos.z).length()
		if dist <= float(r.radius):
			nearest_name = String(r.name)
			discover_region(String(r.id), nearest_name)
			break
	if _current_region_name != nearest_name:
		_current_region_name = nearest_name
		if _region_label:
			_region_label.text = "%s  [M]" % _current_region_name


func discover_region(region_id: String, region_name: String = "") -> bool:
	if discovered_regions.has(region_id):
		return false
	discovered_regions.append(region_id)
	var display_name := region_name
	if display_name == "":
		for r in REGIONS:
			if r.id == region_id:
				display_name = String(r.name)
				break
	region_discovered.emit(region_id, display_name)
	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit("YANGI HUDUD KASHF ETILDI", display_name)
	return true


func is_fast_travel_unlocked(dest_id: String) -> bool:
	for pt in FAST_TRAVEL_POINTS:
		if pt.id == dest_id:
			if pt.always_unlocked:
				return true
			var qs = get_tree().get_first_node_in_group("quest_system")
			if qs and qs.get("communed_balbals") != null:
				return qs.communed_balbals.has(dest_id)
			for b in get_tree().get_nodes_in_group("ancient_balbals"):
				if b.get("balbal_id") == dest_id and bool(b.get("is_communed")):
					return true
			return false
	return false


func fast_travel_to(dest_id: String) -> bool:
	if not is_fast_travel_unlocked(dest_id):
		return false
	var target_pos := Vector3.ZERO
	var dest_name := ""
	var found := false
	for pt in FAST_TRAVEL_POINTS:
		if pt.id == dest_id:
			target_pos = pt.pos
			dest_name = String(pt.name)
			found = true
			break
	if not found:
		return false

	var player := get_tree().get_first_node_in_group("player") as CharacterBody3D
	if player == null:
		return false

	player.global_position = target_pos + Vector3(0.0, 0.35, 0.0)
	player.velocity = Vector3.ZERO
	if player.get("rig") != null:
		player.rig.global_position = player.global_position + Vector3.UP * player.rig.height

	# Boychiborni ham yaqiniga ko'chirish
	var horse := get_tree().get_first_node_in_group("horses") as CharacterBody3D
	if horse != null and is_instance_valid(horse):
		if player.get("is_mounted"):
			horse.global_position = target_pos + Vector3(0.0, 0.35, 0.0)
		else:
			horse.global_position = target_pos + Vector3(3.0, 0.35, 2.0)
		horse.velocity = Vector3.ZERO

	FX.shockwave_ring(target_pos + Vector3.UP * 0.2, 6.0, Color(0.3, 0.85, 1.0), 0.5)
	Audio.play_level_up()
	close_map()
	fast_traveled.emit(dest_id, target_pos)

	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit("TEZ KO'CHISH (FAST TRAVEL)", dest_name)
	return true


func get_save_data() -> Array:
	return discovered_regions.duplicate()


func load_save_data(saved: Array) -> void:
	discovered_regions.clear()
	for r in saved:
		var s := String(r)
		if not discovered_regions.has(s):
			discovered_regions.append(s)
	if not discovered_regions.has("boysun_ovuli"):
		discovered_regions.append("boysun_ovuli")


# ---------------------------------------------------------------------------
# UI Builders
# ---------------------------------------------------------------------------

func _build_minimap() -> void:
	_minimap_panel = Control.new()
	_minimap_panel.anchor_left = 1.0
	_minimap_panel.anchor_right = 1.0
	_minimap_panel.offset_left = -184
	_minimap_panel.offset_right = -16
	_minimap_panel.offset_top = 16
	_minimap_panel.offset_bottom = 204
	add_child(_minimap_panel)

	var bg := Panel.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.07, 0.08, 0.10, 0.84)
	style.border_color = Color(0.85, 0.68, 0.24, 0.9)
	style.set_border_width_all(2)
	style.set_corner_radius_all(10)
	bg.add_theme_stylebox_override("panel", style)
	_minimap_panel.add_child(bg)

	_minimap_canvas = Control.new()
	_minimap_canvas.position = Vector2(6, 6)
	_minimap_canvas.size = Vector2(156, 152)
	_minimap_canvas.draw.connect(_draw_minimap)
	_minimap_panel.add_child(_minimap_canvas)

	_region_label = Label.new()
	_region_label.position = Vector2(4, 160)
	_region_label.size = Vector2(160, 24)
	_region_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_region_label.add_theme_font_size_override("font_size", 12)
	_region_label.add_theme_color_override("font_color", Color(0.96, 0.85, 0.42))
	_region_label.text = "Boysun Ovuli  [M]"
	_minimap_panel.add_child(_region_label)


func _build_full_map() -> void:
	_full_overlay = Control.new()
	_full_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_full_overlay.visible = false
	add_child(_full_overlay)

	var dim := ColorRect.new()
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.03, 0.04, 0.06, 0.82)
	_full_overlay.add_child(dim)

	var frame := Panel.new()
	frame.anchor_left = 0.08
	frame.anchor_right = 0.92
	frame.anchor_top = 0.08
	frame.anchor_bottom = 0.92
	var fstyle := StyleBoxFlat.new()
	fstyle.bg_color = Color(0.10, 0.09, 0.08, 0.96)
	fstyle.border_color = Color(0.88, 0.72, 0.26, 0.95)
	fstyle.set_border_width_all(3)
	fstyle.set_corner_radius_all(12)
	frame.add_theme_stylebox_override("panel", fstyle)
	_full_overlay.add_child(frame)

	var title := Label.new()
	title.text = "BOYSUN VA QALMOQ YURTI — DUNYO XARITASI   ([M] Yopish)"
	title.position = Vector2(22, 14)
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", Color(0.98, 0.86, 0.40))
	frame.add_child(title)

	# Left: Map Canvas
	_full_map_canvas = Control.new()
	_full_map_canvas.anchor_left = 0.02
	_full_map_canvas.anchor_right = 0.69
	_full_map_canvas.anchor_top = 0.11
	_full_map_canvas.anchor_bottom = 0.95
	_full_map_canvas.draw.connect(_draw_full_map)
	frame.add_child(_full_map_canvas)

	# Right: Fast Travel Sidebar
	var side := Panel.new()
	side.anchor_left = 0.71
	side.anchor_right = 0.98
	side.anchor_top = 0.11
	side.anchor_bottom = 0.95
	var sstyle := StyleBoxFlat.new()
	sstyle.bg_color = Color(0.07, 0.07, 0.09, 0.92)
	sstyle.border_color = Color(0.55, 0.45, 0.22, 0.7)
	sstyle.set_border_width_all(1)
	sstyle.set_corner_radius_all(8)
	side.add_theme_stylebox_override("panel", sstyle)
	frame.add_child(side)

	var stitle := Label.new()
	stitle.text = "⚡ TEZ KO'CHISH (BALBALLAR)"
	stitle.position = Vector2(14, 12)
	stitle.add_theme_font_size_override("font_size", 15)
	stitle.add_theme_color_override("font_color", Color(0.45, 0.90, 1.0))
	side.add_child(stitle)

	_travel_list = VBoxContainer.new()
	_travel_list.anchor_left = 0.05
	_travel_list.anchor_right = 0.95
	_travel_list.anchor_top = 0.10
	_travel_list.anchor_bottom = 0.76
	_travel_list.add_theme_constant_override("separation", 8)
	side.add_child(_travel_list)

	var legend := Label.new()
	legend.anchor_left = 0.06
	legend.anchor_right = 0.94
	legend.anchor_top = 0.78
	legend.anchor_bottom = 0.97
	legend.add_theme_font_size_override("font_size", 12)
	legend.add_theme_color_override("font_color", Color(0.82, 0.80, 0.74))
	legend.text = "▲ Oltin: Alpomish  ● Jigarrang: Boychibor\n◆ Moviy: Tosh Balbal  ● Yashil: NPC\n● Qizil: Dushman  ■ Sariq: Sandiq"
	side.add_child(legend)


func _rebuild_travel_buttons() -> void:
	for child in _travel_list.get_children():
		child.queue_free()

	for pt in FAST_TRAVEL_POINTS:
		var unlocked := is_fast_travel_unlocked(String(pt.id))
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, 42)
		btn.disabled = not unlocked
		if unlocked:
			btn.text = "⚡ %s" % pt.name
		else:
			btn.text = "🔒 %s" % pt.name
		var dest_id := String(pt.id)
		btn.pressed.connect(func() -> void: fast_travel_to(dest_id))
		_travel_list.add_child(btn)


# ---------------------------------------------------------------------------
# 2D Map Drawing
# ---------------------------------------------------------------------------

func _draw_minimap() -> void:
	var sz := _minimap_canvas.size
	var center := sz * 0.5
	var radius := minf(sz.x, sz.y) * 0.48
	var world_range := 58.0

	_minimap_canvas.draw_rect(Rect2(Vector2.ZERO, sz), Color(0.11, 0.14, 0.11, 0.95))
	_minimap_canvas.draw_arc(center, radius, 0, TAU, 32, Color(0.85, 0.68, 0.24, 0.45), 1.5)

	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		return
	var ppos := player.global_position

	var to_mini := func(wpos: Vector3) -> Vector2:
		var rel := Vector2(wpos.x - ppos.x, wpos.z - ppos.z) / world_range
		if rel.length() > 0.95:
			rel = rel.normalized() * 0.95
		return center + rel * radius

	# Balbals
	for b in get_tree().get_nodes_in_group("ancient_balbals"):
		if b is Node3D:
			var pt: Vector2 = to_mini.call((b as Node3D).global_position)
			var col := Color(1.0, 0.85, 0.25) if bool(b.get("is_communed")) else Color(0.3, 0.85, 1.0)
			_minimap_canvas.draw_rect(Rect2(pt - Vector2(3, 3), Vector2(6, 6)), col)

	# Chests
	for c in get_tree().get_nodes_in_group("treasure_chests"):
		if c is Node3D and not bool(c.get("is_opened")):
			var pt: Vector2 = to_mini.call((c as Node3D).global_position)
			_minimap_canvas.draw_rect(Rect2(pt - Vector2(2.5, 2.5), Vector2(5, 5)), Color(1.0, 0.9, 0.2))

	# NPCs
	for n in get_tree().get_nodes_in_group("npcs"):
		if n is Node3D:
			var pt: Vector2 = to_mini.call((n as Node3D).global_position)
			_minimap_canvas.draw_circle(pt, 3.5, Color(0.3, 0.95, 0.45))

	# Enemies
	for e in get_tree().get_nodes_in_group("enemies"):
		if e is Node3D:
			var pt: Vector2 = to_mini.call((e as Node3D).global_position)
			_minimap_canvas.draw_circle(pt, 3.2, Color(0.95, 0.22, 0.22))

	# Boychibor
	var horse := get_tree().get_first_node_in_group("horses") as Node3D
	if horse != null:
		var hpt: Vector2 = to_mini.call(horse.global_position)
		_minimap_canvas.draw_circle(hpt, 4.0, Color(0.85, 0.55, 0.25))

	# Player directional triangle at center
	var yaw := -player.rotation.y
	var fwd := Vector2(sin(yaw), -cos(yaw))
	var right := Vector2(fwd.y, -fwd.x)
	var tri := PackedVector2Array([
		center + fwd * 7.0,
		center - fwd * 5.0 + right * 4.5,
		center - fwd * 5.0 - right * 4.5,
	])
	_minimap_canvas.draw_colored_polygon(tri, Color(1.0, 0.88, 0.25))


func _world_to_full(wpos: Vector3, sz: Vector2) -> Vector2:
	var nx := clampf((wpos.x - WORLD_MIN.x) / (WORLD_MAX.x - WORLD_MIN.x), 0.02, 0.98)
	var nz := clampf((wpos.z - WORLD_MIN.y) / (WORLD_MAX.y - WORLD_MIN.y), 0.02, 0.98)
	return Vector2(nx * sz.x, nz * sz.y)


func _draw_full_map() -> void:
	var sz := _full_map_canvas.size
	_full_map_canvas.draw_rect(Rect2(Vector2.ZERO, sz), Color(0.14, 0.16, 0.12, 1.0))

	# Subtle coordinate grid
	for i in range(1, 6):
		var gx := sz.x * (float(i) / 6.0)
		var gy := sz.y * (float(i) / 6.0)
		_full_map_canvas.draw_line(Vector2(gx, 0), Vector2(gx, sz.y), Color(1, 1, 1, 0.06), 1.0)
		_full_map_canvas.draw_line(Vector2(0, gy), Vector2(sz.x, gy), Color(1, 1, 1, 0.06), 1.0)

	# Regions & Fog of War
	var font := ThemeDB.fallback_font
	for r in REGIONS:
		var pt := _world_to_full(r.pos, sz)
		var rad := (float(r.radius) / (WORLD_MAX.x - WORLD_MIN.x)) * sz.x
		var disc := discovered_regions.has(String(r.id))
		if disc:
			_full_map_canvas.draw_circle(pt, rad, r.color)
			_full_map_canvas.draw_arc(pt, rad, 0, TAU, 28, Color(0.95, 0.82, 0.40, 0.55), 1.5)
			_full_map_canvas.draw_string(font, pt - Vector2(45, -4), String(r.name), HORIZONTAL_ALIGNMENT_CENTER, 90, 11, Color(0.96, 0.92, 0.78))
		else:
			_full_map_canvas.draw_circle(pt, rad, Color(0.05, 0.05, 0.07, 0.82))
			_full_map_canvas.draw_string(font, pt - Vector2(30, -4), "???", HORIZONTAL_ALIGNMENT_CENTER, 60, 12, Color(0.55, 0.55, 0.60))

	# Balbals (Fast travel shrines)
	for pt_info in FAST_TRAVEL_POINTS:
		var pt := _world_to_full(pt_info.pos, sz)
		var unlocked := is_fast_travel_unlocked(String(pt_info.id))
		var col := Color(1.0, 0.85, 0.25) if unlocked else Color(0.35, 0.75, 0.95, 0.7)
		_full_map_canvas.draw_rect(Rect2(pt - Vector2(5, 5), Vector2(10, 10)), col)

	# Chests
	for c in get_tree().get_nodes_in_group("treasure_chests"):
		if c is Node3D and not bool(c.get("is_opened")):
			var pt := _world_to_full((c as Node3D).global_position, sz)
			_full_map_canvas.draw_rect(Rect2(pt - Vector2(3, 3), Vector2(6, 6)), Color(1.0, 0.9, 0.2))

	# NPCs
	for n in get_tree().get_nodes_in_group("npcs"):
		if n is Node3D:
			var pt := _world_to_full((n as Node3D).global_position, sz)
			_full_map_canvas.draw_circle(pt, 4.5, Color(0.3, 0.95, 0.45))

	# Enemies
	for e in get_tree().get_nodes_in_group("enemies"):
		if e is Node3D:
			var pt := _world_to_full((e as Node3D).global_position, sz)
			_full_map_canvas.draw_circle(pt, 4.0, Color(0.95, 0.25, 0.25))

	# Boychibor
	var horse := get_tree().get_first_node_in_group("horses") as Node3D
	if horse != null:
		var hpt := _world_to_full(horse.global_position, sz)
		_full_map_canvas.draw_circle(hpt, 5.5, Color(0.88, 0.56, 0.24))

	# Player
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player != null:
		var ppt := _world_to_full(player.global_position, sz)
		_full_map_canvas.draw_circle(ppt, 6.5, Color(1.0, 0.90, 0.25))
		_full_map_canvas.draw_arc(ppt, 9.0, 0, TAU, 16, Color(1.0, 1.0, 1.0, 0.9), 1.5)
