#!/usr/bin/env python3
"""Export the key PAR-26-040 planning and verification files for review."""
from pathlib import Path
import json

ROOT = Path("/home/mtx/repos/c-projects/a/PAR-26-040")
OUTPUT_DIR = Path(__file__).resolve().parent / "logs"
FILES = [
    "Notes/PLAN.md",
    "Schemas/par26_040_dataset_portfolio.yaml",
    "Schemas/HMP/iHMP/MOMS-PI/momspi_data_map.yaml",
    "Schemas/HMP/iHMP/MOMS-PI/schemas/dada2_feature_schema.json",
    "Schemas/HMP/iHMP/MOMS-PI/schemas/stirrups_prepared_observation_schema.json",
    "tests/portfolio_verification_harness.py",
    "tests/portfolio_verification_runs/20261205T202554/acos_execution.log",
    "tests/portfolio_verification_runs/20261205T202554/workspace/.agent-mattl/sessions/f946cdcfe98b.json",
    "tests/portfolio_verification_runs/20261205T204316/acos_execution.log",
    "tests/portfolio_verification_runs/20261205T204809/acos_execution.log",
    "tests/portfolio_verification_runs/20261205T204809/workspace/.agent-mattl/sessions/d9e9233a0358.json",
]

if __name__ == "__main__":
    output = OUTPUT_DIR / "par-26-040-key-files.json"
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
