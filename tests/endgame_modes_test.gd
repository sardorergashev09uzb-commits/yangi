extends Node
## Headless sinov: godot --headless --path . res://tests/endgame_modes_test.tscn
## 15-Bosqich: 10-To'lqinli Survival Arena, Boss Rush, New Game+ va 15 ta Doston Yutuqlari.

var main: Node
var arena_mode: EndgameArena


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _frames(8)

	arena_mode = get_tree().get_first_node_in_group("endgame_arena") as EndgameArena
	_check(arena_mode != null, "EndgameArena sahnada topilmadi")
	_check(Achievements.get_total_count() == 15, "Yutuqlar soni 15 ta bo'lishi kerak")

	# 1. 10-to'lqinli Survival Arena sinovi
	arena_mode.start_survival_waves()
	_check(arena_mode.survival_active and arena_mode.current_wave == 1, "1-to'lqin boshlanmadi")
	for _w in range(EndgameArena.MAX_WAVES):
		arena_mode.complete_current_wave()
	_check(not arena_mode.survival_active, "10-to'lqin tugamadi")
	_check(arena_mode.best_wave == 10, "best_wave 10 bo'lishi kerak")
	_check(Achievements.is_unlocked("arena_champion"), "arena_champion yutug'i ochilmadi")

	# 2. Boss Rush sinovi (6 ta boss)
	arena_mode.start_boss_rush()
	_check(arena_mode.boss_rush_active, "Boss Rush boshlanmadi")
	for _b in range(EndgameArena.BOSS_RUSH_ORDER.size()):
		arena_mode.record_boss_rush_kill()
	_check(not arena_mode.boss_rush_active, "Boss Rush yakunlanmadi")
	_check(Achievements.is_unlocked("boss_rush_king"), "boss_rush_king yutug'i ochilmadi")

	# 3. New Game+ (+50% enemy HP scaling) va Save/Load sinovi
	GameSettings.ng_plus_level = 0
	var hp_mult_0 := GameSettings.get_mult("enemy_hp")
	var ng := arena_mode.start_new_game_plus()
	_check(ng == 1 and GameSettings.ng_plus_level == 1, "NG+ 1 ga oshmadi")
	_check(GameSettings.get_mult("enemy_hp") > hp_mult_0 * 1.45, "NG+ enemy_hp +50% oshmadi")
	_check(Achievements.is_unlocked("ng_plus_hero"), "ng_plus_hero yutug'i ochilmadi")

	var saved := SaveGame.collect_state()
	GameSettings.ng_plus_level = 0
	Achievements.unlocked.clear()
	SaveGame.apply_state(saved)
	_check(GameSettings.ng_plus_level == 1, "SaveGame ng_plus_level tiklamadi")
	_check(Achievements.is_unlocked("arena_champion"), "SaveGame achievements tiklamadi")

	print("ENDGAME MODES & ACHIEVEMENTS (15-BOSQICH): BARCHA TESTLAR MUVAFFAQIYATLI O'TDI!")
	get_tree().quit(0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
