"""Đẩy dữ liệu từ file .xlsx đã chuẩn hóa lên tab Google Sheets kèm định dạng đồng bộ."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from format_output_excel import COL_WIDTHS_PX, RED_DATA_COLS, clean_text, is_red_fill  # noqa: E402


def _gsheets_bin() -> str:
    return shutil.which("gsheets") or "gsheets"


def _run_gsheets(args: list[str], capture: bool = False) -> str:
    cmd = [_gsheets_bin(), *args]
    res = subprocess.run(cmd, text=True, encoding="utf-8", capture_output=capture, check=False)
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip() if capture else f"exit code {res.returncode}"
        raise RuntimeError(f"Lệnh {' '.join(cmd)} thất bại: {detail}")
    return res.stdout if capture else ""


def get_sheet_props(spreadsheet_id: str, tab_name: str) -> tuple[int, int, int, list[dict]]:
    """Tra cứu (sheetId, rowCount, columnCount, merges) của tab_name trên Google Sheets."""
    raw = _run_gsheets(["readonly", "info", spreadsheet_id, "--json"], capture=True)
    info = json.loads(raw)
    sheets = info.get("sheets", [])
    for item in sheets:
        props = item.get("properties", {})
        if props.get("title") == tab_name:
            grid = props.get("gridProperties", {})
            return (
                int(props.get("sheetId", 0)),
                int(grid.get("rowCount", 1000)),
                int(grid.get("columnCount", 26)),
                list(item.get("merges", [])),
            )
    available = ", ".join(repr(s.get("properties", {}).get("title")) for s in sheets[:15])
    raise ValueError(f"Không tìm thấy tab {tab_name!r} trong spreadsheet {spreadsheet_id}. Một số tab hiện có: {available}")


def _cell_json_value(val: object) -> int | str:
    if val is None:
        return ""
    if isinstance(val, bool):
        return str(val)
    if isinstance(val, int):
        return val
    return str(val)


def build_write_rows(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    col_count: int,
    include_header: bool,
) -> tuple[int, list[list[int | str]], int]:
    """Chuẩn bị ma trận dữ liệu (bỏ các dòng không có dữ liệu); trả về (start_row_1based, rows, effective_max_row)."""
    rows: list[list[int | str]] = []
    if include_header:
        a1_val = ws.cell(1, 1).value
        a2_val = ws.cell(2, 1).value
        a3_val = ws.cell(3, 1).value
        if isinstance(a1_val, str) and "\n" in a1_val and a2_val is None and a3_val is None:
            parts = [p.strip() for p in a1_val.split("\n") if p.strip()]
            for i in range(3):
                line = parts[i] if i < len(parts) else ""
                rows.append([line] + [""] * (col_count - 1))
        else:
            for r in (1, 2, 3):
                rows.append([_cell_json_value(ws.cell(r, c).value) for c in range(1, col_count + 1)])
        start_row = 1
    else:
        start_row = 4

    rows.append([_cell_json_value(ws.cell(4, c).value) for c in range(1, col_count + 1)])
    data_count = 0
    for r in range(5, ws.max_row + 1):
        if not any(clean_text(ws.cell(r, c).value) is not None for c in range(2, col_count + 1)):
            continue
        rows.append([_cell_json_value(ws.cell(r, c).value) for c in range(1, col_count + 1)])
        data_count += 1

    effective_max_row = 4 + data_count
    return start_row, rows, effective_max_row


def collect_red_cells(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    col_count: int,
) -> list[tuple[int, int]]:
    """Return 0-based (row_idx, col_idx) coordinates of solid red cells in columns B, C, F for non-empty data rows."""
    red_cells: list[tuple[int, int]] = []
    data_idx = 0
    for r in range(5, ws.max_row + 1):
        if not any(clean_text(ws.cell(r, c).value) is not None for c in range(2, col_count + 1)):
            continue
        out_row_0 = 4 + data_idx
        for c in RED_DATA_COLS:
            if c <= col_count and is_red_fill(ws.cell(r, c)):
                red_cells.append((out_row_0, c - 1))
        data_idx += 1
    return red_cells


def build_format_requests(
    sheet_id: int,
    col_count: int,
    max_row: int,
    merges: list[dict] | None = None,
    red_cells: list[tuple[int, int]] | None = None,
) -> dict:
    """Tạo BatchUpdateSpreadsheetRequest đặt độ rộng pixel, font Times New Roman 15, căn giữa, wrap, viền và nền đỏ ô lỗi."""
    requests: list[dict] = []

    for idx in range(col_count):
        col_letter = openpyxl.utils.get_column_letter(idx + 1)
        requests.append(
            {
                "updateDimensionProperties": {
                    "range": {
                        "sheetId": sheet_id,
                        "dimension": "COLUMNS",
                        "startIndex": idx,
                        "endIndex": idx + 1,
                    },
                    "properties": {"pixelSize": COL_WIDTHS_PX[col_letter]},
                    "fields": "pixelSize",
                }
            }
        )

    black = {"red": 0, "green": 0, "blue": 0}
    black_style = {"rgbColor": black}
    requests.append(
        {
            "repeatCell": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 0,
                    "endRowIndex": 4,
                    "startColumnIndex": 0,
                    "endColumnIndex": col_count,
                },
                "cell": {
                    "userEnteredFormat": {
                        "textFormat": {
                            "fontFamily": "Times New Roman",
                            "fontSize": 15,
                            "bold": True,
                            "foregroundColor": black,
                            "foregroundColorStyle": black_style,
                        },
                        "horizontalAlignment": "CENTER",
                        "verticalAlignment": "MIDDLE",
                        "wrapStrategy": "WRAP",
                    }
                },
                "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,wrapStrategy),textFormatRuns",
            }
        }
    )

    if max_row > 4:
        white = {"red": 1, "green": 1, "blue": 1}
        red = {"red": 1, "green": 0, "blue": 0}
        requests.append(
            {
                "repeatCell": {
                    "range": {
                        "sheetId": sheet_id,
                        "startRowIndex": 4,
                        "endRowIndex": max_row,
                        "startColumnIndex": 0,
                        "endColumnIndex": col_count,
                    },
                    "cell": {
                        "userEnteredFormat": {
                            "textFormat": {
                                "fontFamily": "Times New Roman",
                                "fontSize": 15,
                                "bold": False,
                                "foregroundColor": black,
                                "foregroundColorStyle": black_style,
                            },
                            "horizontalAlignment": "CENTER",
                            "verticalAlignment": "MIDDLE",
                            "wrapStrategy": "WRAP",
                            "numberFormat": {"type": "TEXT"},
                            "backgroundColor": white,
                        }
                    },
                    "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,numberFormat,backgroundColor),textFormatRuns",
                }
            }
        )
        for r0, c0 in red_cells or []:
            requests.append(
                {
                    "repeatCell": {
                        "range": {
                            "sheetId": sheet_id,
                            "startRowIndex": r0,
                            "endRowIndex": r0 + 1,
                            "startColumnIndex": c0,
                            "endColumnIndex": c0 + 1,
                        },
                        "cell": {
                            "userEnteredFormat": {
                                "backgroundColor": red,
                            }
                        },
                        "fields": "userEnteredFormat.backgroundColor",
                    }
                }
            )

    solid_border = {"style": "SOLID", "width": 1, "color": black, "colorStyle": black_style}
    requests.append(
        {
            "updateBorders": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 3,
                    "endRowIndex": max_row,
                    "startColumnIndex": 0,
                    "endColumnIndex": col_count,
                },
                "top": solid_border,
                "bottom": solid_border,
                "left": solid_border,
                "right": solid_border,
                "innerHorizontal": solid_border,
                "innerVertical": solid_border,
            }
        }
    )

    requests.append(
        {
            "autoResizeDimensions": {
                "dimensions": {
                    "sheetId": sheet_id,
                    "dimension": "ROWS",
                    "startIndex": 0,
                    "endIndex": max_row,
                }
            }
        }
    )

    existing_header_merges = {
        (int(m.get("startRowIndex", 0)), int(m.get("endRowIndex", 0)), int(m.get("startColumnIndex", 0)), int(m.get("endColumnIndex", 0)))
        for m in (merges or [])
    }
    for r in range(3):
        if (r, r + 1, 0, col_count) not in existing_header_merges:
            requests.append(
                {
                    "mergeCells": {
                        "range": {
                            "sheetId": sheet_id,
                            "startRowIndex": r,
                            "endRowIndex": r + 1,
                            "startColumnIndex": 0,
                            "endColumnIndex": col_count,
                        },
                        "mergeType": "MERGE_ALL",
                    }
                }
            )

    for merge in merges or []:
        if int(merge.get("endRowIndex", 0)) > max_row or int(merge.get("endColumnIndex", 0)) > col_count:
            requests.append({"unmergeCells": {"range": merge}})

    requests.append(
        {
            "updateSheetProperties": {
                "properties": {
                    "sheetId": sheet_id,
                    "gridProperties": {
                        "rowCount": max_row,
                        "columnCount": col_count,
                    },
                },
                "fields": "gridProperties(rowCount,columnCount)",
            }
        }
    )

    return {"requests": requests}


def push_xlsx_to_gsheet(
    xlsx_path: Path,
    spreadsheet_id: str,
    tab_name: str,
    include_header: bool = False,
) -> None:
    """Đẩy nội dung và định dạng từ xlsx_path lên tab_name của Google Sheets."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb.active
    col_count = ws.max_column
    if col_count not in (7, 8):
        wb.close()
        raise ValueError(f"Số cột của {xlsx_path} phải là 7 hoặc 8, hiện tại: {col_count}")

    start_row, rows, max_row = build_write_rows(ws, col_count, include_header=include_header)
    red_cells = collect_red_cells(ws, col_count)
    wb.close()

    sheet_id, cur_rows, cur_cols, merges = get_sheet_props(spreadsheet_id, tab_name)
    end_col = openpyxl.utils.get_column_letter(col_count)
    target_range = f"'{tab_name}'!A{start_row}:{end_col}{max_row}"

    temp_dir = Path("temp") / xlsx_path.stem
    temp_dir.mkdir(parents=True, exist_ok=True)
    write_json_path = temp_dir / "gsheets_write.json"
    format_json_path = temp_dir / "gsheets_format.json"

    if cur_rows < max_row or cur_cols < col_count:
        expand_json_path = temp_dir / "gsheets_expand.json"
        expand_payload = {
            "requests": [
                {
                    "updateSheetProperties": {
                        "properties": {
                            "sheetId": sheet_id,
                            "gridProperties": {
                                "rowCount": max(cur_rows, max_row),
                                "columnCount": max(cur_cols, col_count),
                            },
                        },
                        "fields": "gridProperties(rowCount,columnCount)",
                    }
                }
            ]
        }
        expand_json_path.write_text(json.dumps(expand_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        _run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", str(expand_json_path)])

    write_payload = [{"op": "write", "range": target_range, "data": rows}]
    write_json_path.write_text(json.dumps(write_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    format_payload = build_format_requests(sheet_id, col_count, max_row, merges=merges, red_cells=red_cells)
    format_json_path.write_text(json.dumps(format_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    _run_gsheets(["mutate", "batch", spreadsheet_id, "-f", str(write_json_path), "--value-input", "RAW"])
    _run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", str(format_json_path)])
    print(f"Đã đẩy {len(rows)} hàng lên {target_range} (sheetId={sheet_id}, grid={max_row}x{col_count}) và áp dụng định dạng chuẩn.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Đẩy dữ liệu từ file .xlsx lên tab Google Sheets kèm độ rộng cột pixel và cỡ chữ 15."
    )
    parser.add_argument("xlsx_path", type=Path, help="Đường dẫn file .xlsx nguồn")
    parser.add_argument("spreadsheet_id", help="ID của Google Spreadsheet")
    parser.add_argument("tab_name", help="Tên tab trên Google Sheets")
    parser.add_argument(
        "--include-header",
        action="store_true",
        help="Ghi cả 3 dòng tiêu đề A1:A3 (mặc định giữ nguyên A1:G3 và ghi từ dòng 4)",
    )
    args = parser.parse_args()
    push_xlsx_to_gsheet(args.xlsx_path, args.spreadsheet_id, args.tab_name, include_header=args.include_header)


if __name__ == "__main__":
    main()
