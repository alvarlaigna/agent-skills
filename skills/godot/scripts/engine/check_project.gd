extends SceneTree
## Loads every script, shader, scene and resource of a project and reports the
## ones that fail. Runs through scripts/gd.py. Unlike --check-only, it resolves
## autoloads and class names.

const EXTENSIONS: Array[String] = ["gd", "gdshader", "tscn", "tres"]


class ErrorLog extends Logger:
	var count := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String,
			_rationale: String, _editor_notify: bool, error_type: int,
			_backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1


func _initialize() -> void:
	var errors := ErrorLog.new()
	OS.add_logger(errors)
	var failed: Array[String] = []
	var paths := _collect("res://")
	for path in paths:
		var before := errors.count
		var resource := load(path)
		if resource == null or errors.count > before:
			failed.append(path)
	OS.remove_logger(errors)
	for path in failed:
		print("BROKEN ", path)
	print("checked %d files, %d broken" % [paths.size(), failed.size()])
	quit(1 if failed else 0)


func _collect(dir: String) -> Array[String]:
	var found: Array[String] = []
	if FileAccess.file_exists(dir.path_join(".gdignore")):
		return found
	for file in DirAccess.get_files_at(dir):
		if file.get_extension() in EXTENSIONS:
			found.append(dir.path_join(file))
	for sub in DirAccess.get_directories_at(dir):
		# Add-ons are third-party code, and some only load inside the editor.
		if not sub.begins_with(".") and sub != "addons":
			found.append_array(_collect(dir.path_join(sub)))
	return found
