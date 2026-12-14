# Thiết Kế: Nâng Cao Độ Chính Xác Đọc & Kiểm Tra `Tờ số` Viết Tay Tiếng Việt

**Ngày:** 2026-12-13
**Phạm vi:** `guide.md`, `.agents/skills/fast-extract/SKILL.md`, `tools/fast_pdf_prep.py`, `tools/build_excel_from_json.py`, và script mới `tools/learn_from_corrections.py`.

---

## 1. Mục tiêu & Bối cảnh

### Vấn đề thực tế
Người dùng thường xuyên gặp lỗi sai cột `F` (`Tờ số/ Trang số`) do AI **nhầm mặt chữ số viết tay tiếng Việt** (VD: `1 ↔ 2 ↔ 7`, `3 ↔ 5 ↔ 8`, `4 ↔ 9`, `0 ↔ 6`, nét bút chì nhạt, nét sửa đè). Có 3 nguyên nhân gốc:
1. `guide.md` (Phần 3) hiện mới có bảng nhận diện chữ viết tay cho **tên riêng**, chưa có quy tắc riêng cho **chữ số viết tay tiếng Việt (`0–9`)**.
2. Ảnh đọc lượt 1 (`montage-*.jpg`, 4 trang/ảnh kích thước `1000×1420`/ô) khiến con số tờ viết tay nhỏ ở góc trên bên phải bị thu nhỏ, dễ sót nét móc/nét ngang mảnh.
3. `evaluate_cell_red_flags` và `run_audit` trong `tools/build_excel_from_json.py` chỉ bắt lỗi khi `Tờ số` bị trùng, đi lùi, vọt ngược (`prev < next < curr`) hoặc khuyết; nếu đọc nhầm mặt chữ số mà chuỗi vẫn **tăng dần hợp lệ** (VD thực tế `1 → 3 → 5` bị đọc thành `1 → 2 → 5`), hệ thống không gắn cờ zoom và xuất thẳng kết quả sai ra Excel.

### Mục tiêu
1. Chuẩn hóa bộ quy tắc nhận diện chữ số viết tay Việt Nam (`0–9`, gạch chéo, 2 số trên–dưới, số sửa đè) và phương pháp **neo nét chữ cùng tập** vào `guide.md` và prompt `fast-extract`.
2. Cho phép cắt **riêng góc trên bên phải (`top-right`)** ở độ phân giải gốc thành lưới `to-so-strip-*.jpg` và chế độ `--zoom-region top-right` trong `tools/fast_pdf_prep.py`.
3. Nâng cấp `tools/build_excel_from_json.py` bắt thêm các bước nhảy khả nghi nhầm mặt chữ số (`TO_SO_SUSPECT_STEP`, mức `medium` để soi zoom, **không** tô đỏ bừa ô `F`).
4. Cung cấp công cụ `tools/learn_from_corrections.py` đối chiếu cặp `merged.json` (máy xuất) ↔ `.xlsx` (người dùng đã sửa tay) để tự tổng hợp các cặp chữ số hay bị nhầm thực tế vào `guide_playlist.md` ở trạng thái `[ ] Chờ duyệt`.

### Ngoài phạm vi (Non-goals & Anti-goals)
- **Không** tích hợp thêm thư viện/mô hình OCR chữ số cục bộ (EasyOCR/PaddleOCR/PyTorch) vì tỷ lệ nhận diện sai trên chữ viết tay sát mép/dấu đỏ cao hơn AI vision và làm nặng môi trường.
- **Không** tự ý sửa trực tiếp `guide.md` trong lúc chạy hồ sơ hàng ngày; mọi phát hiện học mới từ `learn_from_corrections.py` đi qua `guide_playlist.md` (`[ ] Chờ duyệt`).
- **Không** tô màu đỏ (`FFFF0000`) cho cảnh báo nghi ngờ mức `medium` ở cột `F`, và **không** làm quy trình chạy chậm vượt ngưỡng `< 3–5 phút/file` bằng cách ép mở toàn bộ trang lẻ `--pages`.

---

## 2. Hướng tiếp cận đã chọn (Approaches)

