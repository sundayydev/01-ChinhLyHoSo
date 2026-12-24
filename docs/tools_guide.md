# Hướng Dẫn Sử Dụng Các Lệnh Tool (`tools/`)

> Tất cả lệnh dưới đây chạy từ thư mục gốc workspace (`c:\Users\DELL\Documents\01-ChinhLyHoSo`).  
> Nếu terminal chưa nạp sẵn `python` trong `PATH`, thay `python` bằng `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`.

---

## 1. Kiểm tra tiến độ, đối chiếu source & xuất báo cáo (`tools/check_progress.py`)

Đối chiếu file PDF trong `input/` với file Excel trong `output/`, thư mục tạm `temp/` và log ngày `*_list.txt` để phân loại: **Đã xong**, **Cần rà cảnh báo**, **Đang lỗi**, **Đang làm dở**, **Chưa làm**, **Output dư**.

### Các lệnh thường dùng nhất

```powershell
# 1. Xem checklist đầy đủ toàn bộ HoSo-VietNam ngay trên terminal
python tools/check_progress.py

# 2. Chỉ xem tổng quan + danh sách lỗi / cảnh báo / chưa xong (ẩn các file đã xong)
python tools/check_progress.py --summary-only

# 3. Xuất báo cáo Markdown (.md) + Excel 3 sheet (.xlsx) vào temp/ để gửi report
python tools/check_progress.py --out temp/bao_cao_tien_do

# 4. Kiểm tra riêng 1 xã/phường cụ thể và xuất báo cáo
python tools/check_progress.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn" --out temp/bao_cao_an_vien

# 5. Chạy cực nhanh (bỏ qua đếm số trang PDF)
python tools/check_progress.py --no-pages --summary-only

# 6. Xuất dữ liệu JSON ra terminal (để script khác đọc)
python tools/check_progress.py --no-pages --json
```

### Bảng tham số

| Tham số | Ý nghĩa | Mặc định |
|---|---|---|
| `targets` | Đường dẫn thư mục gốc hoặc thư mục xã/phường cần quét | `HoSo-VietNam` |
| `--workspace-root` | Thư mục gốc chứa `temp/` và `logs/*_list.txt` | `.` |
| `--out <tiền_tố>` | Xuất đồng thời `<tiền_tố>.md` và `<tiền_tố>.xlsx` | Không xuất file |
| `--summary-only` | Ẩn danh sách file đạt chuẩn (`XONG`), chỉ giữ phần cần xử lý | Tắt |
| `--no-pages` | Bỏ qua bước mở PDF để đếm số trang (chạy nhanh hơn) | Đếm số trang |
| `--json` | In kết quả chi tiết dạng JSON ra stdout | In Markdown |

### Ý nghĩa các trạng thái

- **`Đã xong` (`XONG`)**: Có `.xlsx`, mở được, `>= 1` dòng văn bản, đạt chuẩn mẫu `01-01` & Google Sheets, STT liên tục `1..N`, đủ trường bắt buộc (hoặc ô cột `B`/`F` đã tô màu Đỏ khi khuyết/sai, hoặc có `Ghi chú` khi mờ/cần đối chiếu hoặc khuyết ở trường khác).
- **`Có output - Cần rà` (`CANH_BAO`)**: Đạt cấu trúc nhưng có cảnh báo nhẹ (thiếu `Ngày tháng` mà chưa có `Ghi chú`, trống `Số, ký hiệu` mà chưa tô màu Đỏ ô `B` và chưa có `Ghi chú`, còn file khóa `~$`, lệch số VB với `*_list.txt`, hoặc có cột `MSHSKT` nhưng trống toàn bộ).
- **`Có output - Đang lỗi` (`LOI`)**: Lỗi mở file, file rỗng `0 VB`, sai chuẩn Excel/Google Sheets, STT đứt quãng, thiếu `Tên loại/trích yếu`, còn viết tắt `V/v`, ngày sai định dạng `dd/mm/yyyy`, thiếu `Tác giả` mà chưa có `Ghi chú`, hoặc thiếu `Tờ số` mà chưa tô màu Đỏ ô `F` (và chưa có `Ghi chú`).
- **`Chưa xong - Đang làm dở` (`DANG_DO`)**: Chưa có `.xlsx` trong `output/` nhưng đã có thư mục tạm trong `temp/<ten_ho_so>/`.
- **`Chưa làm` (`CHUA_LAM`)**: Chưa có `.xlsx` và chưa có `temp/<ten_ho_so>/`.
- **`Output dư` (`THUA_OUTPUT`)**: Có file `.xlsx` trong `output/` nhưng không có `.pdf` trùng tên trong `input/`.

