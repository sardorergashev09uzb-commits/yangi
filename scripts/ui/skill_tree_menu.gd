class_name SkillTreeMenu
extends CanvasLayer
## 12-Bosqich: 3 yo'nalishli Mahorat Daraxti [ K ] va 3D Qurol/Zirh Evolyutsiyasi ko'rsatkichi.

var is_open := false

var _overlay: Control
var _header_label: Label
var _gear_label: Label
var _columns: Dictionary = {} # branch_id -> VBoxContainer

const BRANCHES := [
	{"id": "combat", "title": "⚔ QILICHBOZLIK", "color": Color(0.95, 0.42, 0.28)},
	{"id": "archery", "title": "🏹 MERGANLIK", "color": Color(0.35, 0.85, 0.55)},
	{"id": "spirit", "title": "🦅 ALP RUHI & TULPOR", "color": Color(0.35, 0.78, 1.0)},
]


func _ready() -> void:
	layer = 13
	add_to_group("skill_tree_menu")
	_build_ui()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("skill_tree"):
		toggle_menu()
		get_viewport().set_input_as_handled()
	elif is_open and event.is_action_pressed("pause"):
		close_menu()
		get_viewport().set_input_as_handled()


func toggle_menu() -> void:
	if is_open:
		close_menu()
	else:
		open_menu()


func open_menu() -> void:
	is_open = true
	_overlay.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	refresh()


func close_menu() -> void:
	is_open = false
	_overlay.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build_ui() -> void:
	_overlay = Control.new()
	_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.visible = false
	add_child(_overlay)

	var dim := ColorRect.new()
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.03, 0.04, 0.07, 0.84)
	_overlay.add_child(dim)

	var frame := Panel.new()
	frame.anchor_left = 0.08
	frame.anchor_right = 0.92
	frame.anchor_top = 0.08
	frame.anchor_bottom = 0.92
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.09, 0.09, 0.12, 0.96)
	style.border_color = Color(0.90, 0.72, 0.24, 0.95)
	style.set_border_width_all(3)
	style.set_corner_radius_all(12)
	frame.add_theme_stylebox_override("panel", style)
	_overlay.add_child(frame)

	_header_label = Label.new()
	_header_label.position = Vector2(24, 16)
	_header_label.add_theme_font_size_override("font_size", 21)
	_header_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.36))
	frame.add_child(_header_label)

	var hbox := HBoxContainer.new()
	hbox.anchor_left = 0.03
	hbox.anchor_right = 0.97
	hbox.anchor_top = 0.13
	hbox.anchor_bottom = 0.84
	hbox.add_theme_constant_override("separation", 18)
	frame.add_child(hbox)

	for b in BRANCHES:
		var col_panel := Panel.new()
		col_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var cstyle := StyleBoxFlat.new()
		cstyle.bg_color = Color(0.12, 0.12, 0.16, 0.92)
		cstyle.border_color = b.color
		cstyle.set_border_width_all(2)
		cstyle.set_corner_radius_all(8)
		col_panel.add_theme_stylebox_override("panel", cstyle)
		hbox.add_child(col_panel)

		var vbox := VBoxContainer.new()
		vbox.anchor_left = 0.05
		vbox.anchor_right = 0.95
		vbox.anchor_top = 0.04
		vbox.anchor_bottom = 0.96
		vbox.add_theme_constant_override("separation", 10)
		col_panel.add_child(vbox)

		var btitle := Label.new()
		btitle.text = String(b.title)
		btitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		btitle.add_theme_font_size_override("font_size", 17)
		btitle.add_theme_color_override("font_color", b.color)
		vbox.add_child(btitle)

		var list_box := VBoxContainer.new()
		list_box.add_theme_constant_override("separation", 10)
		vbox.add_child(list_box)
		_columns[String(b.id)] = list_box

	_gear_label = Label.new()
	_gear_label.anchor_left = 0.03
	_gear_label.anchor_right = 0.97
	_gear_label.anchor_top = 0.87
	_gear_label.anchor_bottom = 0.96
	_gear_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_gear_label.add_theme_font_size_override("font_size", 15)
	_gear_label.add_theme_color_override("font_color", Color(0.75, 0.92, 1.0))
	frame.add_child(_gear_label)


