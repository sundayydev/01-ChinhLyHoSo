"""Chuẩn hóa định dạng các file .xlsx đầu ra theo mẫu sheet 01-01 và quy tắc Google Sheets."""

from __future__ import annotations

import argparse
import datetime
import io
import os
import re
import zipfile
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

INVALID_SHEET_CHARS = re.compile(r"[\[\]\*\?:/\\]")
CTRL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
EXCEL_EPOCH = datetime.date(1899, 12, 30)
SERIAL_DATE_RE = re.compile(r"^\d{5}$")
DMY_RE = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$")

HEADERS_7 = [
    "STT",
    "Số, ký hiệu văn bản",
    "Ngày tháng văn bản",
    "Tên loại và trích yếu nội dung văn bản",
    "Tác giả văn bản",
    "Tờ số/ Trang số",
    "Ghi chú",
]
ALLOWED_COL8_HEADERS = ("MSHSKT", "Hồ sơ kèm theo")

COL_WIDTHS_PX = {
    "A": 46,
    "B": 140,
    "C": 100,
    "D": 310,
    "E": 110,
    "F": 75,
    "G": 70,
    "H": 90,
}
COL_WIDTHS = {col: round(px / 7.0, 2) for col, px in COL_WIDTHS_PX.items()}

THIN_SIDE = Side(style="thin", color="FF000000")
CELL_BORDER = Border(top=THIN_SIDE, bottom=THIN_SIDE, left=THIN_SIDE, right=THIN_SIDE)
ALIGN_CENTER_WRAP = Alignment(horizontal="center", vertical="center", wrap_text=True)
FONT_BOLD_15 = Font(name="Times New Roman", size=15, bold=True, color="FF000000")
FONT_DATA_15 = Font(name="Times New Roman", size=15, bold=False, color="FF000000")
RED_FILL = PatternFill(fill_type="solid", start_color="FFFF0000", end_color="FFFF0000")
RED_DATA_COLS = (2, 3, 6)


def open_workbook_safe(path: Path) -> openpyxl.Workbook:
    """Open an .xlsx file, repairing lowercase appname= in xl/workbook.xml if needed."""
    try:
        return openpyxl.load_workbook(path, data_only=False)
    except TypeError as exc:
        if "appname" not in str(exc):
            raise
        buf = io.BytesIO()
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(buf, "w") as dst:
            for item in src.infolist():
                content = src.read(item.filename)
                if item.filename == "xl/workbook.xml":
                    content = content.replace(b"appname=", b"appName=")
                dst.writestr(item, content)
        buf.seek(0)
        return openpyxl.load_workbook(buf, data_only=False)


def clean_text(value: object) -> str | None:
    """Convert cell value to clean text suitable for Google Sheets, or None if empty."""
    if value is None:
        return None
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.strftime("%d/%m/%Y")
    if isinstance(value, float) and value.is_integer():
        text = str(int(value))
    else:
        text = str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = CTRL_CHARS.sub("", text).strip()
    return text if text != "" else None


def extract_title_metadata(ws: openpyxl.worksheet.worksheet.Worksheet, fallback_id: str) -> tuple[str, str]:
    """Extract (so_ho_so, nam) from rows 1..3 regardless of merged A1:G3 or split A1..A3."""
    lines: list[str] = []
    for r in (1, 2, 3):
        val = clean_text(ws.cell(r, 1).value)
        if val:
            lines.extend(part.strip() for part in val.split("\n") if part.strip())

    so_ho_so = fallback_id
    nam = ""
    for line in lines:
        low = line.casefold()
        if low.startswith("số hồ sơ:") or low.startswith("số, ký hiệu hồ sơ:"):
            parsed = line.split(":", 1)[1].strip()
            if parsed:
                so_ho_so = parsed
        elif low.startswith("năm:"):
            nam = line.split(":", 1)[1].strip()

    return so_ho_so, nam


def normalize_stt(value: object) -> int | str | None:
    """Normalize STT column to pure int when numeric."""
    if value is None:
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    text = clean_text(value)
    if text is None:
        return None
    if text.isdigit():
        return int(text)
    return text


