"""Đồng bộ ẩn các thư mục chưa có dữ liệu trong HoSo-VietNam trên Antigravity IDE (.vscode/settings.json)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

SETTINGS_PATH = Path(".vscode") / "settings.json"


def has_any_file(directory: Path) -> bool:
    """Return True if directory contains at least one file at any depth."""
    for item in directory.rglob("*"):
        if item.is_file():
            return True
    return False


def collect_empty_exclusions(root_dir: Path, root_prefix: str) -> tuple[list[str], int, int]:
    """Collect highest-level empty folder paths under root_dir for files.exclude."""
    exclusions: list[str] = []
    hidden_provinces = 0
    hidden_wards = 0

    for province_dir in sorted((p for p in root_dir.iterdir() if p.is_dir()), key=lambda p: p.name):
        if not has_any_file(province_dir):
            exclusions.append(f"{root_prefix}/{province_dir.name}")
            hidden_provinces += 1
            continue

        for ward_dir in sorted((w for w in province_dir.iterdir() if w.is_dir()), key=lambda w: w.name):
            if not has_any_file(ward_dir):
                exclusions.append(f"{root_prefix}/{province_dir.name}/{ward_dir.name}")
                hidden_wards += 1

    return exclusions, hidden_provinces, hidden_wards


def load_settings(settings_path: Path) -> dict:
    """Load existing .vscode/settings.json or return an empty dict."""
    if not settings_path.exists():
        return {}
    text = settings_path.read_text(encoding="utf-8").strip()
    if not text:
        return {}
    return json.loads(text)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ẩn các thư mục chưa có dữ liệu trên Antigravity IDE qua .vscode/settings.json."
    )
    parser.add_argument(
        "--root",
        default="HoSo-VietNam",
        help="Thư mục gốc hành chính cần quét (mặc định: HoSo-VietNam)",
    )
    parser.add_argument(
        "--show-all",
        action="store_true",
        help="Gỡ toàn bộ quy tắc ẩn thuộc thư mục gốc để hiện lại tất cả thư mục",
    )
    args = parser.parse_args()

    root_prefix = Path(args.root).as_posix().rstrip("/")
    root_dir = Path(args.root)
    if not args.show_all and not root_dir.is_dir():
        raise FileNotFoundError(f"Không tìm thấy thư mục: {root_dir}")

    settings = load_settings(SETTINGS_PATH)
    existing_exclude = settings.get("files.exclude", {})
    if not isinstance(existing_exclude, dict):
        raise ValueError("Khóa 'files.exclude' trong .vscode/settings.json phải là object JSON.")

    prefix_slash = f"{root_prefix}/"
    preserved_exclude = {
        k: v for k, v in existing_exclude.items() if k != root_prefix and not k.startswith(prefix_slash)
    }

    if args.show_all:
        settings["files.exclude"] = preserved_exclude
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(
            json.dumps(settings, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Removed all '{prefix_slash}*' exclusions from {SETTINGS_PATH}")
        return

    empty_paths, hidden_provinces, hidden_wards = collect_empty_exclusions(root_dir, root_prefix)
    new_exclude = dict(preserved_exclude)
    for rel_path in empty_paths:
        new_exclude[rel_path] = True

    settings["files.exclude"] = new_exclude
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"Updated {SETTINGS_PATH}: hidden {hidden_provinces} empty provinces + "
        f"{hidden_wards} empty wards = {len(empty_paths)} entries."
    )


if __name__ == "__main__":
    main()
