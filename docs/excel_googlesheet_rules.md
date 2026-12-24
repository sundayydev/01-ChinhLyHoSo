# Quy tắc định dạng Excel (`.xlsx`) chuẩn mẫu `01-01` & tương thích Google Sheets

> Áp dụng bắt buộc cho mọi file `.xlsx` xuất ra thư mục `output/` theo mẫu chuẩn sheet `01-01` trong `3. MỤC LỤC VĂN BẢN ĐI.xlsx`, đồng thời đảm bảo tương thích 100% khi đẩy lên Google Sheets (`DayLenSheet` / Google Sheets API / MCP).

---

## 1. Cấu trúc Workbook, Sheet & Tên file

- **Khởi tạo mới hoàn toàn bằng `openpyxl.Workbook()`**:
  - Tuyệt đối không sao chép trực tiếp từ file template cũ bị lỗi XML (như thuộc tính `appname=` viết thường trong `xl/workbook.xml` khiến `openpyxl` ném `TypeError`).
- **Mỗi file `.xlsx` chỉ có duy nhất 1 sheet (`wb.active`)**:
  - Đặt tên sheet theo tên file hồ sơ (`<ten_ho_so>`), không để dư sheet thừa hay sheet ẩn.
  - Tên sheet hợp lệ với Google Sheets: dài tối đa 100 ký tự, không chứa `[ ] * ? : / \`.
- **Tên file đầu ra**:
  - Đặt trùng khớp 100% tên file PDF đầu vào (`<ten_ho_so>.xlsx`), không để sót file lock tạm `~$*.xlsx` trong `output/`.

---

## 2. Cấu trúc bảng & Thông số chuẩn mẫu `01-01`

### 2.1. Khối tiêu đề đầu bảng (Hàng `1` → `3`)
- **Gộp riêng từng dòng `1`–`3`** từ cột `A` đến cột `G`: `A1:G1`, `A2:G2`, `A3:G3` (hoặc `A1:H1`, `A2:H2`, `A3:H3` nếu bảng có cột `H`; chỉ gộp khi các ô `B:G` / `B:H` của các dòng này trống).
- **Ô phụ trong vùng gộp bắt buộc để `None` (trống tuyệt đối)**: không ghi giá trị hay `""` vào các ô phụ bên trong vùng gộp để `mergeCells` trên Google Sheets API không lỗi mất dữ liệu hoặc xung đột.
- **Nội dung 3 dòng tiêu đề**:
  - `A1`: `MỤC LỤC VĂN BẢN, TÀI LIỆU`
  - `A2`: `Số, ký hiệu hồ sơ: <số_hồ_sơ>`
  - `A3`: `Năm: <năm>`
- **Chiều cao hàng `1..3`**: `24.0` pt trên Excel (đủ rộng cho `Times New Roman` 15 in đậm không bị cắt chữ); trên Google Sheets dùng `autoResizeDimensions`.
- **Định dạng `A1:A3`**:
  - Font: `Times New Roman`, size `15`, `bold=True`, màu RGB `FF000000`.
  - Alignment: `horizontal="center"`, `vertical="center"`, `wrap_text=True`.
  - Không kẻ viền (`Border`), không tô nền (`PatternFill`).

### 2.2. Hàng tiêu đề cột (Hàng `4`)
- **Đúng số cột quy định** (không tô nền/kẻ viền ngoài bảng để giữ `max_column` sạch):
  - **7 cột chuẩn (`A` → `G`)**:
    1. `A4`: `STT`
    2. `B4`: `Số, ký hiệu văn bản`
    3. `C4`: `Ngày tháng văn bản`
    4. `D4`: `Tên loại và trích yếu nội dung văn bản`
    5. `E4`: `Tác giả văn bản`
    6. `F4`: `Tờ số/ Trang số`
    7. `G4`: `Ghi chú`
  - **Cột 8 (`H4`)**:
    - **`Hồ sơ kèm theo`**: **bắt buộc** tạo cho **hồ sơ Tư pháp - Hộ tịch** (vẫn tạo cột `H` tiêu đề `Hồ sơ kèm theo` kể cả khi các dòng chưa có giá trị đính kèm).
    - **`MSHSKT`**: chỉ tạo khi hồ sơ hành chính có số hồ sơ kèm theo.
- **Không gộp ô từ hàng 4 trở xuống** và không tạo vùng gộp chồng lấn.
- **Định dạng hàng `4`**:
  - Font: `Times New Roman`, size `15`, `bold=True`, màu RGB `FF000000`.
  - Alignment: `horizontal="center"`, `vertical="center"`, `wrap_text=True`.
  - Border: 4 cạnh `thin`, màu RGB `FF000000`; không tô nền; chiều cao dòng để `None` (tự giãn dòng trên Google Sheets/Excel).

### 2.3. Các dòng dữ liệu (Từ hàng `5` trở đi) & Bỏ dòng không có dữ liệu
- **Định dạng**:
  - Font: `Times New Roman`, size `15`, `bold=False`, màu RGB `FF000000`.
  - Alignment: tất cả các cột đều `horizontal="center"`, `vertical="center"`, `wrap_text=True`.
  - Border: 4 cạnh `thin`, màu RGB `FF000000`; chiều cao dòng để `None` (tự giãn dòng).
  - **Màu nền ô dữ liệu (`PatternFill`)**: Mặc định không tô nền; **chỉ tô nền trực tiếp trên từng ô cụ thể** tại cột `B` (`Số, ký hiệu văn bản`), cột `C` (`Ngày tháng văn bản`) và cột `F` (`Tờ số/ Trang số`) bằng `PatternFill(fill_type="solid", ...)` mã RGB hex tường minh (không tô cả dòng):
    - **Màu ĐỎ (`FFFF0000` / `#FF0000`)**: ô `B` bị trùng số ký hiệu (trừ dòng Bảng kê/Danh sách/Phụ lục `Kèm theo...` văn bản mẹ), không liên tục/đi lùi hoặc khuyết; ô `C` bị lệch năm hoặc trống/khuyết năm/sai định dạng; ô `F` chỉ tô ĐỎ khi `F5` không bắt đầu từ `1`, trùng/chồng/đi lùi/vọt sai thứ tự, khoảng nghịch `đầu >= cuối` hoặc sai định dạng, khuyết số tờ, hoặc đứt quãng sau khoảng 2 số trên-dưới cố định (mặc định tờ đầu `A` sang `B` với `B > A + 1` phải ghi `A-(B-1)` như `1` → `4` ghi `1-3`, không tô đỏ). **Bắt buộc ghi rõ lý do cho mọi ô bị tô ĐỎ vào cột `Ghi chú` (`G`)** (nối nhiều ý bằng `; ` nếu đã có ghi chú khác; `build_excel_from_json.py` tự động điền và chống trùng).
    - **Điểm mờ / khó đọc (không tô nền màu VÀNG)**: không tô màu vàng lên ô `B`, `C` hoặc `F`; **chỉ ghi rõ lý do vào cột `Ghi chú`** để người dùng đối chiếu lại với PDF.
