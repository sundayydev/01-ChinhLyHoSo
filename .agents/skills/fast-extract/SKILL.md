---
name: fast-extract
description: Use when extracting Vietnamese administrative or civil-registry PDF dossiers into compliant Excel (.xlsx) files in 01-ChinhLyHoSo for maximum speed and accuracy using parallel Hydrogen shards, deterministic auto-audit, and targeted Neon zoom verification.
---

# Fast PDF-to-Excel Extraction Pipeline (< 3 phút / file)

## Nguyên tắc tốc độ & chống nghẽn (Bắt buộc)
- **Xử lý tuần tự từng file PDF lớn (`> 40` trang):** Không chạy đồng thời 2 file lớn cùng lúc để toàn bộ subagent `flash` tập trung cho 1 file, tránh xếp hàng nghẽn luồng.
- **Ảnh nguyên trang 100% ở lượt 1 (`2×2`, 4 trang/ảnh):** Thấy trọn cả tiêu đề lẫn `Điều 1` / người hưởng / ngày ký cuối trang, không phải xuất lại `zoom_full`.
- **Worker nhẹ tối đa:** Không để worker Hydrogen mở đọc `guide.md` (35 KB); nhúng sẵn cheat-sheet ngắn gọn vào prompt và xuất mảng JSON 1 dòng/văn bản.

## Chặng 1 — Chuẩn bị ảnh nguyên trang (~7–10 giây)

```powershell
python tools/fast_pdf_prep.py "<input.pdf>" "temp/<ten_ho_so>"
```
- Mặc định tạo `montage-*.jpg` (`2×2` nguyên trang 100%, `1000×1420`/ô), tự lật trang nằm ngang (`--auto-orient sideways`), chia `shards` mỗi `16` trang (**4 ảnh montage/shard**), không chạy Tesseract OCR và không tạo `header-strip` ở lượt 1 (chỉ thêm `--with-header-strips` nếu muốn).
- Đọc `temp/<ten_ho_so>/manifest.json` để lấy danh sách `shards` (mục `rotated_pages` liệt kê các trang nằm ngang đã được tự động xoay thẳng).

## Chặng 2 — Đọc trích xuất song song bằng Hydrogen (`flash`, ~45–75 giây)

- Nếu `len(shards) >= 2`: gọi song song nhiều `invoke_subagent` (`TypeName: "self"`, `Model: "flash"`, tối đa 8 luồng cùng lúc). Nếu có `> 8` shard, gộp đều hoặc chạy 2 đợt.
- Nếu `len(shards) == 1` (≤ 16 trang): đọc trực tiếp ngay không cần mở subagent.

