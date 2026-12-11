"""Tạo cây thư mục quản lý 34 tỉnh/thành phố và 3.321 phường/xã/đặc khu Việt Nam (2025)."""

from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.request
from pathlib import Path

API_URL = "https://provinces.open-api.vn/api/v2/?depth=2"
EXPECTED_PROVINCES = 34
EXPECTED_WARDS = 3321
INVALID_WIN_CHARS = re.compile(r'[<>:"/\\|?*]')


def validate_segment(name: str, context: str) -> None:
    """Validate that a folder name segment is safe on Windows."""
    if not name or INVALID_WIN_CHARS.search(name) or name.endswith((".", " ")):
        raise ValueError(f"Tên thư mục không hợp lệ ({context}): {name!r}")


def load_data(from_json: Path | None) -> list[dict]:
    """Load administrative unit data from local JSON or provinces.open-api.vn v2."""
    if from_json is not None:
        return json.loads(from_json.read_text(encoding="utf-8"))

    req = urllib.request.Request(API_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def validate_dataset(provinces: list[dict]) -> None:
    """Ensure exact counts, valid Windows folder names, and no duplicate ward names per province."""
    if len(provinces) != EXPECTED_PROVINCES:
        raise ValueError(
            f"Số lượng tỉnh/thành không khớp: {len(provinces)} != {EXPECTED_PROVINCES}"
        )

    total_wards = 0
    seen_province_folders: set[str] = set()

    for province in provinces:
        p_code = int(province["code"])
        p_name = str(province["name"]).strip()
        p_folder = f"{p_code:02d} - {p_name}"
        validate_segment(p_folder, f"tỉnh {p_code}")
        if p_folder.casefold() in seen_province_folders:
            raise ValueError(f"Trùng tên thư mục tỉnh: {p_folder}")
        seen_province_folders.add(p_folder.casefold())

        wards = province.get("wards", [])
        total_wards += len(wards)
        seen_wards: set[str] = set()
        for ward in wards:
            w_name = str(ward["name"]).strip()
            validate_segment(w_name, f"{p_folder} / {ward.get('code')}")
            key = w_name.casefold()
            if key in seen_wards:
                raise ValueError(f"Trùng tên đơn vị cấp xã trong {p_folder}: {w_name}")
            seen_wards.add(key)

    if total_wards != EXPECTED_WARDS:
        raise ValueError(
            f"Số lượng phường/xã/đặc khu không khớp: {total_wards} != {EXPECTED_WARDS}"
        )


def build_folders_and_index(provinces: list[dict], root_dir: Path) -> tuple[int, int]:
    """Create the 2-level folder tree and write JSON/CSV lookup files."""
    root_dir.mkdir(parents=True, exist_ok=True)
    sorted_provinces = sorted(provinces, key=lambda p: int(p["code"]))

    json_path = root_dir / "_danh_muc_hanh_chinh_2025.json"
    json_path.write_text(
        json.dumps(sorted_provinces, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    csv_path = root_dir / "_danh_muc_hanh_chinh_2025.csv"
    province_count = 0
    ward_count = 0

    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "MaTinh",
                "TenTinh",
                "LoaiTinh",
                "MaXaPhuong",
                "TenXaPhuong",
                "LoaiXaPhuong",
                "DuongDanThuMuc",
            ]
        )

        for province in sorted_provinces:
            p_code = int(province["code"])
            p_name = str(province["name"]).strip()
            p_type = str(province.get("division_type", "")).strip()
            p_folder_name = f"{p_code:02d} - {p_name}"
            p_dir = root_dir / p_folder_name
            p_dir.mkdir(parents=True, exist_ok=True)
            province_count += 1

            wards = sorted(province.get("wards", []), key=lambda w: int(w["code"]))
            for ward in wards:
                w_code = int(ward["code"])
                w_name = str(ward["name"]).strip()
                w_type = str(ward.get("division_type", "")).strip()
                w_dir = p_dir / w_name
                w_dir.mkdir(parents=True, exist_ok=True)
                ward_count += 1

                rel_path = f"{p_folder_name}/{w_name}"
                writer.writerow(
                    [
                        f"{p_code:02d}",
                        p_name,
                        p_type,
                        f"{w_code:05d}",
                        w_name,
                        w_type,
                        rel_path,
                    ]
                )

    return province_count, ward_count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tạo cây thư mục 34 tỉnh/thành và 3.321 phường/xã/đặc khu Việt Nam."
    )
    parser.add_argument(
        "--root",
        default="HoSo-VietNam",
        help="Thư mục gốc để tạo cây thư mục (mặc định: HoSo-VietNam)",
    )
    parser.add_argument(
        "--from-json",
        type=Path,
        default=None,
        help="Đường dẫn file JSON offline thay vì tải từ API",
    )
    args = parser.parse_args()

    provinces = load_data(args.from_json)
    validate_dataset(provinces)

    root_dir = Path(args.root).resolve()
    p_count, w_count = build_folders_and_index(provinces, root_dir)
    print(f"Created {p_count} province folders and {w_count} ward folders in: {root_dir}")


if __name__ == "__main__":
    main()
