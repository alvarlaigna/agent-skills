extends SceneTree
## Minimal test runner with no add-on. Runs through scripts/gd.py.
##
## A test is a method named test_* in a file res://tests/**/test_*.gd that
## extends Node. It fails when it logs an error or breaks an assert(), and it
## may use await. Every test gets a fresh node inside the tree.


class ErrorLog extends Logger:
	var messages: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String,
			rationale: String, _editor_notify: bool, error_type: int,
			_backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			messages.append("%s:%d %s %s" % [file, line, code, rationale])


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var errors := ErrorLog.new()
	OS.add_logger(errors)
	var args := OS.get_cmdline_user_args()
	var filter := args[0] if args else ""
	var ran := 0
	var failed := 0
	for path in _collect("res://tests"):
		errors.messages.clear()
		var script := load(path) as GDScript
		if script == null or not script.can_instantiate():
			failed += 1
			print("FAIL ", path, " does not load")
			continue
		for method in script.get_script_method_list():
			var id := "%s::%s" % [path.get_file(), method.name]
			if not method.name.begins_with("test_") or (filter and not filter in id):
				continue
			errors.messages.clear()
			ran += 1
			var node: Node = script.new()
			root.add_child(node)
			await node.call(method.name)
			node.free()
			if errors.messages:
				failed += 1
				print("FAIL ", id, "\n     ", "\n     ".join(errors.messages))
			else:
				print("ok   ", id)
	OS.remove_logger(errors)
	print("%d run, %d failed" % [ran, failed])
	# A run that found no tests is a failure, not a pass.
	quit(1 if failed or ran == 0 else 0)


func _collect(dir: String) -> Array[String]:
	var found: Array[String] = []
	if not DirAccess.dir_exists_absolute(dir):
		return found
	for file in DirAccess.get_files_at(dir):
		if file.begins_with("test_") and file.get_extension() == "gd":
			found.append(dir.path_join(file))
	for sub in DirAccess.get_directories_at(dir):
		found.append_array(_collect(dir.path_join(sub)))
	return found
