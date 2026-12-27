# Physics, input and rendering

## Contents

- Physics engine
- Movement
- Interpolation
- Layers
- Input
- Renderer
- UI scaling

## Physics engine

State the 3D engine in `project.godot`, because `DEFAULT` is Godot Physics:

```ini
[physics]

3d/physics_engine="Jolt Physics"
common/physics_interpolation=true
```

Changing it late changes how everything feels. Decide at the start.

## Movement

- Move bodies in `_physics_process()` only. `CharacterBody3D` uses `velocity` and
  `move_and_slide()`, which already applies the time step: do not multiply `velocity` by `delta`.
  Do multiply accelerations and gravity.
- Never set the position of a `RigidBody3D` each frame. Apply forces, or use
  `_integrate_forces()`.
- `Area3D` overlap lists update once per physics step. After spawning or moving one, wait for the
  next `physics_frame` before reading them, or query the space directly.

```gdscript
extends CharacterBody3D

@export var speed: float = 5.0
@export var acceleration: float = 40.0
@export var jump_speed: float = 4.5

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= _gravity * delta
	elif Input.is_action_just_pressed(&"jump"):
		velocity.y = jump_speed
	var input := Input.get_vector(&"left", &"right", &"forward", &"back")
	var target := basis * Vector3(input.x, 0.0, input.y) * speed
	velocity.x = move_toward(velocity.x, target.x, acceleration * delta)
	velocity.z = move_toward(velocity.z, target.z, acceleration * delta)
	move_and_slide()
```

## Interpolation

Without `common/physics_interpolation`, motion stutters when the display and the physics rate
differ. With it on:

- Move things in `_physics_process()`. Movement in `_process()` fights the interpolation.
- Call `reset_physics_interpolation()` after a teleport, or the object streaks across the screen.
- A camera that follows a body runs in `_process()`, reads
  `target.get_global_transform_interpolated()`, and has its own interpolation turned off.

## Layers

Name the layers under `[layer_names]`. A body's **layer** is what it is, its **mask** is what it
looks for. In code, use `set_collision_layer_value(2, true)`: it counts from 1 as the editor does,
while the raw property is a bit field.

## Input

- Use actions, never key codes, in game code. Bind keys by physical position, so WASD works on
  other keyboard layouts.
- `Input.is_action_just_pressed()` is correct in both `_process()` and `_physics_process()`.
- Handle game input that the UI may consume in `_unhandled_input()`, and mark it with
  `get_viewport().set_input_as_handled()`.
- Actions written into `project.godot` by hand are long and easy to get wrong. Registering them in
  code is shorter, can be tested, and is the base for rebinding:

```gdscript
extends Node

const KEYS: Dictionary[StringName, Key] = {
	&"left": KEY_A, &"right": KEY_D, &"forward": KEY_W, &"back": KEY_S, &"jump": KEY_SPACE,
}


func _enter_tree() -> void:
	for action: StringName in KEYS:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		var event := InputEventKey.new()
		event.physical_keycode = KEYS[action]
		InputMap.action_add_event(action, event)
```

Make that node an autoload. The editor does not list actions added this way.

## Renderer

| Renderer | For | Limits |
|---|---|---|
| Forward+ | Desktop and console | Needs Vulkan, Direct3D 12 or Metal |
| Mobile | Phones, light desktop games | Fewer lights per object and fewer effects |
| Compatibility | Web, old hardware | OpenGL; no volumetric fog, SDFGI, SSR or compute shaders |

- Web builds always use Compatibility and phones default to Mobile, whatever the desktop setting.
  A look tuned in Forward+ changes there. Take a `gd.py shot --renderer gl_compatibility` early.
- Shaders compile on first use and can cause a hitch. Show each new effect once behind a loading
  screen.
- Set `application/run/max_fps` or keep V-Sync on, so that a menu does not run the GPU at full load.

## UI scaling

- `window/stretch/mode` is `disabled` by default, so the UI keeps its pixel size on every screen.
  Use `canvas_items` with aspect `expand` for most games, and `viewport` for pixel art.
- Lay out with containers and anchors. Do not set `position` on a child of a container; the
  container overwrites it.
- Set `mouse_filter` to Ignore on full-screen decorative controls, or they swallow clicks.
- Every screen must work with a gamepad: call `grab_focus()` on one control when it opens.