Đã cân nhắc 3 phương án:
- **Hướng 1 (Được chọn):** Kết hợp phóng to chuyên biệt góc trên bên phải (`top-right` strip/zoom) + bộ quy tắc nét chữ số viết tay Việt Nam + kiểm tra chéo bước nhảy khả nghi trong `build_excel_from_json.py` + script học từ file đã sửa tay. *Lý do chọn:* xử lý đồng thời cả 3 nguyên nhân gốc (kích thước ảnh đọc, tri thức nét chữ Việt, lỗ hổng audit), không cần cài thêm thư viện nặng, giữ tốc độ pipeline hiện tại.
- **Hướng 2 (Loại):** Chạy thêm OCR chữ số viết tay cục bộ (EasyOCR/PaddleOCR) để đối chiếu chéo. *Lý do loại:* sai số cao trên scan hành chính Việt Nam (bút chì nhạt, dấu đỏ đè, mép cắt), tạo nhiều cảnh báo giả và tăng độ phức tạp môi trường.
- **Hướng 3 (Loại):** Chỉ cập nhật text trong `guide.md` và `SKILL.md`. *Lý do loại:* không tăng độ nét ảnh góc phải và vẫn bỏ lọt các lỗi đọc nhầm tăng đều (`1 → 2 → 5`).

---

## 3. Thiết kế chi tiết từng thành phần

### 3.1. Cập nhật `guide.md` & `.agents/skills/fast-extract/SKILL.md`
1. **`guide.md` — Phần 3, thêm Mục 5 mới: `Nhận diện chữ số viết tay tiếng Việt (0–9) & chống nhầm Tờ số`:**
   - Bảng các cặp chữ số viết tay người Việt hay nhầm kèm dấu hiệu phân biệt nét bút:
     - `1 ↔ 7 ↔ 2`: số `1` viết tay Việt hay có nét xiên đầu dài dễ nhầm `7` không gạch ngang; số `7` có gạch ngang thân để phân biệt với `1` và `2` (đầu cong, chân ngang/lượn sóng).
     - `3 ↔ 5 ↔ 8`: số `5` viết nhanh hay hở nét ngang trên thành giống `3` hoặc cong kín thành `6`; số `8` viết hẹp thân hoặc khuyết nét giữa dễ nhầm `3` hoặc `0`.
     - `4 ↔ 9 ↔ 1`: số `4` mở trên dễ nhầm `1`/`7`, số `4` khép kín đầu dễ nhầm `9` (phân biệt bằng góc nhọn dưới bên phải của `4` so với vòng tròn trên của `9`).
     - `0 ↔ 6 ↔ 9`: số `6` có cuống ngắn dễ nhầm `0`; số `9` có đuôi thẳng ngắn dễ nhầm `0`/`4`.
     - Dấu gạch chéo `/` trên `MSHSKT` (`1/4` vs `114`) và dấu gạch nối `-` giữa `2` số trên–dưới của `Tờ số`.
   - **Kỹ thuật "Neo nét chữ cùng một văn thư trong tập":** Trong cùng 1 tập hồ sơ, tìm 3–5 trang viết tay rõ (các số `12, 13, 14, 17, 25, 28...`) để nắm thói quen viết chữ số của chính người đánh số tờ tập đó trước khi chốt các trang mờ/khó đọc.
   - **Quy tắc chống sót:** Nếu vẫn nghi ngờ sau khi phóng to góc phải, áp dụng Phần 1 Mục 7 (để trống + ghi chú rõ vào cột `G`).
2. **`guide.md` — Phần 1 Mục 5 & Phần 2:** Bổ sung chỉ dẫn dùng lưới góc phải (`to-so-strip-*.jpg` / `--zoom-region top-right`) khi hồ sơ có nhiều tờ số viết tay mảnh/mờ hoặc có cờ `TO_SO_SUSPECT_STEP`.
3. **`.agents/skills/fast-extract/SKILL.md`:**
   - Nhúng cheat-sheet ngắn gọn 3–4 dòng về các cặp chữ số Việt hay nhầm (`1↔2↔7`, `3↔5↔8`, `4↔9`, `0↔6`) và kỹ thuật neo nét chữ cùng tập vào prompt mẫu của worker Hydrogen (không tăng dung lượng prompt quá mức).
   - Cập nhật Chặng 3 (Neon Zoom): khi `audit-only` chỉ ra lỗi `TO_SO_ANOMALY` hoặc `TO_SO_SUSPECT_STEP`, ưu tiên lệnh `--zoom-region top-right` (hoặc `top` khi cần soi cả `Số, ký hiệu`), đồng thời hỗ trợ tùy chọn đọc nhanh `to-so-strip-*.jpg` cho hồ sơ viết tay khó.

