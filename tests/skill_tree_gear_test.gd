extends Node
## Headless sinov: godot --headless --path . res://tests/skill_tree_gear_test.tscn
## 12-Bosqich: 3 yo'nalishli Mahorat Daraxti [K], 2-darajali shartlar va 3D Qurol/Zirh Evolyutsiyasi.

var main: Node
var player: Player
var prog: Progression
var skill_menu: SkillTreeMenu


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _frames(8)

	player = main.get_node("Player") as Player
	prog = get_tree().get_first_node_in_group("progression") as Progression
	skill_menu = get_tree().get_first_node_in_group("skill_tree_menu") as SkillTreeMenu

	_check(player != null, "player topilmadi")
	_check(prog != null, "progression topilmadi")
	_check(skill_menu != null, "SkillTreeMenu topilmadi")
	_check(InputMap.has_action("skill_tree"), "skill_tree [K] tugmasi ro'yxatdan o'tmagan")

	# 1. Skill Tree ochish / yopish
	skill_menu.open_menu()
	_check(skill_menu.is_open, "SkillTreeMenu ochilmadi")
	skill_menu.close_menu()
	_check(not skill_menu.is_open, "SkillTreeMenu yopilmadi")

	# 2. Tier-2 shart (prerequisite) tekshiruvi: avval sword_mastery kerak
	prog.skill_points = 5
	_check(not prog.can_unlock("riposte_counter"), "Tier-2 mahorat Tier-1 siz ochilmasligi kerak")
	_check(prog.unlock_skill("sword_mastery"), "sword_mastery ochilmadi")
	_check(prog.can_unlock("riposte_counter"), "sword_mastery dan keyin riposte_counter ochilishi kerak")
	_check(prog.unlock_skill("riposte_counter"), "riposte_counter ochilmadi")

	# Afsonaviy Quyosh Qalqoni 3D modeli taqilganini tekshirish
	_check(player._shield.get_node_or_null("AlpomishShieldLegendGLB") != null, "Afsonaviy Quyosh Qalqoni 3D modeli yuklanmadi")

	# 3. 3D Qilich va Oltin Sovut evolyutsiyasi
	player.upgrade_sword()
	_check(player.weapon.get_node_or_null("AlpomishSwordGoldGLB") != null, "Oltin Alp Qilichi 3D modeli yuklanmadi")

	player.upgrade_armor()
	_check(player.model.get_node_or_null("AlpomishCrownArmorGLB") != null, "Afsonaviy Oltin Sovut 3D modeli yuklanmadi")

	# 4. Save/Load yangi Tier-2 mahoratlarni saqlashini tekshirish
	var saved := SaveGame.collect_state()
	prog.unlocked_skills["riposte_counter"] = false
	SaveGame.apply_state(saved)
	_check(prog.unlocked_skills["riposte_counter"] == true, "SaveGame Tier-2 mahoratni tiklamadi")

	print("SKILL TREE & 3D GEAR (12-BOSQICH): BARCHA TESTLAR MUVAFFAQIYATLI O'TDI!")
	get_tree().quit(0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
