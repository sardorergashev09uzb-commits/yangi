extends Node
## Headless sinov: godot --headless --path . res://tests/ultontoz_finale_test.tscn
## 14-Bosqich: 14 Botmon Parli Yoy Sinovi, Ultontoz 3-bosqichli yakuniy bossi va Boysun To'yi.

var main: Node
var player: Player
var bow_trial: BowTrialShrine
var ultontoz: BossUltontoz


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _frames(8)

	player = main.get_node("Player") as Player
	bow_trial = get_tree().get_first_node_in_group("bow_trial") as BowTrialShrine
	ultontoz = get_tree().get_first_node_in_group("ultontoz_boss") as BossUltontoz

	_check(player != null, "player topilmadi")
	_check(bow_trial != null, "BowTrialShrine sahnada topilmadi")
	_check(ultontoz != null, "BossUltontoz sahnada topilmadi")
	_check(ultontoz.state == BossUltontoz.State.DORMANT, "Ultontoz boshida DORMANT bo'lishi kerak")

	# 1. 14 Botmon Yoy Sinovi (3 marta tortish -> 100%)
	bow_trial.pull_bow(40.0)
	_check(not bow_trial.is_completed, "40% da sinov tugamasligi kerak")
	bow_trial.pull_bow(40.0)
	bow_trial.pull_bow(30.0)
	_check(bow_trial.is_completed, "100% da 14 botmon yoy sinovi tugamadi")
	_check(ultontoz.state == BossUltontoz.State.CHASE, "Yoy sinovidan keyin Ultontoz uyg'onmadi")

	# 2. Ultontoz 3-bosqichli jang sinovi (1 -> 2 -> 3 -> DEAD)
	ultontoz.take_damage(220.0, player.global_position)
	_check(ultontoz.phase == 2, "Ultontoz 2-bosqichga o'tmadi")
	ultontoz.take_damage(200.0, player.global_position)
	_check(ultontoz.phase == 3, "Ultontoz 3-bosqichga o'tmadi")
	ultontoz.take_damage(250.0, player.global_position)
	_check(ultontoz.state == BossUltontoz.State.DEAD, "Ultontoz o'lmadi")

	var qs = get_tree().get_first_node_in_group("quest_system")
	_check(qs != null and qs.is_quest_completed("ultontoz_finale"), "ultontoz_finale kvesti yakunlanmadi")

	print("ULTONTOZ FINALE (14-BOSQICH): 14 BOTMON YOY VA ULTONTOZ TESTLARI MUVAFFAQIYATLI O'TDI!")
	get_tree().quit(0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
