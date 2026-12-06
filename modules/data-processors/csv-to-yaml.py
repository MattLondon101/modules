#!/usr/bin/env python3
"""Convert a CSV file into a YAML file.

Edit the configuration constants below before running the script.
"""

from __future__ import annotations

import csv
from pathlib import Path
import yaml


INPUT_CSV = Path("/home/mtx/repos/c-projects/a/PAR-26-040/experiments/par26_040_readiness/momspi_data_map.csv")
OUTPUT_YAML = Path("/home/mtx/repos/c-projects/a/PAR-26-040/experiments/par26_040_readiness/momspi_data_map.yaml")


def csv_to_yaml(csv_path: Path, yaml_path: Path) -> None:
    if not csv_path.is_file():
        raise SystemExit(f"Input CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    with yaml_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(
            rows,
            f,
            sort_keys=False,           # Keep original CSV column order
            default_flow_style=False,  # Use clean block formatting
            allow_unicode=True,
        )


def main() -> None:
    input_path = INPUT_CSV.expanduser().resolve()
    output_path = OUTPUT_YAML.expanduser().resolve()
    csv_to_yaml(input_path, output_path)
    print(f"Converted {input_path} -> {output_path}")


if __name__ == "__main__":
    main()
