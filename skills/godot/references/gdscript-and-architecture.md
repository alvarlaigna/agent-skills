# GDScript and architecture

## Contents

- Rules without nodes
- Typing
- Signals
- Data as resources
- Autoloads
- Editing scenes as text
- Building scenes in code
- Await and freed objects
- Performance

## Rules without nodes

A rule that needs no scene goes into a `RefCounted` class. It runs in a headless test within
milliseconds, and the node that uses it stays small.

```gdscript
class_name Wallet
extends RefCounted

signal changed(coins: int)

var coins: int = 0


func spend(amount: int) -> bool:
	if amount < 0 or amount > coins:
		return false
	coins -= amount
	changed.emit(coins)
	return true
```

Pass time and randomness in. A rule that calls `Time` or the global `randi()` cannot be tested or
replayed. Give it a `RandomNumberGenerator` with a known `seed`.

## Typing

- Type every variable, parameter and return value, including `Array[Enemy]` and
  `Dictionary[StringName, int]`.
- `:=` infers the type and is fine when the right side makes it obvious.
- Raise the warnings `untyped_declaration`, `unsafe_method_access` and `unsafe_property_access` to
  at least 1 (warn) in `project.godot`. They are off by default.
- `as` returns `null` when the cast fails. Check the result.

## Signals

- Children signal up, parents call down. A child that reaches for `get_parent()` cannot be reused
  or tested alone.
- Connect in code with the typed form: `button.pressed.connect(_on_pressed)`. The compiler checks
  both names. Connections stored in a `.tscn` fail only at run time.
- A connection to a method of a freed object is removed by the engine. A connected lambda that
  captured a freed object is not, and it errors when it runs. Prefer methods.
- Pass data with the signal rather than having the receiver read it back.

## Data as resources

```gdscript
class_name EnemyStats
extends Resource

@export var max_health: int = 10
@export_range(0.0, 20.0, 0.1, "suffix:m/s") var speed: float = 3.0
@export var drops: Array[PackedScene] = []
```

- Save instances as `.tres` text and reference them with `@export var stats: EnemyStats`.
- Loaded resources are shared. Treat them as read-only at run time and keep changing state in the
  node or a rules class. Call `duplicate()` where a private copy is needed.
- Do not load `.tres` files from players or the network: a resource can carry a script, and loading
  it runs code. Use JSON or `FileAccess.store_var()` without objects for save games.

## Autoloads

An autoload is a global. Reasonable uses are scene changes, audio, save data and settings. Game
state that one level owns belongs in that level. Do not give an autoload the same `class_name` as
its global name; the two collide.

## Editing scenes as text

```ini
[gd_scene format=3]

[ext_resource type="Script" path="res://game/door.gd" id="1_door"]

[sub_resource type="BoxShape3D" id="BoxShape3D_1"]
size = Vector3(1, 2, 0.2)

[node name="Door" type="StaticBody3D"]
script = ExtResource("1_door")

[node name="Shape" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0)
shape = SubResource("BoxShape3D_1")
```

- Order matters: external resources, sub-resources, then nodes, with each parent above its children.
- The root node has no `parent`. Its direct children have `parent="."`, deeper ones a path from the
  root without the root's name: `parent="Body/Arm"`.
- IDs only need to be unique within the file. Leave out `uid=` in new files and let Godot add it.
  Never copy a `uid` from another file.
- `Transform3D` lists the three basis rows, then the origin.
- Run `gd.py check` after each edit. A scene with a broken reference still loads in part.

## Building scenes in code

For levels, test rooms and other generated content, keep the generator in the repo and re-run it.

```gdscript
extends SceneTree


func _initialize() -> void:
	var level := Node3D.new()
	level.name = "Level"
	for i in 5:
		var marker := Marker3D.new()
		marker.name = "Spawn%d" % i
		marker.position = Vector3(i * 2.0, 0.0, 0.0)
		level.add_child(marker)
		marker.owner = level  # Without an owner, pack() drops the node.
	var scene := PackedScene.new()
	var error := scene.pack(level)
	if error == OK:
		error = ResourceSaver.save(scene, "res://level_generated.tscn")
	level.free()
	quit(error)
```

Run it with `godot --headless --path . --script res://tools/build_level.gd`. When an instanced
scene is added, set `owner` on its root only, or its contents are copied into the new scene.

## Await and freed objects

- After any `await`, the node may have left the tree or been freed. Check `is_inside_tree()`, or
  stop the flow in `_exit_tree()`.
- `queue_free()` frees at the end of the frame. The object still answers until then; guard with
  `is_queued_for_deletion()` where a second hit in the same frame matters.
- A freed object is not `null`. Test references that may outlive their target with
  `is_instance_valid()`.
- `get_tree().create_timer()` keeps running after the node that made it is gone. Use a `Timer`
  child when it should stop with the node.

## Performance

- Profile first: the editor's profiler for scripts, the monitors for draw calls and physics.
- Cache node lookups with `@onready`. Do not call `get_node()` or `get_nodes_in_group()` per frame.
- Turn off callbacks that are not needed with `set_process(false)` and `set_physics_process(false)`.
- Use `MultiMeshInstance3D` for hundreds of the same mesh, and pool projectiles only after the
  profiler shows that spawning costs time.
- Heavy work goes to `WorkerThreadPool`. The scene tree is not thread-safe: return the data and
  apply it with `call_deferred()`.
