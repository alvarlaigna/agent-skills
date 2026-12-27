#!/usr/bin/env python3
"""Run Godot from the command line and judge the result by its log.

Godot exits with code 0 after script errors, and a script run that fails
before it calls quit() never exits. This wrapper adds a timeout and fails on
logged errors.

    python gd.py env    --project DIR
    python gd.py import --project DIR
    python gd.py check  --project DIR
    python gd.py test   --project DIR [--filter TEXT]
    python gd.py run    --project DIR [--scene res://x.tscn] [--frames 300]
    python gd.py shot   --project DIR --out shot.png [--scene ...] [--frames 30]
    python gd.py export --project DIR --preset Web --out build/web/index.html

The binary comes from --godot, then the GODOT environment variable, then PATH.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ENGINE_SCRIPTS = Path(__file__).resolve().parent / "engine"
ANSI = re.compile(r"\x1b\[[0-9;]*m")
ERROR = re.compile(r"^(SCRIPT ERROR|USER ERROR|SHADER ERROR|ERROR):")
# Printed while the engine shuts down. They point at leaks, not at failures.
SHUTDOWN = re.compile(r"leaked at exit|still in use at exit|exist at exit")


def find_godot(explicit: str | None) -> str:
    candidates = [explicit, os.environ.get("GODOT"), "godot", "godot4",
                  "/Applications/Godot.app/Contents/MacOS/Godot"]
    for candidate in filter(None, candidates):
        found = shutil.which(candidate)
        if found:
            return found
    sys.exit("Godot not found. Pass --godot PATH or set GODOT.")


def run(cmd: list[str], timeout: int, quiet: bool = False) -> bool:
    """Return True when Godot exits with 0 in time and logs no error."""
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=timeout)
        raw, code = done.stdout, done.returncode
    except subprocess.TimeoutExpired as exc:
        raw, code = exc.stdout or b"", None
    log = ANSI.sub("", raw.decode("utf-8", "replace"))
    errors = [line for line in log.splitlines()
              if ERROR.match(line.strip()) and not SHUTDOWN.search(line)]
    ok = code == 0 and not errors
    if not quiet or not ok:
        print(log.strip())
    if code is None:
        print(f"FAIL: no exit within {timeout} s. A script error before quit() "
              f"is the usual cause.")
    elif not ok:
        print(f"FAIL: exit code {code}, {len(errors)} logged error(s)")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["env", "import", "check", "test", "run",
                                            "shot", "export"])
    parser.add_argument("--project", default=".")
    parser.add_argument("--godot")
    parser.add_argument("--timeout", type=int, default=300, help="seconds")
    parser.add_argument("--scene", help="res:// path; default is the main scene")
    parser.add_argument("--frames", type=int, help="frames to run before quitting")
    parser.add_argument("--filter", default="", help="run only tests containing this text")
    parser.add_argument("--renderer", help="for run and shot, e.g. gl_compatibility "
                                           "where Vulkan is missing")
    parser.add_argument("--preset")
    parser.add_argument("--out")
    parser.add_argument("--debug", action="store_true", help="export a debug build")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    if not (project / "project.godot").is_file():
        sys.exit(f"No project.godot in {project}")
    godot = find_godot(args.godot)
    headless = [godot, "--headless", "--path", str(project)]
    scene = ["--scene", args.scene] if args.scene else []
    if args.renderer:
        scene += ["--rendering-method", args.renderer]

    if args.command == "env":
        version = subprocess.run([godot, "--version"], capture_output=True, text=True)
        text = (project / "project.godot").read_text(encoding="utf-8")
        features = re.search(r"config/features=.*", text)
        print(f"godot    {godot}\nversion  {version.stdout.strip()}\nproject  {project}")
        print(features.group(0) if features else "config/features is not set")
        print(f"imported {(project / '.godot').is_dir()}")
        return 0

    # Class names, UIDs and imported assets live in .godot, so refresh it first.
    if not run(headless + ["--import"], args.timeout, quiet=True):
        return 1
    if args.command == "import":
        print("OK: import")
        return 0

    if args.command in ("check", "test"):
        script = "check_project.gd" if args.command == "check" else "run_tests.gd"
        cmd = headless + ["--script", str(ENGINE_SCRIPTS / script), "--", args.filter]
    elif args.command == "run":
        cmd = headless + ["--quit-after", str(args.frames or 300)] + scene
    elif args.command == "shot":
        if not args.out:
            parser.error("shot needs --out FILE.png")
        return shoot(godot, project, scene, args)
    else:
        if not (args.preset and args.out):
            parser.error("export needs --preset and --out")
        out = Path(args.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.unlink(missing_ok=True)
        mode = "--export-debug" if args.debug else "--export-release"
        ok = run(headless + [mode, args.preset, str(out)], args.timeout)
        if ok and not out.exists():
            print(f"FAIL: {out} was not written")
            ok = False
        return 0 if ok else 1

    return 0 if run(cmd, args.timeout) else 1


def shoot(godot: str, project: Path, scene: list[str], args) -> int:
    """Save the last of N frames. Needs a display: --headless draws nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [godot, "--path", str(project), "--write-movie", str(Path(tmp) / "f.png"),
               "--fixed-fps", "60", "--quit-after", str(args.frames or 30)] + scene
        if not run(cmd, args.timeout, quiet=True):
            return 1
        frames = sorted(Path(tmp).glob("f*.png"))
        if not frames:
            print("FAIL: no frame was written")
            return 1
        out = Path(args.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(frames[-1], out)
        print(f"OK: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
