extends Node
## 3D GLB Model Loader — res://assets/models/*.glb fayllarini yuklaydi va keshlaydi.
## Godot Editor import qilgan sahnani ham, import qilinmagan (headless/fresh clone) .glb fayllarini
## GLTFDocument orqali avtomatik yuklaydi.

const MODELS_DIR := "res://assets/models/"

var _packed_cache: Dictionary = {}
var _node_cache: Dictionary = {}


func instantiate_model(rel_name: String) -> Node3D:
	var path := rel_name
	if not path.begins_with("res://"):
		path = MODELS_DIR + rel_name
	if not path.ends_with(".glb"):
		path += ".glb"

	# 1. PackedScene keshdan olish
	if _packed_cache.has(path):
		var ps: PackedScene = _packed_cache[path]
		return ps.instantiate() as Node3D

	# 2. GLTFDocument template keshdan olish
	if _node_cache.has(path):
		var tmpl: Node3D = _node_cache[path]
		if is_instance_valid(tmpl):
			return tmpl.duplicate() as Node3D

	# 3. Godot Editor/Export tomonidan import qilingan PackedScene tekshiruvi
	if ResourceLoader.exists(path):
		var res := ResourceLoader.load(path)
		if res is PackedScene:
			_packed_cache[path] = res
			return (res as PackedScene).instantiate() as Node3D

	# 4. Runtime GLTFDocument fallback (fresh clone / headless testlar uchun ham ishlaydi)
	if not FileAccess.file_exists(path):
		return null

	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.is_empty():
		return null

	var gltf := GLTFDocument.new()
	var state := GLTFState.new()
	var err := gltf.append_from_buffer(bytes, "", state)
	if err != OK:
		push_warning("ModelLoader: GLB yuklashda xato (%s): %d" % [path, err])
		return null

	var generated := gltf.generate_scene(state)
	if generated is Node3D:
		_node_cache[path] = generated
		return (generated as Node3D).duplicate() as Node3D

	return null


func apply_tint(root: Node, color: Color, target_node_substring: String = "") -> void:
	if root == null:
		return
	if root is MeshInstance3D:
		var mi := root as MeshInstance3D
		if target_node_substring == "" or mi.name.to_lower().contains(target_node_substring.to_lower()):
			var mat := StandardMaterial3D.new()
			mat.albedo_color = color
			mat.roughness = 0.72
			mi.material_override = mat
	for child in root.get_children():
		apply_tint(child, color, target_node_substring)


func find_first_mesh(root: Node) -> MeshInstance3D:
	if root == null:
		return null
	if root is MeshInstance3D:
		return root as MeshInstance3D
	for child in root.get_children():
		var found := find_first_mesh(child)
		if found != null:
			return found
	return null


func find_animation_player(root: Node) -> AnimationPlayer:
	if root == null:
		return null
	if root is AnimationPlayer:
		return root as AnimationPlayer
	for child in root.get_children():
		var found := find_animation_player(child)
		if found != null:
			return found
	return null


const ANIM_ALIASES := {
	"Idle": ["Idle", "Idle_2", "Idle_B", "Eating"],
	"Run": ["Running_A", "Run", "Gallop", "Walking_A", "Walk"],
	"Walk": ["Walking_A", "Walk", "Running_A"],
	"Gallop": ["Gallop", "Running_A", "Walk"],
	"Jump": ["Gallop_Jump", "Jump_Full_Short", "Jump_Start"],
	"Attack": ["1H_Melee_Attack_Slice_Diagonal", "1H_Melee_Attack_Chop", "Attack_Headbutt"],
	"Block": ["Blocking", "Block"],
	"Death": ["Death_A", "Death"],
	"Spin": ["Spin"],
}


func play_animation(root: Node, anim_name: String, loop: bool = true) -> void:
	var ap := find_animation_player(root)
	if ap == null:
		return
	var chosen := ""
	if ap.has_animation(anim_name):
		chosen = anim_name
	elif ANIM_ALIASES.has(anim_name):
		for cand in ANIM_ALIASES[anim_name]:
			if ap.has_animation(cand):
				chosen = cand
				break
	if chosen == "":
		return
	var anim := ap.get_animation(chosen)
	if anim != null:
		anim.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	if ap.current_animation != chosen:
		ap.play(chosen)


func _exit_tree() -> void:
	for k in _node_cache:
		var n: Node = _node_cache[k]
		if is_instance_valid(n):
			n.queue_free()
	_node_cache.clear()
	_packed_cache.clear()
