#!/usr/bin/env python3
"""Export a repository tree and selected file contents to one text file.

Edit the configuration constants below before running the script. Paths in
EXCLUDED_FILES and EXCLUDED_DIRS are relative to REPOSITORY_PATH and use POSIX
separators, even on Windows.
"""

from __future__ import annotations

import os
from pathlib import Path


# ------------------------------ configuration -----------------------------
REPOSITORY_PATH = Path("/home/mtx/repos/c-projects/z-misc/extensions/vscode/csv-viewer")
OUTPUT_PATH = Path("/home/mtx/repos/c-projects/z-misc/extensions/vscode/csv-viewer/.logs/repository-tree-and-contents.txt")

# Relative file paths whose contents should not be written. They remain in the
# tree listing so the export still shows that the files exist.
EXCLUDED_FILES = {
    ".env",
    ".env.local",
    "package-lock.json",
    "html-viewer-0.0.1.vsix",
    "vsc-extension-quickstart.md",
    "CHANGELOG.md",
    ".vscodeignore",
}

# Relative directory paths. Every file below an excluded directory is listed
# in the tree but its contents are omitted.
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "out",
    ".vscode-test",
}
# -----------------------------------------------------------------------------


def relative_key(path: Path) -> str:
    return path.as_posix()


def is_excluded_file(relative_path: Path) -> bool:
    return relative_key(relative_path) in {Path(item).as_posix() for item in EXCLUDED_FILES}


def is_excluded_dir(relative_path: Path) -> bool:
    excluded = {Path(item).as_posix().strip("/") for item in EXCLUDED_DIRS}
    current = relative_path.as_posix().strip("/")
    return current in excluded or any(current.startswith(item + "/") for item in excluded)


def walk_repository(root: Path) -> list[tuple[Path, bool, bool]]:
    """Return directories and files in stable order.

    Each tuple is ``(relative_path, is_directory, contents_omitted)``.
    """
    entries: list[tuple[Path, bool, bool]] = []
    for current, dirnames, filenames in os.walk(root):
        current_path = Path(current)
        relative_dir = current_path.relative_to(root)
        dirnames[:] = sorted(dirnames)
        for dirname in dirnames:
            directory = relative_dir / dirname
            entries.append((directory, True, is_excluded_dir(directory)))
        for filename in sorted(filenames):
            file_path = current_path / filename
            relative_path = file_path.relative_to(root)
            omitted = is_excluded_file(relative_path) or is_excluded_dir(relative_path.parent)
            entries.append((relative_path, False, omitted))
    return entries


def render_export(root: Path) -> str:
    entries = walk_repository(root)
    lines = [f"Repository: {root}", "", "TREE", "===="]
    for relative_path, is_directory, omitted in entries:
        suffix = "/" if is_directory else ""
        marker = " [contents omitted]" if omitted else ""
        lines.append(f"{relative_path.as_posix()}{suffix}{marker}")

    lines.extend(["", "FILE CONTENTS", "============="])
    for relative_path, is_directory, omitted in entries:
        if is_directory:
            continue
        lines.extend(["", f"--- {relative_path.as_posix()} ---"])
        if omitted:
            lines.append("[contents omitted by configuration]")
            continue
        try:
            lines.append((root / relative_path).read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            lines.append("[binary or non-UTF-8 file; contents omitted]")
        except OSError as exc:
            lines.append(f"[could not read file: {exc}]")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    root = REPOSITORY_PATH.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Repository path is not a directory: {root}")
    output = OUTPUT_PATH.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_export(root), encoding="utf-8")
    print(f"Wrote repository export to {output.resolve()}")


if __name__ == "__main__":
    main()
