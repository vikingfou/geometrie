extends Control

@onready var continue_button: Button = %ContinueButton
@onready var new_button: Button = %NewButton


func _ready() -> void:
	continue_button.visible = GameState.has_save()
	continue_button.pressed.connect(_on_continue)
	new_button.pressed.connect(_on_new)


func _on_continue() -> void:
	get_tree().change_scene_to_file("res://scenes/open_world.tscn")


func _on_new() -> void:
	GameState.reset_run()
	get_tree().change_scene_to_file("res://scenes/open_world.tscn")