- **Tuyệt đối bỏ những dòng không được thêm dữ liệu**:
  - Không giữ bất kỳ hàng nào từ hàng `5` trở đi mà các cột nội dung (`B..G`, hoặc `B..H` nếu có cột `H`) đều trống — kể cả hàng trống hoàn toàn, hàng chỉ điền sẵn `STT` ở cột `A` hoặc hàng chỉ kẻ viền/tô định dạng dự phòng bên dưới dòng dữ liệu cuối cùng.
  - Tổng số hàng của bảng Excel (`ws.max_row`) phải dừng đúng tại dòng văn bản cuối cùng. Trên Google Sheets, sau khi ghi dữ liệu phải **cắt gọn số hàng và số cột (`gridProperties.rowCount = max_row`, `gridProperties.columnCount = col_count`)** để xóa toàn bộ hàng trắng thừa bên dưới dòng dữ liệu cuối cùng (như hàng `124..1000`).

### 2.4. Độ rộng cột (`column_dimensions` trên Excel & `pixelSize` trên Google Sheets)
Trên Google Sheets dùng `pixelSize` (`COL_WIDTHS_PX`); trên Excel dùng độ rộng hiệu chuẩn cho `Times New Roman` size `15` để giữ đúng tỷ lệ hiển thị và không bị gãy giữa chữ `STT`, ngày `dd/mm/yyyy` hay `Tác giả`:
- `A`: `46px` (Google Sheets) / `8.5` (Excel)
- `B`: `140px` (Google Sheets) / `23.5` (Excel)
- `C`: `100px` (Google Sheets) / `17.5` (Excel)
- `D`: `310px` (Google Sheets) / `52.0` (Excel)
- `E`: `110px` (Google Sheets) / `20.0` (Excel)
- `F`: `75px` (Google Sheets) / `12.5` (Excel)
- `G`: `70px` (Google Sheets) / `12.0` (Excel)
- `H` và các cột sau (nếu có `Hồ sơ kèm theo` hoặc `MSHSKT`): `16.0` (Excel); **giữ nguyên độ rộng** trên Google Sheets (không ép co/giãn lại).

