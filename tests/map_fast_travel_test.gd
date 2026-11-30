extends Node
## Headless sinov: godot --headless --path . res://tests/map_fast_travel_test.tscn
## 11-Bosqich: Dunyo Xaritasi [M], Minimap, Fog of War va Tosh Balbal Fast Travel sinovi.

var main: Node
var player: Player
var horse: Horse
var world_map: WorldMap


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _frames(8)

	player = main.get_node("Player") as Player
	horse = get_tree().get_first_node_in_group("horses") as Horse
	world_map = get_tree().get_first_node_in_group("world_map") as WorldMap

	_check(player != null, "player topilmadi")
	_check(world_map != null, "WorldMap sahnada topilmadi")
	_check(InputMap.has_action("world_map"), "world_map tugmasi [M] ro'yxatdan o'tmagan")

	# 1. Xarita ochish va yopish
	world_map.open_map()
	_check(world_map.is_open, "Xarita ochilmadi")
	world_map.close_map()
	_check(not world_map.is_open, "Xarita yopilmadi")

	# 2. Fog of War — yangi hudud kashf etilishi
	_check(world_map.discovered_regions.has("boysun_ovuli"), "Boysun Ovuli boshidan ochiq bo'lishi kerak")
	_check(not world_map.discovered_regions.has("qora_ajdaho_uyasi"), "Ajdaho uyasi hali kashf etilmagan bo'lishi kerak")
	var newly := world_map.discover_region("qora_ajdaho_uyasi")
	_check(newly and world_map.discovered_regions.has("qora_ajdaho_uyasi"), "Yangi hudud kashf etilmadi")

	# 3. Qulflangan Tosh Balbalga Fast Travel rad etilishi
	_check(not world_map.is_fast_travel_unlocked("balbal_north"), "Shimoliy Balbal hali qulflangan bo'lishi kerak")
	_check(not world_map.fast_travel_to("balbal_north"), "Qulflangan balbalga fast travel o'tib ketdi")

	# 4. Tosh Balbal bilan suhbatlashgandan so'ng Fast Travel ishlashi
	var qs = get_tree().get_first_node_in_group("quest_system")
	_check(qs != null, "quest_system topilmadi")
	qs.communed_balbals.append("balbal_north")
	_check(world_map.is_fast_travel_unlocked("balbal_north"), "Suhbatlashilgan Balbal ochilmadi")

	var ok := world_map.fast_travel_to("balbal_north")
	_check(ok, "Fast travel muvaffaqiyatsiz tugadi")
	_check(player.global_position.distance_to(Vector3(-25.0, 0.55, -71.0)) < 2.0, "O'yinchi Shimoliy Balbalga ko'chmadi")
	if horse != null:
		_check(horse.global_position.distance_to(player.global_position) < 6.0, "Boychibor ham yaqiniga ko'chmadi")

	# 5. Save/Load discovered_regions tekshiruvi
	var saved := SaveGame.collect_state()
	_check(saved.has("discovered_regions"), "SaveGame discovered_regions saqlamadi")
	world_map.discovered_regions.clear()
	SaveGame.apply_state(saved)
	_check(world_map.discovered_regions.has("qora_ajdaho_uyasi"), "SaveGame discovered_regions tiklamadi")

	print("MAP & FAST TRAVEL (11-BOSQICH): BARCHA TESTLAR MUVAFFAQIYATLI O'TDI!")
	get_tree().quit(0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
