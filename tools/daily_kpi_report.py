# -*- coding: utf-8 -*-
"""Tổng hợp báo cáo KPI hàng ngày và theo xã/phường từ dữ liệu workspace 01-ChinhLyHoSo.

Chỉ đọc (read-only) các file nguồn (`*_list.txt`, `HoSo-VietNam/**/*.xlsx`, `DayLenSheet/reports/*`)
và xuất báo cáo chuẩn vào `temp/bao_cao_kpi/` (`.xlsx` và `.md`).
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 6 chỉ tiêu KPI chuẩn (ca 8 tiếng = 480 phút)
SHIFT_MINUTES = 480.0
KPI_DEFS = [
    {
        "code": "1",
        "name": "Tạo danh mục mới",
        "quota": "100 file / ca 8h",
        "unit": "file",
        "minutes": 4.8,
    },
    {
        "code": "2",
        "name": "Đối chiếu & sửa / Tạo lại mục lục theo PDF",
        "quota": "80 file / ca 8h",
        "unit": "file",
        "minutes": 6.0,
    },
    {
        "code": "3",
        "name": "Đẩy đính kèm vào cột trích yếu",
        "quota": "30 phút / lần / sheet",
        "unit": "lần/sheet",
        "minutes": 30.0,
    },
    {
        "code": "4",
        "name": "Chỉnh Format 1 Sheet",
        "quota": "15 phút / lần / sheet",
        "unit": "lần/sheet",
        "minutes": 15.0,
    },
    {
        "code": "5",
        "name": "Chạy lại số hộp, số hồ sơ",
        "quota": "15 phút / lần",
        "unit": "lần",
        "minutes": 15.0,
    },
    {
        "code": "6",
        "name": "Tổ chức dữ liệu, lưu trữ & đồng bộ Google Sheet",
        "quota": "60 phút / lần",
        "unit": "lần",
        "minutes": 60.0,
    },
]

BATCH_FORMAT_TIMESTAMP = "2026-12-04 15:28"

LIST_LINE_RE = re.compile(r"^(.+?)(?::|\s+-\s+)\s*(\d+)\s*VB(?:\s*-\s*(.+))?$", re.IGNORECASE)
SEC_RE = re.compile(r"^###\s*Xã/Phường:\s*(.+)$", re.IGNORECASE)
LIST_FILE_DATE_RE = re.compile(r"^(\d{2})_(\d{2})_(\d{4})_.+_list\.txt$", re.IGNORECASE)


def _nkey(s: str) -> list[Any]:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]


def fmt_date_vi(iso_date: str) -> str:
    if len(iso_date) == 10 and iso_date[4] == "-":
        return f"{iso_date[8:10]}/{iso_date[5:7]}/{iso_date[0:4]}"
    return iso_date


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def normalize_commune(raw: str) -> str:
    s = raw.strip().lower()
    if s in ("output_t64", "output_t28", "output_t62", "output_t57", "xa_an_vien", "xã an viễn"):
        return "Xã An Viễn"
    if "long_b" in s or "long bình tân" in s or "long-binh-tan" in s:
        return "Phường Long Bình Tân"
    if "ho_nai_3" in s or "hố nai 3" in s:
        return "Xã Hố Nai 3"
    if "hiep_hoa" in s or "hiệp hòa" in s:
        return "Phường Hiệp Hòa"
    if "long hưng" in s or "long_hung" in s:
        return "Phường Long Hưng"
    if "an hòa" in s or "an_hoa" in s:
        return "Xã An Hòa"
    if "quang-vinh" in s or "quang vinh" in s:
        return "Phường Quang Vinh"
    if "hoa-binh" in s or "hòa bình" in s:
        return "Phường Hòa Bình"
    return raw.strip()


COMMUNE_SHORT: dict[str, str] = {
    "Phường Long Bình Tân": "LBT",
    "Xã An Viễn": "An Viễn",
    "Phường Hiệp Hòa": "Hiệp Hòa",
    "Phường Long Hưng": "Long Hưng",
    "Xã Hố Nai 3": "Hố Nai 3",
    "Xã An Hòa": "An Hòa",
    "Phường Quang Vinh": "Quang Vinh",
    "Phường Hòa Bình": "Hòa Bình",
}


def short_commune(comm: str) -> str:
    return COMMUNE_SHORT.get(comm, comm)


def count_vb_in_xlsx(xlsx_path: Path) -> int:
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb.active
    cnt, hdr = 0, False
    for row in ws.iter_rows(values_only=True):
        if not row:
            continue
        f0 = row[0]
        if not hdr:
            if f0 is not None and str(f0).strip().upper() == "STT":
                hdr = True
            continue
        if f0 is not None and str(f0).strip():
            try:
                if int(float(str(f0).strip())) > 0:
                    cnt += 1
            except ValueError:
                pass
    wb.close()
    return cnt


@dataclass
class DocEvent:
    date: str  # YYYY-MM-DD
    commune: str
    stem: str
    task_type: str  # TAO_MOI | TAO_LAI
    vb_count: int
    source: str  # list.txt | disk_only | disk_modified
    in_list: bool
    note: str = ""


@dataclass
class BucketStats:
    tao_moi: int = 0
    tao_lai: int = 0
    dinh_kem: int = 0
    format_sheet: int = 0
    so_hop_hs: int = 0
    dong_bo_gs: int = 0
    total_vb: int = 0
    unlisted_count: int = 0
    highlight_pdf_count: int = 0
    recreated_notes: list[str] = field(default_factory=list)
    unlisted_stems: list[str] = field(default_factory=list)
    extra_notes: list[str] = field(default_factory=list)
    sheet_ops_lines: list[str] = field(default_factory=list)
    manual_do_ho_so: list[str] = field(default_factory=list)

    def total_minutes(self) -> float:
        return (
            self.tao_moi * 4.8
            + self.tao_lai * 6.0
            + self.dinh_kem * 30.0
            + self.format_sheet * 15.0
            + self.so_hop_hs * 15.0
            + self.dong_bo_gs * 60.0
        )

    def total_hours(self) -> float:
        return self.total_minutes() / 60.0

    def shift_pct(self) -> float:
        return (self.total_minutes() / SHIFT_MINUTES) * 100.0


def _read_list_records(root: Path) -> list[tuple[str, str, str, int, str]]:
    """Trả về danh sách (date_iso, commune, stem, vb, duration_str) sắp xếp theo ngày."""
    records: list[tuple[str, str, str, int, str]] = []
    list_files = []
    seen_names: set[str] = set()
    for base in (root / "logs", root):
        if not base.is_dir():
            continue
        for lf in base.glob("*_list.txt"):
            if lf.name.lower() in seen_names:
                continue
            m = LIST_FILE_DATE_RE.match(lf.name)
            if m:
                seen_names.add(lf.name.lower())
                d_iso = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
                list_files.append((d_iso, lf))
    for d_iso, lf in sorted(list_files, key=lambda x: (x[0], x[1].name)):
        cur_comm = "Chung"
        for raw in lf.read_text(encoding="utf-8-sig").splitlines():
            ln = raw.strip()
            if not ln:
                continue
            ms = SEC_RE.match(ln)
            if ms:
                cur_comm = normalize_commune(ms.group(1))
                continue
            if ln.lower().startswith(("cộng", "tổng")):
                continue
            mr = LIST_LINE_RE.match(ln)
            if mr:
                stem = mr.group(1).strip().removesuffix(".xlsx").removesuffix(".XLSX")
                vb = int(mr.group(2))
                dur = (mr.group(3) or "").strip()
                records.append((d_iso, cur_comm, stem, vb, dur))
    return records


def _scan_disk_files(root: Path) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[tuple[str, str], list[str]], dict[str, dict[str, Path]], dict[str, dict[str, Path]]]:
    """Quét file `.xlsx`, `*_highlight.pdf`, `temp/<stem>`, và PDF nguồn trong `HoSo-VietNam/`."""
    hoso = root / "HoSo-VietNam"
    disk_xlsx: dict[tuple[str, str], dict[str, Any]] = {}
    highlights_by_dc: dict[tuple[str, str], list[str]] = defaultdict(list)
    pdfs_by_comm: dict[str, dict[str, Path]] = defaultdict(dict)
    temps_by_comm: dict[str, dict[str, Path]] = defaultdict(dict)

    if not hoso.exists():
        return disk_xlsx, highlights_by_dc, pdfs_by_comm, temps_by_comm

    for p in sorted(hoso.rglob("*")):
        rel = p.relative_to(hoso)
        if len(rel.parts) < 2:
            continue
        comm = normalize_commune(rel.parts[1])
        parts_low = [x.lower() for x in rel.parts]

        if p.is_dir() and len(rel.parts) == 4 and rel.parts[2].lower() == "temp":
            temps_by_comm[comm][p.name] = p
            continue

        if not p.is_file():
            continue

        if "temp" in parts_low:
            continue

        st = p.stat()
        mtime_str = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
        mdate = mtime_str[:10]

        if p.suffix.lower() == ".xlsx" and not p.name.startswith("~$"):
            vb = count_vb_in_xlsx(p)
            disk_xlsx[(comm, p.stem)] = {
                "path": p,
                "mtime": mtime_str,
                "mdate": mdate,
                "vb": vb,
            }
        elif p.name.lower().endswith("_highlight.pdf"):
            highlights_by_dc[(mdate, comm)].append(p.name)
        elif p.suffix.lower() == ".pdf" and any(x in parts_low for x in ("input", "intput")):
            pdfs_by_comm[comm][p.stem] = p

    return disk_xlsx, highlights_by_dc, pdfs_by_comm, temps_by_comm


def _infer_unlisted_date(
    comm: str,
    stem: str,
    info: dict[str, Any],
    pdfs_by_comm: dict[str, dict[str, Path]],
    temps_by_comm: dict[str, dict[str, Path]],
) -> tuple[str, str]:
    """Xác định ngày cho file `.xlsx` trên đĩa chưa có trong `*_list.txt`."""
    if info["mtime"] != BATCH_FORMAT_TIMESTAMP:
        return info["mdate"], "Có .xlsx trên đĩa, chưa ghi *_list.txt"

    # File nằm trong batch chạy format_output_excel.py lúc 2026-12-04 15:28
    tdir = temps_by_comm.get(comm, {}).get(stem)
    if tdir is not None:
        tdate = datetime.fromtimestamp(tdir.stat().st_mtime).strftime("%Y-%m-%d")
        return tdate, "Suy luận từ temp/ (chưa ghi *_list.txt; đã format 04/12)"

    pdf_p = pdfs_by_comm.get(comm, {}).get(stem)
    if pdf_p is not None:
        pst = pdf_p.stat()
        cdate = datetime.fromtimestamp(pst.st_ctime).strftime("%Y-%m-%d")
        mdate = datetime.fromtimestamp(pst.st_mtime).strftime("%Y-%m-%d")
        if comm == "Xã An Viễn" and mdate == "2026-12-01":
            return "2026-12-02", "Ước tính từ đợt 02/12 trước batch format 04/12 (chưa ghi *_list.txt)"
        best = max(cdate, mdate)
        return best, "Suy luận từ ngày PDF nguồn (chưa ghi *_list.txt; đã format 04/12)"

    if comm == "Phường Long Bình Tân":
        return "2026-12-03", "Không có PDF gốc, ước tính theo đợt 03/12 Long Bình Tân (chưa ghi *_list.txt)"
    return "2026-12-04", "Chưa ghi *_list.txt (thuộc batch format 04/12)"


def _collect_daylensheet_events(root: Path) -> list[tuple[str, str, str, int, str]]:
    """Trích xuất tác vụ từ `DayLenSheet/reports/` -> (date, commune, metric_key, count, note)."""
    dls = root / "DayLenSheet" / "reports"
    events: list[tuple[str, str, str, int, str]] = []
    if not dls.exists():
        return events

    lbt = dls / "long-binh-tan-20261128.json"
    if lbt.exists():
        d = json.loads(lbt.read_text(encoding="utf-8"))
        summ = d.get("summary", {})
        files_val = d.get("files", 0)
        files_cnt = len(files_val) if isinstance(files_val, list) else int(files_val or 0)
        events.append((
            "2026-11-28",
            "Phường Long Bình Tân",
            "dong_bo_gs",
            1,
            f"DayLenSheet: đồng bộ Google Sheet (rà {files_cnt} file, đẩy mới {summ.get('imported', 0)} tab)",
        ))

    qv_up = dls / "quang-vinh-upload-20261129.jsonl"
    qv_cp = dls / "quang-vinh-copy-14-114.jsonl"
    qv_fmt = dls / "quang-vinh-format-progress.jsonl"
    qv_h = dls / "quang-vinh-dich-xoa-cot-h.jsonl"
    qv_sort = dls / "quang-vinh-tab-order-before.json"
    if qv_up.exists():
        up_lines = [json.loads(x) for x in qv_up.read_text(encoding="utf-8").splitlines() if x.strip()]
        up_sum = [x for x in up_lines if x.get("event") == "summary"]
        up_cnt = len(up_sum[-1].get("uploaded", [])) if up_sum else 0
        cp_cnt = 0
        if qv_cp.exists():
            cp_lines = [json.loads(x) for x in qv_cp.read_text(encoding="utf-8").splitlines() if x.strip()]
            cp_cnt = cp_lines[-1].get("copied", 0) if cp_lines else 0
        events.append((
            "2026-11-29",
            "Phường Quang Vinh",
            "dong_bo_gs",
            1,
            f"DayLenSheet: đẩy mới {up_cnt} tab & copy {cp_cnt} tab Google Sheet",
        ))
    if qv_fmt.exists() or qv_h.exists():
        fmt_tabs = 0
        if qv_fmt.exists():
            fmt_lines = [json.loads(x) for x in qv_fmt.read_text(encoding="utf-8").splitlines() if x.strip()]
            fmt_tabs = sum(len(x.get("tabs", [])) for x in fmt_lines if "tabs" in x)
        h_done = 0
        if qv_h.exists():
            h_lines = [json.loads(x) for x in qv_h.read_text(encoding="utf-8").splitlines() if x.strip()]
            h_done = h_lines[-1].get("done", 0) if h_lines else 0
        events.append((
            "2026-11-29",
            "Phường Quang Vinh",
            "format_sheet",
            1,
            f"DayLenSheet: format {fmt_tabs} tab & xử lý cột H {h_done} tab",
        ))
    if qv_sort.exists():
        tabs_cnt = len(json.loads(qv_sort.read_text(encoding="utf-8")))
        events.append((
            "2026-11-29",
            "Phường Quang Vinh",
            "so_hop_hs",
            1,
            f"DayLenSheet: chạy sắp xếp lại thứ tự số hộp/số hồ sơ ({tabs_cnt} tab)",
        ))

    hb = dls / "hoa-binh-audit-20261129.json"
    if hb.exists():
        d = json.loads(hb.read_text(encoding="utf-8"))
        miss = len(d.get("missing_tabs", []))
        events.append((
            "2026-11-29",
            "Phường Hòa Bình",
            "dong_bo_gs",
            1,
            f"DayLenSheet: kiểm tra & đối chiếu đồng bộ Google Sheet ({d.get('files', 0)} file, thiếu {miss} tab)",
        ))

    return events


def _load_manual_log(manual_path: Path) -> list[dict[str, Any]]:
    if not manual_path.exists():
        return []
    data = json.loads(manual_path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("entries", [])
    if isinstance(data, list):
        return data
    return []


def _load_gsheet_3emails(summary_path: Path) -> dict[str, Any]:
    if not summary_path.exists():
        return {}
    try:
        return json.loads(summary_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def collect_kpi_data(
    root: Path,
    manual_log_path: Path,
    gsheet_summary: dict[str, Any] | None = None,
) -> tuple[dict[str, BucketStats], dict[tuple[str, str], BucketStats], list[DocEvent]]:
    list_records = _read_list_records(root)
    disk_xlsx, highlights_by_dc, pdfs_by_comm, temps_by_comm = _scan_disk_files(root)

    doc_events: list[DocEvent] = []
    first_seen_in_list: dict[tuple[str, str], tuple[str, int]] = {}
    list_event_keys: set[tuple[str, str, str]] = set()  # (date, comm, stem)
    all_list_pairs: set[tuple[str, str]] = set()

    # 1. Xử lý từ các file *_list.txt theo thứ tự ngày tăng dần
    for d_iso, comm, stem, vb_list, _dur in list_records:
        pair = (comm, stem)
        all_list_pairs.add(pair)
        disk_info = disk_xlsx.get(pair)
        vb_actual = disk_info["vb"] if disk_info else vb_list

        if pair not in first_seen_in_list:
            first_seen_in_list[pair] = (d_iso, vb_list)
            note = "Ghi nhận trong *_list.txt"
            if disk_info and disk_info["vb"] != vb_list:
                note += f" (VB trên đĩa hiện tại: {disk_info['vb']})"
            doc_events.append(DocEvent(d_iso, comm, stem, "TAO_MOI", vb_list, "list.txt", True, note))
        else:
            prev_date, prev_vb = first_seen_in_list[pair]
            vb_note = f"{prev_vb} -> {vb_actual} VB" if prev_vb != vb_actual else f"{vb_actual} VB (giữ nguyên số VB)"
            doc_events.append(
                DocEvent(
                    d_iso,
                    comm,
                    stem,
                    "TAO_LAI",
                    vb_actual,
                    "list.txt",
                    True,
                    f"Tạo lại từ ngày {fmt_date_vi(prev_date)} ({vb_note})",
                )
            )
        list_event_keys.add((d_iso, comm, stem))

    # 2. Đối chiếu với file .xlsx thực tế trên đĩa
    batch_fmt_counts: dict[str, int] = defaultdict(int)
    for (comm, stem), info in sorted(disk_xlsx.items(), key=lambda kv: (kv[0][0], _nkey(kv[0][1]))):
        if info["mtime"] == BATCH_FORMAT_TIMESTAMP:
            batch_fmt_counts[comm] += 1

        if (comm, stem) in all_list_pairs:
            prev_date, prev_vb = first_seen_in_list[(comm, stem)]
            # Nếu file bị sửa lại vào ngày sau ngày xuất hiện đầu tiên (và không phải batch format)
            if info["mdate"] > prev_date and info["mtime"] != BATCH_FORMAT_TIMESTAMP:
                if (info["mdate"], comm, stem) not in list_event_keys:
                    vb_note = f"{prev_vb} -> {info['vb']} VB" if prev_vb != info["vb"] else f"{info['vb']} VB"
                    doc_events.append(
                        DocEvent(
                            info["mdate"],
                            comm,
                            stem,
                            "TAO_LAI",
                            info["vb"],
                            "disk_modified",
                            False,
                            f"Sửa/tạo lại .xlsx sau list ngày {fmt_date_vi(prev_date)} ({vb_note}, mtime {info['mtime'][11:]})",
                        )
                    )
        else:
            # Có file .xlsx trên đĩa nhưng chưa từng ghi vào bất kỳ *_list.txt nào
            inferred_date, note = _infer_unlisted_date(comm, stem, info, pdfs_by_comm, temps_by_comm)
            doc_events.append(
                DocEvent(
                    inferred_date,
                    comm,
                    stem,
                    "TAO_MOI",
                    info["vb"],
                    "disk_only",
                    False,
                    note,
                )
            )

    # 3. Tổng hợp vào buckets theo (date, commune) và (date)
    by_day: dict[str, BucketStats] = defaultdict(BucketStats)
    by_day_comm: dict[tuple[str, str], BucketStats] = defaultdict(BucketStats)

    for ev in doc_events:
        for bkt in (by_day[ev.date], by_day_comm[(ev.date, ev.commune)]):
            if ev.task_type == "TAO_MOI":
                bkt.tao_moi += 1
            else:
                bkt.tao_lai += 1
                bkt.recreated_notes.append(f"{ev.stem} ({ev.note})")
            bkt.total_vb += ev.vb_count
            if not ev.in_list and ev.source == "disk_only":
                bkt.unlisted_count += 1
                bkt.unlisted_stems.append(ev.stem)

    # 4. Đợt format hàng loạt ngày 2026-12-04 15:28
    for comm, cnt in sorted(batch_fmt_counts.items()):
        op_line = f"Format chuẩn hóa sheet danh mục {short_commune(comm)} ({cnt} file)"
        for bkt in (by_day["2026-12-04"], by_day_comm[("2026-12-04", comm)]):
            bkt.format_sheet += 1
            bkt.extra_notes.append(f"Format chuẩn hóa hàng loạt ({cnt} file lúc 15:28)")
            bkt.sheet_ops_lines.append(op_line)

    # 5. Highlight PDF (chỉ ghi chú đối chiếu, không tự cộng trùng vào mục 2)
    for (hdate, comm), files in sorted(highlights_by_dc.items()):
        for bkt in (by_day[hdate], by_day_comm[(hdate, comm)]):
            bkt.highlight_pdf_count += len(files)
            bkt.extra_notes.append(f"Highlight đối chiếu PDF: {len(files)} file")

    # 6. DayLenSheet logs
    for d_iso, comm, metric, val, note in _collect_daylensheet_events(root):
        sc = short_commune(comm)
        short_op = note.replace("DayLenSheet: ", f"Google Sheet {sc} — ", 1)
        for bkt in (by_day[d_iso], by_day_comm[(d_iso, comm)]):
            setattr(bkt, metric, getattr(bkt, metric) + val)
            bkt.extra_notes.append(note)
            bkt.sheet_ops_lines.append(short_op)

    # 7. Manual log (nếu người dùng điền thêm)
    for entry in _load_manual_log(manual_log_path):
        d_raw = str(entry.get("date", "")).strip()
        if not d_raw:
            continue
        if re.match(r"^\d{2}/\d{2}/\d{4}$", d_raw):
            d_iso = f"{d_raw[6:10]}-{d_raw[3:5]}-{d_raw[0:2]}"
        else:
            d_iso = d_raw
        comm = normalize_commune(str(entry.get("commune", "Chung")))
        note = str(entry.get("note", "")).strip()
        sheet_op = str(entry.get("sheet_ops", "")).strip()
        do_files = [str(x).strip() for x in (entry.get("do_ho_so_files") or []) if str(x).strip()]
        for bkt in (by_day[d_iso], by_day_comm[(d_iso, comm)]):
            bkt.tao_moi += int(entry.get("tao_moi", 0) or 0)
            bkt.tao_lai += int(entry.get("tao_lai", 0) or 0)
            bkt.dinh_kem += int(entry.get("dinh_kem", 0) or 0)
            bkt.format_sheet += int(entry.get("format_sheet", 0) or 0)
            bkt.so_hop_hs += int(entry.get("so_hop_hs", 0) or 0)
            bkt.dong_bo_gs += int(entry.get("dong_bo_gs", 0) or 0)
            if note:
                bkt.extra_notes.append(f"[Nhập tay] {note}")
            if sheet_op:
                bkt.sheet_ops_lines.append(sheet_op)
        if do_files:
            by_day_comm[(d_iso, comm)].manual_do_ho_so.extend(do_files)
            by_day[d_iso].manual_do_ho_so.extend(do_files)

    # 8. Đối chiếu hoạt động Google Sheet của 3 email cá nhân (chỉ ghi chú tham chiếu, không cộng trùng KPI số)
    rev_dc = (gsheet_summary or {}).get("revisions_by_date_commune", {})
    for d_iso, comm_map in sorted(rev_dc.items()):
        for comm, evs in sorted(comm_map.items()):
            if not evs:
                continue
            by_sheet_email: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
            for ev in evs:
                by_sheet_email[str(ev.get("spreadsheet_name", ""))][str(ev.get("email", ""))] += 1
            parts = []
            for sname, em_map in sorted(by_sheet_email.items()):
                em_str = ", ".join(f"{em} ({cnt})" for em, cnt in sorted(em_map.items()))
                parts.append(f"{em_str} — {sname}")
            gs_note = f"GS (3 mail): {'; '.join(parts)}"
            gs_op = f"Chỉnh sửa / cập nhật Google Sheet {short_commune(comm)} ({', '.join(sorted(by_sheet_email.keys()))})"
            for bkt in (by_day[d_iso], by_day_comm[(d_iso, comm)]):
                bkt.extra_notes.append(gs_note)
                bkt.sheet_ops_lines.append(gs_op)

    doc_events.sort(key=lambda e: (e.date, e.commune, 0 if e.task_type == "TAO_MOI" else 1, _nkey(e.stem)))
    return by_day, by_day_comm, doc_events


def _build_note_summary(bkt: BucketStats, include_commune_prefix: bool = False, comm: str = "") -> str:
    parts: list[str] = []
    if bkt.recreated_notes:
        stems = ", ".join(x.split(" (", 1)[0] for x in bkt.recreated_notes)
        parts.append(f"Tạo lại/sửa ({len(bkt.recreated_notes)}): {stems}")
    if bkt.unlisted_count > 0:
        stems = ", ".join(bkt.unlisted_stems)
        parts.append(f"Chưa ghi *_list.txt ({bkt.unlisted_count}): {stems}")
    if bkt.extra_notes:
        parts.extend(bkt.extra_notes)
    text = " | ".join(parts)
    if include_commune_prefix and text:
        return f"[{comm}] {text}"
    return text


def export_excel(
    out_xlsx: Path,
    by_day: dict[str, BucketStats],
    by_day_comm: dict[tuple[str, str], BucketStats],
    doc_events: list[DocEvent],
    gsheet_summary: dict[str, Any] | None = None,
) -> None:
    wb = openpyxl.Workbook()
    thin = Side(border_style="thin", color="000000")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    f_title = Font(name="Times New Roman", size=15, bold=True)
    f_hdr = Font(name="Times New Roman", size=12, bold=True)
    f_data = Font(name="Times New Roman", size=12)
    f_bold = Font(name="Times New Roman", size=12, bold=True)
    fl_hdr = PatternFill("solid", start_color="D9E1F2", end_color="D9E1F2")
    fl_tot = PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")
    fl_warn = PatternFill("solid", start_color="FCE4D6", end_color="FCE4D6")
    al_c = Alignment("center", "center", wrap_text=True)
    al_l = Alignment("left", "center", wrap_text=True)
    al_r = Alignment("right", "center", wrap_text=True)

    def style_row(ws, row_idx: int, vals: list[Any], font: Font, fill=None, left_cols=(), right_cols=(), int_cols=(), dec_cols=(), text_cols=()):
        for ci, v in enumerate(vals, 1):
            c = ws.cell(row_idx, ci, v)
            c.font = font
            c.border = bdr
            if fill is not None:
                c.fill = fill
            c.alignment = al_l if ci in left_cols else (al_r if ci in right_cols else al_c)
            if ci in int_cols:
                c.number_format = "#,##0"
            elif ci in dec_cols:
                c.number_format = "0.00"
            elif ci in text_cols:
                c.number_format = "@"

    def set_widths(ws, widths: dict[int, float]):
        for col_idx, w in widths.items():
            ws.column_dimensions[get_column_letter(col_idx)].width = w

    # --- Sheet 1: Tong_hop_ngay ---
    ws1 = wb.active
    ws1.title = "Tong_hop_ngay"
    ws1.merge_cells("A1:M1")
    ws1["A1"] = "BÁO CÁO THỐNG KÊ KPI CÔNG VIỆC HÀNG NGÀY"
    ws1["A1"].font = f_title
    ws1["A1"].alignment = al_c
    ws1.row_dimensions[1].height = 28

    headers1 = [
        "Ngày",
        "Xã / Phường thực hiện",
        "[1] Tạo mới",
        "[2] Tạo lại / Sửa",
        "[3] Đính kèm",
        "[4] Format",
        "[5] Số hộp/HS",
        "[6] Đồng bộ GS",
        "Tổng VB",
        "Quy đổi (phút)",
        "Quy đổi (giờ)",
        "% Ca 8h",
        "Ghi chú (Tạo lại / Chưa ghi list / Khác)",
    ]
    style_row(ws1, 3, headers1, f_hdr, fl_hdr)
    ws1.row_dimensions[3].height = 34

    tot = BucketStats()
    days_sorted = sorted(by_day.keys())
    for i, d_iso in enumerate(days_sorted, 1):
        bkt = by_day[d_iso]
        comms = sorted({c for (dd, c) in by_day_comm if dd == d_iso}, key=_nkey)
        day_notes = []
        for c in comms:
            ns = _build_note_summary(by_day_comm[(d_iso, c)], include_commune_prefix=True, comm=c)
            if ns:
                day_notes.append(ns)
        row_vals = [
            fmt_date_vi(d_iso),
            ", ".join(comms),
            bkt.tao_moi,
            bkt.tao_lai,
            bkt.dinh_kem,
            bkt.format_sheet,
            bkt.so_hop_hs,
            bkt.dong_bo_gs,
            bkt.total_vb,
            round(bkt.total_minutes(), 1),
            round(bkt.total_hours(), 2),
            round(bkt.shift_pct(), 2),
            "\n".join(day_notes) if day_notes else "-",
        ]
        style_row(
            ws1,
            3 + i,
            row_vals,
            f_data,
            left_cols=(2, 13),
            right_cols=(3, 4, 5, 6, 7, 8, 9, 10, 11, 12),
            int_cols=(3, 4, 5, 6, 7, 8, 9),
            dec_cols=(10, 11, 12),
            text_cols=(1,),
        )
        tot.tao_moi += bkt.tao_moi
        tot.tao_lai += bkt.tao_lai
        tot.dinh_kem += bkt.dinh_kem
        tot.format_sheet += bkt.format_sheet
        tot.so_hop_hs += bkt.so_hop_hs
        tot.dong_bo_gs += bkt.dong_bo_gs
        tot.total_vb += bkt.total_vb

    tot_row = 4 + len(days_sorted)
    style_row(
        ws1,
        tot_row,
        [
            "TỔNG CỘNG",
            f"{len(days_sorted)} ngày",
            tot.tao_moi,
            tot.tao_lai,
            tot.dinh_kem,
            tot.format_sheet,
            tot.so_hop_hs,
            tot.dong_bo_gs,
            tot.total_vb,
            round(tot.total_minutes(), 1),
            round(tot.total_hours(), 2),
            round(tot.shift_pct(), 2),
            "",
        ],
        f_bold,
        fl_tot,
        left_cols=(2, 13),
        right_cols=(3, 4, 5, 6, 7, 8, 9, 10, 11, 12),
        int_cols=(3, 4, 5, 6, 7, 8, 9),
        dec_cols=(10, 11, 12),
    )
    set_widths(ws1, {1: 13, 2: 34, 3: 12, 4: 14, 5: 12, 6: 11, 7: 13, 8: 14, 9: 11, 10: 14, 11: 13, 12: 11, 13: 52})

    # --- Sheet 2: Theo_ngay_xa_phuong ---
    ws2 = wb.create_sheet("Theo_ngay_xa_phuong")
    ws2.merge_cells("A1:N1")
    ws2["A1"] = "CHI TIẾT KPI THEO NGÀY VÀ XÃ / PHƯỜNG"
    ws2["A1"].font = f_title
    ws2["A1"].alignment = al_c
    ws2.row_dimensions[1].height = 28

    headers2 = [
        "STT",
        "Ngày",
        "Xã / Phường",
        "[1] Tạo mới",
        "[2] Tạo lại / Sửa",
        "[3] Đính kèm",
        "[4] Format",
        "[5] Số hộp/HS",
        "[6] Đồng bộ GS",
        "Tổng VB",
        "Chưa ghi list",
        "Quy đổi (giờ)",
        "% Ca 8h",
        "Note chi tiết (Tạo lại / Chưa ghi list / Tác vụ khác)",
    ]
    style_row(ws2, 3, headers2, f_hdr, fl_hdr)
    ws2.row_dimensions[3].height = 34

    dc_keys = sorted(by_day_comm.keys(), key=lambda k: (k[0], _nkey(k[1])))
    for idx, (d_iso, comm) in enumerate(dc_keys, 1):
        bkt = by_day_comm[(d_iso, comm)]
        ns = _build_note_summary(bkt)
        style_row(
            ws2,
            3 + idx,
            [
                idx,
                fmt_date_vi(d_iso),
                comm,
                bkt.tao_moi,
                bkt.tao_lai,
                bkt.dinh_kem,
                bkt.format_sheet,
                bkt.so_hop_hs,
                bkt.dong_bo_gs,
                bkt.total_vb,
                bkt.unlisted_count,
                round(bkt.total_hours(), 2),
                round(bkt.shift_pct(), 2),
                ns or "-",
            ],
            f_data,
            fill=fl_warn if (bkt.tao_lai > 0 or bkt.unlisted_count > 0) else None,
            left_cols=(3, 14),
            right_cols=(4, 5, 6, 7, 8, 9, 10, 11, 12, 13),
            int_cols=(1, 4, 5, 6, 7, 8, 9, 10, 11),
            dec_cols=(12, 13),
            text_cols=(2,),
        )
    tot_r2 = 4 + len(dc_keys)
    style_row(
        ws2,
        tot_r2,
        [
            "",
            "TỔNG CỘNG",
            f"{len(dc_keys)} dòng",
            tot.tao_moi,
            tot.tao_lai,
            tot.dinh_kem,
            tot.format_sheet,
            tot.so_hop_hs,
            tot.dong_bo_gs,
            tot.total_vb,
            sum(b.unlisted_count for b in by_day_comm.values()),
            round(tot.total_hours(), 2),
            round(tot.shift_pct(), 2),
            "",
        ],
        f_bold,
        fl_tot,
        left_cols=(3, 14),
        right_cols=(4, 5, 6, 7, 8, 9, 10, 11, 12, 13),
        int_cols=(4, 5, 6, 7, 8, 9, 10, 11),
        dec_cols=(12, 13),
    )
    set_widths(ws2, {1: 7, 2: 13, 3: 24, 4: 12, 5: 14, 6: 12, 7: 11, 8: 13, 9: 14, 10: 11, 11: 13, 12: 13, 13: 11, 14: 56})

    # --- Sheet 3: Chi_tiet_ho_so ---
    ws3 = wb.create_sheet("Chi_tiet_ho_so")
    ws3.merge_cells("A1:H1")
    ws3["A1"] = "CHI TIẾT TỪNG HỒ SƠ (TẠO MỚI & TẠO LẠI / SỬA)"
    ws3["A1"].font = f_title
    ws3["A1"].alignment = al_c
    ws3.row_dimensions[1].height = 28

    headers3 = ["STT", "Ngày", "Xã / Phường", "Mã hồ sơ", "Phân loại", "Số VB", "Nguồn ghi nhận", "Ghi chú"]
    style_row(ws3, 3, headers3, f_hdr, fl_hdr)
    ws3.row_dimensions[3].height = 28

    src_label = {
        "list.txt": "Đã ghi *_list.txt",
        "disk_only": "Chỉ có .xlsx trên đĩa (chưa ghi list)",
        "disk_modified": "Sửa .xlsx trên đĩa sau ngày list",
    }
    for idx, ev in enumerate(doc_events, 1):
        kind_lbl = "Tạo mới [1]" if ev.task_type == "TAO_MOI" else "Tạo lại / Sửa [2]"
        fill = fl_warn if (ev.task_type == "TAO_LAI" or not ev.in_list) else None
        style_row(
            ws3,
            3 + idx,
            [idx, fmt_date_vi(ev.date), ev.commune, ev.stem, kind_lbl, ev.vb_count, src_label.get(ev.source, ev.source), ev.note],
            f_data,
            fill=fill,
            left_cols=(3, 7, 8),
            right_cols=(6,),
            int_cols=(1, 6),
            text_cols=(2, 4),
        )
    set_widths(ws3, {1: 7, 2: 13, 3: 24, 4: 15, 5: 19, 6: 10, 7: 34, 8: 48})

    # --- Sheet 4: Dinh_muc_KPI ---
    ws4 = wb.create_sheet("Dinh_muc_KPI")
    ws4.merge_cells("A1:F1")
    ws4["A1"] = "BẢNG ĐỊNH MỨC 6 CHỈ TIÊU KPI (CA 8 TIẾNG = 480 PHÚT)"
    ws4["A1"].font = f_title
    ws4["A1"].alignment = al_c
    ws4.row_dimensions[1].height = 28

    headers4 = ["STT", "Hạng mục công việc", "Định mức chuẩn", "Đơn vị", "Phút / đơn vị", "% Ca 8h / đơn vị"]
    style_row(ws4, 3, headers4, f_hdr, fl_hdr)
    ws4.row_dimensions[3].height = 28

    for idx, kd in enumerate(KPI_DEFS, 1):
        pct = (kd["minutes"] / SHIFT_MINUTES) * 100.0
        style_row(
            ws4,
            3 + idx,
            [int(kd["code"]), kd["name"], kd["quota"], kd["unit"], kd["minutes"], round(pct, 3)],
            f_data,
            left_cols=(2, 3),
            right_cols=(5, 6),
            int_cols=(1,),
            dec_cols=(5, 6),
        )
    set_widths(ws4, {1: 7, 2: 44, 3: 24, 4: 13, 5: 15, 6: 18})

    # --- Sheet 5: GS_Hoat_dong_3_mail ---
    ws5 = wb.create_sheet("GS_Hoat_dong_3_mail")
    ws5.merge_cells("A1:G1")
    ws5["A1"] = "HOẠT ĐỘNG GOOGLE SHEETS THEO 3 EMAIL CÁ NHÂN (CHỦ SỞ HỮU & CHỈNH SỬA)"
    ws5["A1"].font = f_title
    ws5["A1"].alignment = al_c
    ws5.row_dimensions[1].height = 28

    headers5 = ["STT", "Ngày (VN)", "Thời gian (VN)", "Email cá nhân", "Vai trò", "Xã / Phường", "Tên Google Sheet"]
    style_row(ws5, 3, headers5, f_hdr, fl_hdr)
    ws5.row_dimensions[3].height = 28

    gs_acts = (gsheet_summary or {}).get("user_activities", [])
    fl_owner = PatternFill("solid", start_color="DDEBF7", end_color="DDEBF7")
    for idx, act in enumerate(gs_acts, 1):
        d_raw = str(act.get("date_vn", "-") or "-")
        style_row(
            ws5,
            3 + idx,
            [
                idx,
                fmt_date_vi(d_raw) if d_raw != "-" else "-",
                act.get("timestamp_vn", "-"),
                act.get("email", ""),
                act.get("role", ""),
                act.get("commune", ""),
                act.get("spreadsheet_name", ""),
            ],
            f_data,
            fill=fl_owner if act.get("role") == "Chủ sở hữu" else None,
            left_cols=(4, 6, 7),
            int_cols=(1,),
            text_cols=(2, 3),
        )
    set_widths(ws5, {1: 7, 2: 13, 3: 18, 4: 28, 5: 22, 6: 24, 7: 42})

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_xlsx)


def _format_day_zalo_sample(d_iso: str, by_day: dict[str, BucketStats], by_day_comm: dict[tuple[str, str], BucketStats]) -> str:
    bkt = by_day[d_iso]
    comms = sorted({c for (dd, c) in by_day_comm if dd == d_iso}, key=_nkey)
    lines = [
        f"BÁO CÁO NGÀY {fmt_date_vi(d_iso)} — Tổng KPI: {bkt.total_hours():.2f}h / 8h ({bkt.shift_pct():.1f}% ca)",
    ]
    for c in comms:
        cb = by_day_comm[(d_iso, c)]
        parts = []
        if cb.tao_moi:
            parts.append(f"Tạo mới {cb.tao_moi} file")
        if cb.tao_lai:
            stems = ", ".join(x.split(" (", 1)[0] for x in cb.recreated_notes)
            parts.append(f"Tạo lại {cb.tao_lai} file ({stems})")
        if cb.format_sheet:
            parts.append(f"Format {cb.format_sheet} lần")
        if cb.dinh_kem:
            parts.append(f"Đính kèm {cb.dinh_kem} lần")
        if cb.so_hop_hs:
            parts.append(f"Số hộp/HS {cb.so_hop_hs} lần")
        if cb.dong_bo_gs:
            parts.append(f"Đồng bộ GS {cb.dong_bo_gs} lần")
        unlisted_note = f" [chưa ghi list: {cb.unlisted_count}]" if cb.unlisted_count else ""
        lines.append(f"- {c}: {' | '.join(parts)} ({fmt_int(cb.total_vb)} VB, {cb.total_hours():.2f}h){unlisted_note}")
    return "\n".join(lines)


def export_markdown(
    out_md: Path,
    by_day: dict[str, BucketStats],
    by_day_comm: dict[tuple[str, str], BucketStats],
    doc_events: list[DocEvent],
    gsheet_summary: dict[str, Any] | None = None,
) -> None:
    emails_cfg = (gsheet_summary or {}).get("user_emails") or [
        "sundayy.dev@gmail.com",
        "hungnm08.dev@gmail.com",
        "ngomanhhung6666@gmail.com",
    ]
    lines: list[str] = [
        "# BÁO CÁO THỐNG KÊ KPI HÀNG NGÀY THEO XÃ / PHƯỜNG",
        f"- Thời điểm tổng hợp: `{datetime.now().strftime('%d/%m/%Y %H:%M')}`",
        f"- 3 email cá nhân đối chiếu Google Sheets: {', '.join(f'`{e}`' for e in emails_cfg)}",
        "- Ca chuẩn: **8 giờ (480 phút)**",
        "",
        "## 1. Quy đổi 6 chỉ tiêu KPI",
        "| STT | Hạng mục công việc | Định mức | Quy đổi / đơn vị | % Ca 8h / đơn vị |",
        "|---:|---|---|---:|---:|",
    ]
    for kd in KPI_DEFS:
        pct = (kd["minutes"] / SHIFT_MINUTES) * 100.0
        lines.append(f"| {kd['code']} | {kd['name']} | {kd['quota']} | {kd['minutes']:.1f} phút ({kd['minutes']/60:.2f}h) | {pct:.2f}% |")

    lines.extend([
        "",
        "## 2. Thống kê tổng hợp theo ngày",
        "| Ngày | Xã / Phường | [1] Tạo mới | [2] Tạo lại | [3] Đính kèm | [4] Format | [5] Hộp/HS | [6] Đồng bộ GS | Tổng VB | Giờ quy đổi | % Ca 8h |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    tot = BucketStats()
    for d_iso in sorted(by_day.keys()):
        b = by_day[d_iso]
        comms = ", ".join(sorted({c for (dd, c) in by_day_comm if dd == d_iso}, key=_nkey))
        lines.append(
            f"| {fmt_date_vi(d_iso)} | {comms} | {b.tao_moi} | {b.tao_lai} | {b.dinh_kem} | {b.format_sheet} | {b.so_hop_hs} | {b.dong_bo_gs} | {fmt_int(b.total_vb)} | {b.total_hours():.2f}h | {b.shift_pct():.1f}% |"
        )
        tot.tao_moi += b.tao_moi
        tot.tao_lai += b.tao_lai
        tot.dinh_kem += b.dinh_kem
        tot.format_sheet += b.format_sheet
        tot.so_hop_hs += b.so_hop_hs
        tot.dong_bo_gs += b.dong_bo_gs
        tot.total_vb += b.total_vb
    lines.append(
        f"| **TỔNG** | **{len(by_day)} ngày** | **{tot.tao_moi}** | **{tot.tao_lai}** | **{tot.dinh_kem}** | **{tot.format_sheet}** | **{tot.so_hop_hs}** | **{tot.dong_bo_gs}** | **{fmt_int(tot.total_vb)}** | **{tot.total_hours():.2f}h** | **{tot.shift_pct():.1f}%** |"
    )

    lines.extend([
        "",
        "## 3. Chi tiết theo Ngày & Xã / Phường (kèm note Tạo lại / Chưa ghi list)",
        "| Ngày | Xã / Phường | Tạo mới | Tạo lại | Format | Hộp/HS | GS | Tổng VB | Giờ KPI | Ghi chú chi tiết |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for (d_iso, comm) in sorted(by_day_comm.keys(), key=lambda k: (k[0], _nkey(k[1]))):
        b = by_day_comm[(d_iso, comm)]
        note = _build_note_summary(b) or "-"
        lines.append(
            f"| {fmt_date_vi(d_iso)} | {comm} | {b.tao_moi} | {b.tao_lai} | {b.format_sheet} | {b.so_hop_hs} | {b.dong_bo_gs} | {fmt_int(b.total_vb)} | {b.total_hours():.2f}h | {note} |"
        )

    recreated = [e for e in doc_events if e.task_type == "TAO_LAI"]
    unlisted = [e for e in doc_events if not e.in_list and e.source == "disk_only"]
    lines.extend(["", "## 4. Danh sách hồ sơ Tạo lại / Sửa mục lục"])
    if recreated:
        for e in recreated:
            lines.append(f"- `{fmt_date_vi(e.date)}` | **{e.commune}** | `{e.stem}` ({e.vb_count} VB) — {e.note}")
    else:
        lines.append("- Không có.")

    lines.extend(["", f"## 5. Cảnh báo file `.xlsx` trên đĩa chưa ghi `*_list.txt` ({len(unlisted)} file)"])
    if unlisted:
        for e in unlisted:
            lines.append(f"- `{fmt_date_vi(e.date)}` | **{e.commune}** | `{e.stem}` ({e.vb_count} VB) — {e.note}")
    else:
        lines.append("- Không có.")

    lines.extend(["", "## 6. Gợi ý 3 mẫu report ngắn gọn, dễ đọc"])
    for sample_day in ("2026-12-04", "2026-12-05"):
        if sample_day in by_day:
            lines.extend([
                f"### Mẫu 1 — Tin nhắn nhanh cuối ngày {fmt_date_vi(sample_day)} (gửi Zalo/Teams)",
                "```text",
                _format_day_zalo_sample(sample_day, by_day, by_day_comm),
                "```",
            ])
    lines.extend([
        "### Mẫu 2 — Bảng theo Xã/Phường 6 chỉ tiêu (theo dõi chi tiết từng ngày)",
        "- Xem trực tiếp Mục 3 ở trên hoặc Sheet `Theo_ngay_xa_phuong` trong file Excel.",
        "### Mẫu 3 — Scorecard 1 dòng / ngày (theo dõi hiệu suất tuần)",
        "```text",
        "Ngày       | Tạo mới | Tạo lại | DK/Fmt/Hộp/GS | Tổng VB | Giờ KPI | % Ca 8h | Ghi chú chính",
        "-----------|---------|---------|---------------|---------|---------|---------|--------------",
    ])
    for d_iso in sorted(by_day.keys()):
        b = by_day[d_iso]
        ops = f"{b.dinh_kem}/{b.format_sheet}/{b.so_hop_hs}/{b.dong_bo_gs}"
        re_cnt = f"Tạo lại {b.tao_lai}" if b.tao_lai else "-"
        lines.append(
            f"{fmt_date_vi(d_iso)} | {b.tao_moi:7d} | {b.tao_lai:7d} | {ops:13s} | {fmt_int(b.total_vb):7s} | {b.total_hours():6.2f}h | {b.shift_pct():6.1f}% | {re_cnt}"
        )
    lines.append("```")

    gs_acts = (gsheet_summary or {}).get("user_activities", [])
    lines.extend(["", "## 7. Đối chiếu hoạt động Google Sheets theo 3 email cá nhân"])
    if gs_acts:
        lines.extend([
            "| Ngày (VN) | Email cá nhân | Vai trò | Xã / Phường | Tên Google Sheet | Thời gian (VN) |",
            "|---|---|---|---|---|---|",
        ])
        for act in gs_acts:
            d_raw = str(act.get("date_vn", "-") or "-")
            d_disp = fmt_date_vi(d_raw) if d_raw != "-" else "-"
            lines.append(
                f"| {d_disp} | `{act.get('email', '')}` | {act.get('role', '')} | {act.get('commune', '')} | {act.get('spreadsheet_name', '')} | `{act.get('timestamp_vn', '-')}` |"
            )
    else:
        lines.append("- Chưa có dữ liệu `gsheet_3emails_summary.json` (chạy `python tools/gsheet_colored_tabs_report.py` trước).")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _build_copy_paste_text(
    d_iso: str,
    by_day: dict[str, BucketStats],
    by_day_comm: dict[tuple[str, str], BucketStats],
    day_events: list[DocEvent],
) -> str:
    """Tạo khối text thuần dễ copy/paste theo mẫu của người dùng."""
    blocks: list[str] = []

    ops_seen: list[str] = []
    for line in by_day[d_iso].sheet_ops_lines:
        if line not in ops_seen:
            ops_seen.append(line)
    if ops_seen:
        blocks.append("\n".join(f"{ln}." if not ln.endswith(".") else ln for ln in ops_seen))

    comms_in_day = sorted({c for (dd, c) in by_day_comm if dd == d_iso}, key=_nkey)

    # Nhóm 1: Dò hồ sơ / Tạo lại danh mục
    re_by_comm: dict[str, list[str]] = defaultdict(list)
    for ev in day_events:
        if ev.task_type == "TAO_LAI":
            re_by_comm[ev.commune].append(ev.stem)
    for comm in comms_in_day:
        for stem in by_day_comm[(d_iso, comm)].manual_do_ho_so:
            if stem not in re_by_comm[comm]:
                re_by_comm[comm].append(stem)

    if re_by_comm:
        sec_lines = ["Dò hồ sơ / Tạo lại danh mục"]
        for comm in sorted(re_by_comm.keys(), key=_nkey):
            stems = ", ".join(sorted(re_by_comm[comm], key=_nkey))
            sec_lines.append(f"{short_commune(comm)}: {stems}")
        blocks.append("\n\n".join([sec_lines[0], *sec_lines[1:]]))

    # Nhóm 2: Tạo danh mục
    new_by_comm: dict[str, list[str]] = defaultdict(list)
    for ev in day_events:
        if ev.task_type == "TAO_MOI":
            new_by_comm[ev.commune].append(ev.stem)

    if new_by_comm:
        sec_lines = ["Tạo danh mục"]
        for comm in sorted(new_by_comm.keys(), key=_nkey):
            stems = ", ".join(sorted(new_by_comm[comm], key=_nkey))
            sec_lines.append(f"{short_commune(comm)}: {stems}")
        blocks.append("\n\n".join([sec_lines[0], *sec_lines[1:]]))

    if not blocks:
        blocks.append(f"Ngày {fmt_date_vi(d_iso)}: Chưa phát sinh hồ sơ.")
    return "\n\n".join(blocks)


def export_daily_reports(
    report_dir: Path,
    by_day: dict[str, BucketStats],
    by_day_comm: dict[tuple[str, str], BucketStats],
    doc_events: list[DocEvent],
    gsheet_summary: dict[str, Any] | None = None,
) -> list[Path]:
    """Xuất mỗi ngày 1 file `report/YYYY-MM-DD.md` gồm Mục 1 (chi tiết) và Mục 2 (text copy/paste)."""
    report_dir.mkdir(parents=True, exist_ok=True)
    emails_cfg = (gsheet_summary or {}).get("user_emails") or [
        "sundayy.dev@gmail.com",
        "hungnm08.dev@gmail.com",
        "ngomanhhung6666@gmail.com",
    ]
    gs_acts_by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for act in (gsheet_summary or {}).get("user_activities", []):
        if act.get("role") != "Chủ sở hữu" and act.get("date_vn") and act.get("date_vn") != "-":
            gs_acts_by_day[str(act["date_vn"])].append(act)

    written: list[Path] = []
    for d_iso in sorted(by_day.keys()):
        b_day = by_day[d_iso]
        day_events = [e for e in doc_events if e.date == d_iso]
        comms = sorted({c for (dd, c) in by_day_comm if dd == d_iso}, key=_nkey)

        lines: list[str] = [
            f"# BÁO CÁO CÔNG VIỆC NGÀY {fmt_date_vi(d_iso)}",
            f"- Tổng giờ KPI: **{b_day.total_hours():.2f}h / 8h** (`{b_day.shift_pct():.1f}%` ca chuẩn) | Tổng văn bản: **{fmt_int(b_day.total_vb)} VB**",
            f"- 3 email đối chiếu Google Sheets: {', '.join(f'`{e}`' for e in emails_cfg)}",
            "",
            "## MỤC 1. BÁO CÁO CHI TIẾT",
            "",
            "### 1.1. Tổng hợp KPI theo Xã / Phường",
            "| Xã / Phường | [1] Tạo mới | [2] Tạo lại | [3] Đính kèm | [4] Format | [5] Hộp/HS | [6] Đồng bộ GS | Tổng VB | Giờ KPI | % Ca 8h | Ghi chú |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for comm in comms:
            b = by_day_comm[(d_iso, comm)]
            note = _build_note_summary(b) or "-"
            lines.append(
                f"| {comm} | {b.tao_moi} | {b.tao_lai} | {b.dinh_kem} | {b.format_sheet} | {b.so_hop_hs} | {b.dong_bo_gs} | {fmt_int(b.total_vb)} | {b.total_hours():.2f}h | {b.shift_pct():.1f}% | {note} |"
            )
        lines.append(
            f"| **TỔNG NGÀY** | **{b_day.tao_moi}** | **{b_day.tao_lai}** | **{b_day.dinh_kem}** | **{b_day.format_sheet}** | **{b_day.so_hop_hs}** | **{b_day.dong_bo_gs}** | **{fmt_int(b_day.total_vb)}** | **{b_day.total_hours():.2f}h** | **{b_day.shift_pct():.1f}%** | - |"
        )

        lines.extend(["", "### 1.2. Chi tiết danh sách hồ sơ trong ngày"])
        if day_events:
            for comm in comms:
                c_evs = [e for e in day_events if e.commune == comm]
                if not c_evs:
                    continue
                new_evs = [e for e in c_evs if e.task_type == "TAO_MOI"]
                re_evs = [e for e in c_evs if e.task_type == "TAO_LAI"]
                lines.append(f"\n#### {comm} ({len(new_evs)} tạo mới, {len(re_evs)} tạo lại/sửa)")
                if re_evs:
                    lines.append("- **Tạo lại / Sửa mục lục [2]:**")
                    for e in re_evs:
                        lines.append(f"  - `{e.stem}` ({e.vb_count} VB) — {e.note}")
                if new_evs:
                    listed_n = sum(1 for e in new_evs if e.in_list)
                    unlisted_n = len(new_evs) - listed_n
                    lines.append(f"- **Tạo danh mục mới [1] ({len(new_evs)} file; đã ghi list: {listed_n}, chưa ghi list: {unlisted_n}):**")
                    for e in new_evs:
                        status_tag = "đã ghi `*_list.txt`" if e.in_list else "CHƯA ghi `*_list.txt`"
                        lines.append(f"  - `{e.stem}` ({e.vb_count} VB — {status_tag})")
        else:
            lines.append("- Không phát sinh tạo mới / tạo lại file `.xlsx` trên máy trong ngày này (chỉ có tác vụ vận hành / Google Sheets).")

        lines.extend(["", "### 1.3. Tác vụ vận hành & hoạt động Google Sheets (3 email)"])
        ops_found = False
        for comm in comms:
            b = by_day_comm[(d_iso, comm)]
            if b.sheet_ops_lines or b.highlight_pdf_count:
                ops_found = True
                for op in dict.fromkeys(b.sheet_ops_lines):
                    lines.append(f"- **{comm}:** {op}")
                if b.highlight_pdf_count:
                    lines.append(f"- **{comm}:** Highlight PDF đối chiếu `{b.highlight_pdf_count}` file")
        for act in gs_acts_by_day.get(d_iso, []):
            ops_found = True
            lines.append(
                f"- **Google Sheet Revision (`{act.get('timestamp_vn', '')}`):** `{act.get('email', '')}` chỉnh sửa **{act.get('commune', '')}** — {act.get('spreadsheet_name', '')}"
            )
        if not ops_found:
            lines.append("- Không ghi nhận thêm tác vụ ngoài việc tạo/sửa mục lục trên máy.")

        copy_text = _build_copy_paste_text(d_iso, by_day, by_day_comm, day_events)
        lines.extend([
            "",
            "---",
            "",
            "## MỤC 2. MẪU TEXT COPY / PASTE BÁO CÁO",
            "",
            "```text",
            copy_text,
            "```",
        ])

        out_file = report_dir / f"{d_iso}.md"
        out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(out_file)

    return written


def ensure_manual_example(example_path: Path) -> None:
    if example_path.exists():
        return
    sample = {
        "_huong_dan": "Đổi tên file thành kpi_manual_log.json (trong temp/) để cộng thêm các tác vụ ngoài máy (mục 3..6) và ghi vào report/YYYY-MM-DD.md khi chạy daily_kpi_report.py.",
        "entries": [
            {
                "date": "2026-12-06",
                "commune": "Xã An Viễn",
                "tao_moi": 0,
                "tao_lai": 0,
                "dinh_kem": 1,
                "format_sheet": 1,
                "so_hop_hs": 1,
                "dong_bo_gs": 1,
                "sheet_ops": "Chỉnh sửa sheet danh mục VBD An Viễn, LBT.",
                "do_ho_so_files": ["21-120", "21-121"],
                "note": "Ví dụ: đẩy đính kèm 1 sheet, format 1 sheet, chạy lại số hộp/HS, đồng bộ Google Sheet",
            }
        ],
    }
    example_path.parent.mkdir(parents=True, exist_ok=True)
    example_path.write_text(json.dumps(sample, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Xuất báo cáo KPI công việc hàng ngày theo xã/phường.")
    ap.add_argument("--root", default=".", help="Thư mục gốc workspace (mặc định: .)")
    ap.add_argument("--out-dir", default="temp/bao_cao_kpi", help="Thư mục xuất file tổng hợp (mặc định: temp/bao_cao_kpi)")
    ap.add_argument("--report-dir", default="report", help="Thư mục lưu báo cáo từng ngày YYYY-MM-DD.md (mặc định: report)")
    ap.add_argument("--manual-log", default="temp/kpi_manual_log.json", help="File JSON ghi bổ sung công việc thủ công")
    ap.add_argument("--gsheet-summary", default="temp/bao_cao_kpi/gsheet_3emails_summary.json", help="File JSON tổng hợp Google Sheets 3 email")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out_dir) if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
    report_dir = (root / args.report_dir) if not Path(args.report_dir).is_absolute() else Path(args.report_dir)
    manual_path = (root / args.manual_log) if not Path(args.manual_log).is_absolute() else Path(args.manual_log)
    gs_summary_path = (root / args.gsheet_summary) if not Path(args.gsheet_summary).is_absolute() else Path(args.gsheet_summary)

    ensure_manual_example(root / "temp" / "kpi_manual_log.example.json")
    gsheet_summary = _load_gsheet_3emails(gs_summary_path)
    by_day, by_day_comm, doc_events = collect_kpi_data(root, manual_path, gsheet_summary)

    out_xlsx = out_dir / "bao_cao_kpi_hang_ngay.xlsx"
    out_md = out_dir / "bao_cao_kpi_hang_ngay.md"
    export_excel(out_xlsx, by_day, by_day_comm, doc_events, gsheet_summary)
    export_markdown(out_md, by_day, by_day_comm, doc_events, gsheet_summary)
    daily_files = export_daily_reports(report_dir, by_day, by_day_comm, doc_events, gsheet_summary)

    print("Đã xuất báo cáo KPI:")
    print(f"  - XLSX  : {out_xlsx}")
    print(f"  - MD    : {out_md}")
    print(f"  - Report: {report_dir} ({len(daily_files)} file theo ngày: {', '.join(f.name for f in daily_files)})")
    print(f"  - Tổng ngày: {len(by_day)} | Tổng lượt hồ sơ: {len(doc_events)}")
    for d_iso in sorted(by_day.keys()):
        b = by_day[d_iso]
        print(
            f"    {fmt_date_vi(d_iso)}: moi={b.tao_moi:2d}, lai={b.tao_lai:2d}, dk={b.dinh_kem}, "
            f"fmt={b.format_sheet}, hop={b.so_hop_hs}, gs={b.dong_bo_gs}, VB={b.total_vb:4d} -> {b.total_hours():.2f}h ({b.shift_pct():.1f}%)"
        )


if __name__ == "__main__":
    main()
