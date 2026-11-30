class_name BossUltontoz
extends CharacterBody3D
## 14-Bosqich: Yakuniy Boss — ULTONTOZ (Boysun Taxti Bosqinchisi, 3 bosqichli yakuniy duel).
## 1-bosqich: Saroy qo'riqchilari bilan qilich dueli
## 2-bosqich: Zaharli nayza bilan tezkor yugurish va zarba to'lqini
## 3-bosqich: Bosqinchi g'azabi — qizil aura va qo'sh zarba

signal ultontoz_defeated()

const EnemyScript = preload("res://scripts/enemies/enemy.gd")
const VictoryCelebrationScript = preload("res://scripts/ui/victory_celebration.gd")

enum State { DORMANT, CHASE, ATTACK, DASH, DEAD }

@export var max_health := 600.0
var health := 600.0
var phase := 1
var state := State.DORMANT

var _player: CharacterBody3D
var _visual_root: Node3D
var _label: Label3D
var _attack_cd := 0.0
var _dash_cd := 4.0
var _guards_spawned := false


func _ready() -> void:
	health = max_health
	add_to_group("ultontoz_boss")
	add_to_group("enemies")
	add_to_group("hurtable")
	collision_layer = 1 << 2
	collision_mask = 1 | (1 << 1)
	_build_visuals()


func _build_visuals() -> void:
	_visual_root = Node3D.new()
	add_child(_visual_root)

	var glb := ModelLoader.instantiate_model("enemies/boss_ultontoz")
	if glb != null:
		glb.name = "BossUltontozGLB"
		glb.scale = Vector3(1.22, 1.22, 1.22)
		_visual_root.add_child(glb)
	else:
		var mi := MeshInstance3D.new()
		var cap := CapsuleMesh.new()
		cap.radius = 0.55
		cap.height = 2.6
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.55, 0.10, 0.14)
		cap.material = mat
		mi.mesh = cap
		mi.position.y = 1.3
		_visual_root.add_child(mi)

	var col := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.6
	shape.height = 2.6
	col.shape = shape
	col.position.y = 1.3
	add_child(col)

	_label = Label3D.new()
	_label.position.y = 3.5
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label.font_size = 44
	add_child(_label)
	_update_label()


func awaken() -> void:
	if state != State.DORMANT:
		return
	state = State.CHASE
	FX.shockwave_ring(global_position + Vector3.UP * 0.2, 9.0, Color(0.2, 0.95, 0.35), 0.6)
	Audio.play_boss_slam()
	if not _guards_spawned:
		_guards_spawned = true
		_spawn_palace_guards()
	_update_label()


func _spawn_palace_guards() -> void:
	for side in [-1.0, 1.0]:
		var guard := EnemyScript.new()
		guard.kind = EnemyScript.Kind.SWORD
		guard.position = global_position + Vector3(side * 4.5, 0.0, 2.5)
		get_parent().add_child(guard)


func _physics_process(delta: float) -> void:
	if state == State.DEAD or state == State.DORMANT:
		return

	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as CharacterBody3D
		if _player == null:
			return

	if not is_on_floor():
		velocity.y -= 20.0 * delta

	var to_p := _player.global_position - global_position
	var flat_dir := Vector3(to_p.x, 0.0, to_p.z)
	var dist := flat_dir.length()
	if dist > 0.1:
		var dir := flat_dir / dist
		rotation.y = lerp_angle(rotation.y, atan2(-dir.x, -dir.z), 8.0 * delta)

		_attack_cd = maxf(_attack_cd - delta, 0.0)
		_dash_cd = maxf(_dash_cd - delta, 0.0)

		var move_spd := 4.8 + float(phase - 1) * 1.1
		if dist > 3.2:
			velocity.x = dir.x * move_spd
			velocity.z = dir.z * move_spd
		else:
			velocity.x = 0.0
			velocity.z = 0.0
			if _attack_cd <= 0.0:
				_perform_attack()

		if phase >= 2 and _dash_cd <= 0.0 and dist > 5.0 and dist < 18.0:
			_dash_cd = 5.5 if phase == 2 else 3.8
			velocity.x = dir.x * 18.0
			velocity.z = dir.z * 18.0
			FX.shockwave_ring(global_position + Vector3.UP * 0.2, 6.0, Color(0.2, 0.9, 0.35), 0.45)
			Audio.play_boss_slam()

	move_and_slide()


