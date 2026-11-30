class_name BowTrialShrine
extends StaticBody3D
## 14-Bosqich: Alpomishning 14 Botmon Parli Yoy Sinovi (Boysun To'y Maydoni).
## O'yinchi [E] tugmasini bosib ulkan 14 botmonli yoyni 100% ga tortishi va nishonni urishi kerak.

signal trial_completed()

var is_completed := false
var draw_progress := 0.0 # 0.0 .. 100.0

var _bow_display: Node3D
var _target_ring: MeshInstance3D
var _prompt: Label3D


func _ready() -> void:
	add_to_group("bow_trial")
	collision_layer = 1
	collision_mask = 0
	_build_shrine()
	_build_prompt()


func _build_shrine() -> void:
	# Tosh poydevor
	var ped := MeshInstance3D.new()
	var pbox := BoxMesh.new()
	pbox.size = Vector3(1.8, 0.9, 1.4)
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(0.45, 0.42, 0.36)
	pmat.roughness = 0.9
	pbox.material = pmat
	ped.mesh = pbox
	ped.position.y = 0.45
	add_child(ped)

	# 14 Botmonli Parli Yoy 3D modeli (2x katta)
	_bow_display = ModelLoader.instantiate_model("hero/alpomish_bow")
	if _bow_display == null:
		_bow_display = Node3D.new()
	_bow_display.position = Vector3(0, 1.55, 0)
	_bow_display.scale = Vector3(2.0, 2.0, 2.0)
	_bow_display.rotation_degrees.z = 90.0
	add_child(_bow_display)

	# Uzoqdagi tilla tanga nishon (22m uzoqlikda)
	_target_ring = MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = 0.55
	torus.outer_radius = 0.85
	var tmat := StandardMaterial3D.new()
	tmat.albedo_color = Color(1.0, 0.82, 0.2)
	tmat.metallic = 0.92
	tmat.emission_enabled = true
	tmat.emission = Color(1.0, 0.78, 0.15)
	tmat.emission_energy_multiplier = 1.6
	torus.material = tmat
	_target_ring.mesh = torus
	_target_ring.position = Vector3(0, 2.6, -22.0)
	_target_ring.rotation_degrees.x = 90.0
	add_child(_target_ring)

	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.8, 1.2, 1.4)
	col.shape = shape
	col.position.y = 0.6
	add_child(col)


func _build_prompt() -> void:
	_prompt = Label3D.new()
	_prompt.text = "🏹 14 BOTMON PARLI YOY SINOVI\n[ E ] - Yoyni Tortish (0%)"
	_prompt.font_size = 38
	_prompt.position = Vector3(0, 2.6, 0)
	_prompt.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt.no_depth_test = true
	_prompt.modulate = Color(1.0, 0.88, 0.30)
	add_child(_prompt)


func _process(delta: float) -> void:
	if _bow_display:
		_bow_display.rotation_degrees.y += delta * 25.0

	if is_completed:
		return

	# Vaqt o'tishi bilan tortish kuchi asta pasayadi (real kuch sinovi)
	if draw_progress > 0.0:
		draw_progress = maxf(draw_progress - delta * 12.0, 0.0)
		_update_prompt()

	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		return
	var dist := global_position.distance_to(player.global_position)
	_prompt.visible = dist < 8.0
	if dist < 4.5 and Input.is_action_just_pressed("talk"):
		pull_bow(34.0)


func pull_bow(power: float = 34.0) -> bool:
	if is_completed:
		return true
	draw_progress = clampf(draw_progress + power, 0.0, 100.0)
	Audio.play_bow_draw()
	FX.sparks(global_position + Vector3(0, 1.6, 0), Vector3.UP, Color(1.0, 0.85, 0.25), 10)
	_update_prompt()
	if draw_progress >= 100.0:
		complete_trial()
		return true
	return false


func complete_trial() -> void:
	if is_completed:
		return
	is_completed = true
	draw_progress = 100.0
	_prompt.text = "🏹 14 BOTMON YOY TORTILDI! ✓\n(Boysun xalqi Alpomishni tanidi!)"
	_prompt.modulate = Color(0.35, 1.0, 0.45)

	Audio.play_victory()
	FX.shockwave_ring(global_position + Vector3.UP * 0.3, 12.0, Color(1.0, 0.85, 0.25), 0.7)
	FX.impact_burst(global_position + Vector3(0, 2.6, -22.0), Color(1.0, 0.9, 0.2), 28)

	var prog = get_tree().get_first_node_in_group("progression")
	if prog and prog.has_method("add_xp"):
		prog.add_xp(150)
	var player = get_tree().get_first_node_in_group("player")
	if player and player.has_method("add_gold"):
		player.add_gold(120)

	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit(
			"14 BOTMON YOY TORTILDI!",
			"Alpomish o'zini tanitdi! Ultontoz saroy maydonida jangga chiqdi!"
		)

	# Ultontozni uyg'otish
	var ultontoz = get_tree().get_first_node_in_group("ultontoz_boss")
	if ultontoz and ultontoz.has_method("awaken"):
		ultontoz.awaken()

	trial_completed.emit()


func _update_prompt() -> void:
	if _prompt and not is_completed:
		_prompt.text = "🏹 14 BOTMON PARLI YOY SINOVI\n[ E ] - Yoyni Tortish (%d%%)" % int(draw_progress)
