extends Node

signal stats_changed

const SAVE_PATH := "user://savegame.json"
const UPGRADE_COST := 25
const QUEST_TARGET := 3
const QUEST_REWARD := 40

var spare_lives: int = 0
var attack: int = 10
var defense: int = 0
var shards: int = 0
var is_murderer: bool = false
var has_title: bool = false
var dungeon_kills: int = 0
var quest_done: bool = false
var run_count: int = 0


func _ready() -> void:
	load_game()


func block_chance() -> float:
	return minf(0.05 * defense, 0.6)


func gain_shards(amount: int) -> void:
	shards += amount
	stats_changed.emit()


func buy_upgrade() -> bool:
	if shards < UPGRADE_COST:
		return false
	shards -= UPGRADE_COST
	attack += 3
	defense += 1
	stats_changed.emit()
	save_game()
	return true


func gain_spare_life() -> void:
	spare_lives += 1
	stats_changed.emit()


func consume_spare_life() -> bool:
	if spare_lives > 0:
		spare_lives -= 1
		stats_changed.emit()
		return true
	return false


func become_murderer() -> void:
	is_murderer = true
	stats_changed.emit()


func register_kill(is_boss: bool) -> void:
	dungeon_kills += 1
	if is_boss:
		has_title = true
	if not quest_done and dungeon_kills >= QUEST_TARGET:
		quest_done = true
		shards += QUEST_REWARD
	stats_changed.emit()


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func reset_run() -> void:
	spare_lives = 0
	attack = 10
	defense = 0
	shards = 0
	is_murderer = false
	has_title = false
	dungeon_kills = 0
	quest_done = false
	run_count += 1
	stats_changed.emit()
	save_game()


func save_game() -> void:
	var data := {
		"spare_lives": spare_lives,
		"attack": attack,
		"defense": defense,
		"shards": shards,
		"is_murderer": is_murderer,
		"has_title": has_title,
		"dungeon_kills": dungeon_kills,
		"quest_done": quest_done,
		"run_count": run_count,
	}
	var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(data))


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if file == null:
		return
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	spare_lives = int(parsed.get("spare_lives", 0))
	attack = int(parsed.get("attack", 10))
	defense = int(parsed.get("defense", 0))
	shards = int(parsed.get("shards", 0))
	is_murderer = bool(parsed.get("is_murderer", false))
	has_title = bool(parsed.get("has_title", false))
	dungeon_kills = int(parsed.get("dungeon_kills", 0))
	quest_done = bool(parsed.get("quest_done", false))
	run_count = int(parsed.get("run_count", 0))
	stats_changed.emit()