### 2.5. Cấu hình trang in Excel (`Page Setup` khớp Print Preview Google Sheets)
- **Khổ giấy & hướng trang**: `A4` (`PAPERSIZE_A4`), ngang (`ORIENTATION_LANDSCAPE`).
- **Tỷ lệ trang (`fitToPage`)**: `fitToPage = True`, `fitToWidth = 1`, `fitToHeight = 0` (ép vừa khít 1 trang ngang, tự động ngắt trang dọc).
- **Lề trang (inch)**: `left = 0.4`, `right = 0.4`, `top = 0.5`, `bottom = 0.5`, `header = 0.25`, `footer = 0.25`.
- **Tùy chọn in & lặp tiêu đề**: `horizontalCentered = True`, `verticalCentered = False`, `gridLines = False` (chỉ in viền bảng đen từ hàng 4, không in lưới ô mờ), `showGridLines = True` khi xem trên màn hình, và `print_title_rows = "4:4"` (lặp lại hàng tiêu đề 4 ở mỗi trang in).

---

## 3. Kiểu dữ liệu & Chống Google Sheets tự parse sai

- **Cột `A` (`STT`)**:
  - Ghi **số nguyên thuần (`int`)**: `1, 2, 3, ...` kèm `number_format = "@"`.
  - **Tuyệt đối không dùng công thức** (`=ROW()-4`, `=A5+1`, ...) để tránh sai lệch khi chèn/sắp xếp dòng trên Google Sheets.
- **Các cột chuỗi (`B` → `G`, và `H` nếu có)**:
  - Bắt buộc lưu kiểu **`str`** (hoặc `None` nếu ô trống) và gán **`cell.number_format = "@"`** (Text).
  - **Cột `B` (`Số, ký hiệu văn bản`)**: lưu `str` để không mất số `0` đầu (`001`) hay bị đổi `12/05` thành `12-May`.
  - **Cột `C` (`Ngày tháng văn bản`)**: lưu chuỗi chuẩn **`dd/mm/yyyy`** (ví dụ `"26/04/1997"`). **Tuyệt đối không lưu object `datetime.date` / `datetime.datetime`** để tránh Google Sheets đổi theo locale Mỹ (`mm/dd/yyyy`) hoặc biến thành số serial.
  - **Cột `F` (`Tờ số/ Trang số`)**: lưu `str` (`"1"`, `"01"`, `"1-2"`, `"10-12"`) + `number_format = "@"` để tránh `"1-2"` bị đổi thành ngày `01-Feb`.
  - **Cột `H` (`Hồ sơ kèm theo` / `MSHSKT`, nếu có)**: lưu `str` (VD `"1,2,3,4, giấy ủy quyền"`, `"1, 4, 8"`, `"2, 3, 8, 4"`, hoặc `None` nếu ô trống) + `number_format = "@"`.
- **Ô trống & Ký tự đầu dòng nguy hiểm**:
  - Ô không có dữ liệu thì để `None` (trống chuẩn).
  - Tuyệt đối không dùng dấu `-` đơn lẻ thay cho ô trống, và không để văn bản bắt đầu bằng `=`, `+`, `-`, `@` (tránh Google Sheets hiểu nhầm là công thức gây `#ERROR!`, `#NAME?`).
- **Chuẩn hóa text sạch**:
  - `.strip()` đầu cuối, loại bỏ ký tự điều khiển (`\x00`–`\x1f` trừ `\n`), gom khoảng trắng thừa để bước đối soát 1-1 (`audit`) với Google Sheets khớp tuyệt đối.

---

## 4. Tương thích Google Sheets API (`batchUpdate`)

