extends Node


func test_damage_stops_at_zero() -> void:
	var health := Health.new(10)
	health.damage(25)
	assert(health.current == 0, "expected 0, got %d" % health.current)


func test_died_fires_once() -> void:
	var health := Health.new(5)
	var deaths: Array[int] = []
	health.died.connect(func() -> void: deaths.append(1))
	health.damage(5)
	health.damage(5)
	assert(deaths.size() == 1, "died fired %d times" % deaths.size())