def detect_column_spec(ws: openpyxl.worksheet.worksheet.Worksheet) -> tuple[int, str | None]:
    """Return (col_count, col8_header) supporting both 'MSHSKT' and 'Hồ sơ kèm theo'."""
    h4 = clean_text(ws.cell(4, 8).value)
    if h4:
        low = h4.casefold()
        if low == "hồ sơ kèm theo":
            return 8, "Hồ sơ kèm theo"
        if low == "mshskt":
            return 8, "MSHSKT"
    if ws.max_column >= 8:
        for r in range(5, ws.max_row + 1):
            if clean_text(ws.cell(r, 8).value) is not None:
                return 8, (h4 if h4 in ALLOWED_COL8_HEADERS else "MSHSKT")
    return 7, None


def detect_column_count(ws: openpyxl.worksheet.worksheet.Worksheet) -> int:
    """Return 8 if column H ('MSHSKT' or 'Hồ sơ kèm theo') exists or has data, else 7."""
    return detect_column_spec(ws)[0]


def sanitize_sheet_title(stem: str) -> str:
    """Create a valid Google Sheets tab title from file stem."""
    title = INVALID_SHEET_CHARS.sub("-", stem).strip()[:100]
    return title or "MucLuc"


def normalize_date_text(value: object) -> str | None:
    """Normalize column C date values (datetime, Excel serial, d/m/yyyy) to dd/mm/yyyy text."""
    if value is None:
        return None
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.strftime("%d/%m/%Y")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if float(value).is_integer() and 20000 <= int(value) <= 60000:
            return (EXCEL_EPOCH + datetime.timedelta(days=int(value))).strftime("%d/%m/%Y")

    text = clean_text(value)
    if text is None:
        return None
    if SERIAL_DATE_RE.fullmatch(text) and 20000 <= int(text) <= 60000:
        return (EXCEL_EPOCH + datetime.timedelta(days=int(text))).strftime("%d/%m/%Y")
    m = DMY_RE.fullmatch(text)
    if m:
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime.date(year, month, day).strftime("%d/%m/%Y")
        except ValueError:
            return text
    return text


def is_red_fill(cell: openpyxl.cell.cell.Cell) -> bool:
    """Return True when cell has a solid red background fill."""
    fill = cell.fill
    if not fill or fill.fill_type != "solid" or not fill.start_color:
        return False
    rgb = fill.start_color.rgb
    return isinstance(rgb, str) and rgb.upper().endswith("FF0000")


def extract_data_rows_with_fills(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    col_count: int,
) -> list[tuple[list[object], set[int]]]:
    """Read rows from row 5 downwards along with 1-based column indices that have solid red fills."""
    rows: list[tuple[list[object], set[int]]] = []
    for r in range(5, ws.max_row + 1):
        row_vals: list[object] = []
        red_cols: set[int] = set()
        for c in range(1, col_count + 1):
            cell = ws.cell(r, c)
            raw = cell.value
            if c == 1:
                row_vals.append(normalize_stt(raw))
            elif c == 3:
                row_vals.append(normalize_date_text(raw))
            else:
                row_vals.append(clean_text(raw))
            if c in RED_DATA_COLS and is_red_fill(cell):
                red_cols.add(c)
        if any(v is not None for v in row_vals[1:]):
            rows.append((row_vals, red_cols))
    return rows


def extract_data_rows(ws: openpyxl.worksheet.worksheet.Worksheet, col_count: int) -> list[list[object]]:
    """Read rows from row 5 downwards, dropping rows with no data in content columns B..col_count."""
    return [row_vals for row_vals, _ in extract_data_rows_with_fills(ws, col_count)]


