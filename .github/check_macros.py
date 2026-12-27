"""Checks every script for mistakes that would stop it from running in the client."""

import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
problems = []

for path in sorted(ROOT.rglob("*.py")):
    name = path.relative_to(ROOT)
    if name.parts[0].startswith("."):
        continue

    text = path.read_text(encoding="utf-8")

    # The client runs scripts on IronPython 3.4, so newer syntax fails there.
    try:
        ast.parse(text, feature_version=(3, 4))
    except SyntaxError as error:
        problems.append(f"{name}:{error.lineno}: {error.msg}")
        continue

    if len(name.parts) < 2:
        problems.append(f"{name}: put it in a folder, such as Training")
    if "while True" in text:
        problems.append(f"{name}: use 'while not API.StopRequested:' so it can be stopped")
    if "\r" in path.read_bytes().decode("utf-8"):
        problems.append(f"{name}: use LF line endings")

if problems:
    print("\n".join(problems))
    sys.exit(1)

print("Every script is fine.")
