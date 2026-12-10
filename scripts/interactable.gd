extends Node2D

var prompt_text := ""
var shape_color := Color.WHITE
var sides := 3
var handler := Callable()

var _prompt: Label


func _ready() -> void:
	add_to_group("interactable")
	var visual := Polygon2D.new()
	var pts := PackedVector2Array()
	for i in sides:
		var a := TAU * float(i) / float(sides) - PI / 2.0
		pts.append(Vector2(cos(a), sin(a)) * 26.0)
	visual.polygon = pts
	visual.color = shape_color
	add_child(visual)

	_prompt = Label.new()
	_prompt.text = prompt_text
	_prompt.position = Vector2(-90, -70)
	_prompt.add_theme_font_size_override("font_size", 15)
	_prompt.visible = false
	add_child(_prompt)

	var area := Area2D.new()
	var collider := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 90.0
	collider.shape = circle
	area.add_child(collider)
	add_child(area)
	area.body_entered.connect(_on_body_entered)
	area.body_exited.connect(_on_body_exited)


func _on_body_entered(body: Node) -> void:
	if body.is_in_group("player"):
		_prompt.visible = true


func _on_body_exited(body: Node) -> void:
	if body.is_in_group("player"):
		_prompt.visible = false


func interact(_player: Node) -> void:
	if handler.is_valid():
		handler.call()
