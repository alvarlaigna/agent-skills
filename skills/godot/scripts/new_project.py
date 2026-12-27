#!/usr/bin/env python3
"""Create a small Godot 4 project with a tested rules layer.

    python new_project.py ./my-game --name "My Game"

Refuses to write into a directory that is not empty.
"""

import argparse
import shutil
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "project"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    if any(c in args.name for c in '"\\\n'):
        parser.error("--name must not contain quotes, backslashes or line breaks")

    target = Path(args.target).resolve()
    if target.exists() and any(target.iterdir()):
        print(f"{target} is not empty", file=sys.stderr)
        return 1
    shutil.copytree(TEMPLATE, target, dirs_exist_ok=True)
    # Stored without the dot, so that it does not act on this repository.
    (target / "gitattributes").rename(target / ".gitattributes")
    config = target / "project.godot"
    config.write_text(config.read_text(encoding="utf-8").replace("{{NAME}}", args.name),
                      encoding="utf-8")
    print(f"Created {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
