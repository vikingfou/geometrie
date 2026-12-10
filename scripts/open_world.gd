extends Node2D

const DUNGEON_SCENE := "res://scenes/dungeon.tscn"

var _ui_layer: CanvasLayer


func _ready() -> void:
	_build()
	_ui_layer = CanvasLayer.new()
	add_child(_ui_layer)


func _build() -> void:
	LevelBuilder.make_ground(self, Rect2(0, 0, 2000, 1400), Color(0.12, 0.16, 0.13))
	LevelBuilder.make_wall(self, Rect2(0, 0, 2000, 40))
	LevelBuilder.make_wall(self, Rect2(0, 1360, 2000, 40))
	LevelBuilder.make_wall(self, Rect2(0, 0, 40, 1400))
	LevelBuilder.make_wall(self, Rect2(1960, 0, 40, 1400))

	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	for i in 14:
		var pos := Vector2(rng.randf_range(150.0, 1850.0), rng.randf_range(150.0, 1250.0))
		var size := rng.randf_range(20.0, 60.0)
		var rot := rng.randf_range(0.0, TAU)
		var sides: int = [3, 4, 6][rng.randi() % 3]
		var color := Color(0.2, 0.35, 0.28, 0.7)
		LevelBuilder.make_decoration(self, pos, size, rot, color, sides)

	LevelBuilder.spawn_player(self, Vector2(200, 700))
	LevelBuilder.make_interactable(
		self, Vector2(500, 400), "PNJ — E", Color(0.7, 0.4, 1.0), 3, _on_npc_interact
	)
	LevelBuilder.make_interactable(
		self, Vector2(800, 300), "FORGE — E", Color(1.0, 0.8, 0.2), 4, _on_station_interact
	)
	LevelBuilder.make_portal(self, Vector2(1850, 700), DUNGEON_SCENE, "DONJON")


func _on_npc_interact() -> void:
	if GameState.quest_done:
		_show_message("PNJ : Le donjon n'a plus de secret pour toi. Le niveau 120 t'attend, porteur du titre.")
	elif GameState.has_title:
		_show_message("PNJ : Tu portes le titre. Un seul adversaire peut te détrôner : le prochain qui te battra.")
	else:
		_show_message("PNJ : Élimine %d ennemis dans le donjon. Récompense : %d éclats. Progression : %d/%d" % [
			GameState.QUEST_TARGET, GameState.QUEST_REWARD,
			mini(GameState.dungeon_kills, GameState.QUEST_TARGET), GameState.QUEST_TARGET,
		])


func _on_station_interact() -> void:
	if GameState.buy_upgrade():
		_show_message("FORGE : Amélioration ! ATQ +3, DEF +1.")
	else:
		_show_message("FORGE : Pas assez d'éclats (%d requis)." % GameState.UPGRADE_COST)


func _show_message(text: String) -> void:
	for child in _ui_layer.get_children():
		child.queue_free()
	var label := Label.new()
	label.text = text
	label.position = Vector2(340, 60)
	label.add_theme_font_size_override("font_size", 22)
	label.modulate = Color(1, 1, 1, 0.95)
	_ui_layer.add_child(label)
	var tween := create_tween()
	tween.tween_interval(3.0)
	tween.tween_property(label, "modulate:a", 0.0, 0.5)
	tween.tween_callback(label.queue_free)
