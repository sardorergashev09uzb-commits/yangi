class_name FPSOverlay
extends CanvasLayer
## 16-Bosqich: FPS va Grafika Sifati ko'rsatkichi ([F3] FPS yoqish/o'chirish, [F4] Grafika sifati).

var _label: Label
var _accum := 0.0


func _ready() -> void:
	layer = 20
	add_to_group("fps_overlay")

	_label = Label.new()
	_label.position = Vector2(14, 10)
	_label.add_theme_font_size_override("font_size", 13)
	_label.add_theme_color_override("font_color", Color(0.55, 1.0, 0.65))
	_label.visible = GameSettings.show_fps
	add_child(_label)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_F3:
			GameSettings.show_fps = not GameSettings.show_fps
			_label.visible = GameSettings.show_fps
		elif event.keycode == KEY_F4:
			GameSettings.cycle_graphics_quality()
			var qs = get_tree().get_first_node_in_group("quest_system")
			if qs and qs.has_signal("banner_requested"):
				qs.banner_requested.emit("GRAFIKA SIFATI", GameSettings.get_quality_name())


func _process(delta: float) -> void:
	if not _label.visible:
		return
	_accum += delta
	if _accum >= 0.25:
		_accum = 0.0
		var fps := Engine.get_frames_per_second()
		_label.text = "FPS: %d  |  Sifat: %s  [F4]  |  NG+%d" % [
			fps, GameSettings.get_quality_name(), GameSettings.ng_plus_level
		]
