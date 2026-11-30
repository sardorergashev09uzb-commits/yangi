extends Node
## Headless sinov: godot --headless --path . res://tests/weather_audio_test.tscn
## 13-Bosqich: Dinamik Ob-havo Tizimi (Yomg'ir/Qum Bo'roni) va Milliy Dinamik Audio sinovi.

var main: Node
var player: Player
var weather: WeatherSystem


func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _frames(8)

	player = main.get_node("Player") as Player
	weather = get_tree().get_first_node_in_group("weather_system") as WeatherSystem

	_check(player != null, "player topilmadi")
	_check(weather != null, "WeatherSystem sahnada topilmadi")

	# 1. Ob-havo almashinuvi (Yomg'ir va Qum Bo'roni)
	weather.set_weather(WeatherSystem.Weather.RAIN, true)
	_check(weather.current_weather == WeatherSystem.Weather.RAIN, "Yomg'ir holatiga o'tmadi")
	_check(weather._rain_particles.emitting, "Yomg'ir zarrachalari yoqilmadi")

	weather.set_weather(WeatherSystem.Weather.SANDSTORM, true)
	_check(weather.current_weather == WeatherSystem.Weather.SANDSTORM, "Qum bo'roni holatiga o'tmadi")
	_check(weather._sand_particles.emitting, "Qum bo'roni zarrachalari yoqilmadi")
	_check(not weather._rain_particles.emitting, "Qum bo'ronida yomg'ir o'chishi kerak")

	weather.set_weather(WeatherSystem.Weather.CLEAR, true)
	_check(not weather._rain_particles.emitting and not weather._sand_particles.emitting, "Ochiq havoda zarrachalar o'chmadi")

	# 2. Milliy Nay, Surnay, Momaqaldiroq va Shamol audio oqimlari
	for sname in ["nay_d4", "nay_a4", "surnay_g4", "surnay_d5", "thunder", "wind_gust"]:
		_check(Audio._streams.has(sname), "Audio stream topilmadi: %s" % sname)
	Audio.play_thunder()
	Audio.play_wind_gust()

	# 3. Chorsu Bozori yaqinida BAZAAR musiqasiga o'tish
	Audio._combat_cooldown = 0.0
	player.global_position = Vector3(28.0, 0.2, 8.0)
	Audio._process(0.05)
	_check(Audio.current_music_state == Audio.MusicState.BAZAAR, "Chorsu bozorida BAZAAR musiqasiga o'tmadi")

	print("WEATHER & NATIONAL AUDIO (13-BOSQICH): BARCHA TESTLAR MUVAFFAQIYATLI O'TDI!")
	get_tree().quit(0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(cond: bool, msg: String) -> void:
	if not cond:
		push_error("FAIL: " + msg)
		get_tree().quit(1)
