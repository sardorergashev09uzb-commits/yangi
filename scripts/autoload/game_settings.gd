extends Node
## Global o'yin sozlamalari va qiyinlik darajalari:
## - OSON (Story): kamroq zarar oladi, ko'proq zarar yetkazadi
## - ODDIY (Normal): dostonning standart muvozanati
## - ALP (Hard): dushmanlar shafqatsiz, yuqori zarar, kamroq xato kechiriladi

enum Difficulty { EASY, NORMAL, HARD }

signal difficulty_changed(level: Difficulty)

var difficulty: Difficulty = Difficulty.NORMAL:
	set(val):
		if difficulty != val:
			difficulty = val
			difficulty_changed.emit(difficulty)

const NAMES := {
	Difficulty.EASY: "Oson (Sayr)",
	Difficulty.NORMAL: "Oddiy (Doston)",
	Difficulty.HARD: "Alp (Sinov)"
}

# Multiplikatorlar: [dushman zarari, dushman salomatligi, o'yinchi zarari]
const MULTIPLIERS := {
	Difficulty.EASY:   {"enemy_dmg": 0.65, "enemy_hp": 0.8,  "player_dmg": 1.25},
	Difficulty.NORMAL: {"enemy_dmg": 1.0,  "enemy_hp": 1.0,  "player_dmg": 1.0},
	Difficulty.HARD:   {"enemy_dmg": 1.45, "enemy_hp": 1.25, "player_dmg": 0.9},
}


var ng_plus_level: int = 0


func get_mult(key: String) -> float:
	var base: float = MULTIPLIERS[difficulty].get(key, 1.0)
	if ng_plus_level > 0:
		if key == "enemy_hp":
			base *= 1.0 + 0.50 * float(ng_plus_level)
		elif key == "enemy_dmg":
			base *= 1.0 + 0.35 * float(ng_plus_level)
	return base


func get_difficulty_name() -> String:
	return NAMES.get(difficulty, "Oddiy")


enum GraphicsQuality { LOW, MEDIUM, HIGH }

signal graphics_quality_changed(quality: GraphicsQuality)

var graphics_quality: GraphicsQuality = GraphicsQuality.HIGH
var show_fps: bool = false

const QUALITY_NAMES := {
	GraphicsQuality.LOW: "Past (Tezkor)",
	GraphicsQuality.MEDIUM: "O'rta",
	GraphicsQuality.HIGH: "Yuqori (Ultra)",
}


func get_quality_name() -> String:
	return QUALITY_NAMES.get(graphics_quality, "Yuqori")


func cycle_graphics_quality() -> GraphicsQuality:
	match graphics_quality:
		GraphicsQuality.HIGH:
			graphics_quality = GraphicsQuality.MEDIUM
		GraphicsQuality.MEDIUM:
			graphics_quality = GraphicsQuality.LOW
		GraphicsQuality.LOW:
			graphics_quality = GraphicsQuality.HIGH
	apply_graphics_quality()
	graphics_quality_changed.emit(graphics_quality)
	return graphics_quality


func apply_graphics_quality() -> void:
	var vp := get_viewport()
	if vp == null:
		return
	match graphics_quality:
		GraphicsQuality.LOW:
			vp.msaa_3d = Viewport.MSAA_DISABLED
			vp.scaling_3d_scale = 0.75
		GraphicsQuality.MEDIUM:
			vp.msaa_3d = Viewport.MSAA_2X
			vp.scaling_3d_scale = 0.90
		GraphicsQuality.HIGH:
			vp.msaa_3d = Viewport.MSAA_4X
			vp.scaling_3d_scale = 1.0


func cycle_difficulty() -> Difficulty:
	match difficulty:
		Difficulty.EASY:
			difficulty = Difficulty.NORMAL
		Difficulty.NORMAL:
			difficulty = Difficulty.HARD
		Difficulty.HARD:
			difficulty = Difficulty.EASY
	return difficulty
