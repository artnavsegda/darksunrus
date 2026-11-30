extends Node

# Runs the prototype for a moment and quits, so MCP can capture its output.
func _ready() -> void:
	print("SMOKE START: loading prototype")
	var main: Node = preload("res://main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	print("SMOKE OK: prototype built")
	await get_tree().create_timer(8.0).timeout
	get_tree().quit()
