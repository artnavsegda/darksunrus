extends Node

func _ready() -> void:
	print("WORLD SMOKE START: loading navigation prototype")
	var world: Node = preload("res://world.tscn").instantiate()
	add_child(world)
	await get_tree().process_frame
	print("WORLD SMOKE OK: navigation built")
	await get_tree().create_timer(8.0).timeout
	get_tree().quit()
