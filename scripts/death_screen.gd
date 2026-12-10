extends Control

@onready var summary: Label = %Summary
@onready var respawn_button: Button = %RespawnButton


func _ready() -> void:
	summary.text = "Vies consommées : %d\nLe paiement d'une nouvelle vie (10 EUR) est simulé dans ce prototype." % (GameState.run_count + 1)
	respawn_button.pressed.connect(_on_respawn)


func _on_respawn() -> void:
	GameState.reset_run()
	get_tree().change_scene_to_file("res://scenes/open_world.tscn")
