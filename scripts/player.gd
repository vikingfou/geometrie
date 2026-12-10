extends CharacterBody2D

const SPEED := 320.0
const ATTACK_RANGE := 90.0
const ATTACK_ARC_DEG := 70.0
const ATTACK_COOLDOWN := 0.45
const INVULN_TIME := 0.8

var cooldown := 0.0
var invuln := 0.0
var facing := Vector2.RIGHT

@onready var shape: Polygon2D = $Shape


func _ready() -> void:
	add_to_group("player")
	_update_color()
	GameState.stats_changed.connect(_update_color)


func _exit_tree() -> void:
	if GameState.stats_changed.is_connected(_update_color):
		GameState.stats_changed.disconnect(_update_color)


func _update_color() -> void:
	shape.color = Color(1.0, 0.25, 0.25) if GameState.is_murderer else Color(0.35, 0.7, 1.0)


func _physics_process(delta: float) -> void:
	cooldown = maxf(cooldown - delta, 0.0)
	if invuln > 0.0:
		invuln = maxf(invuln - delta, 0.0)
	shape.visible = invuln <= 0.0 or fmod(invuln, 0.2) > 0.1

	var dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	velocity = dir * SPEED
	move_and_slide()
	if dir.length_squared() > 0.0:
		facing = dir.normalized()

	if Input.is_action_just_pressed("attack") and cooldown <= 0.0:
		_attack()
	if Input.is_action_just_pressed("interact"):
		get_tree().call_group("interactable", "interact", self)


func _attack() -> void:
	cooldown = ATTACK_COOLDOWN
	_attack_fx()
	for enemy in get_tree().get_nodes_in_group("enemies"):
		var to_enemy: Vector2 = enemy.global_position - global_position
		if to_enemy.length() > ATTACK_RANGE:
			continue
		if absf(rad_to_deg(facing.angle_to(to_enemy))) > ATTACK_ARC_DEG:
			continue
		enemy.take_damage(GameState.attack)


func _attack_fx() -> void:
	var fx := Polygon2D.new()
	var pts := PackedVector2Array([Vector2.ZERO])
	for i in 9:
		var a := deg_to_rad(-40.0 + 80.0 * float(i) / 8.0)
		pts.append(Vector2(cos(a), sin(a)) * ATTACK_RANGE * 0.8)
	fx.polygon = pts
	fx.color = Color(1, 1, 1, 0.55)
	fx.rotation = facing.angle()
	add_child(fx)
	var tween := create_tween()
	tween.tween_property(fx, "modulate:a", 0.0, 0.15)
	tween.tween_callback(fx.queue_free)


func take_hit() -> void:
	if invuln > 0.0:
		return
	if randf() < GameState.block_chance():
		invuln = 0.5
		_spawn_float_text("PARADE !", Color(1.0, 0.9, 0.3))
		return
	if GameState.consume_spare_life():
		invuln = INVULN_TIME
		_spawn_float_text("VIE PERDUE", Color(1.0, 0.5, 0.2))
		return
	die()


func die() -> void:
	GameState.save_game()
	get_tree().change_scene_to_file("res://scenes/death_screen.tscn")


func _spawn_float_text(text: String, color: Color) -> void:
	var label := Label.new()
	label.text = text
	label.position = Vector2(-40, -60)
	label.add_theme_font_size_override("font_size", 18)
	label.modulate = color
	add_child(label)
	var tween := create_tween()
	tween.tween_property(label, "position:y", -110.0, 0.7)
	tween.parallel().tween_property(label, "modulate:a", 0.0, 0.7)
	tween.tween_callback(label.queue_free)