- **Màu sắc (`Font.color`, `Border`, `PatternFill`)**: chỉ dùng mã **RGB hex tường minh** (`FF000000` cho chữ/viền, `FFFF0000` cho ô cảnh báo đỏ), tuyệt đối không dùng `theme color` hay `indexed color`.
- **Đường viền (`Border`)**: chỉ dùng kiểu chuẩn `thin`, `medium`, `thick`, `dashed`, `dotted`, `double`.
- **Không dùng tính năng không tương thích**: không dùng rich text nhiều kiểu chữ trong 1 ô (`CellRichText`), hình ảnh nhúng, comment ẩn, data validation hay conditional formatting phức tạp.
- **Script chuẩn hóa hàng loạt**: dùng [format_output_excel.py](tools/format_output_excel.py) để áp dụng toàn bộ quy chuẩn trên cho file hoặc thư mục `output/`.
- **Đẩy lên Google Sheets & định dạng tab mục lục (tên dạng `số hộp-số hồ sơ`)**:
  - Bắt buộc định dạng cỡ chữ `15` (`Times New Roman`), in đậm dòng `1`–`4` (dữ liệu không đậm), gộp riêng từng dòng `1`–`3` (`A1:G1`, `A2:G2`, `A3:G3`, chỉ gộp khi `B:G` trống), căn giữa ngang/dọc + `WRAP` + tự chỉnh chiều cao dòng, viền `SOLID` mảnh màu đen cho bảng `A`–`G` (hoặc `A`–`H` nếu có cột `H`) từ hàng `4` đến dòng dữ liệu cuối, đồng bộ màu nền **Đỏ (`#FF0000`)** trên đúng từng ô dữ liệu cụ thể, đặt đúng độ rộng cột theo pixel (`A: 46px, B: 140px, C: 100px, D: 310px, E: 110px, F: 75px, G: 70px`; **cột `H` và các cột sau giữ nguyên**), đồng thời **cắt bỏ toàn bộ hàng/cột trống thừa** (`rowCount = max_row`, `columnCount = col_count`).
  - **Quy tắc chống lỗi biến cột `C` (Ngày tháng) và cột `F` (Tờ số) thành số serial (`39449`, `46054`, `01-Feb`) khi format trên Google Sheets:**
    1. **Nguyên nhân:** Dữ liệu nhập/dán tay trước đó không có định dạng Text `@` bị Google Sheets tự parse thành `numberValue` (số serial ngày) nhưng vẫn hiển thị giả dạng `dd/mm/yyyy` hoặc `1-2`. Nếu áp dụng `numberFormat: {"type": "TEXT"}` trực tiếp lên các ô đang giữ `numberValue`, Sheets sẽ lộ số serial (`39449`, `46054`).
    2. **Thứ tự 3 bước bắt buộc khi format sheet có sẵn:**
       - **Bước 1 (Đọc trước khi format):** Đọc cả `FORMATTED_VALUE` lẫn `UNFORMATTED_VALUE` để phát hiện mọi ô `numberValue` ở cột `B`, `C`, `F`, `H`.
       - **Bước 2 (Ép chuỗi chuẩn qua `RAW` trước):** Ghi đè các cột chuỗi bằng `gsheets mutate batch --value-input RAW` (chuẩn `dd/mm/yyyy` cho cột `C`, `1-2` cho cột `F`) để chuyển toàn bộ `numberValue` thành `stringValue`.
       - **Bước 3 (Khóa `@` Text sau cùng):** Chỉ sau khi bước 2 xong mới chạy `raw-batch` áp dụng `numberFormat: {"type": "TEXT"}` lên `B5:H` (không ép `TEXT` lên cột `A` `STT` để giữ số nguyên thuần) kèm font, viền, căn lề và tự giãn dòng.
    3. **Lệnh chuẩn khi format trực tiếp Google Sheets:**
       - `python tools/format_gsheet_safe.py <spreadsheet_id> [--tab <tên_tab>] [--white-bg] [--clear-notes] --apply` (mặc định không có `--apply` là chế độ `dry-run` kiểm tra trước).
  - **Không định dạng các tab chữ** (ví dụ `Mẫu scan văn bản`) trừ khi được yêu cầu.
  - Công cụ đẩy từ `.xlsx`: `python tools/push_to_gsheet.py <file.xlsx> <spreadsheet_id> <tab_name>` (đã tự động chạy `--value-input RAW` trước khi format).

---

## 5. Checklist kiểm tra nhanh trước khi bàn giao `.xlsx`