func refresh() -> void:
	var prog = get_tree().get_first_node_in_group("progression")
	if prog == null:
		return

	_header_label.text = "MAHORAT DARAXTI [K]  —  Daraja: %d  |  XP: %d/%d  |  Mavjud ochko: %d" % [
		prog.level, prog.xp, prog.next_level_xp, prog.skill_points
	]

	for b_id in _columns.keys():
		var box: VBoxContainer = _columns[b_id]
		for child in box.get_children():
			child.queue_free()

		for skill_id in prog.skill_info.keys():
			var info: Dictionary = prog.skill_info[skill_id]
			if String(info.get("branch", "")) != b_id:
				continue
			var unlocked: bool = bool(prog.unlocked_skills.get(skill_id, false))
			var tier: int = int(info.get("tier", 1))
			var req: String = String(info.get("req", ""))

			var card := PanelContainer.new()
			var cstyle := StyleBoxFlat.new()
			cstyle.bg_color = Color(0.14, 0.26, 0.16, 0.95) if unlocked else Color(0.08, 0.09, 0.12, 0.95)
			cstyle.border_color = Color(0.35, 0.95, 0.45) if unlocked else Color(0.42, 0.42, 0.48)
			cstyle.set_border_width_all(1)
			cstyle.set_corner_radius_all(6)
			cstyle.set_content_margin_all(8)
			card.add_theme_stylebox_override("panel", cstyle)
			box.add_child(card)

			var cv := VBoxContainer.new()
			cv.add_theme_constant_override("separation", 4)
			card.add_child(cv)

			var name_lbl := Label.new()
			var prefix := "★ " if tier == 2 else "• "
			name_lbl.text = "%s%s" % [prefix, String(info.name)]
			name_lbl.add_theme_font_size_override("font_size", 14)
			name_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.35) if tier == 2 else Color(0.95, 0.95, 0.95))
			cv.add_child(name_lbl)

			var desc_lbl := Label.new()
			desc_lbl.text = String(info.desc)
			desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			desc_lbl.add_theme_font_size_override("font_size", 12)
			desc_lbl.add_theme_color_override("font_color", Color(0.78, 0.78, 0.82))
			cv.add_child(desc_lbl)

			var btn := Button.new()
			if unlocked:
				btn.text = "✓ OCHILGAN"
				btn.disabled = true
			elif req != "" and not prog.unlocked_skills.get(req, false):
				var req_name := String(prog.skill_info[req].name)
				btn.text = "🔒 Avval: %s" % req_name
				btn.disabled = true
			else:
				btn.text = "Ochish (%d ochko)" % int(info.get("cost", 1))
				btn.disabled = not prog.can_unlock(skill_id)
				var sid := String(skill_id)
				btn.pressed.connect(func() -> void:
					if prog.unlock_skill(sid):
						Audio.play_level_up()
						refresh()
				)
			cv.add_child(btn)

	# 3D Gear Evolution summary
	var player = get_tree().get_first_node_in_group("player")
	if player:
		var sw := "Oltin Alp Qilichi (3D)" if bool(player.get("is_steel_sword_equipped")) else "Oddiy Po'lat Qilich"
		var ar := "Afsonaviy Oltin Sovut (3D)" if bool(player.get("is_plate_armor_equipped")) else "Oddiy Boysun Sovuti"
		var sh := "Afsonaviy Quyosh Qalqoni (3D)" if bool(prog.unlocked_skills.get("riposte_counter", false)) else "Sayyor Qalqon"
		_gear_label.text = "3D ANJOMLAR:   ⚔ %s   |   🛡 %s   |   🔰 %s" % [sw, sh, ar]
