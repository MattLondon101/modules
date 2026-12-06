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
LEGACY_EXPORT_PATH = Path("/home/mtx/repos/c-projects/z-misc/extensions/vscode/csv-viewer/logs/repository-tree-and-contents.txt")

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

# Relative directory paths. Every excluded directory is listed once in the tree
# and skipped completely during traversal.
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "out",
    ".vscode-test",
    ".logs",
    "logs",
}
# -----------------------------------------------------------------------------


def is_excluded_file(relative_path: Path, extra_excluded: set[str] | None = None) -> bool:
    excluded = {os.path.normpath(item) for item in EXCLUDED_FILES}
    if extra_excluded:
        excluded |= extra_excluded
    return os.path.normpath(relative_path) in excluded


def is_excluded_dir(relative_path: Path) -> bool:
    excluded = {os.path.normpath(item) for item in EXCLUDED_DIRS}
    current = os.path.normpath(relative_path)
    return current in excluded or any(
        current.startswith(item + os.sep) for item in excluded
    )


def walk_repository(root: Path, output: Path | None = None) -> list[tuple[Path, bool, bool]]:
    """Return directories and files in stable order.

    Each tuple is ``(relative_path, is_directory, contents_omitted)``.
    """
    extra_excluded_files: set[str] = set()
    if output is not None:
        try:
            rel_output = output.resolve().relative_to(root)
            extra_excluded_files.add(os.path.normpath(rel_output))
        except ValueError:
            pass

    entries: list[tuple[Path, bool, bool]] = []
    for current, dirnames, filenames in os.walk(root):
        current_path = Path(current)
        relative_dir = current_path.relative_to(root)

        kept_dirs: list[str] = []
        for dirname in sorted(dirnames):
            directory = Path(dirname) if relative_dir == Path(".") else relative_dir / dirname
            excluded = is_excluded_dir(directory)
            entries.append((directory, True, excluded))
            if not excluded:
                kept_dirs.append(dirname)

        # Modifying dirnames in place prevents os.walk from descending into excluded folders
        dirnames[:] = kept_dirs

        for filename in sorted(filenames):
            relative_path = Path(filename) if relative_dir == Path(".") else relative_dir / filename
            omitted = is_excluded_file(relative_path, extra_excluded_files)
            entries.append((relative_path, False, omitted))
    return entries


def render_export(root: Path, output: Path | None = None) -> str:
    entries = walk_repository(root, output)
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


def cleanup_legacy_export() -> None:
    legacy = LEGACY_EXPORT_PATH.expanduser()
    if legacy.exists():
        legacy.unlink()
        print(f"Deleted old export: {legacy}")
    # Remove the old logs/ directory if it is now completely empty
    if legacy.parent.is_dir() and not any(legacy.parent.iterdir()):
        legacy.parent.rmdir()


def main() -> None:
    cleanup_legacy_export()

    root = REPOSITORY_PATH.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Repository path is not a directory: {root}")
    output = OUTPUT_PATH.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_export(root, output), encoding="utf-8")
    print(f"Wrote repository export to {output.resolve()}")


if __name__ == "__main__":
    main()
