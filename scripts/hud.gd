extends CanvasLayer

@onready var info: Label = $Info
@onready var hint: Label = $Hint


func _ready() -> void:
	GameState.stats_changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	var title := "  |  TITRE OBTENU" if GameState.has_title else ""
	var murderer := "  |  MEURTRIER" if GameState.is_murderer else ""
	info.text = "Vies supplémentaires : %d  |  ATQ %d  |  DEF %d (parade %d%%)  |  Éclats : %d%s%s" % [
		GameState.spare_lives,
		GameState.attack,
		GameState.defense,
		int(GameState.block_chance() * 100.0),
		GameState.shards,
		title,
		murderer,
	]
