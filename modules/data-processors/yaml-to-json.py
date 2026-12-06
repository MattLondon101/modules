import json
from pathlib import Path
import yaml

# --- Hardcoded Paths ---
INPUT_YAML = Path("/home/mtx/repos/c-projects/a/PAR-26-040/Schemas/par26_040_dataset_portfolio.yaml")
OUTPUT_JSON = Path("/home/mtx/repos/c-projects/a/PAR-26-040/Schemas/par26_040_dataset_portfolio.json")
INDENT = 2
# -----------------------


def main() -> None:
    if not INPUT_YAML.exists():
        raise FileNotFoundError(f"YAML file not found: {INPUT_YAML}")

    with INPUT_YAML.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=INDENT, ensure_ascii=False, default=str)
        f.write("\n")

    print(f"Converted {INPUT_YAML} -> {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
