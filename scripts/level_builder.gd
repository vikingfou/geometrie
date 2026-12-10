class_name LevelBuilder


static func make_wall(parent: Node2D, rect: Rect2, color := Color(0.25, 0.27, 0.35)) -> void:
	var body := StaticBody2D.new()
	body.position = rect.get_center()
	var shape := RectangleShape2D.new()
	shape.size = rect.size
	var collider := CollisionShape2D.new()
	collider.shape = shape
	body.add_child(collider)
	var visual := Polygon2D.new()
	var hw := rect.size.x / 2.0
	var hh := rect.size.y / 2.0
	visual.polygon = PackedVector2Array([
		Vector2(-hw, -hh), Vector2(hw, -hh), Vector2(hw, hh), Vector2(-hw, hh),
	])
	visual.color = color
	body.add_child(visual)
	parent.add_child(body)


static func make_ground(parent: Node2D, rect: Rect2, color: Color) -> void:
	var ground := Polygon2D.new()
	ground.position = rect.get_center()
	var hw := rect.size.x / 2.0
	var hh := rect.size.y / 2.0
	ground.polygon = PackedVector2Array([
		Vector2(-hw, -hh), Vector2(hw, -hh), Vector2(hw, hh), Vector2(-hw, hh),
	])
	ground.color = color
	parent.add_child(ground)


static func make_decoration(parent: Node2D, pos: Vector2, size: float, rotation: float, color: Color, sides: int) -> void:
	var visual := Polygon2D.new()
	var pts := PackedVector2Array()
	for i in sides:
		var a := TAU * float(i) / float(sides)
		pts.append(Vector2(cos(a), sin(a)) * size)
	visual.polygon = pts
	visual.position = pos
	visual.rotation = rotation
	visual.color = color
	parent.add_child(visual)


static func make_portal(parent: Node2D, pos: Vector2, target_scene: String, label_text: String) -> void:
	var area := Area2D.new()
	area.position = pos
	var collider := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 40.0
	collider.shape = circle
	area.add_child(collider)
	var visual := Polygon2D.new()
	var pts := PackedVector2Array()
	for i in 8:
		var a := TAU * float(i) / 8.0
		pts.append(Vector2(cos(a), sin(a)) * 34.0)
	visual.polygon = pts
	visual.color = Color(0.6, 0.3, 1.0, 0.85)
	area.add_child(visual)
	var label := Label.new()
	label.text = label_text
	label.position = Vector2(-50, -76)
	label.add_theme_font_size_override("font_size", 18)
	area.add_child(label)
	area.body_entered.connect(func(body: Node) -> void:
		if body.is_in_group("player"):
			body.get_tree().change_scene_to_file(target_scene)
	)
	parent.add_child(area)


static func make_interactable(parent: Node2D, pos: Vector2, prompt: String, color: Color, sides: int, handler: Callable) -> void:
	var node: Node2D = load("res://scripts/interactable.gd").new()
	node.prompt_text = prompt
	node.shape_color = color
	node.sides = sides
	node.handler = handler
	node.position = pos
	parent.add_child(node)


static func spawn_player(parent: Node2D, pos: Vector2) -> Node2D:
	var scene: PackedScene = load("res://scenes/player.tscn")
	var player := scene.instantiate()
	player.position = pos
	parent.add_child(player)
	return player


static func spawn_enemy(parent: Node2D, pos: Vector2, params: Dictionary) -> Node:
	var enemy: Node = load("res://scenes/enemy.tscn").instantiate()
	for key: String in params:
		enemy.set(key, params[key])
	enemy.position = pos
	parent.add_child(enemy)
	return enemy