### 3.2. Nâng cấp `tools/fast_pdf_prep.py` — Cắt chuyên biệt góc `Tờ số` (`top-right`)
1. **Thêm lựa chọn `--zoom-region top-right`:**
   - Cắt đúng vùng góc trên bên phải của trang đã tự động xoay thẳng: `x ∈ [0.70, 1.00]`, `y ∈ [0.00, 0.20]` (giữ tỷ lệ đủ rộng để lấy trọn `Tờ số` đơn hoặc cặp 2 số trên–dưới dù văn thư viết lệch nhẹ vào trong).
   - Xếp thành lưới `4 cột × 5 hàng` (tối đa **20 góc tờ / 1 ảnh** `zoom-review-top-right-XX.jpg`, hoặc xếp dọc 1 cột nếu số trang ≤ 4) ở độ phân giải gốc/phóng to nét (`tile_w=400, tile_h=240` → ảnh tổng ~`1600×1370`), có banner `TRANG XXX` rõ nét ngay phía trên từng ô.
2. **Thêm cờ `--with-to-so-strips` (mặc định tắt ở `--preset fast` để giữ nguyên tốc độ mặc định, bật khi cần rà toàn bộ `Tờ số` 1 tập khó):**
   - Tạo sẵn `to-so-strip-01.jpg`, `to-so-strip-02.jpg`... (tối đa 24 trang/ảnh, lưới `4×6`, ô `380×220`) chứa toàn bộ góc trên phải của tất cả các trang trong PDF (đã auto-orient), ghi danh sách đường dẫn vào `manifest.json` dưới khóa `to_so_strips`.
   - Khi dùng `--zoom-pages` với `--zoom-region top-right`, in ra đường dẫn file ảnh lưới góc phải vừa tạo.

### 3.3. Nâng cấp `tools/build_excel_from_json.py` — Bắt bước nhảy khả nghi nhầm mặt chữ (`TO_SO_SUSPECT_STEP`)
1. **Không thay đổi logic tô màu đỏ (`evaluate_cell_red_flags`):** Chỉ giữ nguyên 5 lỗi cứng hiện tại cho màu đỏ ô `F`.
2. **Bổ sung kiểm tra cảnh báo mức `medium` (`TO_SO_SUSPECT_STEP`) trong `run_audit`:**
   - **Điều kiện 1 (Lệch nhịp trong tập có tính 1-1 cao):** Đếm các bước chuyển tiếp hợp lệ giữa 2 dòng liên tiếp `(curr_row, next_row)` có cả `page` và `to_so` hợp lệ. Nếu có ít nhất 5 bước chuyển tiếp hợp lệ và tỷ lệ bước khớp `1-1` (`(next_start - curr_start) == (next_page - curr_page)`) đạt `>= 70%`, nhưng tại một cặp dòng có `next_page - curr_page == 1` mà `next_start - curr_start > 1` (và không có ghi chú giải thích như `thiếu trang`/`phụ lục`/`bản gốc`), gắn cờ `medium` `TO_SO_SUSPECT_STEP` cho dòng hiện tại và dòng kế tiếp (vì 1 trong 2 dòng có thể bị đọc nhầm mặt chữ số làm nhảy khoảng).
   - **Điều kiện 2 (Bắt cặp với các dòng sát cạnh `TO_SO_ANOMALY`):** Khi một dòng bị `TO_SO_ANOMALY` (trùng/lùi/vọt/đứt quãng), trang của dòng **ngay trước đó** nếu chưa nằm trong `flagged_pages` cũng được đưa vào `flagged_pages` (kèm cờ `medium` `TO_SO_NEIGHBOR_CHECK`) vì thực tế rất nhiều trường hợp dòng trước đọc nhầm số cao/thấp quá mới làm dòng sau bị báo lùi/vọt.
   - **Điều kiện 3 (Nhảy lớn bất thường trong 1 trang PDF đơn):** Kể cả ở hồ sơ thưa (không đạt 70% 1-1), nếu `next_page - curr_page == 1` nhưng `next_start - curr_start >= 10` (mà không có ghi chú kèm danh sách/phụ lục), gắn cờ `medium` `TO_SO_SUSPECT_STEP` để soi lại mặt chữ số (`1x ↔ 2x ↔ 7x` hay nhầm hàng chục).
