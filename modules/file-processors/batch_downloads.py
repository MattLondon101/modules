import shutil
from pathlib import Path

# ==========================================
# HARDCODED SETTINGS
# ==========================================
DOWNLOADS_DIR = Path.home() / "Downloads"
BATCH_SIZE = 10
# ==========================================


def batch_files_into_dirs(target_dir: Path, batch_size: int = 10):
    # Grab only visible regular files (ignores existing directories and hidden files)
    files = sorted(
        f for f in target_dir.iterdir()
        if f.is_file() and not f.name.startswith(".")
    )

    if not files:
        print(f"No files found to move in '{target_dir}'.")
        return

    dir_num = 1
    total_moved = 0

    for i in range(0, len(files), batch_size):
        batch = files[i : i + batch_size]

        # Find the next folder number (1...n) that does NOT already exist
        while (target_dir / str(dir_num)).exists():
            print(f"Skipping existing folder: '{target_dir / str(dir_num)}'")
            dir_num += 1

        dest_dir = target_dir / str(dir_num)
        dest_dir.mkdir(parents=True, exist_ok=False)

        for file_path in batch:
            shutil.move(str(file_path), str(dest_dir / file_path.name))
            total_moved += 1

        print(f"Moved {len(batch)} file(s) -> '{dest_dir}'")
        dir_num += 1

    print(f"\nDone! Moved {total_moved} total file(s).")


if __name__ == "__main__":
    batch_files_into_dirs(DOWNLOADS_DIR, BATCH_SIZE)
