class_name WeatherSystem
extends Node3D
## 13-Bosqich: Dinamik Ob-havo Tizimi (Quyoshli Dasht, Shamol, Yomg'ir/Chaqmoq, Sahro Qum Bo'roni).

signal weather_changed(new_weather: int, weather_name: String)

enum Weather { CLEAR, WINDY, RAIN, SANDSTORM }

const WEATHER_NAMES := {
	Weather.CLEAR: "Ochiq Quyoshli Dasht",
	Weather.WINDY: "Boysun Shamoli",
	Weather.RAIN: "Dasht Yomg'iri va Momaqaldiroq",
	Weather.SANDSTORM: "Qoraqum Qum Bo'roni",
}

@export var auto_cycle := true
@export var cycle_interval := 95.0

var current_weather: int = Weather.CLEAR
var _cycle_timer := 0.0
var _lightning_timer := 4.5
var _wind_sfx_timer := 6.0
var _lightning_flash := 0.0

var _rain_particles: CPUParticles3D
var _sand_particles: CPUParticles3D
var _lightning_light: DirectionalLight3D


func _ready() -> void:
	add_to_group("weather_system")
	_build_particles()
	_build_lightning()
	set_weather(Weather.CLEAR, true)


func _build_particles() -> void:
	# 1. Yomg'ir tomchilari (Rain streaks)
	_rain_particles = CPUParticles3D.new()
	_rain_particles.name = "RainParticles"
	_rain_particles.amount = 180
	_rain_particles.lifetime = 0.85
	_rain_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_rain_particles.emission_box_extents = Vector3(24.0, 1.0, 24.0)
	_rain_particles.direction = Vector3(-0.15, -1.0, 0.05)
	_rain_particles.spread = 4.0
	_rain_particles.initial_velocity_min = 20.0
	_rain_particles.initial_velocity_max = 26.0
	_rain_particles.gravity = Vector3(0, -9.8, 0)

	var rmesh := BoxMesh.new()
	rmesh.size = Vector3(0.03, 0.65, 0.03)
	var rmat := StandardMaterial3D.new()
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.albedo_color = Color(0.75, 0.85, 1.0, 0.55)
	rmesh.material = rmat
	_rain_particles.mesh = rmesh
	_rain_particles.emitting = false
	add_child(_rain_particles)

	# 2. Qum bo'roni zarrachalari (Desert Sandstorm)
	_sand_particles = CPUParticles3D.new()
	_sand_particles.name = "SandParticles"
	_sand_particles.amount = 160
	_sand_particles.lifetime = 1.6
	_sand_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_sand_particles.emission_box_extents = Vector3(26.0, 6.0, 26.0)
	_sand_particles.direction = Vector3(1.0, -0.1, 0.35)
	_sand_particles.spread = 18.0
	_sand_particles.initial_velocity_min = 12.0
	_sand_particles.initial_velocity_max = 18.0
	_sand_particles.gravity = Vector3(0, -0.5, 0)

	var smesh := BoxMesh.new()
	smesh.size = Vector3(0.18, 0.10, 0.18)
	var smat := StandardMaterial3D.new()
	smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.albedo_color = Color(0.88, 0.68, 0.38, 0.48)
	smesh.material = smat
	_sand_particles.mesh = smesh
	_sand_particles.emitting = false
	add_child(_sand_particles)


func _build_lightning() -> void:
	_lightning_light = DirectionalLight3D.new()
	_lightning_light.name = "LightningFlash"
	_lightning_light.light_color = Color(0.82, 0.90, 1.0)
	_lightning_light.light_energy = 0.0
	_lightning_light.rotation_degrees = Vector3(-55.0, 25.0, 0.0)
	add_child(_lightning_light)


func set_weather(w: int, silent: bool = false) -> void:
	current_weather = w
	_rain_particles.emitting = (w == Weather.RAIN)
	_sand_particles.emitting = (w == Weather.SANDSTORM or w == Weather.WINDY)
	if w == Weather.WINDY:
		_sand_particles.amount = 60
	elif w == Weather.SANDSTORM:
		_sand_particles.amount = 160

	_apply_environment_mood()
	var wname := String(WEATHER_NAMES.get(w, "Ochiq Dasht"))
	weather_changed.emit(w, wname)

	if not silent and (w == Weather.RAIN or w == Weather.SANDSTORM):
		var qs = get_tree().get_first_node_in_group("quest_system")
		if qs and qs.has_signal("banner_requested"):
			qs.banner_requested.emit("OB-HAVO O'ZGARDI", wname)


func _apply_environment_mood() -> void:
	var dnc := get_tree().get_first_node_in_group("day_night_cycle")
	if dnc == null or dnc.get("env") == null:
		return
	var env: Environment = dnc.env
	match current_weather:
		Weather.CLEAR:
			env.fog_density = 0.0022
		Weather.WINDY:
			env.fog_density = 0.0038
		Weather.RAIN:
			env.fog_density = 0.0085
			env.fog_light_color = Color(0.32, 0.38, 0.46)
		Weather.SANDSTORM:
			env.fog_density = 0.0145
			env.fog_light_color = Color(0.78, 0.56, 0.30)


func _process(delta: float) -> void:
	# Zarrachalarni o'yinchi atrofida olib yurish
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player != null and is_instance_valid(player):
		_rain_particles.global_position = player.global_position + Vector3(0, 16.0, 0)
		_sand_particles.global_position = player.global_position + Vector3(-8.0, 4.0, 0)

	# Chaqmoq nuri so'nishi
	if _lightning_flash > 0.0:
		_lightning_flash = maxf(_lightning_flash - delta * 5.0, 0.0)
		_lightning_light.light_energy = _lightning_flash * 3.2

	if current_weather == Weather.RAIN:
		_lightning_timer -= delta
		if _lightning_timer <= 0.0:
			_lightning_timer = randf_range(7.0, 15.0)
			_lightning_flash = 1.0
			if Audio.has_method("play_thunder"):
				Audio.play_thunder()

	if current_weather == Weather.SANDSTORM or current_weather == Weather.WINDY:
		_wind_sfx_timer -= delta
		if _wind_sfx_timer <= 0.0:
			_wind_sfx_timer = randf_range(6.0, 11.0)
			if Audio.has_method("play_wind_gust"):
				Audio.play_wind_gust()

	if auto_cycle:
		_cycle_timer += delta
		if _cycle_timer >= cycle_interval:
			_cycle_timer = 0.0
			var in_desert := player != null and (player.global_position.x > 42.0 or player.global_position.x < -55.0) and player.global_position.z > 30.0
			if in_desert:
				set_weather(Weather.SANDSTORM if current_weather != Weather.SANDSTORM else Weather.WINDY)
			else:
				var choices := [Weather.CLEAR, Weather.WINDY, Weather.RAIN]
				set_weather(choices[randi() % choices.size()])
