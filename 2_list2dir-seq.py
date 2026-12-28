import argparse
from pathlib import Path
import shutil


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy listed files with sequential prefixes.")
    parser.add_argument("list_file", help="Path to the list file")
    parser.add_argument("dest_dir", nargs="?", default=None, help="Optional destination folder")
    args = parser.parse_args()

    list_path = Path(args.list_file.strip().strip('"').strip("'")).resolve()
    if not list_path.is_file():
        print(f"[ERROR] List file not found: {list_path}")
        return

    if args.dest_dir:
        dest_dir = Path(args.dest_dir.strip().strip('"').strip("'")).resolve()
    else:
        dest_dir = list_path.parent / list_path.stem

    dest_dir.mkdir(parents=True, exist_ok=True)
    report_file = dest_dir / "copy_report.tsv"

    lines = list_path.read_text(encoding="utf-8-sig").splitlines()
    entries = [line.strip().strip('"').strip("'") for line in lines if line.strip()]

    if not entries:
        print("[WARNING] List file is empty.")
        return

    seq = 1
    ok_count = 0
    err_count = 0
    report_rows = ["Status\tSeq\tSourcePath\tOutputName\tReason"]

    for entry in entries:
        src = Path(entry)
        if not src.is_file():
            err_count += 1
            print(f"[MISSING] {entry}")
            report_rows.append(f"MISSING\t-\t{entry}\t-\tFile not found")
            continue

        prefix = f"{seq:03d}"
        out_name = f"{prefix}_{src.name}"
        dst = dest_dir / out_name

        try:
            shutil.copy2(src, dst)
            ok_count += 1
            print(f"[OK {prefix}] {src.name}")
            report_rows.append(f"OK\t{prefix}\t{src}\t{out_name}\tCopied")
            seq += 1
        except Exception as exc:
            err_count += 1
            print(f"[ERROR] {src} -> {exc}")
            report_rows.append(f"ERROR\t{prefix}\t{src}\t{out_name}\t{exc}")

    report_file.write_text("\n".join(report_rows) + "\n", encoding="utf-8")
    print(f"\nDone -> Copied: {ok_count} | Missing/Errors: {err_count} | Total entries: {len(entries)}")
    print(f"Report saved to: {report_file}")


if __name__ == "__main__":
    main()

