extends Node
## Headless sinov: godot --headless --path . res://tests/models_3d_test.tscn
## Barcha 20 ta 3D .glb modelining ModelLoader orqali muvaffaqiyatli yuklanishini tekshiradi.

const EXPECTED_MODELS := [
	"hero/alpomish_hero",
	"hero/alpomish_sword",
	"hero/alpomish_shield",
	"hero/alpomish_bow",
	"creatures/boychibor_horse",
	"creatures/camel",
	"creatures/sheep",
	"enemies/kalmyk_warrior",
	"enemies/bandit_chief",
	"enemies/steppe_giant",
	"enemies/allied_warrior",
	"enemies/boss_surxayil",
	"enemies/boss_dragon",
	"enemies/boss_shaman",
	"enemies/boss_colossus",
	"npcs/npc_villager",
	"world/yurt",
	"world/ancient_balbal",
	"world/treasure_chest",
	"world/siege_catapult",
]


func _ready() -> void:
	for model_name in EXPECTED_MODELS:
		var inst := ModelLoader.instantiate_model(model_name)
		_check(inst != null, "3D model yuklanmadi: %s" % model_name)
		var mesh := ModelLoader.find_first_mesh(inst)
		_check(mesh != null, "3D modelda MeshInstance3D topilmadi: %s" % model_name)
		add_child(inst)

	print("3D MODELS: BARCHA %d TA GLB 3D MODEL MUVAFFAQIYATLI YUKLANDI!" % EXPECTED_MODELS.size())
	get_tree().quit(0)


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