---

## 2. Chuẩn hóa & kiểm tra file Excel đầu ra (`tools/format_output_excel.py`)

Chuẩn hóa lại file `.xlsx` theo mẫu sheet `01-01` và quy tắc tương thích Google Sheets (`docs/excel_googlesheet_rules.md`).

```powershell
# Kiểm tra lỗi định dạng 1 thư mục output (chỉ đọc, không sửa file)
python tools/format_output_excel.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/output" --check-only

# Chuẩn hóa định dạng toàn bộ file .xlsx trong 1 thư mục output
python tools/format_output_excel.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/output"

# Quét đệ quy nhiều thư mục con
python tools/format_output_excel.py HoSo-VietNam --recursive --check-only
```

Độ rộng cột chuẩn áp dụng đồng nhất cho Excel & Google Sheets (font `Times New Roman`, cỡ chữ `15`):
- `A: 46px` (`6.57`), `B: 140px` (`20.0`), `C: 100px` (`14.29`), `D: 310px` (`44.29`), `E: 110px` (`15.71`), `F: 75px` (`10.71`), `G: 70px` (`10.0`), và `H: 90px` (`12.86`, nếu có `MSHSKT`).

### Đẩy file `.xlsx` lên Google Sheets (`tools/push_to_gsheet.py`)

Đẩy dữ liệu từ `.xlsx` lên tab Google Sheets qua `gsheets` CLI (cô lập file JSON tạm trong `temp/<ten_ho_so>/`), tự lọc bỏ các dòng không có dữ liệu (`B..G/H` trống), đồng bộ độ rộng pixel (`46, 140, 100, 310, 110, 75, 70[, 90]`), font `Times New Roman` cỡ `15`, căn chỉnh, wrap text, viền mảnh, màu nền Đỏ (`#FF0000`) trên các ô lỗi cột `B`, `C`, `F` (reset nền trắng các ô hợp lệ), định dạng chuỗi `@` (`TEXT`) từ hàng 5 trở đi, và **cắt gọn lưới (`rowCount`, `columnCount`) đúng theo số hàng/cột thực tế** để không còn dòng trắng thừa dưới bảng.

```powershell
# Đẩy vùng bảng từ hàng 4 trở đi (mặc định, giữ nguyên 3 dòng tiêu đề A1:G3 trên Sheet)
python tools/push_to_gsheet.py "<file.xlsx>" <spreadsheet_id> <tab_name>

# Đẩy luôn cả 3 dòng tiêu đề đầu bảng A1:G3/H3 (nên dùng khi tab mới hoặc tiêu đề A1 cần đồng bộ)
python tools/push_to_gsheet.py "<file.xlsx>" <spreadsheet_id> <tab_name> --include-header
```

---

## 3. Tách ảnh nguyên trang, tự lật chiều & chuẩn bị đọc PDF (`tools/fast_pdf_prep.py`)

Tách ảnh nhúng trong PDF, tự động phát hiện và lật đứng các trang nằm ngang (`--auto-orient sideways`), ghép bảng montage nguyên trang `2×2` (`1000×1420`/ô, thấy trọn từ tiêu đề đến chữ ký cuối trang), tạo `manifest.json` chia shard 16 trang (4 ảnh/shard) và hỗ trợ ghép zoom 1500px kiểm tra (`--zoom-pages`).