def format_workbook(path: Path) -> tuple[int, int]:
    """Re-create workbook matching sheet 01-01 and Google Sheets rules; return (data_rows, col_count)."""
    src_wb = open_workbook_safe(path)
    src_ws = src_wb.active

    so_ho_so, nam = extract_title_metadata(src_ws, path.stem)
    col_count, col8_header = detect_column_spec(src_ws)
    data_rows = extract_data_rows_with_fills(src_ws, col_count)
    src_wb.close()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sanitize_sheet_title(path.stem)

    headers = HEADERS_7 + ([col8_header] if col_count == 8 and col8_header else [])
    for idx in range(1, col_count + 1):
        letter = openpyxl.utils.get_column_letter(idx)
        ws.column_dimensions[letter].width = COL_WIDTHS[letter]

    end_col_letter = openpyxl.utils.get_column_letter(col_count)
    ws.merge_cells(f"A1:{end_col_letter}3")
    for r in (1, 2, 3):
        ws.row_dimensions[r].height = 18.0

    year_line = f"Năm: {nam}" if nam else "Năm:"
    ws["A1"] = f"MỤC LỤC VĂN BẢN, TÀI LIỆU\nSố, ký hiệu hồ sơ: {so_ho_so}\n{year_line}"
    ws["A1"].font = FONT_BOLD_15
    ws["A1"].alignment = ALIGN_CENTER_WRAP

    for c_idx, title in enumerate(headers, start=1):
        cell = ws.cell(4, c_idx, title)
        cell.font = FONT_BOLD_15
        cell.alignment = ALIGN_CENTER_WRAP
        cell.border = CELL_BORDER

    for r_offset, (row_vals, red_cols) in enumerate(data_rows, start=5):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(r_offset, c_idx, val)
            cell.font = FONT_DATA_15
            cell.alignment = ALIGN_CENTER_WRAP
            cell.border = CELL_BORDER
            cell.number_format = "@"
            if c_idx in red_cols:
                cell.fill = RED_FILL

    tmp_path = path.with_name(f".~tmp_{path.name}")
    wb.save(tmp_path)
    wb.close()
    os.replace(tmp_path, path)
    return len(data_rows), col_count


def check_xlsx_for_gsheet(path: Path) -> list[str]:
    """Validate an .xlsx file against sheet 01-01 and Google Sheets rules."""
    errors: list[str] = []
    wb = open_workbook_safe(path)
    if len(wb.sheetnames) != 1:
        errors.append(f"Số sheet phải là 1, hiện có {len(wb.sheetnames)}: {wb.sheetnames}")

    ws = wb.active
    if INVALID_SHEET_CHARS.search(ws.title) or len(ws.title) > 100:
        errors.append(f"Tên sheet không hợp lệ trên Google Sheets: {ws.title!r}")

    if ws.max_column not in (7, 8):
        errors.append(f"max_column={ws.max_column} (phải đúng 7 hoặc 8)")

    expected_merge = f"A1:{'H' if ws.max_column == 8 else 'G'}3"
    merges = [str(m) for m in ws.merged_cells.ranges]
    if merges != [expected_merge]:
        errors.append(f"Merged cells phải là [{expected_merge}], hiện tại: {merges}")

    for m in ws.merged_cells.ranges:
        for r in range(m.min_row, m.max_row + 1):
            for c in range(m.min_col, m.max_col + 1):
                if (r, c) != (m.min_row, m.min_col):
                    v = ws.cell(r, c).value
                    if v not in (None, ""):
                        errors.append(
                            f"Ô phụ {ws.cell(r, c).coordinate} trong vùng merge {m.coord} có dữ liệu: {v!r}"
                        )

    a1_lines = (ws["A1"].value or "").split("\n") if isinstance(ws["A1"].value, str) else []
    if len(a1_lines) != 3 or a1_lines[0] != "MỤC LỤC VĂN BẢN, TÀI LIỆU" or not a1_lines[1].startswith("Số, ký hiệu hồ sơ:") or not a1_lines[2].startswith("Năm:"):
        errors.append(f"Nội dung A1 không đúng mẫu 3 dòng: {ws['A1'].value!r}")

    if ws["A1"].font.name != "Times New Roman" or ws["A1"].font.size != 15 or not ws["A1"].font.bold:
        errors.append(f"Font A1 chưa chuẩn: {ws['A1'].font.name} {ws['A1'].font.size} bold={ws['A1'].font.bold}")

    headers = [ws.cell(4, c).value for c in range(1, ws.max_column + 1)]
    if ws.max_column == 8:
        if headers[:7] != HEADERS_7 or headers[7] not in ALLOWED_COL8_HEADERS:
            errors.append(f"Header dòng 4 chưa chuẩn (8 cột): {headers}")
    elif headers != HEADERS_7:
        errors.append(f"Header dòng 4 chưa chuẩn: {headers}")

    for c in range(1, ws.max_column + 1):
        letter = openpyxl.utils.get_column_letter(c)
        actual_w = ws.column_dimensions[letter].width
        if actual_w is None or abs(actual_w - COL_WIDTHS[letter]) > 0.05:
            errors.append(f"Độ rộng cột {letter}={actual_w} (chuẩn: {COL_WIDTHS[letter]})")

    for r in range(5, ws.max_row + 1):
        content_vals = [clean_text(ws.cell(r, c).value) for c in range(2, ws.max_column + 1)]
        if all(v is None for v in content_vals):
            end_col_letter = openpyxl.utils.get_column_letter(ws.max_column)
            errors.append(f"Hàng {r} không có dữ liệu ở các cột B..{end_col_letter} (phải xóa bỏ dòng trống)")
        stt = ws.cell(r, 1).value
        if isinstance(stt, str) and stt.startswith("="):
            errors.append(f"Ô A{r} không được dùng công thức: {stt!r}")
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(r, c)
            val = cell.value
            if isinstance(val, (datetime.date, datetime.datetime)):
                errors.append(f"Ô {cell.coordinate} đang lưu datetime thay vì chuỗi dd/mm/yyyy")
            if c == 3 and val is not None:
                s_val = str(val).strip()
                if SERIAL_DATE_RE.fullmatch(s_val) and 20000 <= int(s_val) <= 60000:
                    errors.append(f"Ô {cell.coordinate} đang lưu số serial ngày Excel ({s_val}) thay vì dd/mm/yyyy")
            if isinstance(val, str) and val.startswith(("=", "+", "-", "@")):
                errors.append(f"Ô {cell.coordinate} bắt đầu bằng ký tự dễ lỗi công thức: {val!r}")
            if cell.number_format != "@":
                errors.append(f"Ô {cell.coordinate} thiếu number_format='@' (hiện tại: {cell.number_format!r})")
            if cell.font.name != "Times New Roman" or cell.font.size != 15:
                errors.append(f"Ô {cell.coordinate} sai font: {cell.font.name} {cell.font.size}")

    wb.close()
    return errors


