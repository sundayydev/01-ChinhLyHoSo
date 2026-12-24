# QUY TẮC FILE LIST TỔNG `<dd_mm_yyyy>_<tên_máy>_list.txt` TẠI `logs/` (CHIA XÃ/PHƯỜNG BÊN TRONG) – ĐỘC LẬP 100%

**Tính độc lập tuyệt đối:** Tài liệu này tự thân 100% cho mọi việc liên quan đến file danh sách (`*_list.txt`) và báo cáo tổng hợp (`bao_cao_tong_hop.txt` / `.xlsx`). Tuyệt đối không đọc PDF, không ghi/sửa/format các file hồ sơ `.xlsx` trong `output/`.

---

### PHẦN 1. TẠO & CẬP NHẬT `<dd_mm_yyyy>_<tên_máy>_list.txt` TẠI `logs/`

1. **Vị trí & Tên file bắt buộc:**
   - **Vị trí lưu:** Đặt **duy nhất tại thư mục `logs/`**, **KHÔNG** tạo file `list.txt` hay `*_list.txt` bên trong từng thư mục `output/` của xã/phường nữa.
   - **Tên file chuẩn:** **`<dd_mm_yyyy>_<tên_máy>_list.txt`** (`UTF-8`, `snake_case`), trong đó `<dd_mm_yyyy>` là ngày chạy hiện tại (`29_11_2026`), `<tên_máy>` lấy từ `COMPUTERNAME` / `socket.gethostname()` (VD: `logs/29_11_2026_alice_list.txt`).
   - **Chia Xã/Phường bên trong file:** Tự lấy tên xã/phường từ thư mục cha của `output/` (`an_hoa`, `tan_bien`, `loc_thien`...), gom thành từng mục `### Xã/Phường: <tên_xã_phường>`, có `Cộng xã/phường:` riêng và dòng `Tổng:` toàn file ở cuối:
     ```text
     ### Xã/Phường: an_hoa
     4.4: 100 VB - 4 phút 15 giây
     Cộng xã/phường: 1 file - 100 VB - 4 phút 15 giây

     ### Xã/Phường: tan_bien
     24-165: 40 VB - 3 phút 10 giây
     Cộng xã/phường: 1 file - 40 VB - 3 phút 10 giây

     Tổng: 2 file - 140 VB - 7 phút 25 giây
     ```
   - **Khi qua ngày mới:** Giữ nguyên vẹn file các ngày cũ ở root, tạo file mới `<dd_mm_yyyy>_<tên_máy>_list.txt` tại root và **chỉ ghi hồ sơ mới xử lý trong ngày mới** (tự loại trừ cặp `(xã/phường, hồ sơ)` đã chốt ở ngày trước).
   - **Không làm rác:** Script tạm, `.lock`, `.tmp` đặt trong `e:\cds\temp`.

2. **Thời gian thực tế & Báo cáo:**
   - **Wall-Clock Time:** Tính từ `The current local time is: YYYY-MM-DDTHH:MM:SS+07:00` trong `<ADDITIONAL_METADATA>` đầu message đến lúc ghi xong file list.
   - **Trả lời user:** Chỉ báo cáo ngắn gọn tổng số `VB` và tổng thời gian thực tế message đã chạy.

---

### PHẦN 2. THU THẬP CÁC FILE LIST & XUẤT BÁO CÁO TỔNG HỢP (`bao_cao_tong_hop.txt` & `.xlsx`)

Quét đệ quy thư mục chỉ định (mặc định `e:\cds`, bỏ qua `temp`, `archive`, `.agent`, `.vscode`, `scratch*`, `tong_list.txt`, `bao_cao_tong_hop.txt`), đọc mọi `*_list.txt` (hỗ trợ cả file chia `### Xã/Phường:` ở root lẫn file cũ `list_*.txt` / `list.txt`), tổng hợp theo **Ngày**, **Máy**, **Xã/Phường** và xuất `bao_cao_tong_hop.txt` + `bao_cao_tong_hop.xlsx` (3 sheet: `Tổng hợp`, `Theo ngày - Máy - Xã`, `Chi tiết hồ sơ`).

