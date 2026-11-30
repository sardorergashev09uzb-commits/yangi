class_name EndgameArena
extends Node3D
## 15-Bosqich: Qayta O'ynash (Replayability) — Boysun 10-To'lqinli Kurash Arenasi, Boss Rush va New Game+.

signal wave_started(wave: int)
signal wave_cleared(wave: int, score: int)
signal survival_completed(total_score: int)
signal boss_rush_started()
signal boss_rush_completed(elapsed_sec: float)
signal new_game_plus_started(ng_level: int)

const EnemyScript = preload("res://scripts/enemies/enemy.gd")

const MAX_WAVES := 10
const BOSS_RUSH_ORDER := ["bandit_chief", "surxayil", "shaman", "colossus", "dragon", "ultontoz"]

var survival_active := false
var current_wave := 0
var best_wave := 0
var score := 0
var _wave_enemies: Array[Node] = []

var boss_rush_active := false
var boss_rush_index := 0
var boss_rush_time := 0.0

var _prompt: Label3D


func _ready() -> void:
	add_to_group("endgame_arena")
	_build_monument()


func _build_monument() -> void:
	# Kurash maydoni bayrog'i va tosh ustuni
	var banner := ModelLoader.instantiate_model("world/camp_banner")
	if banner != null:
		banner.position = Vector3(0, 0, -4.0)
		ModelLoader.play_animation(banner, "Idle", true)
		add_child(banner)

	_prompt = Label3D.new()
	_prompt.text = "⚔ BOYSUN KURASH ARENASI\n10 To'lqin | Boss Rush | New Game+"
	_prompt.font_size = 38
	_prompt.position = Vector3(0, 3.2, -4.0)
	_prompt.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt.modulate = Color(1.0, 0.86, 0.30)
	add_child(_prompt)


func _process(delta: float) -> void:
	if boss_rush_active:
		boss_rush_time += delta

	if survival_active and not _wave_enemies.is_empty():
		var alive := 0
		for e in _wave_enemies:
			if e != null and is_instance_valid(e) and not e.is_queued_for_deletion():
				if e.get("health") == null or float(e.get("health")) > 0.0:
					alive += 1
		if alive == 0:
			complete_current_wave()


# ---------------------------------------------------------------------------
# 1. 10-To'lqinli Survival Arena
# ---------------------------------------------------------------------------

func start_survival_waves() -> void:
	survival_active = true
	current_wave = 0
	score = 0
	_spawn_next_wave()


func _spawn_next_wave() -> void:
	current_wave += 1
	_wave_enemies.clear()
	var count := mini(2 + current_wave, 8)
	for i in range(count):
		var ang := (TAU * float(i)) / float(count)
		var e := EnemyScript.new()
		e.kind = i % 3
		e.position = global_position + Vector3(cos(ang) * 9.0, 0.0, sin(ang) * 9.0)
		get_parent().add_child(e)
		_wave_enemies.append(e)

	wave_started.emit(current_wave)
	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit("ARENA: %d-TO'LQIN!" % current_wave, "%d ta dushman maydonga kirdi!" % count)


func complete_current_wave() -> void:
	if not survival_active:
		return
	for e in _wave_enemies:
		if e != null and is_instance_valid(e):
			e.queue_free()
	_wave_enemies.clear()

	score += current_wave * 100
	if current_wave > best_wave:
		best_wave = current_wave

	var player = get_tree().get_first_node_in_group("player")
	if player and player.has_method("add_gold"):
		player.add_gold(25 * current_wave)
	var prog = get_tree().get_first_node_in_group("progression")
	if prog and prog.has_method("add_xp"):
		prog.add_xp(40 * current_wave)

	wave_cleared.emit(current_wave, score)

	if current_wave >= MAX_WAVES:
		survival_active = false
		Achievements.unlock("arena_champion")
		Audio.play_victory()
		survival_completed.emit(score)
	else:
		_spawn_next_wave()


# ---------------------------------------------------------------------------
# 2. Boss Rush Rejimi
# ---------------------------------------------------------------------------

func start_boss_rush() -> void:
	boss_rush_active = true
	boss_rush_index = 0
	boss_rush_time = 0.0
	boss_rush_started.emit()
	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit("BOSS RUSH BOSHLANDI!", "6 ta afsonaviy bossga qarshi vaqtga bellashuv!")


func record_boss_rush_kill() -> bool:
	if not boss_rush_active:
		return false
	boss_rush_index += 1
	if boss_rush_index >= BOSS_RUSH_ORDER.size():
		boss_rush_active = false
		Achievements.unlock("boss_rush_king")
		Audio.play_victory()
		boss_rush_completed.emit(boss_rush_time)
		return true
	return false


# ---------------------------------------------------------------------------
# 3. Yangi O'yin+ (New Game+)
# ---------------------------------------------------------------------------

func start_new_game_plus() -> int:
	GameSettings.ng_plus_level += 1
	var ng := GameSettings.ng_plus_level

	# Kvestlarni yangi sayohat uchun qayta ochish (mahoratlar, oltin va 3D qurollar saqlanadi!)
	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.get("quests") != null:
		for qid in qs.quests.keys():
			qs.quests[qid].completed = false
			qs.quests[qid].progress = 0

	var player := get_tree().get_first_node_in_group("player") as CharacterBody3D
	if player != null:
		player.health = player.max_health
		player.stamina = player.max_stamina
		player.global_position = Vector3(0.0, 0.5, 0.0)

	Achievements.unlock("ng_plus_hero")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit(
			"YANGI O'YIN+ (NG+%d) BOSHLANDI!" % ng,
			"Mahorat va qurollaringiz saqlandi! Dushmanlar +%d%% kuchliroq!" % (ng * 50)
		)
	new_game_plus_started.emit(ng)
	return ng
