---
name: progress-checklist
description: Use when checking dossier processing progress, reconciling input PDFs against output Excel files, identifying completed, incomplete, in-progress, or errored files, or generating statistical work reports in 01-ChinhLyHoSo.
---

# Progress Checklist & Report

## Overview

Đối chiếu tự động giữa thư mục nguồn (`input/*.pdf`), thư mục kết quả (`output/*.xlsx`), thư mục tạm (`temp/<ten_ho_so>/`) và log danh sách ngày (`*_list.txt` tại `logs/`) để phân loại chính xác hồ sơ nào **đã xong**, **cần rà cảnh báo**, **đang lỗi**, **đang làm dở**, hay **chưa làm**, kèm tổng hợp số liệu báo cáo.

## When to Use

- Cần kiểm tra nhanh tiến độ xử lý một xã/phường hoặc toàn bộ `HoSo-VietNam`.
- Cần checklist tách riêng file đã có output đạt chuẩn, file đang lỗi định dạng/nội dung, file đang làm dở ở `temp/` và file chưa làm.
- Cần xuất báo cáo thống kê (Markdown hoặc Excel 3 sheet) để gửi hoặc theo dõi khối lượng công việc đã làm.

**Không dùng khi:**
- Chỉ muốn ghi/cập nhật log `*_list.txt` sau một phiên trích xuất → làm theo [docs/output_list_rules.md](../../../docs/output_list_rules.md).
- Chỉ muốn chuẩn hóa lại định dạng `.xlsx` hàng loạt → chạy `python tools/format_output_excel.py <thư_mục_output>`.

## Quick Reference

```powershell
# 1. Xem checklist đầy đủ toàn bộ HoSo-VietNam trên terminal
python tools/check_progress.py

# 2. Xem nhanh tổng quan + danh sách lỗi/cảnh báo/chưa xong (ẩn file đã xong)
python tools/check_progress.py --summary-only

# 3. Kiểm tra riêng 1 xã/phường và xuất báo cáo Markdown + Excel vào temp/
python tools/check_progress.py "HoSo-VietNam/75 - Tỉnh Đồng Nai/Xã An Viễn" --out temp/bao_cao_an_vien

# 4. Chạy nhanh không đếm số trang PDF / xuất JSON cho script khác
python tools/check_progress.py --no-pages --json
```

## Status Classification

| Trạng thái | Ý nghĩa | Điều kiện nhận diện |
|---|---|---|
| **Đã xong (`XONG`)** | Có `.xlsx` và đạt chuẩn | Mở được, `>= 1` VB, đạt `check_xlsx_for_gsheet`, STT `1..N`, đủ trường bắt buộc (hoặc có `Ghi chú` giải thích khi khuyết) |
| **Cần rà (`CANH_BAO`)** | Có `.xlsx`, cần kiểm tra nhẹ | Đạt cấu trúc nhưng thiếu `Số, ký hiệu`/`Ngày tháng` chưa có `Ghi chú`, còn file khóa `~$`, lệch số VB với `*_list.txt`, hoặc cột `MSHSKT` trống toàn bộ |
| **Đang lỗi (`LOI`)** | Có `.xlsx` nhưng không đạt | Không mở được, rỗng `0 VB`, sai chuẩn Google Sheets/mẫu `01-01`, STT đứt quãng, thiếu trích yếu, viết tắt `V/v`, ngày sai định dạng, hoặc thiếu Tác giả/Tờ số mà không có `Ghi chú` |
| **Đang làm dở (`DANG_DO`)** | Chưa có `.xlsx`, đã chạy dở | Có thư mục `temp/<ten_ho_so>/` (ở root `temp/` hoặc `<don_vi>/temp/`) hoặc file khóa tạm nhưng chưa có `.xlsx` trong `output/` |
| **Chưa làm (`CHUA_LAM`)** | Chưa xử lý | Có `.pdf` trong `input/`, chưa có `.xlsx` và chưa có `temp/<ten_ho_so>/` |
| **Output dư (`THUA_OUTPUT`)** | Có `.xlsx` không rõ nguồn | Có trong `output/` nhưng không có `.pdf` trùng tên trong `input/` |

## Workflow

1. Chạy `python tools/check_progress.py` (thêm `--summary-only` nếu danh sách lớn, hoặc `--out temp/<ten_bao_cao>` khi người dùng cần file báo cáo `.md` / `.xlsx`).
2. Trình bày ngắn gọn phần **Tổng quan** trước (tổng PDF, số file đã có output phân theo `Xong` / `Cảnh báo` / `Lỗi`, số file chưa xong phân theo `Đang dở` / `Chưa làm`, tổng số VB).
3. Liệt kê rõ các file thuộc nhóm `LOI`, `CANH_BAO`, `DANG_DO`, `CHUA_LAM` kèm nguyên nhân cụ thể từ output của script.
4. Nếu phát hiện file `LOI` thuần túy về format/font/number_format, đề xuất chạy `python tools/format_output_excel.py <thư_mục_output>` rồi chạy lại `tools/check_progress.py` để xác nhận.
5. Giữ mọi file báo cáo tạm xuất ra nằm trong `temp/`, không tạo file rác ở thư mục gốc workspace trừ khi người dùng yêu cầu rõ.
