"""Định dạng an toàn tab mục lục trực tiếp trên Google Sheets, chống lỗi biến cột C/F thành số serial.

Nguyên nhân lỗi thường gặp:
- Khi dữ liệu trên Google Sheets từng được nhập/dán không có định dạng Text (`@`),
  cột C (`02/01/2008`) và cột F (`1-2`) bị Sheets lưu ngầm dưới dạng `numberValue` (serial như `39449`, `46054`)
  kèm định dạng hiển thị Date.
- Nếu chạy `repeatCell` gán `numberFormat: TEXT` trực tiếp lên các ô đang giữ `numberValue`,
  Google Sheets sẽ bỏ hiển thị ngày và lộ ra số serial (`39449`, `46054`).

Quy trình an toàn bắt buộc của script này:
1. Đọc đồng thời `FORMATTED_VALUE` và `UNFORMATTED_VALUE` TRƯỚC khi đổi `numberFormat`.
2. Chuẩn hóa & ghi lại chuỗi sạch cho các cột chuỗi (`B`, `C`, `F`, và `H` nếu có) bằng
   `gsheets mutate batch --value-input RAW` để ép mọi `numberValue` thành `stringValue`.
3. Chỉ SAU KHI bước 2 hoàn tất mới chạy `raw-batch` áp dụng font Times New Roman 15,
   viền đen, tự giãn dòng, độ rộng cột chuẩn và khóa `numberFormat: TEXT` (`@`) từ cột `B` trở đi.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from format_output_excel import COL_WIDTHS_PX  # noqa: E402

SKIP_TABS = {
    "Trang tính3",
    "BAO_CAO_KIEM_TRA",
}
SKIP_SUBSTRINGS = ("test", "mẫu", "mau", "báo cáo", "bao_cao", "danh mục", "tiến độ", "thống kê")

BLACK = {"red": 0.0, "green": 0.0, "blue": 0.0}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
SOLID_BORDER = {"style": "SOLID", "width": 1, "color": BLACK}
NONE_BORDER = {"style": "NONE"}

# Map Excel/Google Sheets serial date back to dd/mm/yyyy if a raw serial slipped in
SHEETS_EPOCH = datetime.date(1899, 12, 30)
DMY_RE = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$")
MANGLED_DATE_SLASH_RE = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(20\d{2})\s*$")
MANGLED_ISO_RE = re.compile(r"^\s*(20\d{2})-(\d{1,2})-(\d{1,2})\s*$")


def _gsheets_bin() -> str:
    return shutil.which("gsheets") or "gsheets"


def _run_gsheets(args: list[str], capture: bool = False) -> str:
    cmd = [_gsheets_bin(), *args]
    res = subprocess.run(cmd, text=True, encoding="utf-8", capture_output=capture, check=False)
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip() if capture else f"exit code {res.returncode}"
        raise RuntimeError(f"Lệnh {' '.join(cmd)} thất bại: {detail}")
    return res.stdout if capture else ""


def _read_range(spreadsheet_id: str, rng: str, render_opt: str = "FORMATTED_VALUE") -> list[list[Any]]:
    args = ["readonly", "read", spreadsheet_id, rng, "--json"]
    if render_opt != "FORMATTED_VALUE":
        args.extend(["--value-render-option", render_opt])
    raw = _run_gsheets(args, capture=True).strip()
    if not raw or raw == "null":
        return []
    return json.loads(raw)


def _pad_dmy(text: str) -> str:
    m = DMY_RE.match(text)
    if not m:
        return text.strip()
    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{d:02d}/{mo:02d}/{y:04d}"


def _serial_to_dmy(serial: float | int) -> str:
    dt = SHEETS_EPOCH + datetime.timedelta(days=int(serial))
    return f"{dt.day:02d}/{dt.month:02d}/{dt.year:04d}"


def recover_safe_cell_text(
    col_idx_0: int,
    formatted_val: Any,
    unformatted_val: Any,
) -> tuple[str, bool]:
    """Return (safe_string, changed_from_serial) for text columns B(1), C(2), F(5), H(7)."""
    f_str = "" if formatted_val is None else str(formatted_val).strip()
    is_numeric = isinstance(unformatted_val, (int, float)) and not isinstance(unformatted_val, bool)

    if col_idx_0 == 2:  # C: Ngày tháng văn bản
        if is_numeric and 25000 <= float(unformatted_val) <= 60000:
            if DMY_RE.match(f_str):
                return _pad_dmy(f_str), True
            return _serial_to_dmy(unformatted_val), True
        if DMY_RE.match(f_str):
            padded = _pad_dmy(f_str)
            return padded, padded != f_str or is_numeric
        return f_str, is_numeric

    if col_idx_0 == 5:  # F: Tờ số / Trang số
        if is_numeric and 25000 <= float(unformatted_val) <= 60000:
            # Sheets parsed "1-2" or "10-12" into a date serial!
            if f_str and not f_str.isdigit():
                m_slash = MANGLED_DATE_SLASH_RE.match(f_str)
                m_iso = MANGLED_ISO_RE.match(f_str)
                if m_slash:
                    return f"{int(m_slash.group(1))}-{int(m_slash.group(2))}", True
                if m_iso:
                    return f"{int(m_iso.group(3))}-{int(m_iso.group(2))}", True
                return f_str, True
            dt = SHEETS_EPOCH + datetime.timedelta(days=int(unformatted_val))
            return f"{dt.day}-{dt.month}", True
        if is_numeric:
            # Preserve leading zero if formatted_val has it (e.g. "01")
            return f_str or str(int(unformatted_val)), True
        return f_str, False

    # Columns B(1) or H(7)
    if is_numeric:
        return f_str or str(unformatted_val), True
    return f_str, False


def build_tab_format_requests(
    sheet_id: int,
    col_count: int,
    max_row: int,
    *,
    white_bg: bool = False,
    clear_notes: bool = False,
    cur_rows: int | None = None,
    cur_cols: int | None = None,
) -> list[dict[str, Any]]:
    """Build BatchUpdate requests for one sheet tab (after RAW string normalization)."""
    reqs: list[dict[str, Any]] = []

    if clear_notes and max_row > 4:
        reqs.append({
            "repeatCell": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 4,
                    "endRowIndex": max_row,
                    "startColumnIndex": 6,
                    "endColumnIndex": 7,
                },
                "cell": {},
                "fields": "userEnteredValue",
            }
        })

    for idx, letter in enumerate(("A", "B", "C", "D", "E", "F", "G")):
        reqs.append({
            "updateDimensionProperties": {
                "range": {
                    "sheetId": sheet_id,
                    "dimension": "COLUMNS",
                    "startIndex": idx,
                    "endIndex": idx + 1,
                },
                "properties": {"pixelSize": COL_WIDTHS_PX[letter]},
                "fields": "pixelSize",
            }
        })

    hdr_fmt: dict[str, Any] = {
        "textFormat": {"fontFamily": "Times New Roman", "fontSize": 15, "bold": True, "foregroundColor": BLACK},
        "horizontalAlignment": "CENTER",
        "verticalAlignment": "MIDDLE",
        "wrapStrategy": "WRAP",
    }
    hdr_fields = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy"
    if white_bg:
        hdr_fmt["backgroundColor"] = WHITE
        hdr_fields += ",backgroundColor"

    reqs.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 4, "startColumnIndex": 0, "endColumnIndex": col_count},
            "cell": {"userEnteredFormat": hdr_fmt},
            "fields": f"userEnteredFormat({hdr_fields})",
        }
    })

    if max_row > 4:
        # Format A5:A as pure integer/center/wrap without overriding numberFormat to TEXT
        data_fmt_a: dict[str, Any] = {
            "textFormat": {"fontFamily": "Times New Roman", "fontSize": 15, "bold": False, "foregroundColor": BLACK},
            "horizontalAlignment": "CENTER",
            "verticalAlignment": "MIDDLE",
            "wrapStrategy": "WRAP",
        }
        fields_a = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy"
        if white_bg:
            data_fmt_a["backgroundColor"] = WHITE
            fields_a += ",backgroundColor"

        reqs.append({
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 4, "endRowIndex": max_row, "startColumnIndex": 0, "endColumnIndex": 1},
                "cell": {"userEnteredFormat": data_fmt_a},
                "fields": f"userEnteredFormat({fields_a})",
            }
        })

        # Format B5:H as pure TEXT ("@") ONLY AFTER RAW string rewrite!
        data_fmt_rest: dict[str, Any] = {
            "textFormat": {"fontFamily": "Times New Roman", "fontSize": 15, "bold": False, "foregroundColor": BLACK},
            "horizontalAlignment": "CENTER",
            "verticalAlignment": "MIDDLE",
            "wrapStrategy": "WRAP",
            "numberFormat": {"type": "TEXT"},
        }
        fields_rest = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,numberFormat"
        if white_bg:
            data_fmt_rest["backgroundColor"] = WHITE
            fields_rest += ",backgroundColor"

        reqs.append({
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 4, "endRowIndex": max_row, "startColumnIndex": 1, "endColumnIndex": col_count},
                "cell": {"userEnteredFormat": data_fmt_rest},
                "fields": f"userEnteredFormat({fields_rest})",
            }
        })

    reqs.append({
        "updateBorders": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 3, "startColumnIndex": 0, "endColumnIndex": col_count},
            "top": NONE_BORDER, "bottom": NONE_BORDER, "left": NONE_BORDER, "right": NONE_BORDER,
            "innerHorizontal": NONE_BORDER, "innerVertical": NONE_BORDER,
        }
    })
    reqs.append({
        "updateBorders": {
            "range": {"sheetId": sheet_id, "startRowIndex": 3, "endRowIndex": max_row, "startColumnIndex": 0, "endColumnIndex": col_count},
            "top": SOLID_BORDER, "bottom": SOLID_BORDER, "left": SOLID_BORDER, "right": SOLID_BORDER,
            "innerHorizontal": SOLID_BORDER, "innerVertical": SOLID_BORDER,
        }
    })
    reqs.append({
        "autoResizeDimensions": {
            "dimensions": {"sheetId": sheet_id, "dimension": "ROWS", "startIndex": 0, "endIndex": max_row}
        }
    })
    if cur_rows != max_row or cur_cols != col_count:
        reqs.append({
            "updateSheetProperties": {
                "properties": {"sheetId": sheet_id, "gridProperties": {"rowCount": max_row, "columnCount": col_count}},
                "fields": "gridProperties(rowCount,columnCount)",
            }
        })

    return reqs


def _is_skippable(title: str) -> bool:
    if title in SKIP_TABS:
        return True
    low = title.lower()
    return any(k in low for k in SKIP_SUBSTRINGS)


def process_spreadsheet(
    spreadsheet_id: str,
    tabs: list[str] | None,
    *,
    apply: bool,
    white_bg: bool,
    clear_notes: bool,
) -> None:
    info = json.loads(_run_gsheets(["readonly", "info", spreadsheet_id, "--json"], capture=True))
    all_sheets = info.get("sheets", [])
    target_sheets = []
    wanted = set(tabs) if tabs else None
    for s in all_sheets:
        title = s["properties"]["title"]
        if wanted is not None:
            if title in wanted:
                target_sheets.append(s)
        elif not _is_skippable(title):
            target_sheets.append(s)

    if not target_sheets:
        print("Không có tab nào khớp điều kiện.")
        return

    raw_write_ops: list[dict[str, Any]] = []
    format_reqs: list[dict[str, Any]] = []
    fixed_cells_count = 0

    for s in target_sheets:
        props = s["properties"]
        title = props["title"]
        sid = int(props["sheetId"])
        cur_rows = int(props["gridProperties"]["rowCount"])
        cur_cols = int(props["gridProperties"]["columnCount"])
        read_cols = min(cur_cols, 8)
        end_col = "H" if read_cols >= 8 else "G"

        fmt_rows = _read_range(spreadsheet_id, f"'{title}'!A1:{end_col}{cur_rows}", "FORMATTED_VALUE")
        raw_rows = _read_range(spreadsheet_id, f"'{title}'!A1:{end_col}{cur_rows}", "UNFORMATTED_VALUE")
        if len(fmt_rows) < 4:
            continue

        hdr = fmt_rows[3]
        has_h = len(hdr) >= 8 and bool(str(hdr[7]).strip())
        col_count = 8 if has_h else 7

        last_row = 4
        for ri in range(4, len(fmt_rows)):
            if any(str(c).strip() for c in fmt_rows[ri][:col_count]):
                last_row = ri + 1

        if last_row > 4:
            # Recover any numeric/serial values in B(1), C(2), F(5), H(7) as clean text strings
            text_cols = [1, 2, 5] + ([7] if has_h else [])
            col_letters = {1: "B", 2: "C", 5: "F", 7: "H"}
            for cidx in text_cols:
                col_data = []
                col_dirty = False
                for r0 in range(4, last_row):
                    f_val = fmt_rows[r0][cidx] if r0 < len(fmt_rows) and cidx < len(fmt_rows[r0]) else ""
                    u_val = raw_rows[r0][cidx] if r0 < len(raw_rows) and cidx < len(raw_rows[r0]) else ""
                    safe_txt, dirty = recover_safe_cell_text(cidx, f_val, u_val)
                    col_data.append([safe_txt])
                    if dirty:
                        col_dirty = True
                        fixed_cells_count += 1
                if col_dirty:
                    col_let = col_letters[cidx]
                    raw_write_ops.append({
                        "op": "write",
                        "range": f"'{title}'!{col_let}5:{col_let}{last_row}",
                        "data": col_data,
                        "value_input": "RAW",
                    })

        format_reqs.extend(
            build_tab_format_requests(
                sid,
                col_count,
                last_row,
                white_bg=white_bg,
                clear_notes=clear_notes,
                cur_rows=cur_rows,
                cur_cols=cur_cols,
            )
        )

    print(f"Tabs mục tiêu: {len(target_sheets)} | Cột có ô serial cần ép về stringValue RAW: {len(raw_write_ops)} ({fixed_cells_count} ô)")
    print(f"Tổng format requests: {len(format_reqs)}")

    if not apply:
        print("[DRY-RUN] Chưa ghi lên Google Sheets. Thêm --apply để thực thi.")
        return

    tmp_dir = Path("temp") / f"safe_fmt_{spreadsheet_id[:8]}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for i in range(0, len(raw_write_ops), 60):
        fp = tmp_dir / f"raw_fix_{i // 60 + 1:02d}.json"
        fp.write_text(json.dumps(raw_write_ops[i:i + 60], ensure_ascii=False), encoding="utf-8")
        _run_gsheets(["mutate", "batch", spreadsheet_id, "-f", str(fp), "--value-input", "RAW"])

    for i in range(0, len(format_reqs), 350):
        fp = tmp_dir / f"fmt_{i // 350 + 1:02d}.json"
        fp.write_text(json.dumps({"requests": format_reqs[i:i + 350]}, ensure_ascii=False), encoding="utf-8")
        _run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", str(fp)])

    print("Hoàn tất định dạng an toàn (không lỗi ngày/serial cột C & F).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Format tab Google Sheets an toàn (chuyển serial C/F về string RAW trước khi khóa @ TEXT)."
    )
    parser.add_argument("spreadsheet_id", help="ID Google Spreadsheet")
    parser.add_argument("--tab", action="append", help="Tên tab cần format (lặp lại nhiều lần nếu cần; bỏ trống = tất cả tab mục lục)")
    parser.add_argument("--white-bg", action="store_true", help="Chuyển nền toàn bộ về màu trắng (#FFFFFF)")
    parser.add_argument("--clear-notes", action="store_true", help="Xóa trắng nội dung cột G (Ghi chú) từ hàng 5")
    parser.add_argument("--apply", action="store_true", help="Thực thi ghi lên Google Sheets (mặc định là dry-run)")
    args = parser.parse_args()

    process_spreadsheet(
        args.spreadsheet_id,
        args.tab,
        apply=args.apply,
        white_bg=args.white_bg,
        clear_notes=args.clear_notes,
    )


if __name__ == "__main__":
    main()