```powershell
# 1. Mặc định --preset fast: montage 2x2 nguyên trang 100% + manifest 16 trang/shard (không OCR, không header-strip)
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/46-185.pdf" temp/46-185

# 2. Xuất kèm thêm dải tiêu đề độ phân giải cao (header-strip-*.jpg) khi cần soi sẵn hàng loạt đầu trang
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/46-185.pdf" temp/46-185 --with-header-strips

# 3. Chế độ cũ (montage 2x4 40% + Tesseract OCR tiếng Việt song song)
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/46-185.pdf" temp/46-185 --preset legacy

# 4. Gom các trang nghi vấn thành ảnh zoom-review-*.jpg nét cao 1500px để soi 1 lượt
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/46-185.pdf" temp/46-185 --zoom-pages 5,12-14 --zoom-region top

# 5. Xuất ảnh trang đầy đủ rời khi cần soi nguyên tờ
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/46-185.pdf" temp/46-185 --pages 5,12-14

# 6. Tự động kiểm tra cả trang ngược 180° hoặc xoay thủ công theo góc kim đồng hồ (90/180/270)
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/54-209.pdf" temp/54-209 --auto-orient all
python tools/fast_pdf_prep.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/54-209.pdf" temp/54-209 --zoom-pages 12,48 --rotate-pages 12:270,48:90
```

Các tùy chọn thêm: `--preset` (`fast`/`hanh-chinh`/`ho-tich`/`legacy`), `--auto-orient` (`sideways`/`all`/`off`, mặc định `sideways`), `--rotate-pages` (`<trang>:<90|180|270>`), `--zoom-region` (`top`/`bottom`/`both`/`full`), `--shard-pages` (`16`), `--with-header-strips` / `--no-header-strips`, `--with-ocr` / `--no-ocr`, `--top-ratio`, `--bottom-ratio`, `--cols`, `--rows`, `--tile-w`, `--tile-h`, `--header-ratio`, `--strip-w`, `--lang`, `--workers`, `--save-pages`, `--save-crops`.

---

## 4. Gom JSON, hậu kiểm chéo & xuất Excel chuẩn (`tools/build_excel_from_json.py`)

Gom các file `chunk_*.json` (hỗ trợ cả JSON object lẫn mảng gọn `[page, so_ky_hieu, ngay_thang, trich_yeu, tac_gia, to_so, ghi_chu, mshskt, review_reason]`) hoặc `merged.json`, chuẩn hóa ngày `dd/mm/yyyy` và chữ `V/v`, tự động tính khoảng `Tờ số` mặc định `A-(B-1)` xuyên shard (chỉ giữ số đơn khi `B == A + 1` hoặc có ngoại lệ spike/lùi/khuyết), chạy hậu kiểm chéo (tách riêng `high_flagged_pages` cho lỗi thực sự cần zoom và hạ trùng tiêu đề hành chính chung xuống `info` để tránh nghẽn zoom), tự động tô nền **Đỏ (`#FF0000`)** trực tiếp vào ô cột `B` (`Số, ký hiệu` trùng/đi lùi/khuyết), cột `C` (`Ngày tháng` lệch năm hoặc trống/khuyết năm/sai định dạng) và ô cột `F` (`F5 != 1`, trùng/lùi/vọt sai thứ tự, khoảng nghịch, khuyết tờ số, hoặc đứt quãng sau khoảng 2 số cố định — không tô màu vàng; điểm mờ ghi rõ vào `Ghi chú`), rồi xuất `.xlsx` chuẩn mẫu `01-01` & Google Sheets.

```powershell
# 1. Gom chunks và chạy hậu kiểm chéo (chưa xuất Excel, in danh sách lỗi + lệnh --zoom-pages)
python tools/build_excel_from_json.py temp/55-212/chunks --audit-only --pdf "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input/55-212.pdf"

# 2. Xuất file Excel chuẩn từ merged.json (hoặc trực tiếp từ thư mục chunks/)
python tools/build_excel_from_json.py temp/55-212/merged.json "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/output/55-212.xlsx"
```

Các tùy chọn thêm: `--so-ho-so`, `--nam`, `--with-mshskt`, `--merged-out <path>`, `--audit-out <path>`, `--pdf <path>`.