func _perform_attack() -> void:
	_attack_cd = 1.6 if phase < 3 else 1.1
	Audio.play_sword_swing()
	if _player and global_position.distance_to(_player.global_position) < 3.8:
		var dmg := (22.0 + float(phase - 1) * 8.0) * GameSettings.get_mult("enemy_dmg")
		if _player.has_method("take_damage"):
			_player.take_damage(dmg, global_position)
		FX.impact_burst(_player.global_position + Vector3.UP * 1.0, Color(0.25, 0.95, 0.35), 14)


func take_damage(amount: float, _from: Vector3 = Vector3.ZERO) -> void:
	if state == State.DEAD:
		return
	if state == State.DORMANT:
		awaken()

	health = maxf(health - amount, 0.0)
	FX.popup(global_position + Vector3.UP * 3.0, amount, Color(1.0, 0.45, 0.2))
	Audio.play_hit()

	var pct := health / max_health
	if pct <= 0.33 and phase < 3:
		phase = 3
		FX.shockwave_ring(global_position + Vector3.UP * 0.3, 12.0, Color(0.95, 0.15, 0.15), 0.6)
		Audio.play_boss_slam()
	elif pct <= 0.66 and phase < 2:
		phase = 2
		FX.shockwave_ring(global_position + Vector3.UP * 0.3, 10.0, Color(0.2, 0.95, 0.35), 0.55)
		Audio.play_boss_slam()

	_update_label()
	if health <= 0.0:
		_die()


func _die() -> void:
	state = State.DEAD
	velocity = Vector3.ZERO
	Audio.play_victory()
	FX.shockwave_ring(global_position + Vector3.UP * 0.3, 16.0, Color(1.0, 0.85, 0.25), 0.9)
	FX.impact_burst(global_position + Vector3.UP * 1.5, Color(1.0, 0.88, 0.3), 36)

	var prog = get_tree().get_first_node_in_group("progression")
	if prog and prog.has_method("add_xp"):
		prog.add_xp(500)
	var player = get_tree().get_first_node_in_group("player")
	if player and player.has_method("add_gold"):
		player.add_gold(300)

	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs:
		if qs.has_method("complete_quest"):
			qs.complete_quest("ultontoz_finale")
		if qs.has_signal("banner_requested"):
			qs.banner_requested.emit(
				"ULTONTOZ MAG'LUB BO'LDI! — BOYSUN TO'YI!",
				"Alpomish va Barchinoy qayta uchrashdi! Qo'ng'irot yurti ozod!"
			)

	# Boysun Yakuniy To'y Tantanasi (Victory Celebration)
	var celebration := VictoryCelebrationScript.new()
	get_tree().current_scene.add_child(celebration)
	if celebration.has_method("show_victory"):
		celebration.show_victory()

	ultontoz_defeated.emit()
	visible = false
	set_physics_process(false)


func _update_label() -> void:
	if _label == null:
		return
	var pct := clampf(health / max_health, 0.0, 1.0)
	var filled := int(round(pct * 16.0))
	var bar := "█".repeat(filled) + "░".repeat(16 - filled)
	_label.text = "👑 ULTONTOZ [BOSQICH %d]\n[%s] %d/%d HP" % [phase, bar, int(ceil(health)), int(max_health)]
	_label.modulate = Color(1.0, 0.35, 0.25) if phase == 3 else Color(1.0, 0.82, 0.28)
