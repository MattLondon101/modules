from pathlib import Path

# Hardcoded variables
src_dir = Path.home() / "Downloads"
prepend_str = "new-Puck-"

for file_path in src_dir.iterdir():
    # Only rename files (skips subdirectories) and avoid double-prepending
    if file_path.is_file() and not file_path.name.startswith(prepend_str):
        new_path = file_path.with_name(f"{prepend_str}{file_path.name}")
        file_path.rename(new_path)
        print(f"Renamed: '{file_path.name}' -> '{new_path.name}'")
