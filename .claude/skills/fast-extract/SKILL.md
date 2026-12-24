---
name: fast-extract
description: Use when extracting Vietnamese administrative or civil-registry PDF dossiers into compliant Excel (.xlsx) files in 01-ChinhLyHoSo for maximum speed and accuracy using parallel lightweight subagent shards, deterministic auto-audit, and targeted zoom verification by the main model.
---

# fast-extract (bản nối cho Claude Code)

Quy trình gốc dùng chung với Codex/Antigravity nằm ở `.agents/skills/fast-extract/SKILL.md` (tính từ gốc workspace). **Đọc trọn file đó bằng `Read` trước, rồi làm đúng theo từng chặng.** Không chép nội dung sang đây; mọi thay đổi quy tắc chỉ sửa ở file gốc.

Hồ sơ cần xử lý (nếu có): $ARGUMENTS

## Quy đổi tên công cụ/model sang Claude Code

| Trong file gốc | Dùng trong Claude Code |
|---|---|
| `invoke_subagent` (`TypeName: "self"`) | Tool `Agent` với `subagent_type: "general-purpose"`, gọi nhiều worker trong cùng một lượt (tối đa 8) |
| `Model: "flash"` / Hydrogen | `model: "haiku"` |
| **Neon** / model chính | Phiên chính đang chạy, tự soi `zoom-review-*.jpg`, không giao cho subagent |
| `read_file` | Tool `Read` (gọi song song các ảnh trong một lượt) |

- Worker không thấy hội thoại này: nhúng trọn prompt mẫu ở Chặng 2 cùng `shard_id`, đường dẫn tuyệt đối của các ảnh `montage-*.jpg` và của file `chunk_<XX>.json` cần ghi.
- Chờ đủ thông báo hoàn tất của mọi worker và kiểm tra đủ file `chunk_*.json` rồi mới chạy Chặng 3.
- Trước khi bàn giao, chạy `python tools/check_output_xlsx.py "<thư_mục_output>"` theo `AGENTS.md`; chỉ báo hoàn tất khi các file in `[OK]`.
