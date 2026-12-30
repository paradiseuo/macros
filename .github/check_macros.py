"""Checks every script for mistakes that would stop it from running in the client."""

import ast
import pathlib
import sys

# The Scripts window shows a script's second and third paragraphs beside its name, so they have to be short.
LONGEST_LINE = 240

ROOT = pathlib.Path(__file__).resolve().parent.parent
problems = []


def read_header(text):
    """Split the comment at the top into paragraphs: the name, what it does, how to use it, and anything else."""
    lines = []

    for line in text.split("\n"):
        if not line.startswith("#"):
            break
        lines.append(line[1:].strip())

    return [" ".join(part.split()) for part in "\n".join(lines).split("\n\n") if part.strip()]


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
    header = read_header(text)

    if len(header) < 3:
        problems.append(f"{name}: start with its name, a line on what it does, and a line on how to use it")
    elif len(header[1]) > LONGEST_LINE or len(header[2]) > LONGEST_LINE:
        problems.append(f"{name}: keep each line at the top under {LONGEST_LINE} letters")
    if "while True" in text:
        problems.append(f"{name}: use 'while not API.StopRequested:' so it can be stopped")
    if "\r" in path.read_bytes().decode("utf-8"):
        problems.append(f"{name}: use LF line endings")

if problems:
    print("\n".join(problems))
    sys.exit(1)

print("Every script is fine.")