**Prompt mẫu chuẩn giao cho mỗi worker Hydrogen (nhúng sẵn rule, KHÔNG đọc `guide.md`):**
> Đọc song song TẤT CẢ các ảnh `montage-*.jpg` được giao trong ĐÚNG 1 lượt `read_file`, rồi ghi ngay ra `temp/<ten_ho_so>/chunks/chunk_<XX>.json` ở dạng JSON mảng gọn (1 dòng / 1 văn bản mới, bỏ qua trang nối tiếp của cùng văn bản trừ khi là tờ đầu văn bản mới):
> `{"shard_id": X, "rows": [[page, so_ky_hieu, ngay_thang, trich_yeu, tac_gia, to_so, ghi_chu, mshskt, review_reason], ...]}` (lược bỏ các phần tử `null` ở cuối hàng nếu không có `ghi_chu`/`mshskt`/`review_reason`).
>
> **Quy tắc nghiệp vụ cốt lõi:**
> - **Bắt buộc không bỏ qua trang nằm ngang/xoay chiều & Danh sách/Bảng kê kèm theo**: đọc đầy đủ (nếu vẫn ngược chiều chưa lật, ghi `"Trang bị xoay/ngược chiều"` vào `review_reason`). Mọi trang `Danh sách / Thống kê chi tiết / Bảng kê / Phụ lục` có tiêu đề bảng và `Tờ số` riêng ở góc trên phải (kể cả khổ ngang) **bắt buộc tách thành 1 dòng riêng** ngay sau văn bản chính, ngắt `to_so` của văn bản chính ở `(tờ đầu bảng kê - 1)`; nếu bảng kê ghi `(Kèm theo <Loại VB> số: ... ngày ...)`, lấy đúng `so_ky_hieu` và `ngay_thang` của văn bản mẹ và giữ nguyên cụm `(Kèm theo ...)` trong `trich_yeu`.
> - `so_ky_hieu`: giữ đúng số + ký hiệu (VD `"326/TTr-UBND"`), không số/bị khuyết → `null` (**tuyệt đối không đoán** khi số ký hiệu mờ/không rõ — để `null` và ghi chú rõ vào `ghi_chu` + `review_reason` để soi zoom/tự rà soát lại; **KHÔNG** cần worker tự gõ note trùng số/không liên tục vào `ghi_chu`, `build_excel_from_json.py` sẽ tự động tô ĐỎ ô cột `B` và tự ghi lý do vào cột `Ghi chú`).
> - `ngay_thang`: chuỗi `"dd/mm/yyyy"` (hoặc `"mm/yyyy"`/`"yyyy"` nếu khuyết); hồ sơ hộ tịch lấy ngày đăng ký cuối trang. Khuyết/mờ/không rõ → **không đoán**, để `null` + ghi chú rõ vào `ghi_chu` để tự rà soát lại.
> - `trich_yeu`: **không viết tắt `V/v`** (viết `"Về việc..."` / `"Tờ trình về việc..."`); với văn bản **UBND / hành chính** không có tiêu đề loại văn bản mà chỉ có chữ `Về việc ...` / `V/v ...` thì **bắt buộc thêm `"Công văn về việc ..."`** ở cột `D`; với **Giấy mời (`.../GM-...`)** không có dòng trích yếu sẵn, đọc mục `Nội dung:`/thân giấy viết theo mẫu **`Giấy mời về việc <nội dung chính> [đối với/cho <đối tượng 1–4 cá nhân/tổ chức>]`** (không chép `Thời gian`/`Địa điểm`/`Kính gửi`, VD: `Giấy mời về việc phối hợp kiểm tra, khảo sát nội dung báo cáo đoàn thanh tra liên ngành đối với bà Phạm Thị Hạnh`); nếu tiêu đề chung chung, bổ sung đối tượng/nội dung từ `Điều 1` hoặc thửa đất/tờ bản đồ (không gắn tên loại giấy tờ + `:` cho hồ sơ hộ tịch; riêng **Quyết định / Tờ khai khác** trong hồ sơ hộ tịch giữ nguyên tên loại văn bản đầy đủ, **trừ `Tờ khai đăng ký [lại/quá hạn] khai sinh` và `Tờ khai đăng ký kết hôn`**). Chuẩn hóa toàn bộ **tên người** sang viết hoa chữ cái đầu mỗi tiếng (`BÙI NGUYỄN MINH HUY` → `Bùi Nguyễn Minh Huy`, không để IN HOA toàn bộ); với `Giấy khai sinh` và `Tờ khai đăng ký [lại/quá hạn] khai sinh` chuẩn hóa theo 3 mẫu: thường → `Về việc đăng ký khai sinh cho <Họ và tên>`; có đăng ký lại → `Về việc đăng ký lại khai sinh cho <Họ và tên>`; có quá hạn → `Về việc đăng ký quá hạn khai sinh cho <Họ và tên>` (không thêm chữ `giấy`). Với `Giấy chứng nhận kết hôn` và `Tờ khai đăng ký kết hôn` đều chuẩn hóa thành `Về việc đăng ký kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>` (chuyển `Tờ khai đăng ký kết hôn ...` → `Về việc đăng ký kết hôn ...`).
> - `tac_gia`: **tuyệt đối KHÔNG ghi tên cá nhân/tên người** (không lấy tên người ký hay tên công dân/người yêu cầu trong Tờ khai); bắt buộc là **tên cơ quan/đơn vị/tổ chức** kèm địa danh (VD `"UBND xã ..."`, `"UBND phường ..."`, `"Ban ... xã ..."`, `"Hội đồng ... xã ..."`, `"Công an xã ..."` — viết tắt `Ủy ban nhân dân` → `UBND`; lấy từ góc trên trái, nơi đăng ký/xác nhận hoặc con dấu; với Tờ khai công dân lấy cơ quan thụ lý/xác nhận/đóng dấu trên giấy, nếu thực sự không có tên cơ quan nào thì để `null` + ghi chú).
> - `to_so`: số viết tay góc trên phải. **Cảnh giác chữ số `7` viết tay kiểu chữ `γ` (đỉnh trên MỞ, bụng dưới kín hình giọt nước) rất dễ nhìn nhầm thành `8`**: luôn kiểm tra đỉnh trên (nếu mở = `7`, chỉ khi cả 2 vòng kín = `8`); khi gặp cặp `...8 → ...8` hoặc nhảy `...6 → ...8` thì đối chiếu kỹ tiến độ trang trước/sau và gắn cờ `review_reason` để soi zoom. Nếu trang đó có sẵn **2 số trên–dưới** thì ghi đúng `"trên-dưới"` (khoảng cố định). Nếu chỉ có **1 số tờ đầu `A`**, **không quan tâm tính chất văn bản nào**, trong phạm vi shard nếu văn bản kế tiếp bắt đầu ở `B > A + 1` (và không lùi) thì **BẮT BUỘC phải điền số đuôi `"A-(B-1)"`** (VD tờ 1 đánh `1`, tờ 2 đánh `5` → `"1-4"`, **kể cả khi chỉ có 1 trang PDF hoặc đã có chữ ký cuối trang**); nếu `B == A + 1` ghi số đơn `"A"`. Dòng cuối cùng của shard ghi số đơn `"A"` để `build_excel_from_json.py` tự động nối khoảng `A-(B-1)` sang trang đầu shard kế tiếp. Khuyết/sai tờ số → để `null` hoặc giữ nguyên số trên giấy (**KHÔNG** cần worker tự gõ note thiếu/trùng/nhảy tờ số vào `ghi_chu`, `build_excel_from_json.py` sẽ tự tô ĐỎ ô cột `F` và tự ghi lý do vào cột `Ghi chú` khi thực sự sai/khuyết; nếu mờ không nhìn rõ thì báo ở `review_reason` để soi zoom và ghi rõ vào `ghi_chu`, không tô màu vàng).
> - `ghi_chu` / `mshskt`: con số mã hồ sơ kèm theo ghi ở `mshskt` (cột thứ 8; với hồ sơ Tư pháp - Hộ tịch, nếu có ghi kèm `BHYT` thì viết đầy đủ `Bảo Hiểm Y Tế` và ghép vào `mshskt`, **không** đưa sang `ghi_chu`); `ghi_chu` (cột thứ 7) ghi chữ viết tay trên giấy, các điểm mờ/khó đọc cần đối chiếu lại PDF, hoặc lưu ý nghiệp vụ khác (lý do các ô bị tô ĐỎ ở cột `B`, `C`, `F` sẽ được `build_excel_from_json.py` tự động bổ sung vào cột `Ghi chú` và nối bằng `; `).
> - `review_reason` (cột thứ 9): **CHỈ** điền khi chữ số viết tay thật sự mờ/đè dấu hoặc có mâu thuẫn không đọc chắc chắn trên ảnh nguyên trang — **không gắn cờ đại trà**.
> - Trả lời kết thúc ngắn gọn 1 dòng: `Done shard X: N rows, K flagged`.

