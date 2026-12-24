"""Kiểm tra chuẩn định dạng cho mọi file .xlsx trong một thư mục output.

Dùng: python tools/check_output_xlsx.py "<thư_mục_output>" [--strict]
- Gọi lại đúng bộ kiểm tra check_xlsx_for_gsheet (docs/excel_googlesheet_rules.md mục 5).
- Thêm kiểm tra: tên file .xlsx phải trùng tên file PDF trong thư mục input (nếu có).
- Thoát mã 1 nếu có file lỗi (--strict coi cả file thiếu PDF tương ứng là lỗi).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from format_output_excel import check_xlsx_for_gsheet  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    out_dir = Path(sys.argv[1])
    strict = "--strict" in sys.argv
    input_dir = out_dir.parent / "input"
    pdf_stems = {p.stem for p in input_dir.glob("*.pdf")} if input_dir.is_dir() else set()

    files = sorted(out_dir.glob("*.xlsx"))
    if not files:
        print(f"Không có file .xlsx trong {out_dir}")
        return 1

    failed = 0
    for f in files:
        errs = check_xlsx_for_gsheet(f)
        if pdf_stems and f.stem not in pdf_stems:
            errs.append(f"Tên file không khớp PDF nào trong {input_dir}")
        if errs:
            failed += 1
            print(f"[LỖI] {f.name}: {len(errs)} lỗi")
            for e in errs[:5]:
                print(f"    - {e}")
        else:
            print(f"[OK]  {f.name}")
    print(f"Tổng: {len(files)} file, lỗi: {failed}")
    return 1 if failed or (strict and not pdf_stems) else 0


if __name__ == "__main__":
    sys.exit(main())
