#!/usr/bin/env python3
"""Build a compact Google AI Mode context packet for the InstaDeep project.

The output is intentionally curated rather than a complete source dump. It
contains the project map, important instructions/configuration, core source,
experiment entry points, and tests, while omitting data, model artifacts,
generated results, environments, caches, secrets, and oversized files.
"""

from __future__ import annotations

import fnmatch
import os
from pathlib import Path


# ------------------------------ configuration -----------------------------
REPOSITORY_PATH = Path("/home/mtx/repos/c-projects/a/bio-dir/instadeep-ml")
OUTPUT_PATH = Path("instadeep-ml-ai-context.txt")

# Keep the result small enough to paste into a Google AI Mode query. Increase
# these only when the resulting packet still fits your intended prompt size.
MAX_OUTPUT_CHARS = 90_000
MAX_FILE_CHARS = 7_000
MAX_TREE_ENTRIES = 500

# Relative directories whose files are not useful for understanding code.
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "data",
    "datasets",
    "checkpoints",
    "artifacts",
    "results",
    "outputs",
}

# Never include credentials or local machine configuration.
EXCLUDED_FILE_PATTERNS = {
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "*.secret",
    "*.sqlite",
    "*.db",
    "*.h5",
    "*.hdf5",
    "*.pt",
    "*.pth",
    "*.onnx",
    "*.bin",
}

# These files explain the project before implementation details do.
PRIORITY_PATTERNS = (
    "README*",
    "pyproject.toml",
    "requirements*.txt",
    "environment*.yml",
    "environment*.yaml",
    "Dockerfile",
    "compose*.yml",
    "compose*.yaml",
    "Makefile",
    "QUICKSTART*",
    "docs/**",
    "src/**",
    "experiments/*.py",
    "tests/**",
    "tools/*.py",
)

TEXT_EXTENSIONS = {
    ".py", ".pyi", ".toml", ".txt", ".md", ".rst", ".yaml", ".yml",
    ".json", ".ini", ".cfg", ".sh", ".sql", ".html", ".css", ".js",
    ".jsx", ".ts", ".tsx",
}
# -----------------------------------------------------------------------------


def relative(path: Path) -> str:
    return path.as_posix()


def excluded_dir(path: Path) -> bool:
    parts = path.parts
    return any(part in EXCLUDED_DIRS for part in parts)


def excluded_file(path: Path) -> bool:
    name = path.name
    return any(fnmatch.fnmatch(name, pattern) for pattern in EXCLUDED_FILE_PATTERNS)


def is_priority(path: Path) -> bool:
    value = relative(path)
    return any(fnmatch.fnmatch(value, pattern) for pattern in PRIORITY_PATTERNS)


def collect_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirnames, filenames in os.walk(root):
        current_path = Path(current)
        relative_dir = current_path.relative_to(root)
        dirnames[:] = sorted(name for name in dirnames if not excluded_dir(relative_dir / name))
        for filename in sorted(filenames):
            path = current_path / filename
            relative_path = path.relative_to(root)
            if excluded_file(relative_path) or path.suffix.casefold() not in TEXT_EXTENSIONS:
                continue
            files.append(relative_path)
    return files


def tree_lines(root: Path, files: list[Path]) -> list[str]:
    directories = sorted({path.parent for path in files if path.parent != Path(".")})
    entries = [(directory, True) for directory in directories] + [(path, False) for path in files]
    lines = []
    for path, is_directory in sorted(entries, key=lambda item: (relative(item[0]).casefold(), item[1]))[:MAX_TREE_ENTRIES]:
        lines.append(f"{relative(path)}{'/' if is_directory else ''}")
    if len(entries) > MAX_TREE_ENTRIES:
        lines.append(f"[tree truncated: {len(entries) - MAX_TREE_ENTRIES} more entries]")
    return lines


def read_file(root: Path, path: Path) -> str:
    try:
        text = (root / path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "[non-UTF-8 file omitted]"
    except OSError as exc:
        return f"[read error: {exc}]"
    if len(text) > MAX_FILE_CHARS:
        return text[:MAX_FILE_CHARS] + f"\n[truncated after {MAX_FILE_CHARS} characters]"
    return text


def render(root: Path) -> str:
    all_files = collect_files(root)
    priority = [path for path in all_files if is_priority(path)]
    secondary = [path for path in all_files if path not in priority]
    selected = priority + secondary

    lines = [
        "# InstaDeep ML repository context",
        "",
        f"Repository: {root}",
        "Purpose: Give a coding assistant enough context to suggest changes to the important data, training, evaluation, and experiment processes.",
        "Curation: generated files, datasets, model artifacts, secrets, caches, and virtual environments are omitted.",
        "",
        "## Repository tree",
        "",
        *tree_lines(root, all_files),
        "",
        "## Selected file contents",
    ]

    # Reserve room for the completion note and suggested follow-up prompt.
    remaining = MAX_OUTPUT_CHARS - sum(len(line) + 1 for line in lines) - 1_000
    included = 0
    omitted_count = 0
    for path in selected:
        content = read_file(root, path)
        block = f"\n\n### {relative(path)}\n\n```\n{content}\n```"
        if len(block) > remaining:
            omitted_count += 1
            continue
        lines.append(block)
        remaining -= len(block)
        included += 1

    lines.extend([
        "",
        f"[Included {included} files; omitted {omitted_count} lower-priority files because the context limit was reached.]",
        "",
        "## Suggested questions for the coding assistant",
        "",
        "Ask the assistant to first identify the relevant files and data flow, then propose a minimal patch with tests. Focus on dataset loading, model/training flow, evaluation, experiment orchestration, and result visualization.",
    ])
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    root = REPOSITORY_PATH.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Repository path is not a directory: {root}")
    output = OUTPUT_PATH.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    output.write_text(render(root), encoding="utf-8")
    print(f"Wrote {output.resolve()} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
