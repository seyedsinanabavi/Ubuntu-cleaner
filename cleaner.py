#!/usr/bin/env python3
"""A small, conservative cache cleaner for Ubuntu and other APT-based systems."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class CleanupItem:
    name: str
    path: Path
    size: int
    action: Callable[[], None]
    requires_sudo: bool = False


def get_size(path: Path) -> int:
    """Return the size of a file or directory, without following symlinks."""
    try:
        if path.is_symlink():
            return 0
        if path.is_file():
            return path.stat().st_size
        if not path.is_dir():
            return 0

        total = 0
        for entry in path.iterdir():
                try:
                    if entry.is_symlink():
                        continue
                    if entry.is_file():
                        total += entry.stat().st_size
                    elif entry.is_dir():
                        total += get_size(entry)
                except (PermissionError, FileNotFoundError, OSError):
                    continue
        return total
    except (PermissionError, FileNotFoundError, OSError):
        return 0


def format_size(size: int) -> str:
    """Format bytes using binary units."""
    value = float(max(size, 0))
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TiB"


def scan_apt_cache() -> CleanupItem | None:
    cache = Path("/var/cache/apt/archives")
    if not cache.is_dir():
        return None
    size = get_size(cache)
    if size <= 0:
        return None

    def clean() -> None:
        subprocess.run(["sudo", "apt-get", "clean"], check=True)

    return CleanupItem("APT package cache", cache, size, clean, True)


def scan_thumbnails() -> CleanupItem | None:
    thumbnails = Path.home() / ".cache" / "thumbnails"
    if not thumbnails.is_dir():
        return None
    size = get_size(thumbnails)
    if size <= 0:
        return None

    def clean() -> None:
        # Remove the directory itself and recreate it. Symlinks are not followed.
        shutil.rmtree(thumbnails)
        thumbnails.mkdir(parents=True, exist_ok=True)

    return CleanupItem("User thumbnail cache", thumbnails, size, clean)


def scan_old_logs(days: int = 7, log_dir: Path | None = None, now: float | None = None) -> CleanupItem | None:
    log_dir = log_dir or Path("/var/log")
    if not log_dir.is_dir():
        return None

    cutoff = (time.time() if now is None else now) - days * 24 * 60 * 60
    old_files: list[Path] = []

    # Only regular *.log files are considered. Do not follow symlinks.
    try:
        for path in log_dir.rglob("*.log"):
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                if path.stat().st_mtime < cutoff:
                    old_files.append(path)
            except (PermissionError, FileNotFoundError, OSError):
                continue
    except (PermissionError, OSError):
        return None

    size = sum(get_size(path) for path in old_files)
    if not old_files or size <= 0:
        return None

    def clean() -> None:
        # Re-check age immediately before deletion to avoid removing a recently
        # updated log between scan and cleanup.
        for path in old_files:
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                if path.stat().st_mtime < cutoff:
                    subprocess.run(["sudo", "rm", "--", str(path)], check=True)
            except FileNotFoundError:
                continue

    return CleanupItem(f"Old system logs (older than {days} days)", log_dir, size, clean, True)


def scan(days: int = 7) -> list[CleanupItem]:
    items: list[CleanupItem] = []
    for scanner in (scan_apt_cache, scan_thumbnails, lambda: scan_old_logs(days)):
        try:
            item = scanner()
            if item and item.size > 0:
                items.append(item)
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"Warning: scan failed: {exc}", file=sys.stderr)
    return items


def print_report(items: list[CleanupItem]) -> None:
    print("\nUbuntu Cleaner — scan report")
    print("-" * 68)
    if not items:
        print("No cleanable files were found.")
        return
    for index, item in enumerate(items, 1):
        print(f"{index:>2}. {item.name:<43} {format_size(item.size):>12}")
    print("-" * 68)
    print(f"{'Estimated reclaimable space:':<46} {format_size(sum(i.size for i in items)):>12}")
    print("\nNote: reported sizes are estimates and may change before cleanup.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Safely inspect and clean selected Ubuntu caches.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--clean", action="store_true", help="perform cleanup after showing the report")
    parser.add_argument("--yes", action="store_true", help="skip the interactive confirmation (requires --clean)")
    parser.add_argument("--days", type=int, default=7, help="minimum age of log files eligible for cleanup")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.days < 1:
        parser.error("--days must be at least 1")
    if args.yes and not args.clean:
        parser.error("--yes can only be used together with --clean")

    print("Scanning selected cleanup locations...")
    items = scan(args.days)
    print_report(items)

    if not items or not args.clean:
        if not args.clean:
            print("\nDry run only. Use --clean to perform the listed operations.")
        return 0

    if not args.yes:
        try:
            answer = input("\nProceed with cleanup? Type 'yes' to continue: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled.")
            return 1
        if answer != "yes":
            print("Cancelled.")
            return 0

    failures = 0
    print("\nCleanup results:")
    for item in items:
        print(f"- {item.name}: ", end="", flush=True)
        try:
            item.action()
            print("OK")
        except (OSError, subprocess.CalledProcessError) as exc:
            failures += 1
            print(f"FAILED ({exc})")

    if failures:
        print(f"\nFinished with {failures} failed operation(s).")
        return 1
    print("\nCleanup completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
