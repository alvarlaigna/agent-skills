# Testing, CLI and export

## Contents

- How Godot fails headless
- The test runner
- GUT and gdUnit4
- Screenshots
- Export
- CI
- MCP servers

## How Godot fails headless

Measured with Godot 4.8:

| Case | What happens |
|---|---|
| Script error during `--quit-after N` | Logged; exit code 0 |
| `--script` run that errors or breaks an `assert()` before `quit()` | Never exits |
| `--scene` with a missing script | Logged; runs on without it; exit code 0 |
| `--import` with a broken script or scene in the project | Nothing logged; exit code 0 |
| `--check-only` on a script that uses an autoload | Fails, although the script is correct |
| `--check-only` before the first import | Fails on `class_name` types |
| `--export-release` without export templates | Exit code 1 |
| `--export-release` with keys missing from the preset | Errors logged; may exit with 0 |

So every run needs a timeout and a log scan, which `scripts/gd.py` adds. Lines about leaked
instances at exit are not failures. The script ignores them.

## The test runner

`gd.py test` needs no add-on. A test is a `test_*` method in `res://tests/**/test_*.gd`:

```gdscript
extends Node


func test_body_falls() -> void:
	var body := RigidBody3D.new()
	add_child(body)
	for i in 10:
		await get_tree().physics_frame
	assert(body.position.y < 0.0, "expected the body to fall, y = %f" % body.position.y)
```

- A test fails on a broken `assert()`, any script error and any `push_error()`.
- Each test gets a new node inside the tree. Children are freed with it.
- To test code that is meant to call `push_error()`, return the error as a value instead.
- `--filter health` runs only the tests whose file or method name contains the text.
- A hanging `await` is stopped by `--timeout`.

Test rules first, then one scene test for each important wiring: the scene loads, the action moves
the player, the pickup disappears. Simulate input with `Input.action_press(&"jump")` followed by a
physics frame.

## GUT and gdUnit4

Use one of these add-ons when the project needs mocks, parameterized tests, JUnit reports or an
editor panel. If a project already has one, keep it, and do not add a second runner. Read the
number of tests as well as the result: a test file that does not load can disappear from the count.

## Screenshots

`gd.py shot` uses `--write-movie` with a fixed frame rate, so that frame N shows the same moment on
every run. It needs a display. On a server use `xvfb-run -a` with `--renderer gl_compatibility`.
For a menu or a late level, start that scene directly with `--scene`.

## Export

1. Install the export templates for the exact editor version. They are a separate download.
2. Create the preset in the editor once, then commit `export_presets.cfg`. Hand-written presets miss
   keys. Passwords and signing keys go to `.godot/export_credentials.cfg`, which is not committed.
3. Leave tests out with `exclude_filter="tests/*"`.
4. `gd.py export` deletes the old file first, so a stale build cannot look like a new one.
5. Start the exported build. Missing files loaded by path show up only there.

- **Web:** exports have thread support off by default and then need no special server headers. With
  threads on, the host must send the cross-origin isolation headers. Serve the folder over HTTP;
  opening `index.html` from disk does not work. Check that C# can be exported to the web in the
  chosen version before starting a web game in C#.
- **macOS and iOS:** signing and notarization need a Mac or a signing tool.
- **Android:** needs a JDK and the Android SDK, set in the editor settings, and a release keystore.
- **Paths:** exported games are case-sensitive on every platform. A wrong case that works on
  Windows fails in the build.

## CI

```bash
export GODOT=/opt/godot/godot
python scripts/gd.py check --project .
python scripts/gd.py test --project .
python scripts/gd.py export --project . --preset Web --out build/web/index.html
```

Cache `.godot/imported/` between runs with a key made from the asset files. Pin the Godot version.

## MCP servers

The Godot project does not publish an MCP server of its own, and there are many community ones. Files and the
command line cover most work. A server adds the live editor: selecting nodes, undoable edits,
playing the game and reading its state.

Before installing one: read its source and licence, pin a version, and check how many tools it adds
to the agent's context. Many can run arbitrary code in the editor. Keep it on localhost and commit
before a session. Verify with `gd.py` either way.