```python
import datetime
import re
from pathlib import Path
import openpyxl

INVALID_SHEET_CHARS = re.compile(r"[\[\]\*\?:/\\]")
EXPECTED_HEADERS_7 = [
    "STT",
    "Số, ký hiệu văn bản",
    "Ngày tháng văn bản",
    "Tên loại và trích yếu nội dung văn bản",
    "Tác giả văn bản",
    "Tờ số/ Trang số",
    "Ghi chú",
]
EXPECTED_WIDTHS = {
    "A": 8.5,
    "B": 23.5,
    "C": 17.5,
    "D": 52.0,
    "E": 20.0,
    "F": 12.5,
    "G": 12.0,
}


def check_xlsx_for_gsheet(path: Path) -> list[str]:
    errors = []
    wb = openpyxl.load_workbook(path, data_only=False)
    if len(wb.sheetnames) != 1:
        errors.append(f"Số sheet phải là 1, hiện có {len(wb.sheetnames)}: {wb.sheetnames}")

    ws = wb.active
    if INVALID_SHEET_CHARS.search(ws.title) or len(ws.title) > 100:
        errors.append(f"Tên sheet không hợp lệ trên Google Sheets: {ws.title!r}")

    if ws.max_column not in (7, 8):
        errors.append(f"max_column={ws.max_column} (phải đúng 7 hoặc 8)")

    end_col = "H" if ws.max_column == 8 else "G"
    expected_merges = {f"A1:{end_col}1", f"A2:{end_col}2", f"A3:{end_col}3"}
    merges = {str(m) for m in ws.merged_cells.ranges}
    if merges != expected_merges:
        errors.append(f"Merged cells phải là {sorted(expected_merges)}, hiện tại: {sorted(merges)}")

    for m in ws.merged_cells.ranges:
        for r in range(m.min_row, m.max_row + 1):
            for c in range(m.min_col, m.max_col + 1):
                if (r, c) != (m.min_row, m.min_col):
                    v = ws.cell(r, c).value
                    if v not in (None, ""):
                        errors.append(f"Ô phụ {ws.cell(r, c).coordinate} trong vùng merge {m.coord} có dữ liệu: {v!r}")

    headers = [ws.cell(4, c).value for c in range(1, ws.max_column + 1)]
    if ws.max_column == 8:
        if headers[:7] != EXPECTED_HEADERS_7 or headers[7] not in ("MSHSKT", "Hồ sơ kèm theo"):
            errors.append(f"Header dòng 4 chưa chuẩn (8 cột): {headers}")
    elif headers != EXPECTED_HEADERS_7:
        errors.append(f"Header dòng 4 chưa chuẩn: {headers}")

    for col_letter, width in EXPECTED_WIDTHS.items():
        actual_w = ws.column_dimensions[col_letter].width
        if actual_w is None or abs(actual_w - width) > 0.05:
            errors.append(f"Độ rộng cột {col_letter}={actual_w} (chuẩn: {width})")

    for r in range(5, ws.max_row + 1):
        content_vals = [ws.cell(r, c).value for c in range(2, ws.max_column + 1)]
        if all(v is None or (isinstance(v, str) and not v.strip()) for v in content_vals):
            errors.append(f"Hàng {r} không có dữ liệu ở các cột B..{openpyxl.utils.get_column_letter(ws.max_column)} (phải xóa bỏ dòng trống)")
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
                if re.fullmatch(r"\d{5}", s_val) and 20000 <= int(s_val) <= 60000:
                    errors.append(f"Ô {cell.coordinate} đang lưu số serial ngày Excel ({s_val}) thay vì dd/mm/yyyy")
            if isinstance(val, str) and val.startswith(("=", "+", "-", "@")):
                errors.append(f"Ô {cell.coordinate} bắt đầu bằng ký tự dễ lỗi công thức: {val!r}")
            if cell.number_format != "@":
                errors.append(f"Ô {cell.coordinate} thiếu number_format='@' (hiện tại: {cell.number_format!r})")
            if cell.font.name != "Times New Roman" or cell.font.size != 15:
                errors.append(f"Ô {cell.coordinate} sai font: {cell.font.name} {cell.font.size}")
            if cell.fill and cell.fill.fill_type is not None:
                fg = cell.fill.fgColor
                if fg is None or fg.type != "rgb":
                    errors.append(f"Ô {cell.coordinate} dùng màu nền không phải RGB hex tường minh")

    wb.close()
    return errors
```
