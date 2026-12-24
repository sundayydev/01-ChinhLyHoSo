"""Kiểm tra tiến độ, đối chiếu source PDF với output .xlsx và xuất checklist/báo cáo."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from typing import Iterable

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

try:
    import pymupdf
except ImportError:  # pragma: no cover - optional fallback when --no-pages is used
    pymupdf = None

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from format_output_excel import (  # noqa: E402
    check_xlsx_for_gsheet,
    clean_text,
    open_workbook_safe,
)

DATE_LIST_RE = re.compile(r"^(\d{2})[_-](\d{2})[_-](\d{4})_(.+)_list\.txt$", re.IGNORECASE)
SEC_RE = re.compile(r"^###\s*Xã/Phường:\s*(.+)$", re.IGNORECASE)
LIST_ITEM_RE = re.compile(r"^(.+?)(?::|\s+-\s+)\s*(\d+)\s*VB(?:\s*-\s*(.+))?$", re.IGNORECASE)
VALID_DATE_TEXT_RE = re.compile(r"^(?:\d{2}/\d{2}/\d{4}|\d{2}/\d{4}|\d{4})$")
VV_ABBREV_RE = re.compile(r"^(?:v/v|vv)\b", re.IGNORECASE)

STATUS_ORDER = ("LOI", "CANH_BAO", "DANG_DO", "CHUA_LAM", "XONG", "THUA_OUTPUT")
STATUS_LABELS = {
    "XONG": "Đã xong",
    "CANH_BAO": "Có output - Cần rà",
    "LOI": "Có output - Đang lỗi",
    "DANG_DO": "Chưa xong - Đang làm dở",
    "CHUA_LAM": "Chưa làm",
    "THUA_OUTPUT": "Output dư (không có PDF)",
}


def natural_key(text: str) -> list[int | str]:
    """Return natural sort key splitting numeric tokens."""
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", text)]


@dataclass
class ListLogEntry:
    """Metadata parsed from root *_list.txt files for a document stem."""

    date_str: str
    machine: str
    commune_section: str
    vb_count: int
    duration_text: str
    source_file: str


@dataclass
class RecordStatus:
    """Full audit state of a single PDF/XLSX dossier."""

    unit_name: str
    unit_rel: str
    stem: str
    has_pdf: bool
    has_output: bool
    has_temp: bool
    has_lock: bool
    status: str
    pdf_path: str | None = None
    output_path: str | None = None
    pdf_pages: int | None = None
    vb_count: int | None = None
    col_count: int | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    list_logs: list[ListLogEntry] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "unit_name": self.unit_name,
            "unit_rel": self.unit_rel,
            "stem": self.stem,
            "has_pdf": self.has_pdf,
            "has_output": self.has_output,
            "has_temp": self.has_temp,
            "has_lock": self.has_lock,
            "status": self.status,
            "status_label": STATUS_LABELS.get(self.status, self.status),
            "pdf_path": self.pdf_path,
            "output_path": self.output_path,
            "pdf_pages": self.pdf_pages,
            "vb_count": self.vb_count,
            "col_count": self.col_count,
            "errors": self.errors,
            "warnings": self.warnings,
            "list_logs": [
                {
                    "date": item.date_str,
                    "machine": item.machine,
                    "section": item.commune_section,
                    "vb_count": item.vb_count,
                    "duration": item.duration_text,
                    "source_file": item.source_file,
                }
                for item in self.list_logs
            ],
        }


def load_root_list_logs(workspace_root: Path) -> dict[str, list[ListLogEntry]]:
    """Index all *_list.txt files in workspace_root/logs (and workspace_root) by document stem."""
    index: dict[str, list[ListLogEntry]] = {}
    if not workspace_root.is_dir():
        return index

    seen_names: set[str] = set()
    search_dirs = [d for d in (workspace_root / "logs", workspace_root) if d.is_dir()]
    candidates: list[Path] = []
    for d in search_dirs:
        for path in sorted(d.iterdir(), key=lambda p: natural_key(p.name)):
            if not path.is_file():
                continue
            if path.name.lower() in seen_names:
                continue
            if DATE_LIST_RE.match(path.name):
                seen_names.add(path.name.lower())
                candidates.append(path)

    for path in sorted(candidates, key=lambda p: natural_key(p.name)):
        m_file = DATE_LIST_RE.match(path.name)
        if not m_file:
            continue
        date_str = f"{m_file.group(1)}/{m_file.group(2)}/{m_file.group(3)}"
        machine = m_file.group(4)
        cur_section = "chung"

        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line:
                continue
            m_sec = SEC_RE.match(line)
            if m_sec:
                cur_section = m_sec.group(1).strip()
                continue
            low = line.lower()
            if low.startswith(("cộng xã/phường:", "tổng:", "cộng nhóm:", "tổng cộng:")):
                continue
            m_item = LIST_ITEM_RE.match(line)
            if m_item:
                stem = m_item.group(1).strip().removesuffix(".xlsx").removesuffix(".XLSX")
                vb = int(m_item.group(2))
                dur = m_item.group(3).strip() if m_item.group(3) else ""
                index.setdefault(stem, []).append(
                    ListLogEntry(
                        date_str=date_str,
                        machine=machine,
                        commune_section=cur_section,
                        vb_count=vb,
                        duration_text=dur,
                        source_file=path.name,
                    )
                )
    return index


def discover_units(targets: Iterable[Path]) -> list[tuple[Path, Path, Path]]:
    """Discover (unit_dir, input_dir, output_dir) tuples under targets."""
    units: list[tuple[Path, Path, Path]] = []
    seen_units: set[Path] = set()
    skip_dirs = {"temp", "input", "output", "input_compressed", "__pycache__", ".git", ".vscode", ".agents"}

    def add_unit(unit_dir: Path, input_dir: Path, output_dir: Path) -> None:
        resolved = unit_dir.resolve()
        if resolved not in seen_units:
            seen_units.add(resolved)
            units.append((resolved, input_dir.resolve(), output_dir.resolve()))

    for target in targets:
        t = target.resolve()
        if not t.is_dir():
            raise FileNotFoundError(f"Không tìm thấy thư mục: {target}")

        if (t / "input").is_dir() or (t / "output").is_dir():
            add_unit(t, t / "input", t / "output")
            continue

        found_nested = False
        stack = [t]
        while stack:
            cur = stack.pop()
            if (cur / "input").is_dir() or (cur / "output").is_dir():
                add_unit(cur, cur / "input", cur / "output")
                found_nested = True
                continue
            try:
                children = sorted((d for d in cur.iterdir() if d.is_dir()), key=lambda p: natural_key(p.name))
            except OSError:
                continue
            for child in reversed(children):
                if child.name.lower() not in skip_dirs:
                    stack.append(child)

        if not found_nested:
            has_direct = any(p.is_file() and p.suffix.lower() in (".pdf", ".xlsx") for p in t.iterdir())
            if has_direct:
                add_unit(t, t, t)

    units.sort(key=lambda item: natural_key(str(item[0])))
    return units


def count_pdf_pages(pdf_path: Path) -> int | None:
    """Return page count of a PDF without rendering pages."""
    if pymupdf is None:
        return None
    try:
        with pymupdf.open(pdf_path) as doc:
            return len(doc)
    except Exception:
        return None


def has_temp_artifacts(stem: str, unit_dir: Path, workspace_root: Path) -> bool:
    """Return True if a non-empty temp/<stem> directory exists in workspace or unit temp."""
    for base in (workspace_root / "temp", unit_dir / "temp"):
        candidate = base / stem
        if candidate.is_dir():
            try:
                if any(candidate.iterdir()):
                    return True
            except OSError:
                return True
    return False


def audit_xlsx(xlsx_path: Path) -> tuple[int | None, int | None, list[str], list[str]]:
    """Validate structure, format, and content completeness of an output .xlsx file."""
    errors: list[str] = []
    warnings: list[str] = []

    try:
        wb = open_workbook_safe(xlsx_path)
    except Exception as exc:
        return None, None, [f"Không mở được file Excel: {exc}"], warnings

    try:
        ws = wb.active
        col_count = ws.max_column if ws.max_column in (7, 8) else ws.max_column

        # Thu thập các dòng dữ liệu thực tế từ hàng 5 trở đi
        data_rows: list[tuple[int, list[object]]] = []
        for r in range(5, ws.max_row + 1):
            vals = [clean_text(ws.cell(r, c).value) for c in range(1, max(col_count, 7) + 1)]
            if any(v is not None for v in vals[:7]) or (col_count >= 8 and len(vals) >= 8 and vals[7] is not None):
                data_rows.append((r, vals))
        vb_count = len(data_rows)
    finally:
        wb.close()

    # Kiểm tra chuẩn Google Sheets & mẫu 01-01 dùng hàm có sẵn
    try:
        gsheet_errs = check_xlsx_for_gsheet(xlsx_path)
    except Exception as exc:
        gsheet_errs = [f"Lỗi khi kiểm tra chuẩn Google Sheets: {exc}"]

    if len(gsheet_errs) > 5:
        errors.extend(gsheet_errs[:5])
        errors.append(f"... và {len(gsheet_errs) - 5} lỗi định dạng khác")
    else:
        errors.extend(gsheet_errs)

    if vb_count == 0:
        errors.append("File rỗng (0 dòng văn bản từ hàng 5)")
        return 0, col_count, errors, warnings

    # Kiểm tra nội dung nghiệp vụ từng dòng
    bad_stt: list[str] = []
    missing_title: list[int] = []
    vv_abbrev: list[int] = []
    missing_author: list[int] = []
    missing_page: list[int] = []
    bad_date: list[str] = []
    missing_date_no_note: list[int] = []
    missing_num_no_note: list[int] = []
    has_mshskt_value = False

    for expected_idx, (r, vals) in enumerate(data_rows, start=1):
        stt_raw, so_kh, ngay, trich_yeu, tac_gia, to_so, ghi_chu = vals[:7]
        if col_count == 8 and len(vals) >= 8 and vals[7] is not None:
            has_mshskt_value = True

        if stt_raw != str(expected_idx):
            bad_stt.append(f"hàng {r}={stt_raw!r} (kỳ vọng {expected_idx})")
        if not trich_yeu:
            missing_title.append(r)
        elif VV_ABBREV_RE.match(trich_yeu):
            vv_abbrev.append(r)
        if not tac_gia and not ghi_chu:
            missing_author.append(r)
        if not to_so and not ghi_chu:
            missing_page.append(r)

        if ngay:
            if not VALID_DATE_TEXT_RE.fullmatch(ngay):
                bad_date.append(f"hàng {r}={ngay!r}")
        elif not ghi_chu:
            missing_date_no_note.append(r)

        if not so_kh and not ghi_chu:
            missing_num_no_note.append(r)

    if bad_stt:
        errors.append(f"STT không liên tục ({len(bad_stt)} dòng, VD: {', '.join(bad_stt[:3])})")
    if missing_title:
        errors.append(f"Thiếu Tên loại/trích yếu ở {len(missing_title)} dòng (hàng {missing_title[:5]})")
    if vv_abbrev:
        errors.append(f"Trích yếu viết tắt V/v ở {len(vv_abbrev)} dòng (hàng {vv_abbrev[:5]})")
    if missing_author:
        errors.append(f"Thiếu Tác giả văn bản và chưa có Ghi chú ở {len(missing_author)} dòng (hàng {missing_author[:5]})")
    if missing_page:
        errors.append(f"Thiếu Tờ số/Trang số và chưa có Ghi chú ở {len(missing_page)} dòng (hàng {missing_page[:5]})")
    if bad_date:
        errors.append(f"Ngày tháng sai định dạng dd/mm/yyyy ở {len(bad_date)} dòng ({', '.join(bad_date[:3])})")

    if missing_date_no_note:
        warnings.append(f"{len(missing_date_no_note)} dòng thiếu Ngày tháng và chưa có Ghi chú (hàng {missing_date_no_note[:5]})")
    if missing_num_no_note:
        warnings.append(f"{len(missing_num_no_note)} dòng trống Số, ký hiệu nhưng chưa ghi chú lý do (hàng {missing_num_no_note[:5]})")
    if col_count == 8 and not has_mshskt_value:
        warnings.append("Có cột H (MSHSKT) nhưng toàn bộ cột đều trống")

    return vb_count, col_count, errors, warnings


def collect_records(
    targets: list[Path],
    workspace_root: Path,
    check_pages: bool = True,
) -> list[RecordStatus]:
    """Scan targets and produce full audit status for every input/output dossier."""
    units = discover_units(targets)
    list_index = load_root_list_logs(workspace_root)
    records: list[RecordStatus] = []

    for unit_dir, input_dir, output_dir in units:
        try:
            unit_rel = str(unit_dir.relative_to(workspace_root)).replace("\\", "/")
        except ValueError:
            unit_rel = str(unit_dir)
        unit_name = unit_dir.name

        pdf_map: dict[str, Path] = {}
        if input_dir.is_dir():
            for p in sorted(input_dir.glob("*.pdf"), key=lambda x: natural_key(x.stem)):
                if p.stem.lower().endswith("_highlight"):
                    continue
                pdf_map[p.stem] = p

        xlsx_map: dict[str, Path] = {}
        lock_stems: set[str] = set()
        if output_dir.is_dir():
            for p in sorted(output_dir.glob("*.xlsx"), key=lambda x: natural_key(x.stem)):
                if p.name.startswith("~$"):
                    lock_stems.add(p.stem.removeprefix("~$"))
                elif p.name.startswith(".~tmp_"):
                    lock_stems.add(p.stem.removeprefix(".~tmp_"))
                else:
                    xlsx_map[p.stem] = p

        all_stems = sorted(set(pdf_map) | set(xlsx_map), key=natural_key)
        for stem in all_stems:
            pdf_path = pdf_map.get(stem)
            xlsx_path = xlsx_map.get(stem)
            has_pdf = pdf_path is not None
            has_output = xlsx_path is not None
            has_temp = has_temp_artifacts(stem, unit_dir, workspace_root)
            has_lock = stem in lock_stems
            logs = list_index.get(stem, [])

            pdf_pages = count_pdf_pages(pdf_path) if (check_pages and pdf_path is not None) else None

            rec = RecordStatus(
                unit_name=unit_name,
                unit_rel=unit_rel,
                stem=stem,
                has_pdf=has_pdf,
                has_output=has_output,
                has_temp=has_temp,
                has_lock=has_lock,
                status="CHUA_LAM",
                pdf_path=str(pdf_path) if pdf_path else None,
                output_path=str(xlsx_path) if xlsx_path else None,
                pdf_pages=pdf_pages,
                list_logs=logs,
            )

            if has_output and xlsx_path is not None:
                vb_count, col_count, errs, warns = audit_xlsx(xlsx_path)
                rec.vb_count = vb_count
                rec.col_count = col_count
                rec.errors.extend(errs)
                rec.warnings.extend(warns)

                if has_lock:
                    rec.warnings.append("Còn file khóa tạm (~$ hoặc .~tmp_) trong output/")
                if logs and vb_count is not None:
                    latest_log = logs[-1]
                    if latest_log.vb_count != vb_count:
                        rec.warnings.append(
                            f"Số VB lệch với {latest_log.source_file} (list={latest_log.vb_count}, xlsx={vb_count})"
                        )

                if not has_pdf:
                    rec.status = "THUA_OUTPUT"
                elif rec.errors:
                    rec.status = "LOI"
                elif rec.warnings:
                    rec.status = "CANH_BAO"
                else:
                    rec.status = "XONG"
            else:
                if has_temp or has_lock:
                    rec.status = "DANG_DO"
                else:
                    rec.status = "CHUA_LAM"

            records.append(rec)

    return records


def build_summary(records: list[RecordStatus]) -> dict:
    """Aggregate counts across all scanned records."""
    counts = Counter(r.status for r in records)
    total_pdf = sum(1 for r in records if r.has_pdf)
    with_output = sum(1 for r in records if r.has_pdf and r.has_output)
    without_output = sum(1 for r in records if r.has_pdf and not r.has_output)
    total_vb = sum(r.vb_count or 0 for r in records if r.has_output)
    total_pages = sum(r.pdf_pages or 0 for r in records if r.has_pdf)
    logged_in_list = sum(1 for r in records if r.has_pdf and r.list_logs)

    return {
        "generated_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "total_pdf": total_pdf,
        "with_output": with_output,
        "without_output": without_output,
        "xong": counts["XONG"],
        "canh_bao": counts["CANH_BAO"],
        "loi": counts["LOI"],
        "dang_do": counts["DANG_DO"],
        "chua_lam": counts["CHUA_LAM"],
        "thua_output": counts["THUA_OUTPUT"],
        "total_vb": total_vb,
        "total_pages": total_pages,
        "logged_in_list": logged_in_list,
    }


def render_markdown(records: list[RecordStatus], summary: dict, summary_only: bool = False) -> str:
    """Render checklist & statistics report in clean Vietnamese Markdown."""
    lines: list[str] = [
        "# BÁO CÁO TIẾN ĐỘ & CHECKLIST HỒ SƠ",
        f"- Thời gian kiểm tra: `{summary['generated_at']}`",
        "",
        "## 1. Tổng quan",
        f"- **Tổng file nguồn (PDF)**: **{summary['total_pdf']}** ({summary['total_pages']} trang)"
        if summary["total_pages"]
        else f"- **Tổng file nguồn (PDF)**: **{summary['total_pdf']}**",
        f"- **Đã có output (`.xlsx`)**: **{summary['with_output']}/{summary['total_pdf']}** "
        f"(Đạt chuẩn xong: **{summary['xong']}** | Cần rà cảnh báo: **{summary['canh_bao']}** | Đang lỗi: **{summary['loi']}**)",
        f"- **Chưa có output**: **{summary['without_output']}/{summary['total_pdf']}** "
        f"(Đang làm dở `temp/`: **{summary['dang_do']}** | Chưa bắt đầu: **{summary['chua_lam']}**)",
        f"- **Tổng số văn bản đã trích xuất**: **{summary['total_vb']} VB** (đã ghi list ngày: {summary['logged_in_list']} file)",
    ]
    if summary["thua_output"]:
        lines.append(f"- **Output dư (không có PDF nguồn)**: **{summary['thua_output']}**")

    # Nhóm theo đơn vị (xã/phường)
    units: dict[str, list[RecordStatus]] = {}
    for r in records:
        units.setdefault(r.unit_rel, []).append(r)

    if len(units) > 1:
        lines.extend(["", "## 2. Thống kê theo thư mục / Xã-Phường", ""])
        lines.append("| Thư mục | PDF | Đã có output | Xong | Cảnh báo | Lỗi | Đang dở | Chưa làm | Tổng VB |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for unit_rel, items in units.items():
            uc = Counter(i.status for i in items)
            u_pdf = sum(1 for i in items if i.has_pdf)
            u_out = sum(1 for i in items if i.has_pdf and i.has_output)
            u_vb = sum(i.vb_count or 0 for i in items if i.has_output)
            lines.append(
                f"| `{unit_rel}` | {u_pdf} | {u_out} | {uc['XONG']} | {uc['CANH_BAO']} | {uc['LOI']} | {uc['DANG_DO']} | {uc['CHUA_LAM']} | {u_vb} |"
            )

    def fmt_item(r: RecordStatus) -> str:
        box = "[x]" if r.status == "XONG" else ("[ ]" if r.status in ("CHUA_LAM", "DANG_DO") else "[!]")
        parts = [f"- {box} `{r.stem}`"]
        if r.pdf_pages is not None:
            parts.append(f"({r.pdf_pages} trang)")
        if r.vb_count is not None:
            parts.append(f"— **{r.vb_count} VB**")
        if r.list_logs:
            last = r.list_logs[-1]
            parts.append(f"[list: {last.date_str}]")
        if r.errors:
            parts.append(f"| LỖI: {'; '.join(r.errors)}")
        elif r.warnings:
            parts.append(f"| Cảnh báo: {'; '.join(r.warnings)}")
        elif r.status == "DANG_DO":
            parts.append("| Đã có thư mục tạm trong `temp/`, chưa xuất `.xlsx`")
        return " ".join(parts)

    section_num = 3 if len(units) > 1 else 2
    lines.extend(["", f"## {section_num}. Checklist chi tiết theo trạng thái"])

    groups_to_show = [
        ("LOI", "Đang lỗi (cần sửa ngay)"),
        ("CANH_BAO", "Đã có output nhưng cần rà cảnh báo"),
        ("DANG_DO", "Chưa xong — Đang làm dở (có `temp/`)"),
        ("CHUA_LAM", "Chưa làm (chưa có output và `temp/`)"),
        ("THUA_OUTPUT", "Output dư (không có PDF tương ứng)"),
    ]
    if not summary_only:
        groups_to_show.append(("XONG", "Đã xong & đạt chuẩn"))

    for code, title in groups_to_show:
        items = [r for r in records if r.status == code]
        if not items:
            continue
        lines.extend(["", f"### {title} ({len(items)})"])
        for item in items:
            prefix = f"[{item.unit_name}] " if len(units) > 1 else ""
            line = fmt_item(item)
            if prefix:
                line = line.replace("`", f"`{prefix}", 1)
            lines.append(line)

    if summary_only and summary["xong"]:
        lines.extend(["", f"### Đã xong & đạt chuẩn ({summary['xong']})", "- *(Đang ẩn danh sách file đạt chuẩn do bật `--summary-only`)*"])

    return "\n".join(lines) + "\n"


def export_excel_report(records: list[RecordStatus], summary: dict, xlsx_path: Path) -> None:
    """Export a clean 3-sheet Excel progress report."""
    wb = openpyxl.Workbook()
    thin = Side(style="thin", color="FF000000")
    border = Border(top=thin, bottom=thin, left=thin, right=thin)
    f_title = Font(name="Times New Roman", size=14, bold=True)
    f_head = Font(name="Times New Roman", size=12, bold=True)
    f_data = Font(name="Times New Roman", size=12)
    fill_head = PatternFill("solid", start_color="D9E1F2", end_color="D9E1F2")
    fill_map = {
        "XONG": PatternFill("solid", start_color="E2EFDA", end_color="E2EFDA"),
        "CANH_BAO": PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC"),
        "LOI": PatternFill("solid", start_color="FCE4D6", end_color="FCE4D6"),
        "DANG_DO": PatternFill("solid", start_color="EDEDED", end_color="EDEDED"),
        "CHUA_LAM": PatternFill("solid", start_color="FFFFFF", end_color="FFFFFF"),
        "THUA_OUTPUT": PatternFill("solid", start_color="EAD1DC", end_color="EAD1DC"),
    }
    al_c = Alignment("center", "center", wrap_text=True)
    al_l = Alignment("left", "center", wrap_text=True)

    def style_row(ws, row_idx: int, values: list, font: Font, fill=None, left_cols: tuple[int, ...] = ()) -> None:
        for col_idx, val in enumerate(values, start=1):
            c = ws.cell(row_idx, col_idx, val)
            c.font = font
            c.border = border
            c.alignment = al_l if col_idx in left_cols else al_c
            if fill is not None:
                c.fill = fill

    # Sheet 1: Tổng quan
    ws1 = wb.active
    ws1.title = "Tổng quan"
    ws1.merge_cells("A1:D1")
    ws1["A1"] = "BÁO CÁO TIẾN ĐỘ XỬ LÝ HỒ SƠ"
    ws1["A1"].font = f_title
    ws1["A1"].alignment = al_c
    ws1["A2"] = f"Thời gian kiểm tra: {summary['generated_at']}"
    ws1["A2"].font = f_data

    style_row(ws1, 4, ["Chỉ tiêu", "Số lượng", "Ghi chú"], f_head, fill_head, left_cols=(1, 3))
    overview_rows = [
        ("Tổng hồ sơ nguồn (PDF)", summary["total_pdf"], f"Tổng {summary['total_pages']} trang PDF" if summary["total_pages"] else ""),
        ("Đã có output (.xlsx)", summary["with_output"], "Bao gồm Xong + Cần rà + Đang lỗi"),
        ("  - Đã xong (đạt chuẩn)", summary["xong"], "Đủ điều kiện đẩy Google Sheets"),
        ("  - Có output - Cần rà", summary["canh_bao"], "Cần kiểm tra lại cảnh báo nghiệp vụ"),
        ("  - Có output - Đang lỗi", summary["loi"], "Lỗi cấu trúc, format hoặc thiếu trường bắt buộc"),
        ("Chưa có output", summary["without_output"], "Chưa hoàn thành file .xlsx"),
        ("  - Đang làm dở (có temp/)", summary["dang_do"], "Đã tách ảnh/dữ liệu tạm nhưng chưa ra .xlsx"),
        ("  - Chưa bắt đầu", summary["chua_lam"], "Chưa có temp/ và chưa có .xlsx"),
        ("Output dư (không có PDF)", summary["thua_output"], "Có trong output/ nhưng thiếu PDF trong input/"),
        ("Tổng số văn bản đã trích", summary["total_vb"], f"Đã ghi list ngày: {summary['logged_in_list']} file"),
    ]
    for idx, (label, val, note) in enumerate(overview_rows, start=5):
        style_row(ws1, idx, [label, val, note], f_data, left_cols=(1, 3))
    for col, width in (("A", 32), ("B", 14), ("C", 48)):
        ws1.column_dimensions[col].width = width

    # Sheet 2: Checklist chi tiết
    ws2 = wb.create_sheet("Checklist chi tiết")
    ws2.merge_cells("A1:I1")
    ws2["A1"] = "CHECKLIST TRẠNG THÁI TỪNG HỒ SƠ"
    ws2["A1"].font = f_title
    ws2["A1"].alignment = al_c
    headers_2 = ["STT", "Đơn vị", "Hồ sơ", "Trạng thái", "Có PDF", "Có Output", "Trang PDF", "Số VB", "Chi tiết lỗi / Cảnh báo / List"]
    style_row(ws2, 3, headers_2, f_head, fill_head)

    ordered = sorted(records, key=lambda r: (STATUS_ORDER.index(r.status), natural_key(r.unit_rel), natural_key(r.stem)))
    for idx, rec in enumerate(ordered, start=1):
        notes = []
        if rec.errors:
            notes.append("LỖI: " + "; ".join(rec.errors))
        if rec.warnings:
            notes.append("Cảnh báo: " + "; ".join(rec.warnings))
        if rec.status == "DANG_DO":
            notes.append("Đã có temp/, chưa có .xlsx")
        if rec.list_logs:
            last = rec.list_logs[-1]
            notes.append(f"List {last.date_str} ({last.machine}): {last.vb_count} VB")
        row_vals = [
            idx,
            rec.unit_name,
            rec.stem,
            STATUS_LABELS.get(rec.status, rec.status),
            "Có" if rec.has_pdf else "Không",
            "Có" if rec.has_output else "Không",
            rec.pdf_pages if rec.pdf_pages is not None else "",
            rec.vb_count if rec.vb_count is not None else "",
            " | ".join(notes),
        ]
        style_row(ws2, 3 + idx, row_vals, f_data, fill=fill_map.get(rec.status), left_cols=(2, 4, 9))
        ws2.cell(3 + idx, 3).number_format = "@"

    ws2.auto_filter.ref = f"A3:I{3 + len(ordered)}"
    for col, width in (("A", 6), ("B", 18), ("C", 14), ("D", 24), ("E", 10), ("F", 12), ("G", 12), ("H", 10), ("I", 58)):
        ws2.column_dimensions[col].width = width

    # Sheet 3: Cần xử lý
    ws3 = wb.create_sheet("Cần xử lý")
    ws3.merge_cells("A1:E1")
    ws3["A1"] = "DANH SÁCH HỒ SƠ LỖI, CẢNH BÁO VÀ CHƯA XONG"
    ws3["A1"].font = f_title
    ws3["A1"].alignment = al_c
    style_row(ws3, 3, ["STT", "Đơn vị", "Hồ sơ", "Tình trạng", "Nội dung cần xử lý"], f_head, fill_head)
    pending = [r for r in ordered if r.status != "XONG"]
    for idx, rec in enumerate(pending, start=1):
        detail = "; ".join(rec.errors + rec.warnings)
        if not detail:
            detail = "Đã tách temp/, cần hoàn tất xuất .xlsx" if rec.status == "DANG_DO" else "Chưa xử lý PDF"
        style_row(
            ws3,
            3 + idx,
            [idx, rec.unit_name, rec.stem, STATUS_LABELS.get(rec.status, rec.status), detail],
            f_data,
            fill=fill_map.get(rec.status),
            left_cols=(2, 4, 5),
        )
        ws3.cell(3 + idx, 3).number_format = "@"
    for col, width in (("A", 6), ("B", 18), ("C", 14), ("D", 24), ("E", 64)):
        ws3.column_dimensions[col].width = width

    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(xlsx_path)
    wb.close()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Kiểm tra tiến độ xử lý hồ sơ (đã có output, xong, chưa xong, đang lỗi) và xuất báo cáo."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        type=Path,
        default=[Path("HoSo-VietNam")],
        help="Thư mục gốc hoặc thư mục xã/phường cần kiểm tra (mặc định: HoSo-VietNam)",
    )
    parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path("."),
        help="Thư mục gốc workspace chứa temp/ và logs/*_list.txt (mặc định: .)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Tiền tố đường dẫn xuất file báo cáo .md và .xlsx (VD: temp/report_tien_do)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="In kết quả dạng JSON ra stdout",
    )
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Ẩn danh sách các file đã xong đạt chuẩn, chỉ hiện tổng quan và danh sách cần xử lý",
    )
    parser.add_argument(
        "--no-pages",
        action="store_true",
        help="Bỏ qua đếm số trang PDF để chạy nhanh hơn",
    )
    args = parser.parse_args()

    ws_root = args.workspace_root.resolve()
    records = collect_records(args.targets, ws_root, check_pages=not args.no_pages)
    if not records:
        print("Không tìm thấy hồ sơ nào trong đường dẫn chỉ định.")
        return

    summary = build_summary(records)

    if args.json:
        payload = {"summary": summary, "records": [r.to_dict() for r in records]}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        md_text = render_markdown(records, summary, summary_only=args.summary_only)
        print(md_text, end="")

    if args.out is not None:
        out_base = args.out.with_suffix("") if args.out.suffix.lower() in (".md", ".xlsx", ".json") else args.out
        out_base.parent.mkdir(parents=True, exist_ok=True)
        md_path = out_base.with_suffix(".md")
        xlsx_path = out_base.with_suffix(".xlsx")
        md_path.write_text(render_markdown(records, summary, summary_only=False), encoding="utf-8")
        export_excel_report(records, summary, xlsx_path)
        print(f"\nĐã xuất báo cáo:\n- Markdown: {md_path}\n- Excel   : {xlsx_path}")


if __name__ == "__main__":
    main()
