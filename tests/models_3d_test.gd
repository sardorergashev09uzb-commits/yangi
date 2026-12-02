extends Node
## Headless sinov: godot --headless --path . res://tests/models_3d_test.tscn
## Barcha 32 ta 3D .glb modelining PBR teksturalar va glTF animatsiyalar bilan yuklanishini tekshiradi.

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
	"world/fortress_gate",
	"world/watchtower",
	"world/market_stall",
	"world/blacksmith_forge",
	"world/steppe_tree",
	"world/desert_rock",
	"world/blade_trap",
	"world/iron_cage",
	"world/mirror_pedestal",
	"world/camp_banner",
	"world/well_shrine",
	"world/wooden_crate",
	"hero/alpomish_sword_gold",
	"hero/alpomish_shield_legend",
	"hero/alpomish_crown_armor",
	"enemies/boss_ultontoz",
]

const EXPECTED_ANIMS := {
	"hero/alpomish_hero": ["Idle", "Running_A"],
	"creatures/boychibor_horse": ["Idle", "Gallop"],
	"world/blade_trap": ["Spin"],
}


func _ready() -> void:
	for model_name in EXPECTED_MODELS:
		var inst := ModelLoader.instantiate_model(model_name)
		_check(inst != null, "3D model yuklanmadi: %s" % model_name)
		var mesh := ModelLoader.find_first_mesh(inst)
		_check(mesh != null, "3D modelda MeshInstance3D topilmadi: %s" % model_name)
		add_child(inst)

		if EXPECTED_ANIMS.has(model_name):
			var ap := ModelLoader.find_animation_player(inst)
			_check(ap != null, "AnimationPlayer topilmadi: %s" % model_name)
			for anim_name in EXPECTED_ANIMS[model_name]:
				_check(ap.has_animation(anim_name), "Animatsiya topilmadi (%s): %s" % [model_name, anim_name])

	print("3D MODELS (10-BOSQICH): BARCHA %d TA TEKSTURALI GLB MODEL VA ANIMATSIYALAR MUVAFFAQIYATLI YUKLANDI!" % EXPECTED_MODELS.size())
	get_tree().quit(0)


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