def gather_xlsx_files(targets: list[Path], recursive: bool) -> list[Path]:
    """Collect .xlsx files from file/folder arguments, skipping temporary lock files."""
    files: list[Path] = []
    for target in targets:
        if target.is_file():
            if target.suffix.lower() == ".xlsx" and not target.name.startswith(("~$", ".~tmp_")):
                files.append(target)
        elif target.is_dir():
            iterator = target.rglob("*.xlsx") if recursive else target.glob("*.xlsx")
            for item in sorted(iterator):
                if item.is_file() and not item.name.startswith(("~$", ".~tmp_")):
                    files.append(item)
        else:
            raise FileNotFoundError(f"Không tìm thấy đường dẫn: {target}")
    return files


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Chuẩn hóa định dạng file .xlsx theo mẫu sheet 01-01 và tương thích Google Sheets."
    )
    parser.add_argument("targets", nargs="+", type=Path, help="File .xlsx hoặc thư mục chứa .xlsx")
    parser.add_argument("--recursive", action="store_true", help="Quét đệ quy vào các thư mục con")
    parser.add_argument("--check-only", action="store_true", help="Chỉ kiểm tra lỗi, không ghi đè file")
    args = parser.parse_args()

    files = gather_xlsx_files(args.targets, args.recursive)
    if not files:
        print("Không có file .xlsx nào để xử lý.")
        return

    failed = 0
    for file_path in files:
        if not args.check_only:
            rows_n, cols_n = format_workbook(file_path)
            errs = check_xlsx_for_gsheet(file_path)
            status = "OK" if not errs else f"ERROR ({len(errs)})"
            print(f"{file_path}: rows={rows_n}, cols={cols_n} -> {status}")
        else:
            errs = check_xlsx_for_gsheet(file_path)
            status = "OK" if not errs else f"ERROR ({len(errs)})"
            print(f"{file_path} -> {status}")
        if errs:
            failed += 1
            for e in errs[:10]:
                print(f"  - {e}")

    if failed:
        raise SystemExit(1)
    print(f"Verified {len(files)} file(s): 0 errors.")


if __name__ == "__main__":
    main()