## Chặng 3 — Auto-Audit (<1s) & Neon Zoom đúng `high_flagged_pages` (~20–35 giây)

```powershell
python tools/build_excel_from_json.py "temp/<ten_ho_so>/chunks" --audit-only --pdf "<input.pdf>"
```
- Script gom toàn bộ `chunk_*.json` ra `temp/<ten_ho_so>/merged.json`, tự chuẩn hóa ngày `dd/mm/yyyy` và chữ `V/v`, rồi phân tầng cờ:
  - `high_flagged_pages`: các trang có lỗi thực sự (`WORKER_FLAGGED`, thiếu trường bắt buộc không ghi chú, ngày sai/lệch năm, trùng số, `Tờ số` lỗi thực sự như `F5 != 1` / trùng / lùi / nghịch / spike / khuyết, ký tự công thức).
  - `DUPLICATE_TRICH_YEU` trên các văn bản hành chính chung (như báo cáo/tờ trình ngân sách không có tên công dân/thửa đất) được hạ xuống mức `info` để **không làm nghẽn hàng đợi zoom**.
- Nếu `high_flagged_pages` (hoặc `flagged_pages` khi cần rà thêm) khác rỗng:
  1. Chạy lệnh zoom gọn in sẵn từ `--audit-only`:
     `python tools/fast_pdf_prep.py "<input.pdf>" "temp/<ten_ho_so>" --zoom-pages <csv> --zoom-region top` (dùng `bottom`/`both`/`full` nếu cần soi chữ ký/cuối trang; thêm `--rotate-pages <p>:<90|180|270>` nếu cần lật thủ công).
  2. **Neon** đọc `zoom-review-*.jpg` trong **1 lượt duy nhất**, sửa trực tiếp các dòng tương ứng trong `temp/<ten_ho_so>/merged.json` (đặt `needs_review: false`; **không** tô màu vàng; nếu sau khi zoom mà vẫn mờ/khó đọc thì ghi rõ lý do vào `ghi_chu` để đối chiếu lại PDF; các lỗi thật sự ở cột `B`, `C`, `F` sẽ được `build_excel_from_json.py` tự động tô nền **ĐỎ (`FFFF0000`)** tại đúng ô và tự động ghi rõ lý do vào cột `Ghi chú` (`G`)).

## Chặng 4 — Xuất Excel chuẩn & Xác minh cuối (<2 giây)

```powershell
# Hồ sơ hành chính thường (hoặc tự nhận diện hồ sơ Tư pháp - Hộ tịch):
python tools/build_excel_from_json.py "temp/<ten_ho_so>/merged.json" "<output_dir>/<ten_ho_so>.xlsx"
# Ép 8 cột với tiêu đề cột H = "Hồ sơ kèm theo" cho hồ sơ Tư pháp - Hộ tịch:
python tools/build_excel_from_json.py "temp/<ten_ho_so>/merged.json" "<output_dir>/<ten_ho_so>.xlsx" --ho-tich
python tools/check_progress.py "<don_vi_dir>" --no-pages --summary-only
```
- Lưu ý: hồ sơ **Tư pháp - Hộ tịch** bắt buộc có 8 cột (`A..H`) với cột `H` tiêu đề **`Hồ sơ kèm theo`** (`build_excel_from_json.py` tự nhận diện hoặc ép bằng `--ho-tich`).
- Đảm bảo đạt `XONG` (`0` lỗi cấu trúc/Google Sheets). Nếu có ngoại lệ nghiệp vụ mới chưa có trong `docs/guide.md`, bổ sung vào `docs/guide_playlist.md` với trạng thái `[ ] Chờ duyệt`.
