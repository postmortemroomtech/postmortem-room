"""Check that the newest backup file is recent and not tiny.

Exit code 0 = OK, 1 = problem (wire this to a chat alert, not only email).
"""
import argparse
import sys
import time
from pathlib import Path


def newest_backup(directory: Path) -> Path | None:
    files = [p for p in directory.iterdir() if p.is_file()]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def check(directory: Path, max_age_hours: float, min_size_mb: float, now: float | None = None) -> list[str]:
    now = time.time() if now is None else now
    problems: list[str] = []
    latest = newest_backup(directory)
    if latest is None:
        return [f"no backup files in {directory}"]
    age_h = (now - latest.stat().st_mtime) / 3600
    size_mb = latest.stat().st_size / (1024 * 1024)
    if age_h > max_age_hours:
        problems.append(f"newest backup {latest.name} is {age_h:.1f} h old (limit {max_age_hours} h)")
    if size_mb < min_size_mb:
        problems.append(f"newest backup {latest.name} is only {size_mb:.2f} MB (minimum {min_size_mb} MB)")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", type=Path)
    ap.add_argument("--max-age-hours", type=float, default=24)
    ap.add_argument("--min-size-mb", type=float, default=1)
    args = ap.parse_args(argv)
    problems = check(args.directory, args.max_age_hours, args.min_size_mb)
    for p in problems:
        print("BACKUP PROBLEM:", p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
