extends CharacterBody2D

signal died(enemy: Node)

@export var max_hp := 3
@export var speed := 120.0
@export var contact_range := 44.0
@export var shards_value := 10
@export var is_murderer := false
@export var is_boss := false
@export var label_text := ""

var hp: int
var hit_cooldown := 0.0

@onready var shape: Polygon2D = $Shape


func _ready() -> void:
	add_to_group("enemies")
	hp = max_hp
	if is_murderer:
		shape.color = Color(0.9, 0.1, 0.1)
	elif is_boss:
		shape.color = Color(0.85, 0.15, 0.6)
	if label_text != "":
		var label := Label.new()
		label.text = label_text
		label.position = Vector2(-60, -52)
		label.add_theme_font_size_override("font_size", 14)
		add_child(label)


func _physics_process(delta: float) -> void:
	hit_cooldown = maxf(hit_cooldown - delta, 0.0)
	var player: Node2D = get_tree().get_first_node_in_group("player")
	if player == null:
		return
	var to_player: Vector2 = player.global_position - global_position
	if to_player.length() > 24.0:
		velocity = to_player.normalized() * speed
		move_and_slide()
	if to_player.length() < contact_range and hit_cooldown <= 0.0:
		hit_cooldown = 1.0
		player.take_hit()


func take_damage(amount: int) -> void:
	hp -= amount
	if hp <= 0:
		_die()
		return
	_flash()


func _flash() -> void:
	shape.modulate = Color(3.0, 3.0, 3.0)
	var tween := create_tween()
	tween.tween_property(shape, "modulate", Color.WHITE, 0.15)


func _die() -> void:
	GameState.gain_shards(shards_value)
	if is_murderer:
		GameState.gain_spare_life()
	GameState.register_kill(is_boss)
	died.emit(self)
	queue_free()