3. **Cập nhật gợi ý lệnh zoom ở cuối `--audit-only`:**
   - Giữ lệnh `Zoom command` cho `high_flagged_pages`.
   - Nếu có các trang chỉ dính `TO_SO_SUSPECT_STEP` / `TO_SO_NEIGHBOR_CHECK`, in thêm gợi ý gọn:
     `Zoom top-right command: python tools/fast_pdf_prep.py "<pdf>" "<temp_root>" --zoom-pages <csv> --zoom-region top-right`.

### 3.4. Script học từ file đã sửa tay (`tools/learn_from_corrections.py`)
1. **Đầu vào:**
   - Nhận `--temp-dir` (chứa `merged.json` hoặc quét nhiều thư mục trong `temp/`) và `--xlsx` (hoặc thư mục `output/` chứa các file `.xlsx` đã được người dùng chỉnh sửa), hoặc `--ho-so-dir` (tự ghép đôi `temp/<ten_ho_so>/merged.json` với `<ho_so_dir>/output/<ten_ho_so>.xlsx`).
2. **Cách khớp dòng & trích xuất sai khác:**
   - Khớp dòng theo `STT` (khi số dòng khớp nhau) hoặc fallback theo `page` / độ tương đồng `(trich_yeu, tac_gia)` nếu người dùng có thêm/bớt dòng.
   - So sánh 3 trường dễ nhầm số viết tay: `to_so`, `so_ky_hieu`, `ngay_thang` (tập trung chính vào `to_so`).
   - Chuẩn hóa khoảng `Tờ số` (bỏ qua khác biệt do `A` vs `A-(B-1)` ở số đuôi nếu phần **số đầu** giống nhau, trừ khi người dùng sửa chính số đầu hoặc sửa cả số đuôi cố định!).
   - Ghi nhận các cặp `(raw_digit_seq -> corrected_digit_seq)` vào thống kê nhầm chữ số (VD: `2 -> 3`, `17 -> 12`).
3. **Đầu ra:**
   - In báo cáo tóm tắt ra terminal + lưu JSON thống kê vào `temp/correction_learning_report.json`.
   - Hỗ trợ cờ `--append-playlist` để tự động chèn các mẫu lỗi lặp lại (`count >= 2` hoặc khác biệt số tờ rõ rệt) vào mục `## 7. Nhận diện chữ viết tay, tên riêng & dấu thanh` của `guide_playlist.md` dưới dạng `[ ] GP-XXX | ...` (tránh ghi trùng mục đã có).

---

## 4. Ràng buộc & Kiểm thử
- **Tương thích ngược:** Không làm gãy bất kỳ cờ CLI hiện có nào của `tools/fast_pdf_prep.py` và `tools/build_excel_from_json.py`.
- **Kiểm thử tự động (unittest/pytest trong `tests/` hoặc chạy trực tiếp):**
  1. Test `fast_pdf_prep.py`: tạo PDF giả lập nhiều trang, chạy `--zoom-region top-right` và `--with-to-so-strips`, kiểm tra kích thước ảnh, số ô lưới, `manifest.json`.
  2. Test `build_excel_from_json.py`: test các case `1 → 2 → 5` (tập 1-1), case `10 → 18 → 14` (neighbor check), case nhảy `>= 10` trong 1 trang PDF, và xác nhận **không** tô đỏ nhầm ô `F` ở các dòng chỉ có cờ `medium`.
  3. Test `learn_from_corrections.py`: tạo `merged.json` + `.xlsx` đã sửa `to_so` (`12 → 17`, `3 → 8`), kiểm tra khớp đúng cặp nhầm và sinh báo cáo/playlist sạch không trùng lặp.
- **Điều chưa quyết định (dành cho phần triển khai):** Ngưỡng kích thước ô crop `tile_w × tile_h` hoặc ngưỡng nhảy `>= 10` có thể chỉnh qua hằng số cấu hình trong script sau khi test thực tế trên 1–2 hồ sơ mẫu trong `temp/`.
