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
import time
import unicodedata
from pathlib import Path
from typing import Any

import openpyxl

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from format_output_excel import COL_WIDTHS_PX  # noqa: E402

SKIP_TABS = {
    "DM",
    "HSKT",
    "Trang tính3",
    "BAO_CAO_KIEM_TRA",
    "HO_SO_DIEU_KHIEN",
    "HO_SO_LICH_SU",
}
SKIP_SUBSTRINGS = (
    "test",
    "mẫu",
    "mau",
    "báo cáo",
    "bao_cao",
    "danh mục",
    "tiến độ",
    "thống kê",
    "thong ke",
    "report",
    "trang tính",
    "dm lần",
    "cấu hình",
    "lỗi tư pháp",
    "danh sách màu",
)

BLACK = {"red": 0.0, "green": 0.0, "blue": 0.0}
BLACK_STYLE = {"rgbColor": BLACK}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
WHITE_STYLE = {"rgbColor": WHITE}
SOLID_BORDER = {"style": "SOLID", "width": 1, "color": BLACK, "colorStyle": BLACK_STYLE}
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
    backoffs = (5, 10, 15, 20)
    for attempt in range(len(backoffs) + 1):
        res = subprocess.run(cmd, text=True, encoding="utf-8", capture_output=True, check=False)
        if res.returncode == 0:
            if not capture and res.stdout:
                print(res.stdout, end="")
            return res.stdout if capture else ""
        detail = (res.stderr or res.stdout or "").strip()
        is_rate_limit = any(tok in detail for tok in ("RATE_LIMIT_EXCEEDED", "429", "Quota exceeded"))
        if is_rate_limit and attempt < len(backoffs):
            wait_s = backoffs[attempt]
            print(f"[Retry {attempt + 1}/{len(backoffs)}] Quota/rate limit, đợi {wait_s}s...")
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"Lệnh {' '.join(cmd)} thất bại: {detail or f'exit code {res.returncode}'}")
    raise RuntimeError(f"Lệnh {' '.join(cmd)} thất bại sau khi thử lại.")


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

    if col_idx_0 == 6:  # G: Ghi chú (chỉ ép serial ngày về chuỗi, giữ nguyên text/số khác)
        if is_numeric and 25000 <= float(unformatted_val) <= 60000:
            if DMY_RE.match(f_str):
                return _pad_dmy(f_str), True
            dt = SHEETS_EPOCH + datetime.timedelta(days=int(unformatted_val))
            if dt.year == 2026:
                return f"{dt.day:02d}/{dt.month:02d}", True
            return f"{dt.day:02d}/{dt.month:02d}/{dt.year:04d}", True
        return f_str, False

    # Columns B(1) or H(7)
    if is_numeric:
        return f_str or str(unformatted_val), True
    return f_str, False


def recover_from_xlsx_cell(
    col_idx_0: int,
    value: Any,
    number_format: str | None,
) -> tuple[str, bool]:
    """Recover clean string and dirty flag from an openpyxl-exported cell."""
    if value is None:
        return "", False
    if isinstance(value, (datetime.datetime, datetime.date)):
        if col_idx_0 == 2:
            return f"{value.day:02d}/{value.month:02d}/{value.year:04d}", True
        if col_idx_0 == 6:
            nf = str(number_format or "").lower()
            if "y" not in nf or value.year == 2026:
                return f"{value.day:02d}/{value.month:02d}", True
            return f"{value.day:02d}/{value.month:02d}/{value.year:04d}", True
        if col_idx_0 == 5:
            nf = str(number_format or "").lower()
            if "dd" in nf:
                return f"{value.day:02d}-{value.month:02d}", True
            return f"{value.day}-{value.month}", True
        return value.strftime("%d/%m/%Y"), True
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if col_idx_0 == 2 and 25000 <= float(value) <= 60000:
            return _serial_to_dmy(value), True
        if col_idx_0 == 6:
            if 25000 <= float(value) <= 60000:
                dt = SHEETS_EPOCH + datetime.timedelta(days=int(value))
                if dt.year == 2026:
                    return f"{dt.day:02d}/{dt.month:02d}", True
                return f"{dt.day:02d}/{dt.month:02d}/{dt.year:04d}", True
            if float(value) == int(value):
                return str(int(value)), False
            return str(value), False
        if col_idx_0 == 5 and 25000 <= float(value) <= 60000:
            dt = SHEETS_EPOCH + datetime.timedelta(days=int(value))
            return f"{dt.day}-{dt.month}", True
        if float(value) == int(value):
            return str(int(value)), True
        return str(value), True
    return str(value).strip(), False


