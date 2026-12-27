#!/usr/bin/env python3
"""Find Blender and run scripts in it without a window.

    python bl.py env
    python bl.py run in_blender/audit_asset.py --blend crate.blend -- --max-tris 5000
    python bl.py run build.py --blender "C:/Program Files/.../blender.exe"

Script arguments go after `--`. The binary comes from --blender, then
BLENDER_PATH, then PATH, then the default install folders. With several
versions installed, name one: the newest is not always the one a project uses.
"""

from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

INSTALL_GLOBS = [
    "C:/Program Files/Blender Foundation/Blender */blender.exe",
    "/Applications/Blender*.app/Contents/MacOS/Blender",
    "/opt/blender*/blender",
    str(Path.home() / "blender*/blender"),
]


def installed() -> list[str]:
    found = [os.environ.get("BLENDER_PATH"), shutil.which("blender")]
    for pattern in INSTALL_GLOBS:
        found += sorted(glob.glob(pattern), reverse=True)
    return list(dict.fromkeys(p for p in found if p and Path(p).exists()))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("env", help="list the Blender installs found")
    run = sub.add_parser("run", help="run a Python script in background Blender")
    run.add_argument("script")
    run.add_argument("--blend", help="file to open first; default is an empty factory scene")
    run.add_argument("--blender")
    run.add_argument("--timeout", type=int, default=600, help="seconds")

    argv = sys.argv[1:]
    script_args: list[str] = []
    if "--" in argv:
        split = argv.index("--")
        argv, script_args = argv[:split], argv[split + 1:]
    args = parser.parse_args(argv)

    if args.command == "env":
        for path in installed():
            out = subprocess.run([path, "--version"], capture_output=True, text=True)
            print(f"{(out.stdout.splitlines() or ['unknown'])[0]:<24} {path}")
        return 0 if installed() else 1

    blender = args.blender or next(iter(installed()), None)
    if not blender:
        sys.exit("Blender not found. Pass --blender PATH or set BLENDER_PATH.")
    for path in filter(None, [args.script, args.blend]):
        if not Path(path).is_file():
            sys.exit(f"No such file: {path}")

    # --factory-startup keeps the user's add-ons and preferences out of the run.
    # --python-exit-code makes a Python exception fail the process; without it
    # Blender exits with 0. Both must come before --python.
    cmd = [blender, "--background", "--factory-startup"]
    if args.blend:
        cmd.append(str(Path(args.blend).resolve()))
    cmd += ["--python-exit-code", "1", "--python", str(Path(args.script).resolve()),
            "--", *script_args]
    try:
        return subprocess.run(cmd, timeout=args.timeout).returncode
    except subprocess.TimeoutExpired:
        print(f"FAIL: no exit within {args.timeout} s", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
