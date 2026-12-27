class_name Health
extends RefCounted
## Hit point rules. No nodes, so tests need no scene.

signal died

var current: int
var maximum: int


func _init(max_points: int) -> void:
	maximum = max_points
	current = max_points


func damage(amount: int) -> void:
	if current == 0 or amount <= 0:
		return
	current = maxi(current - amount, 0)
	if current == 0:
		died.emit()
