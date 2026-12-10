extends Node2D

const OPEN_WORLD_SCENE := "res://scenes/open_world.tscn"

var _ui_layer: CanvasLayer
var _boss: Node
var _boss_spawned := false
var _victory := false


func _ready() -> void:
	_build()
	_ui_layer = CanvasLayer.new()
	add_child(_ui_layer)


func _process(_delta: float) -> void:
	if _boss_spawned and not _victory and not is_instance_valid(_boss):
		_victory = true
		_show_victory()


func _build() -> void:
	LevelBuilder.make_ground(self, Rect2(0, 0, 1600, 1000), Color(0.1, 0.08, 0.14))
	LevelBuilder.make_wall(self, Rect2(0, 0, 1600, 40), Color(0.3, 0.15, 0.4))
	LevelBuilder.make_wall(self, Rect2(0, 960, 1600, 40), Color(0.3, 0.15, 0.4))
	LevelBuilder.make_wall(self, Rect2(0, 0, 40, 1000), Color(0.3, 0.15, 0.4))
	LevelBuilder.make_wall(self, Rect2(1560, 0, 40, 1000), Color(0.3, 0.15, 0.4))
	LevelBuilder.make_wall(self, Rect2(400, 200, 60, 320), Color(0.3, 0.15, 0.4))
	LevelBuilder.make_wall(self, Rect2(880, 520, 320, 60), Color(0.3, 0.15, 0.4))

	LevelBuilder.make_decoration(self, Vector2(1300, 280), 120.0, 0.0, Color(0.5, 0.1, 0.3, 0.35), 6)

	LevelBuilder.spawn_player(self, Vector2(140, 500))
	LevelBuilder.make_portal(self, Vector2(110, 120), OPEN_WORLD_SCENE, "FUIR")

	LevelBuilder.spawn_enemy(self, Vector2(700, 300), {
		"max_hp": 3, "speed": 120.0, "shards_value": 10, "label_text": "",
	})
	LevelBuilder.spawn_enemy(self, Vector2(900, 720), {
		"max_hp": 4, "speed": 135.0, "shards_value": 12, "label_text": "",
	})
	LevelBuilder.spawn_enemy(self, Vector2(1150, 420), {
		"max_hp": 4, "speed": 140.0, "shards_value": 12, "label_text": "",
	})
	LevelBuilder.spawn_enemy(self, Vector2(1250, 800), {
		"max_hp": 8, "speed": 165.0, "shards_value": 60,
		"is_murderer": true, "label_text": "MEURTRIER",
	})

	_boss = LevelBuilder.spawn_enemy(self, Vector2(1380, 220), {
		"max_hp": 40, "speed": 95.0, "shards_value": 250,
		"contact_range": 70.0, "is_boss": true, "label_text": "BOSS — DÉTENTEUR DU TITRE",
	})
	_boss_spawned = true


func _show_victory() -> void:
	GameState.save_game()
	for child in _ui_layer.get_children():
		child.queue_free()
	var label := Label.new()
	label.text = "BOSS VAINCU — TITRE OBTENU\nRetourne par le portail pour continuer ton aventure."
	label.position = Vector2(440, 60)
	label.add_theme_font_size_override("font_size", 26)
	label.modulate = Color(1.0, 0.85, 0.3)
	_ui_layer.add_child(label)
