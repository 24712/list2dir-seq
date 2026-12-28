import argparse
from pathlib import Path
import shutil


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy files listed in a text file with zero-padded sequential prefixes."
    )
    parser.add_argument("list_file", help="Path to the text file containing source paths")
    parser.add_argument("dest_dir", help="Destination directory for copied files")
    args = parser.parse_args()

    list_path = Path(args.list_file.strip().strip('"').strip("'"))
    dest_dir = Path(args.dest_dir.strip().strip('"').strip("'"))

    if not list_path.is_file():
        print(f"ERROR: List file not found -> {list_path}")
        return

    dest_dir.mkdir(parents=True, exist_ok=True)

    raw_lines = list_path.read_text(encoding="utf-8-sig").splitlines()
    entries = [line.strip().strip('"').strip("'") for line in raw_lines if line.strip()]

    if not entries:
        print("WARNING: List file is empty or contains no valid lines.")
        return

    seq = 1
    ok_count = 0
    err_count = 0

    for raw_entry in entries:
        src = Path(raw_entry)
        if not src.is_file():
            print(f"ERROR: Missing file -> {raw_entry}")
            err_count += 1
            continue

        new_name = f"{seq:03d}_{src.name}"
        dst = dest_dir / new_name

        try:
            shutil.copy2(src, dst)
            print(f"OK: [{seq:03d}] {src.name} -> {dst}")
            seq += 1
            ok_count += 1
        except Exception as exc:
            print(f"ERROR: Failed copying {src} -> {exc}")
            err_count += 1

    print(f"\nSummary: Copied={ok_count}, Errors={err_count}")


if __name__ == "__main__":
    main()