---

## 5. Highlight PDF phục vụ rà soát tay (`tools/highlight_pdf.py`)

Tạo bản sao `<tên_file>_highlight.pdf` trong `output/` để rà soát trực quan các đoạn chữ in đã đưa vào cột `D` (tô **vàng** phần tiêu đề gốc, **xanh lá nhạt** phần đối tượng từ `Điều 1`/thân văn bản), tự động bỏ qua văn bản viết tay và trang scan mờ/khó đọc.

```powershell
# Option 2 (Mặc định - dùng spec JSON khi xuất cùng Excel)
python tools/highlight_pdf.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/input/9-41.pdf" "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/output/9-41_highlight.pdf" --spec temp/9-41/highlight_spec.json

# Option 2 (Tạo highlight từ file .xlsx đã xuất)
python tools/highlight_pdf.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/input/9-41.pdf" "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/output/9-41_highlight.pdf" --from-xlsx "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/output/9-41.xlsx"

# Option 1 (Chỉ xuất PDF highlight tự động, không xuất Excel)
python tools/highlight_pdf.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/input/9-41.pdf" "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Hòa/UBND/output/9-41_highlight.pdf" --auto
```

Các tùy chọn thêm: `--pages` (VD: `1-6,10`), `--dpi` (mặc định `180`), `--workers` (`0` = tự động), `--min-page-conf` (`55.0`), `--min-good-ratio` (`0.45`), `--min-match-score` (`0.68`), `--opacity` (`0.55`), `--report <path.json>`.

---

## 6. Nén file PDF giữ độ nét (`tools/compress_pdf.py`)

Giảm dung lượng file PDF hoặc cả thư mục PDF để lưu trữ / chia sẻ.

```powershell
# Nén cả thư mục theo preset mặc định (high: 2200px, JPEG Q82)
python tools/compress_pdf.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input" "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn/input_compressed"

# Chọn preset nhẹ hơn hoặc chuyển ảnh sang xám (grayscale)
python tools/compress_pdf.py input.pdf output_compressed.pdf --preset balanced --grayscale --workers 4
```

Các preset có sẵn: `lossless` (giữ nguyên 100% ảnh gốc), `high` (mặc định), `balanced`, `compact`.

---

## 7. Quản lý cây thư mục hành chính & hiển thị IDE

```powershell
# Ẩn các thư mục tỉnh/xã trống chưa có dữ liệu trên IDE (.vscode/settings.json)
python tools/sync_antigravity_visibility.py

# Hiện lại toàn bộ thư mục đã ẩn
python tools/sync_antigravity_visibility.py --show-all

# Tạo cây thư mục 34 tỉnh/thành & 3.321 phường/xã (từ API hoặc JSON offline)
python tools/create_vn_admin_folders.py --root HoSo-VietNam
```

---

## 8. Quy trình phối hợp nhanh hàng ngày

1. **Trước khi làm / khi cần báo cáo**: chạy `python tools/check_progress.py --summary-only --out temp/bao_cao_hom_nay` để biết ngay file nào đang lỗi, file nào đang dở ở `temp/` và file nào chưa làm.
2. **Khi xử lý PDF mới**: chạy `tools/fast_pdf_prep.py` vào `temp/<ten_ho_so>/`, xử lý từng file lớn một bằng cách chia shard 16 trang theo `manifest.json` cho subagent `flash` đọc trọn 4 ảnh `montage-*.jpg` trong 1 lượt và xuất mảng JSON gọn ra `chunks/chunk_XX.json`.
3. **Hậu kiểm & xuất `.xlsx`**: chạy `tools/build_excel_from_json.py temp/<ten_ho_so>/chunks --audit-only`, dùng `--zoom-pages` soi chốt riêng các trang `high_flagged_pages` vào `merged.json`, rồi xuất `.xlsx` bằng `tools/build_excel_from_json.py` (tự đạt chuẩn Google Sheets), đẩy lên Sheet bằng `tools/push_to_gsheet.py` nếu cần, và chạy `python tools/check_progress.py --summary-only` để chốt 100%.
