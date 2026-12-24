---
name: gsheet-sync-list
description: Use when checking which output .xlsx files are missing from a Google Sheet, pushing missing dossier tabs, sorting Google Sheet tabs in natural numeric order, or formatting dossier lists as comma-separated names in 01-ChinhLyHoSo.
---

# Google Sheet Sync, Tab Sort & Dossier List

## Overview

Quy trình chuẩn hóa để đối chiếu thư mục `output/*.xlsx` với Google Sheet mục lục tổng (`3. MỤC LỤC ...`), đẩy các hồ sơ còn thiếu lên Google Sheet bằng [push_to_gsheet.py](../../../tools/push_to_gsheet.py), sắp xếp lại toàn bộ tab theo thứ tự tự nhiên, và xuất danh sách hồ sơ dạng chuỗi cách nhau bởi dấu phẩy (`"37-195, 37-196, ..."`).

## When to Use

- Cần kiểm tra trong `<xã_phường>/output/` những file `.xlsx` nào chưa có trên Google Sheet (hoặc có tab nhưng trống/thiếu dòng).
- Cần đẩy hàng loạt các file `.xlsx` còn thiếu lên Google Sheet và định dạng chuẩn.
- Cần sắp xếp lại thứ tự các tab trên Google Sheet theo số hồ sơ tự nhiên (giữ `Mẫu scan văn bản` ở đầu).
- Cần xuất danh sách hồ sơ (vừa đẩy, còn thiếu, hoặc toàn bộ) theo đúng dạng `"37-195, 37-196, ..."`.

**Không dùng khi:**
- Cần kiểm tra tiến độ `input/*.pdf` ↔ `output/*.xlsx` ↔ `temp/` → dùng skill `progress-checklist`.
- Cần ghi log thống kê `*_list.txt` theo ngày/máy tại `logs/` → làm theo [docs/output_list_rules.md](../../../docs/output_list_rules.md).
- Cần chỉnh sửa ô lẻ, công thức, hoặc thao tác Google Sheets tổng quát → dùng skill `gsheets`.

## Quick Reference

Luôn chạy bằng **`.venv/bin/python`** (không dùng `python` hoặc `/usr/bin/python3` vì thiếu `openpyxl`). Mọi file batch tạm phải nằm trong `temp/` và được dọn sạch sau khi xong.

| Mục tiêu | Lệnh chuẩn |
|---|---|
| **1. Đối chiếu nhanh** (tên tab + kiểm tra `rowCount`) | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py check "<output_dir>" "<SPREADSHEET_URL_OR_ID>"` |
| **1b. Đối chiếu sâu** (đọc nội dung kiểm tra tab trống) | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py check "<output_dir>" "<SPREADSHEET_URL_OR_ID>" --verify-content` |
| **2. Đẩy toàn bộ file còn thiếu + tự sắp xếp** | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py push "<output_dir>" "<SPREADSHEET_URL_OR_ID>" --sort` |
| **2b. Chỉ đẩy danh sách chỉ định** | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py push "<output_dir>" "<SPREADSHEET_URL_OR_ID>" --only "37-195,37-196" --sort` |
| **3. Sắp xếp lại toàn bộ tab** | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py sort "<SPREADSHEET_URL_OR_ID>"` |
| **4. Xuất list dạng `"a, b, c"`** | `.venv/bin/python .agents/skills/gsheet-sync-list/scripts/sync_gsheet.py list "<output_dir>" --spreadsheet "<URL_OR_ID>" --mode missing` |

*(Trong lệnh `list`, `--mode` nhận `all` | `missing` | `pushed`; bỏ `--spreadsheet` nếu chỉ muốn liệt kê toàn bộ `.xlsx` trong `output_dir`.)*

## Quy tắc bắt buộc khi thao tác thủ công hoặc mở rộng

1. **Tạo tab trước, luôn kèm `--include-header` cho tab mới:** `tools/push_to_gsheet.py` sẽ báo `ValueError` nếu tab chưa tồn tại và mặc định chỉ ghi từ dòng 4. Khi có `N` tab thiếu, gộp `addSheet` vào **1 lần** `gsheets mutate raw-batch`, sau đó truyền `--include-header` để ghi đủ tiêu đề `A1:A3`.
2. **Đọc `index` an toàn & giữ `Mẫu scan văn bản` ở đầu:** Google Sheets API lược bỏ key `"index"` khi `index == 0`, nên luôn dùng `props.get("index", 0)` (không dùng `props["index"]`). Khi sắp xếp tự nhiên, chuẩn hóa dấu phân tách `[-_.]+` để `3-19` < `3-19.1` < `3-20` và `1-6` < `1-6-1` < `1-7`.
3. **Tránh lỗi quota Google Sheets API:**
   - **Không** dùng `gsheets readonly export --format xlsx` cho bảng tính lớn để kiểm tra tồn tại/dòng (dễ gặp `403 rateLimitExceeded` từ `drive.googleapis.com`). Dùng `readonly info` hoặc `readonly read-all --json` (lưu ý `read-all --json` trả về từng block `--- <tên tab> ---\n[...]`, không phải 1 JSON object đơn).
   - Giữ nhịp `--delay 2.1` giây giữa các file khi đẩy và tự retry backoff khi gặp `429` (`60 writes/min`).
4. **Định dạng danh sách trả về:** Khi người dùng yêu cầu list dạng `"37-195, 37-196, ..."` (hoặc sau mỗi đợt đẩy), luôn in chuỗi phân tách bằng `", "` theo đúng thứ tự tự nhiên, không chèn bullet hoặc ghi chú thừa vào giữa danh sách.

## Common Mistakes

| Lỗi thường gặp | Hậu quả | Cách tránh |
|---|---|---|
| Chạy `python` / `/usr/bin/python3` | `ModuleNotFoundError: openpyxl` | Luôn dùng `.venv/bin/python` |
| Gọi `push_to_gsheet.py` khi chưa tạo tab hoặc thiếu `--include-header` | Crash `Không tìm thấy tab` hoặc trống dòng `A1:A3` | Tạo tab bằng `raw-batch` `addSheet` trước và luôn truyền `--include-header` |
| Đọc `props["index"]` trực tiếp | `KeyError: 'index'` tại tab đầu tiên | Luôn dùng `props.get("index", 0)` |
| Đẩy liên tục không nghỉ trên >25 tab | Lỗi `429 RATE_LIMIT_EXCEEDED` (`60 writes/min`) | Dùng `sync_gsheet.py push` (có sẵn `--delay 2.1` và retry `429`) |
| Dùng `json.loads()` trực tiếp lên output của `read-all --json` | `JSONDecodeError` do header `--- <tab> ---` | Tách section theo `^--- (.+?) ---$` trước khi parse JSON |
