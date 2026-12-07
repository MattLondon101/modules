#!/usr/bin/env python3
"""Export ACOS prompt, agent control flow, and run evidence for review."""
from pathlib import Path
import json

ROOT = Path("/home/mtx/repos/c-projects/a/agent-coding-open-source")
OUTPUT_DIR = Path(__file__).resolve().parent / "logs"
FILES = [
    "README.md",
    "pyproject.toml",
    "src/agent_mattl/prompts.py",
    "src/agent_mattl/agent.py",
    "src/agent_mattl/ollama.py",
    "src/agent_mattl/config.py",
    "src/agent_mattl/protocol.py",
    "src/agent_mattl/cli.py",
    "src/agent_mattl/tools.py",
    "src/agent_mattl/session.py",
    "tests/test_agent.py",
    "tests/test_ollama.py",
]

if __name__ == "__main__":
    output = OUTPUT_DIR / "acos-key-files.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "repository": str(ROOT),
        "files": {
            relative: {
                "exists": (ROOT / relative).is_file(),
                "content": (ROOT / relative).read_text(encoding="utf-8") if (ROOT / relative).is_file() else None,
            }
            for relative in FILES
        },
    }
    output.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(output)
