extends Node


func watch(bubble: Node) -> void:
	bubble.tree_exited.connect(
		func():
			if bubble.is_queued_for_deletion():
				spawn_bubble()
	)


func spawn_bubble() -> void:
	pass