---

### PHẦN 3. CODE PYTHON ĐỘC LẬP TRỌN GÓI

```python
import argparse
from collections import defaultdict
from datetime import datetime
import hashlib
import msvcrt
import os
from pathlib import Path
import re
import socket
import time
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

EXCLUDED_DIRS = {".agent", ".vscode", "__pycache__", "archive", "temp", ".git", "node_modules"}
DATE_RE = re.compile(r"^(\d{2})[_-](\d{2})[_-](\d{4})_(.+)$")
SEC_RE = re.compile(r"^###\s*Xã/Phường:\s*(.+)$", flags=re.IGNORECASE)


def _nkey(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_") or "unknown"


def _infer_commune(output_dir: str, commune_name: str | None = None) -> str:
    if commune_name:
        return _slug(commune_name)
    out_abs = os.path.abspath(output_dir)
    base = os.path.basename(out_abs)
    return _slug(os.path.basename(os.path.dirname(out_abs)) if base.lower() == "output" else base)


def resolve_root_list_filename(date_slug: str | None = None, machine_name: str | None = None) -> str:
    """Trả về tên file chuẩn tại root: <dd_mm_yyyy>_<tên_máy>_list.txt (VD: 29_11_2026_alice_list.txt)."""
    d_s = date_slug or datetime.now().strftime("%d_%m_%Y")
    m_s = _slug(machine_name or os.environ.get("COMPUTERNAME") or socket.gethostname())
    return f"{d_s}_{m_s}_list.txt"


def format_duration_vi(seconds: float) -> str:
    sec = max(1, int(round(seconds)))
    if sec < 60:
        return f"{sec} giây"
    mins, s = divmod(sec, 60)
    if mins < 60:
        return f"{mins} phút {s} giây" if s else f"{mins} phút"
    hrs, m = divmod(mins, 60)
    return f"{hrs} giờ {m} phút {s} giây" if s else (f"{hrs} giờ {m} phút" if m else f"{hrs} giờ")


def parse_duration_vi(text: str | None) -> float | None:
    if not text:
        return None
    tail = text.split("-", 1)[1].strip().lower() if "-" in text else text.strip().lower()
    total, matched = 0.0, False
    for pat, mult in ((r"(\d+)\s*giờ", 3600), (r"(\d+)\s*phút", 60), (r"([\d.]+)\s*(?:giây|s\b)", 1)):
        m = re.search(pat, tail)
        if m:
            total += float(m.group(1)) * mult
            matched = True
    return total if matched else None


def count_vb_in_xlsx(xlsx_path: str) -> int:
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=False)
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
        if f0 is None or not str(f0).strip():
            continue
        sf = str(f0).strip()
        if sf.startswith("="):
            if any(c is not None and str(c).strip() != "" for c in row[1:6]):
                cnt += 1
        else:
            try:
                if int(float(sf)) > 0:
                    cnt += 1
            except ValueError:
                pass
    wb.close()
    return cnt


def _read_root_sections(path: str) -> dict[str, dict]:
    """Đọc file <dd_mm_yyyy>_<tên_máy>_list.txt thành dict theo từng xã/phường."""
    sections: dict[str, dict] = {}
    if not os.path.exists(path):
        return sections
    cur_comm = "chung"
    with open(path, "r", encoding="utf-8-sig") as rf:
        for raw in rf:
            ln = raw.strip()
            if not ln:
                continue
            ms = SEC_RE.match(ln)
            if ms:
                cur_comm = _slug(ms.group(1))
                sections.setdefault(cur_comm, {"order": [], "counts": {}, "times": {}})
                continue
            low = ln.lower()
            if low.startswith(("tổng:", "cộng xã/phường:", "cộng nhóm:", "tổng cộng:")):
                continue
            m = re.match(r"^(.+?)(?::|\s+-\s+)\s*(\d+)\s*VB(?:\s*-\s*(.+))?$", ln, flags=re.IGNORECASE)
            if m:
                sec = sections.setdefault(cur_comm, {"order": [], "counts": {}, "times": {}})
                did = m.group(1).strip().removesuffix(".xlsx").removesuffix(".XLSX")
                if did not in sec["order"]:
                    sec["order"].append(did)
                sec["counts"][did] = int(m.group(2))
                ps = parse_duration_vi(m.group(3)) if m.group(3) else None
                if ps is not None:
                    sec["times"][did] = ps
    return sections


def update_output_list_txt(
    output_dir: str,
    updated_file: str | None = None,
    msg_start_iso: str | None = None,
    elapsed_seconds: float | None = None,
    machine_name: str | None = None,
    commune_name: str | None = None,
    root_dir: str = r"e:\cds",
    temp_root: str = r"e:\cds\temp",
) -> tuple[str, float | None]:
    out_abs = os.path.abspath(output_dir)
    root_abs = os.path.abspath(root_dir)
    logs_dir = os.path.join(root_abs, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    os.makedirs(temp_root, exist_ok=True)

    now_dt = datetime.now()
    actual_elapsed = elapsed_seconds
    if msg_start_iso:
        dt_s = datetime.fromisoformat(msg_start_iso.strip())
        now_dt = datetime.now(dt_s.tzinfo) if dt_s.tzinfo else datetime.now()
        actual_elapsed = max(1.0, (now_dt - dt_s).total_seconds())

    today_slug = now_dt.strftime("%d_%m_%Y")
    comm_slug = _infer_commune(out_abs, commune_name)
    list_path = os.path.join(logs_dir, resolve_root_list_filename(today_slug, machine_name))
    upd_stem = os.path.splitext(os.path.basename(updated_file))[0] if updated_file else None

    lhash = hashlib.md5(list_path.lower().encode("utf-8")).hexdigest()[:12]
    lock_p = os.path.join(temp_root, f".list_lock_{lhash}.lock")

    with open(lock_p, "a+b") as lf:
        lf.seek(0)
        if lf.tell() == 0:
            lf.write(b"0")
            lf.flush()
        lf.seek(0)
        while True:
            try:
                msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(0.05)
        try:
            # 1. Thu thập cặp (xã/phường, hồ sơ) đã chốt ở ngày trước để tránh đếm trùng
            prior_pairs: set[tuple[str, str]] = set()
            other_dated: list[str] = []
            for scan_dir in (logs_dir, root_abs):
                if not os.path.isdir(scan_dir):
                    continue
                for f in sorted(os.listdir(scan_dir), key=_nkey):
                    fl, fp = f.lower(), os.path.join(scan_dir, f)
                    if not os.path.isfile(fp) or os.path.abspath(fp) == os.path.abspath(list_path):
                        continue
                    if fl.endswith("_list.txt") and fl != "tong_list.txt" and DATE_RE.match(os.path.splitext(fl)[0]):
                        other_dated.append(fp)
                        for sc, sdata in _read_root_sections(fp).items():
                            for st in sdata["order"]:
                                prior_pairs.add((sc, st))

            # 2. Đọc file root hôm nay (giữ nguyên các xã/phường khác)
            sections = _read_root_sections(list_path)
            cur_sec = sections.setdefault(comm_slug, {"order": [], "counts": {}, "times": {}})

            xlsx_counts = {
                os.path.splitext(f)[0]: count_vb_in_xlsx(os.path.join(out_abs, f))
                for f in sorted(os.listdir(out_abs), key=_nkey)
                if f.lower().endswith(".xlsx") and not f.startswith("~$")
            } if os.path.isdir(out_abs) else {}

            if upd_stem and actual_elapsed is not None:
                cur_sec["times"][upd_stem] = actual_elapsed

            cands = {
                s for s in xlsx_counts
                if s in cur_sec["order"] or s == upd_stem or (comm_slug, s) not in prior_pairs
            }
            new_order = [k for k in cur_sec["order"] if k in cands] + [
                s for s in sorted(cands, key=_nkey) if s not in cur_sec["order"]
            ]

            if not new_order and upd_stem is None and not sections.get(comm_slug, {}).get("order"):
                sections.pop(comm_slug, None)
                if not sections and other_dated:
                    return other_dated[-1], actual_elapsed
            else:
                cur_sec["order"] = new_order
                for s in new_order:
                    cur_sec["counts"][s] = xlsx_counts[s]
                    if s not in cur_sec["times"] and upd_stem is None and actual_elapsed is not None and len(new_order) == 1:
                        cur_sec["times"][s] = actual_elapsed

            # 3. Kết xuất file list tổng ngày hôm nay tại root (chia theo từng Xã/Phường)
            lines: list[str] = []
            grand_files, grand_vb, grand_sec = 0, 0, 0.0
            for c_key, sdata in sections.items():
                if not sdata["order"]:
                    continue
                lines.append(f"### Xã/Phường: {c_key}")
                sub_files = len(sdata["order"])
                sub_vb, sub_sec = 0, 0.0
                for s in sdata["order"]:
                    vb = sdata["counts"].get(s, 0)
                    sub_vb += vb
                    if s in sdata["times"]:
                        sub_sec += sdata["times"][s]
                        lines.append(f"{s}: {vb} VB - {format_duration_vi(sdata['times'][s])}")
                    else:
                        lines.append(f"{s}: {vb} VB")
                lines.append(
                    f"Cộng xã/phường: {sub_files} file - {sub_vb} VB - {format_duration_vi(sub_sec)}"
                    if sub_sec > 0 else f"Cộng xã/phường: {sub_files} file - {sub_vb} VB"
                )
                lines.append("")
                grand_files += sub_files
                grand_vb += sub_vb
                grand_sec += sub_sec

            if grand_sec == 0 and upd_stem is None and actual_elapsed is not None:
                grand_sec = actual_elapsed
            lines.append(
                f"Tổng: {grand_files} file - {grand_vb} VB - {format_duration_vi(grand_sec)}"
                if grand_sec > 0 else f"Tổng: {grand_files} file - {grand_vb} VB"
            )

            tmp_p = os.path.join(temp_root, f".list_tmp_{lhash}_{os.getpid()}.txt")
            with open(tmp_p, "w", encoding="utf-8", newline="\n") as wf:
                wf.write("\n".join(lines) + "\n")
            os.replace(tmp_p, list_path)
        finally:
            lf.seek(0)
            msvcrt.locking(lf.fileno(), msvcrt.LK_UNLCK, 1)
    return list_path, actual_elapsed


def _parse_file_header(list_path: Path, known_communes: set[str]) -> tuple[str, str, str]:
    stem = list_path.stem.strip()
    f_com = list_path.parent.parent.name if list_path.parent.name.lower() == "output" else ""
    m_date = datetime.fromtimestamp(list_path.stat().st_mtime).strftime("%d/%m/%Y")
    if stem.lower() == "list":
        return m_date, _slug(os.environ.get("COMPUTERNAME") or socket.gethostname() or "local"), (f_com or list_path.parent.name)
    rest = stem[:-5] if stem.lower().endswith("_list") else (stem[5:] if stem.lower().startswith("list_") else stem)
    d_disp = "-"
    md = DATE_RE.match(rest)
    if md:
        d_disp, rest = f"{md.group(1)}/{md.group(2)}/{md.group(3)}", md.group(4)
    rl = rest.lower()
    if f_com:
        fc = _slug(f_com)
        if rl == fc:
            return d_disp, "-", f_com
        if rl.endswith("_" + fc):
            return d_disp, rest[: -(len(fc) + 1)].lower(), f_com
    for c in sorted(known_communes, key=len, reverse=True):
        if rl == c or re.match(rf"^{re.escape(c)}_(?:dot_?)?\d+$", rl):
            return d_disp, "-", rest
        ms = re.match(rf"^(.+?)_({re.escape(c)}(?:_(?:dot_?)?\d+)?)$", rl)
        if ms:
            return d_disp, ms.group(1), ms.group(2)
    return d_disp, _slug(rl), "chung"


def collect_and_merge_list_reports(
    scan_paths: list[str] | None = None,
    out_prefix: str = r"e:\cds\bao_cao_tong_hop",
    workspace_root: str = r"e:\cds",
) -> tuple[str, str]:
    ws_root = Path(workspace_root).resolve()
    known = {
        sub.name.lower()
        for p in (ws_root.iterdir() if ws_root.exists() else [])
        if p.is_dir() and p.name.lower() not in EXCLUDED_DIRS and not p.name.lower().startswith("scratch")
        for sub in [p] + [s for s in p.iterdir() if s.is_dir() and s.name.lower() not in ("input", "output")]
    }
    found, seen = [], set()
    skip_names = {"doc_list.txt", "tong_list.txt", "bao_cao_tong_hop.txt"}
    for t in [Path(p).resolve() for p in (scan_paths or [str(ws_root)])]:
        if t.is_file() and t not in seen:
            seen.add(t)
            found.append(t)
        elif t.is_dir():
            for dp, dns, fns in os.walk(t):
                if t == ws_root:
                    dns[:] = [d for d in dns if d.lower() not in EXCLUDED_DIRS and not d.lower().startswith("scratch")]
                for fn in fns:
                    fl = fn.lower()
                    if fl not in skip_names and (fl == "list.txt" or fl.endswith("_list.txt") or (fl.startswith("list_") and fl.endswith(".txt"))):
                        fp = (Path(dp) / fn).resolve()
                        if fp not in seen:
                            seen.add(fp)
                            found.append(fp)

    groups = []
    for p in sorted(found, key=lambda x: _nkey(str(x))):
        d_disp, mach, def_comm = _parse_file_header(p, known)
        rel_d = str(p.relative_to(ws_root)).replace("\\", "/") if p.is_relative_to(ws_root) else p.name
        sec_rows: dict[str, list] = defaultdict(list)
        sec_rep_s: dict[str, int] = defaultdict(int)
        cur_comm, has_section = def_comm, False
        for raw in p.read_text(encoding="utf-8-sig").splitlines():
            ln = raw.strip()
            if not ln or ln.startswith("==="):
                continue
            ms = SEC_RE.match(ln)
            if ms:
                cur_comm = _slug(ms.group(1))
                has_section = True
                continue
            if ln.startswith("#"):
                continue
            low = ln.lower()
            if low.startswith(("cộng xã/phường:", "tổng:", "cộng nhóm:", "tổng cộng:")):
                if low.startswith("cộng xã/phường:") or not has_section:
                    sec_rep_s[cur_comm] = int(round(parse_duration_vi(ln) or 0))
                continue
            m = re.match(r"^(.+?)(?::|\s+-\s+)\s*(\d+)\s*VB(?:\s*-\s*(.+))?$", ln, flags=re.IGNORECASE)
            if m:
                did = m.group(1).strip().removesuffix(".xlsx").removesuffix(".XLSX")
                ds = m.group(3).strip() if m.group(3) else ""
                sec_rows[cur_comm].append((d_disp, mach, cur_comm, did, int(m.group(2)), ds, int(round(parse_duration_vi(ds) or 0))))

        for comm, rows in sec_rows.items():
            if rows:
                groups.append({
                    "date": d_disp, "machine": mach, "commune": comm, "rel_path": rel_d, "rows": rows,
                    "doc_count": len(rows), "calc_vb": sum(r[4] for r in rows),
                    "calc_sec": sum(r[6] for r in rows) or sec_rep_s.get(comm, 0),
                })

    if not groups:
        raise RuntimeError("Không tìm thấy file list hợp lệ nào để tổng hợp!")

    t_docs, t_vb, t_sec = sum(g["doc_count"] for g in groups), sum(g["calc_vb"] for g in groups), sum(g["calc_sec"] for g in groups)
    g_dur = format_duration_vi(t_sec) if t_sec > 0 else ""
    by_date, by_mach, by_comm = defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0])
    for g in groups:
        for bkt, k in ((by_date, g["date"]), (by_mach, g["machine"]), (by_comm, g["commune"])):
            bkt[k][0] += g["doc_count"]
            bkt[k][1] += g["calc_vb"]
            bkt[k][2] += g["calc_sec"]

    base_out = Path(out_prefix).with_suffix("") if Path(out_prefix).suffix.lower() in (".txt", ".xlsx") else Path(out_prefix)
    base_out.parent.mkdir(parents=True, exist_ok=True)

    tl = ["BÁO CÁO TỔNG HỢP CÁC DANH SÁCH ĐÃ XỬ LÝ", "=" * 60, ""]
    for g in groups:
        tl.append(f"### Ngày: {g['date']} | Máy: {g['machine']} | Xã/Phường: {g['commune']} ({g['rel_path']}) ({g['doc_count']} hồ sơ - {g['calc_vb']} VB)")
        tl.extend(f"{d}: {v} VB - {ds}" if ds else f"{d}: {v} VB" for _, _, _, d, v, ds, _ in g["rows"])
        sd = format_duration_vi(g["calc_sec"]) if g["calc_sec"] > 0 else ""
        tl.extend([f"Cộng nhóm: {g['doc_count']} hồ sơ - {g['calc_vb']} VB" + (f" - {sd}" if sd else ""), ""])
    for title, bkt in (("THỐNG KÊ THEO NGÀY:", by_date), ("THỐNG KÊ THEO MÁY:", by_mach), ("THỐNG KÊ THEO XÃ/PHƯỜNG:", by_comm)):
        tl.append(title)
        tl.extend(f"- {k}: {bkt[k][0]} hồ sơ - {bkt[k][1]} VB" + (f" - {format_duration_vi(bkt[k][2])}" if bkt[k][2] > 0 else "") for k in sorted(bkt, key=_nkey))
        tl.append("")
    tl.extend(["=" * 60, f"TỔNG CỘNG: {t_docs} hồ sơ - {t_vb} VB" + (f" - {g_dur}" if g_dur else "")])
    txt_out = base_out.with_suffix(".txt")
    txt_out.write_text("\n".join(tl) + "\n", encoding="utf-8")

    wb = openpyxl.Workbook()
    thin = Side(border_style="thin", color="000000")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    f_t = Font(name="Times New Roman", size=15, bold=True)
    f_h = Font(name="Times New Roman", size=12, bold=True)
    f_d = Font(name="Times New Roman", size=12)
    fl_h = PatternFill("solid", start_color="D9E1F2", end_color="D9E1F2")
    fl_tot = PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")
    al_c = Alignment("center", "center", wrap_text=True)
    al_l = Alignment("left", "center", wrap_text=True)
    al_r = Alignment("right", "center", wrap_text=True)

    def _srow(ws, r, vals, font, fill=None, lc=(), rc=(), nc=(), tc=()):
        for ci, v in enumerate(vals, 1):
            c = ws.cell(r, ci, v)
            c.font, c.border = font, bdr
            if fill:
                c.fill = fill
            c.alignment = al_l if ci in lc else (al_r if ci in rc else al_c)
            if ci in nc:
                c.number_format = "#,##0"
            elif ci in tc:
                c.number_format = "@"

    def _setw(ws, widths):
        for col, w in widths.items():
            ws.column_dimensions[col].width = w

    ws1 = wb.active
    ws1.title = "Tổng hợp"
    ws1.merge_cells("A1:H1")
    ws1["A1"], ws1["A1"].font, ws1["A1"].alignment = "BÁO CÁO TỔNG HỢP SỐ LIỆU HỒ SƠ", f_t, al_c
    _srow(ws1, 3, ["STT", "Ngày", "Tên máy", "Xã / Phường", "File nguồn", "Số hồ sơ", "Tổng số VB", "Thời gian"], f_h, fl_h)
    for i, g in enumerate(groups, 1):
        _srow(ws1, 3 + i, [i, g["date"], g["machine"], g["commune"], g["rel_path"], g["doc_count"], g["calc_vb"], format_duration_vi(g["calc_sec"]) if g["calc_sec"] > 0 else "-"], f_d, lc=(4, 5), rc=(6, 7), nc=(6, 7))
    _srow(ws1, 4 + len(groups), ["", "", "", "TỔNG CỘNG", f"{len(groups)} nhóm", t_docs, t_vb, g_dur or "-"], f_h, fl_tot, lc=(4,), rc=(6, 7), nc=(6, 7))
    _setw(ws1, {"A": 7, "B": 14, "C": 15, "D": 24, "E": 38, "F": 12, "G": 14, "H": 22})

    ws2 = wb.create_sheet("Theo ngày - Máy - Xã")
    ws2.merge_cells("A1:E1")
    ws2["A1"], ws2["A1"].font, ws2["A1"].alignment = "THỐNG KÊ THEO NGÀY, MÁY VÀ XÃ/PHƯỜNG", f_t, al_c
    cur = 3
    for lbl, bkt in (("Ngày", by_date), ("Tên máy", by_mach), ("Xã / Phường", by_comm)):
        _srow(ws2, cur, ["STT", lbl, "Số hồ sơ", "Tổng số VB", "Thời gian"], f_h, fl_h)
        for i, k in enumerate(sorted(bkt, key=_nkey), 1):
            cur += 1
            dc, vc, sc = bkt[k]
            _srow(ws2, cur, [i, k, dc, vc, format_duration_vi(sc) if sc > 0 else "-"], f_d, lc=(2,) if lbl == "Xã / Phường" else (), rc=(3, 4), nc=(3, 4))
        cur += 2
    _setw(ws2, {"A": 7, "B": 28, "C": 14, "D": 15, "E": 24})

    ws3 = wb.create_sheet("Chi tiết hồ sơ")
    ws3.merge_cells("A1:G1")
    ws3["A1"], ws3["A1"].font, ws3["A1"].alignment = "CHI TIẾT HỒ SƠ ĐÃ XỬ LÝ", f_t, al_c
    _srow(ws3, 3, ["STT", "Ngày", "Tên máy", "Xã / Phường", "Số hồ sơ", "Số VB", "Thời gian"], f_h, fl_h)
    stt = 0
    for g in groups:
        for d_s, mach, comm, did, vb, ds, _ in g["rows"]:
            stt += 1
            _srow(ws3, 3 + stt, [stt, d_s, mach, comm, did, vb, ds or "-"], f_d, lc=(4,), rc=(6,), nc=(6,), tc=(5,))
    _srow(ws3, 4 + stt, ["", "", "", "TỔNG CỘNG", f"{t_docs} hồ sơ", t_vb, g_dur or "-"], f_h, fl_tot, lc=(4,), rc=(6,), nc=(6,))
    _setw(ws3, {"A": 7, "B": 14, "C": 15, "D": 25, "E": 18, "F": 12, "G": 22})

    xlsx_out = base_out.with_suffix(".xlsx")
    wb.save(xlsx_out)
    return str(txt_out), str(xlsx_out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", default=[r"e:\cds"])
    ap.add_argument("--out", default=r"e:\cds\bao_cao_tong_hop")
    ns = ap.parse_args()
    tp, xp = collect_and_merge_list_reports(ns.paths, out_prefix=ns.out)
    print(f"Đã xuất báo cáo tổng hợp:\n  - TXT : {tp}\n  - XLSX: {xp}")
```