def build_tab_format_requests(
    sheet_id: int,
    col_count: int,
    max_row: int,
    *,
    white_bg: bool = False,
    clear_notes: bool = False,
    cur_rows: int | None = None,
    cur_cols: int | None = None,
    existing_merges: list[dict[str, Any]] | None = None,
    ensure_header_merges: bool = False,
    hide_col_h: bool = False,
) -> list[dict[str, Any]]:
    """Build BatchUpdate requests for one sheet tab (after RAW string normalization)."""
    reqs: list[dict[str, Any]] = []

    if ensure_header_merges:
        merge_tuples = [
            (
                int(m.get("startRowIndex", 0)),
                int(m.get("endRowIndex", 0)),
                int(m.get("startColumnIndex", 0)),
                int(m.get("endColumnIndex", 0)),
            )
            for m in (existing_merges or [])
        ]
        merge_set = set(merge_tuples)
        need_fix = any((r_idx, r_idx + 1, 0, col_count) not in merge_set for r_idx in (0, 1, 2))
        if need_fix:
            # First unmerge every existing merge that overlaps rows 0..2 and cols 0..col_count
            for sr, er, sc, ec in merge_tuples:
                if sr < 3 and er > 0 and sc < col_count and ec > 0:
                    reqs.append({
                        "unmergeCells": {
                            "range": {
                                "sheetId": sheet_id,
                                "startRowIndex": sr,
                                "endRowIndex": er,
                                "startColumnIndex": sc,
                                "endColumnIndex": ec,
                            }
                        }
                    })
            for r_idx in (0, 1, 2):
                row_range = {
                    "sheetId": sheet_id,
                    "startRowIndex": r_idx,
                    "endRowIndex": r_idx + 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": col_count,
                }
                reqs.append({
                    "repeatCell": {
                        "range": {
                            "sheetId": sheet_id,
                            "startRowIndex": r_idx,
                            "endRowIndex": r_idx + 1,
                            "startColumnIndex": 1,
                            "endColumnIndex": col_count,
                        },
                        "cell": {},
                        "fields": "userEnteredValue",
                    }
                })
                reqs.append({
                    "mergeCells": {
                        "range": row_range,
                        "mergeType": "MERGE_ALL",
                    }
                })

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
        "textFormat": {
            "fontFamily": "Times New Roman",
            "fontSize": 15,
            "bold": True,
            "foregroundColor": BLACK,
            "foregroundColorStyle": BLACK_STYLE,
        },
        "horizontalAlignment": "CENTER",
        "verticalAlignment": "MIDDLE",
        "wrapStrategy": "WRAP",
    }
    hdr_fields = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy"
    if white_bg:
        hdr_fmt["backgroundColor"] = WHITE
        hdr_fmt["backgroundColorStyle"] = WHITE_STYLE
        hdr_fields += ",backgroundColor,backgroundColorStyle"

    reqs.append({
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 4, "startColumnIndex": 0, "endColumnIndex": col_count},
            "cell": {"userEnteredFormat": hdr_fmt},
            "fields": f"userEnteredFormat({hdr_fields}),textFormatRuns",
        }
    })

    if max_row > 4:
        # Format A5:A as pure integer/center/wrap without overriding numberFormat to TEXT
        data_fmt_a: dict[str, Any] = {
            "textFormat": {
                "fontFamily": "Times New Roman",
                "fontSize": 15,
                "bold": False,
                "foregroundColor": BLACK,
                "foregroundColorStyle": BLACK_STYLE,
            },
            "horizontalAlignment": "CENTER",
            "verticalAlignment": "MIDDLE",
            "wrapStrategy": "WRAP",
        }
        fields_a = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy"
        if white_bg:
            data_fmt_a["backgroundColor"] = WHITE
            data_fmt_a["backgroundColorStyle"] = WHITE_STYLE
            fields_a += ",backgroundColor,backgroundColorStyle"

        reqs.append({
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 4, "endRowIndex": max_row, "startColumnIndex": 0, "endColumnIndex": 1},
                "cell": {"userEnteredFormat": data_fmt_a},
                "fields": f"userEnteredFormat({fields_a}),textFormatRuns",
            }
        })

        # Format B5:H as pure TEXT ("@") ONLY AFTER RAW string rewrite!
        data_fmt_rest: dict[str, Any] = {
            "textFormat": {
                "fontFamily": "Times New Roman",
                "fontSize": 15,
                "bold": False,
                "foregroundColor": BLACK,
                "foregroundColorStyle": BLACK_STYLE,
            },
            "horizontalAlignment": "CENTER",
            "verticalAlignment": "MIDDLE",
            "wrapStrategy": "WRAP",
            "numberFormat": {"type": "TEXT"},
        }
        fields_rest = "textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,numberFormat"
        if white_bg:
            data_fmt_rest["backgroundColor"] = WHITE
            data_fmt_rest["backgroundColorStyle"] = WHITE_STYLE
            fields_rest += ",backgroundColor,backgroundColorStyle"

        reqs.append({
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 4, "endRowIndex": max_row, "startColumnIndex": 1, "endColumnIndex": col_count},
                "cell": {"userEnteredFormat": data_fmt_rest},
                "fields": f"userEnteredFormat({fields_rest}),textFormatRuns",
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

    if hide_col_h and col_count >= 8:
        reqs.append({
            "updateDimensionProperties": {
                "range": {
                    "sheetId": sheet_id,
                    "dimension": "COLUMNS",
                    "startIndex": 7,
                    "endIndex": 8,
                },
                "properties": {"hiddenByUser": True},
                "fields": "hiddenByUser",
            }
        })

    return reqs


def _is_skippable(title: str) -> bool:
    if title in SKIP_TABS or title.startswith("__"):
        return True
    low = unicodedata.normalize("NFC", title).lower()
    return any(k in low for k in SKIP_SUBSTRINGS)


def _find_columns_to_delete(ws: Any, delete_header: str) -> tuple[list[int], int]:
    """Return (sorted_desc_1based_cols_to_delete, spacer_h_count) for a worksheet."""
    target_hdr = unicodedata.normalize("NFC", delete_header).strip().upper()
    cols_to_del: set[int] = set()
    for c in range(1, ws.max_column + 1):
        val = unicodedata.normalize("NFC", str(ws.cell(4, c).value or "")).strip().upper()
        if val == target_hdr:
            cols_to_del.add(c)

    spacer_h = 0
    if 8 not in cols_to_del and ws.max_column >= 9:
        col8_empty = all(
            str(ws.cell(r, 8).value or "").strip() == ""
            for r in range(1, ws.max_row + 1)
        )
        col9_has_content = any(
            str(ws.cell(r, 9).value or "").strip() != ""
            for r in range(1, ws.max_row + 1)
        )
        if col8_empty and col9_has_content:
            cols_to_del.add(8)
            spacer_h = 1

    return sorted(cols_to_del, reverse=True), spacer_h


def process_spreadsheet(
    spreadsheet_id: str,
    tabs: list[str] | None,
    *,
    apply: bool,
    white_bg: bool,
    clear_notes: bool,
    from_export: bool = False,
    delete_header: str | None = None,
    hide_col_h: bool = False,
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

    tmp_dir = Path("temp") / f"safe_fmt_{spreadsheet_id[:8]}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    use_export = from_export or bool(delete_header) or (tabs is None and len(target_sheets) > 10)
    wb = None
    if use_export:
        export_path = tmp_dir / "source.xlsx"
        _run_gsheets(["readonly", "export", spreadsheet_id, str(export_path), "--format", "xlsx"])
        wb = openpyxl.load_workbook(export_path, data_only=False)

    # Phase 1: Delete specified header column(s) + any empty spacer col H before col I
    if delete_header and wb is not None:
        del_reqs: list[dict[str, Any]] = []
        del_tabs = 0
        spacer_h_tabs = 0
        for s in target_sheets:
            props = s["properties"]
            title = props["title"]
            sheet_key = title[:31]
            if sheet_key not in wb.sheetnames:
                continue
            sid = int(props.get("sheetId", 0))
            ws = wb[sheet_key]
            cols_desc, spacer_h = _find_columns_to_delete(ws, delete_header)
            if cols_desc:
                del_tabs += 1
                spacer_h_tabs += spacer_h
                for c in cols_desc:
                    del_reqs.append({
                        "deleteDimension": {
                            "range": {
                                "sheetId": sid,
                                "dimension": "COLUMNS",
                                "startIndex": c - 1,
                                "endIndex": c,
                            }
                        }
                    })
        print(
            f"[Phase 1] Tabs mục tiêu: {len(target_sheets)} | "
            f"Cột cần xóa: {len(del_reqs)} (trên {del_tabs} tab; "
            f"trong đó {len(del_reqs) - spacer_h_tabs} cột '{delete_header}' + {spacer_h_tabs} cột H trống đệm trước cột I)"
        )
        if apply and del_reqs:
            for i in range(0, len(del_reqs), 200):
                if i > 0:
                    time.sleep(0.5)
                fp = tmp_dir / f"del_{i // 200 + 1:02d}.json"
                fp.write_text(json.dumps({"requests": del_reqs[i:i + 200]}, ensure_ascii=False), encoding="utf-8")
                _run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", str(fp)])
            print("[Phase 1] Đã xóa cột xong. Đang đọc lại info và export trạng thái mới...")
            info = json.loads(_run_gsheets(["readonly", "info", spreadsheet_id, "--json"], capture=True))
            all_sheets = info.get("sheets", [])
            target_sheets = [
                s for s in all_sheets
                if (s["properties"]["title"] in wanted if wanted is not None else not _is_skippable(s["properties"]["title"]))
            ]
            export_path = tmp_dir / "source_after_del.xlsx"
            _run_gsheets(["readonly", "export", spreadsheet_id, str(export_path), "--format", "xlsx"])
            wb = openpyxl.load_workbook(export_path, data_only=False)

    raw_write_ops: list[dict[str, Any]] = []
    format_reqs: list[dict[str, Any]] = []
    fixed_cells_count = 0
    hide_h_count = 0

    for s in target_sheets:
        props = s["properties"]
        title = props["title"]
        sid = int(props.get("sheetId", 0))
        cur_rows = int(props["gridProperties"]["rowCount"])
        cur_cols = int(props["gridProperties"]["columnCount"])
        existing_merges = s.get("merges", [])

        if wb is not None:
            sheet_key = title[:31]
            if sheet_key not in wb.sheetnames:
                continue
            ws = wb[sheet_key]
            if ws.max_row < 4:
                continue
            hdr = [ws.cell(4, c).value for c in range(1, min(ws.max_column, 8) + 1)]
            has_h_hdr = len(hdr) >= 8 and bool(str(hdr[7] or "").strip())

            last_row = 4
            for r in range(5, ws.max_row + 1):
                if any(ws.cell(r, c).value is not None and str(ws.cell(r, c).value).strip() != "" for c in range(2, min(ws.max_column, 8) + 1)):
                    last_row = r

            has_h_data = False
            if not has_h_hdr and ws.max_column >= 8 and last_row > 4:
                has_h_data = any(
                    ws.cell(r, 8).value is not None and str(ws.cell(r, 8).value).strip() != ""
                    for r in range(5, last_row + 1)
                )
            has_h = has_h_hdr or has_h_data
            col_count = 8 if has_h else 7

            if last_row > 4:
                text_cols = [1, 2, 5, 6] + ([7] if has_h else [])
                col_letters = {1: "B", 2: "C", 5: "F", 6: "G", 7: "H"}
                for cidx in text_cols:
                    col_data = []
                    col_dirty = False
                    for r_num in range(5, last_row + 1):
                        cell = ws.cell(r_num, cidx + 1)
                        safe_txt, dirty = recover_from_xlsx_cell(cidx, cell.value, cell.number_format)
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

            header_tail_empty = all(
                str(ws.cell(r_num, c_num).value or "").strip() == ""
                for r_num in (1, 2, 3)
                for c_num in range(2, col_count + 1)
            )
        else:
            read_cols = min(cur_cols, 8)
            end_col = "H" if read_cols >= 8 else "G"

            fmt_rows = _read_range(spreadsheet_id, f"'{title}'!A1:{end_col}{cur_rows}", "FORMATTED_VALUE")
            raw_rows = _read_range(spreadsheet_id, f"'{title}'!A1:{end_col}{cur_rows}", "UNFORMATTED_VALUE")
            if len(fmt_rows) < 4:
                continue

            hdr = fmt_rows[3]
            has_h_hdr = len(hdr) >= 8 and bool(str(hdr[7]).strip())

            last_row = 4
            for ri in range(4, len(fmt_rows)):
                if any(str(c).strip() for c in fmt_rows[ri][1:min(len(fmt_rows[ri]), 8)]):
                    last_row = ri + 1

            has_h_data = False
            if not has_h_hdr and last_row > 4:
                has_h_data = any(
                    len(fmt_rows[ri]) >= 8 and str(fmt_rows[ri][7]).strip()
                    for ri in range(4, last_row)
                )
            has_h = has_h_hdr or has_h_data
            col_count = 8 if has_h else 7

            if last_row > 4:
                # Recover any numeric/serial values in B(1), C(2), F(5), G(6), H(7) as clean text strings
                text_cols = [1, 2, 5, 6] + ([7] if has_h else [])
                col_letters = {1: "B", 2: "C", 5: "F", 6: "G", 7: "H"}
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

            header_tail_empty = all(
                str((fmt_rows[r0][c0] if r0 < len(fmt_rows) and c0 < len(fmt_rows[r0]) else "") or "").strip() == ""
                for r0 in (0, 1, 2)
                for c0 in range(1, col_count)
            )

        if hide_col_h and col_count >= 8:
            hide_h_count += 1

        format_reqs.extend(
            build_tab_format_requests(
                sid,
                col_count,
                last_row,
                white_bg=white_bg,
                clear_notes=clear_notes,
                cur_rows=cur_rows,
                cur_cols=cur_cols,
                existing_merges=existing_merges,
                ensure_header_merges=header_tail_empty,
                hide_col_h=hide_col_h,
            )
        )

    print(f"Tabs mục tiêu: {len(target_sheets)} | Cột có ô serial cần ép về stringValue RAW: {len(raw_write_ops)} ({fixed_cells_count} ô)")
    print(f"Tổng format requests: {len(format_reqs)} | Tabs sẽ ẩn cột H: {hide_h_count}")

    if not apply:
        print("[DRY-RUN] Chưa ghi lên Google Sheets. Thêm --apply để thực thi.")
        return

    for i in range(0, len(raw_write_ops), 60):
        if i > 0:
            time.sleep(0.5)
        fp = tmp_dir / f"raw_fix_{i // 60 + 1:02d}.json"
        fp.write_text(json.dumps(raw_write_ops[i:i + 60], ensure_ascii=False), encoding="utf-8")
        _run_gsheets(["mutate", "batch", spreadsheet_id, "-f", str(fp), "--value-input", "RAW"])

    for i in range(0, len(format_reqs), 350):
        if i > 0:
            time.sleep(0.5)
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
    parser.add_argument("--from-export", action="store_true", help="Đọc dữ liệu qua export .xlsx một lần (nhanh cho nhiều tab)")
    parser.add_argument("--delete-header", help="Xóa mọi cột có tiêu đề hàng 4 khớp (không phân biệt hoa/thường) trước khi format")
    parser.add_argument("--hide-col-h", action="store_true", help="Ẩn cột H (hiddenByUser=true) trên các tab có 8 cột")
    parser.add_argument("--apply", action="store_true", help="Thực thi ghi lên Google Sheets (mặc định là dry-run)")
    args = parser.parse_args()

    process_spreadsheet(
        args.spreadsheet_id,
        args.tab,
        apply=args.apply,
        white_bg=args.white_bg,
        clear_notes=args.clear_notes,
        from_export=args.from_export,
        delete_header=args.delete_header,
        hide_col_h=args.hide_col_h,
    )


if __name__ == "__main__":
    main()
