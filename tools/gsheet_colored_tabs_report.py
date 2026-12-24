# -*- coding: utf-8 -*-
"""Quét toàn bộ tab tô màu Đỏ / Xanh lá / Xanh dương trên Google Sheets Mục lục.

Chỉ dùng `gsheets readonly` (không sửa đổi dữ liệu Google Sheets hay file cục bộ),
đối chiếu với hồ sơ trong `HoSo-VietNam/` và `*_list.txt`, quy đổi KPI mục [2]
(80 file / ca 8h = 6 phút / file) và xuất báo cáo ra `temp/bao_cao_kpi/`.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import unicodedata
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_USER_EMAILS: tuple[str, ...] = (
    "sundayy.dev@gmail.com",
    "hungnm08.dev@gmail.com",
    "ngomanhhung6666@gmail.com",
)
USER_NAME_HINTS: dict[str, str] = {
    "sundayy.dev": "sundayy.dev@gmail.com",
    "hungnm08.dev": "hungnm08.dev@gmail.com",
    "ngomanhhung6666": "ngomanhhung6666@gmail.com",
    "ngô mạnh hùng": "ngomanhhung6666@gmail.com",
}
VN_TZ = timezone(timedelta(hours=7))

KNOWN_SPREADSHEETS: list[tuple[str, str, str]] = [
    ("1BUp9JHxXifSdD8UEY_ZzYdYyAUC_kMnz0-gWkSDIKW0", "Xã An Viễn", "4. MỤC LỤC AN VIỄN SCAN 25/11"),
    ("17_fqMJyAQr-CQlmMK0H8XWtSiaAAEa2uP-YyI8xBFHI", "Xã An Viễn", "6. MỤC LỤC AN VIỄN SCAN 5/12"),
    ("1odQTCXCLFYIZoyToEsJ1hSRJTCBre4pBWmRqfJ8cBOQ", "Phường Hiệp Hòa", "2. MỤC LỤC HIỆP HÒA"),
    ("10YI7SgwjFyxLlEM3rIchQWDXAnhOzS6DCy7yqr4Y4_I", "Phường Long Bình Tân", "1. MỤC LỤC LBT MỚI-VBĐ (HỘP 1 - HỘP 36)"),
    ("1tSEZMfHYPBjCH-4ascLDLxKOB_7Jk6BUzLV8LigZwro", "Phường Long Bình Tân", "2.1. MỤC LỤC LBT (HỘP 37-HỘP 151)"),
    ("1Y9P9-P34kevAqzsZlVTsAPsrFjA2fMt2YLhtEc1VbUg", "Phường Long Bình Tân", "2.2.MỤC LỤC LBT (HỘP 152- HỘP 238)"),
    ("1cLot-cZihbSr3GEud3PD6ly2k5qfP6F-vtbPELSZzW0", "Phường Long Hưng", "4. MỤC LỤC TƯ PHÁP LONG HƯNG"),
    ("1QdSGs93kjCqMVZWn8_OQPTywOcD_ZdmRRU3jFkyWNiU", "Xã Hố Nai 3", "2. MỤC LỤC HĐND HỐ NAI 3"),
    ("1pHDpLEhyFiLyVOpFbsvxSTX5xxPR38fRuB6XPbM9aKg", "Phường Quang Vinh", "2. MỤC LỤC TƯ PHÁP HỘ TỊCH (9-77)"),
    ("1Ec-UkUSI-Zknr4B-cJzhwhwyAs5zIo2Su2RRj14HNAU", "Phường Quang Vinh", "1. MỤC LỤC TƯ PHÁP HỘ TỊCH (Quang Vinh 1)"),
    ("1xYngEcxbqvdQ4U8nGqHzkmd0Ko_JdDMdeHlLSNV_rqk", "Phường Hòa Bình", "2. MỤC LỤC PHƯỜNG HÒA BÌNH (1-25)"),
    ("1fTUIED-p2SsPkRE_fmTRduDO98gaBffx13bRlsxcYes", "Phường Hòa Bình", "3. MỤC LỤC PHƯỜNG HÒA BÌNH (26 trở đi)"),
]

SYSTEM_KEYWORDS = (
    "danh mục",
    "danh muc",
    "bản sao của",
    "tien do",
    "tiến độ",
    "thong ke",
    "thống kê",
    "cần kiểm tra",
    "bao_cao",
    "chú thích",
    "đối chiếu",
    "chạy lại",
    "mẫu",
    "mau",
    "fm100",
)

SEC_RE = re.compile(r"^###\s*Xã/Phường:\s*(.+)$", re.IGNORECASE)
LIST_LINE_RE = re.compile(r"^(.+?)(?::|\s+-\s+)\s*(\d+)\s*VB(?:\s*-\s*(.+))?$", re.IGNORECASE)


def _nkey(s: str) -> list[Any]:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def _norm_commune(raw: str) -> str:
    s = _nfc(raw).strip().lower()
    if s in ("output_t64", "output_t28", "output_t62", "output_t57", "xa_an_vien", "xã an viễn") or "an viễn" in s:
        return "Xã An Viễn"
    if "long_b" in s or "long bình tân" in s or "lbt" in s:
        return "Phường Long Bình Tân"
    if "ho_nai_3" in s or "hố nai 3" in s:
        return "Xã Hố Nai 3"
    if "hiep_hoa" in s or "hiệp hòa" in s:
        return "Phường Hiệp Hòa"
    if "long hưng" in s or "long_hung" in s:
        return "Phường Long Hưng"
    if "an hòa" in s or "an_hoa" in s:
        return "Xã An Hòa"
    if "quang vinh" in s or "tư pháp hộ tịch" in s:
        return "Phường Quang Vinh"
    if "hòa bình" in s:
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


def _is_system_tab(title: str) -> bool:
    t = _nfc(title).strip().lower()
    if t == "dm":
        return True
    return any(kw in t for kw in SYSTEM_KEYWORDS)


def _classify_color(rgb: dict[str, Any] | None) -> tuple[str, str]:
    """Trả về (nhóm_màu, mã_hex). Nhóm màu: 'Đỏ', 'Xanh lá', 'Xanh dương', hoặc ''."""
    if not rgb:
        return "", "NONE"
    r = float(rgb.get("red", 0) or 0)
    g = float(rgb.get("green", 0) or 0)
    b = float(rgb.get("blue", 0) or 0)
    hx = f"#{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"

    if r >= 0.6 and (r - g) >= 0.25 and (r - b) >= 0.25:
        return "Đỏ", hx
    if g >= 0.45 and (g - r) >= 0.15 and (g - b) >= 0.15:
        return "Xanh lá", hx
    # Loại trừ màu tím (#9900FF: r=0.6, b=1.0); xanh dương chuẩn (#0000FF, #4A86E8) có r <= 0.40
    if b >= 0.45 and r <= 0.40 and (b - r) >= 0.25 and b >= g:
        return "Xanh dương", hx
    return "", hx


@dataclass
class ColoredTab:
    commune: str
    spreadsheet_id: str
    spreadsheet_name: str
    title: str
    color_group: str  # Đỏ | Xanh lá | Xanh dương
    hex_code: str
    matched_local: bool
    local_code: str
    match_note: str


@dataclass
class UserActivityEvent:
    date_vn: str
    timestamp_vn: str
    email: str
    display_name: str
    role: str  # Chủ sở hữu | Chỉnh sửa (Revision)
    commune: str
    spreadsheet_id: str
    spreadsheet_name: str
    queried_account: str


def _collect_local_stems(root: Path) -> dict[str, set[str]]:
    """Thu thập toàn bộ mã hồ sơ cục bộ theo xã/phường từ HoSo-VietNam/**/*.xlsx và *_list.txt."""
    stems_by_comm: dict[str, set[str]] = defaultdict(set)

    hoso = root / "HoSo-VietNam"
    if hoso.exists():
        for p in hoso.rglob("*.xlsx"):
            if "temp" in [x.lower() for x in p.parts] or p.name.startswith("~$"):
                continue
            rel = p.relative_to(hoso)
            if len(rel.parts) >= 2:
                comm = _norm_commune(rel.parts[1])
                stems_by_comm[comm].add(p.stem.strip())

    seen_names: set[str] = set()
    for base in (root / "logs", root):
        if not base.is_dir():
            continue
        for lf in base.glob("*_list.txt"):
            if lf.name.lower() in seen_names:
                continue
            seen_names.add(lf.name.lower())
            cur_comm = ""
            for raw in lf.read_text(encoding="utf-8-sig").splitlines():
                ln = raw.strip()
                if not ln:
                    continue
                ms = SEC_RE.match(ln)
                if ms:
                    cur_comm = _norm_commune(ms.group(1))
                    continue
                if ln.lower().startswith(("cộng", "tổng")):
                    continue
                mr = LIST_LINE_RE.match(ln)
                if mr and cur_comm:
                    stems_by_comm[cur_comm].add(mr.group(1).strip().removesuffix(".xlsx").removesuffix(".XLSX"))

    return stems_by_comm


def _tail_code(code: str) -> str | None:
    m = re.match(r"^\s*\d+\s*[-_]\s*(\d+(?:[.,_]\d+)?)\s*$", code)
    return m.group(1) if m else None


def _match_local_file(
    comm: str,
    tab_title: str,
    spreadsheet_name: str,
    local_stems: dict[str, set[str]],
) -> tuple[bool, str, str]:
    """Khớp tên tab trên Google Sheet với mã hồ sơ cục bộ."""
    stems = local_stems.get(comm, set())
    if not stems:
        return False, "", "Chỉ có trên Google Sheet"

    t_clean = _nfc(tab_title).strip()
    t_compact = re.sub(r"\s+", "", t_clean)

    # 1. Khớp trực tiếp hoặc kèm hậu tố ghi chú: VD "33-149-(Scan lại)", "140-527 ( ĐÃ CÓ MỤC LỤC )"
    for st in sorted(stems, key=_nkey):
        st_compact = re.sub(r"\s+", "", st)
        if t_clean == st or t_compact == st_compact:
            return True, st, "Khớp hồ sơ trên máy"
        if (
            t_clean.startswith(st + "-")
            or t_clean.startswith(st + " ")
            or t_clean.startswith(st + "(")
            or t_compact.startswith(st_compact + "-(")
            or t_compact.startswith(st_compact + "(")
        ):
            return True, st, "Khớp hồ sơ trên máy (tab có ghi chú)"

    # 2. Riêng Long Bình Tân hộp 1-36: đối chiếu theo số hồ sơ đuôi (đổi số hộp cũ/mới)
    if comm == "Phường Long Bình Tân" and "HỘP 1 - HỘP 36" in spreadsheet_name.upper():
        t_tail = _tail_code(t_clean)
        if t_tail:
            for st in sorted(stems, key=_nkey):
                if _tail_code(st) == t_tail:
                    return True, st, f"Khớp số đuôi hồ sơ trên máy ({st}, đổi số hộp)"

    return False, "", "Chỉ có trên Google Sheet"


def _run_gsheets_json(cmd_args: str, account: str | None = None, retries: int = 2) -> tuple[Any | None, str]:
    """Chạy `gsheets readonly <cmd_args>` ở chế độ chỉ đọc và trả về (json_data, error_msg)."""
    env = dict(os.environ)
    if account:
        env["AGY_ACCOUNT"] = account

    last_err = ""
    for attempt in range(retries):
        r = subprocess.run(
            f"gsheets readonly {cmd_args}",
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
        )
        if r.returncode == 0 and r.stdout.strip():
            try:
                return json.loads(r.stdout), ""
            except json.JSONDecodeError as exc:
                return None, f"Lỗi JSON: {exc}"
        raw_err = (r.stderr or r.stdout).strip()
        last_err = raw_err.splitlines()[0] if raw_err else f"Exit code {r.returncode}"
        if ("Quota exceeded" in raw_err or "403" in raw_err) and attempt + 1 < retries:
            time.sleep(2)
            continue
        break
    return None, last_err


def _discover_spreadsheets(
    accounts: list[str | None],
    user_emails: set[str],
) -> tuple[list[tuple[str, str, str]], dict[str, dict[str, Any]], list[str]]:
    """Kết hợp KNOWN_SPREADSHEETS với kết quả `gsheets readonly list --json` theo các tài khoản."""
    seen: dict[str, tuple[str, str, str]] = {sid: (sid, comm, name) for sid, comm, name in KNOWN_SPREADSHEETS}
    drive_meta: dict[str, dict[str, Any]] = {}
    disc_warnings: list[str] = []

    project_kw = ("MỤC LỤC", "MUC LUC", "HỒ SƠ", "CHỈNH LÝ", "SCAN")
    for acc in accounts:
        items, err = _run_gsheets_json("list --json", account=acc, retries=2)
        if items is None:
            acc_lbl = acc or "mặc định"
            disc_warnings.append(f"Không liệt kê được Drive cho tài khoản [{acc_lbl}]: {err}")
            continue
        if not isinstance(items, list):
            continue
        for it in items:
            sid = it.get("id", "")
            if not sid:
                continue
            name = it.get("name", "")
            owners = [str(o.get("emailAddress", "")).strip().lower() for o in it.get("owners", []) if o.get("emailAddress")]
            mod_time = it.get("modifiedTime", "")
            existing = drive_meta.get(sid, {"owners": [], "modifiedTime": "", "seen_in_accounts": []})
            merged_owners = sorted(set(existing["owners"]) | set(owners))
            seen_accs = list(existing["seen_in_accounts"])
            acc_lbl = acc or "default"
            if acc_lbl not in seen_accs:
                seen_accs.append(acc_lbl)
            drive_meta[sid] = {
                "owners": merged_owners,
                "modifiedTime": max(existing["modifiedTime"], mod_time),
                "seen_in_accounts": seen_accs,
                "name": name,
            }

            up = _nfc(name).upper()
            has_muc_luc = "MỤC LỤC" in up or "MUC LUC" in up
            owned_project = any(o in user_emails for o in owners) and any(k in up for k in project_kw)
            if sid not in seen and (has_muc_luc or owned_project):
                seen[sid] = (sid, _norm_commune(name), name)

    return list(seen.values()), drive_meta, disc_warnings


def _match_user_email(raw_email: str, display_name: str, user_emails: set[str]) -> str:
    em = raw_email.strip().lower()
    if em in user_emails:
        return em
    dn = _nfc(display_name).strip().lower()
    if not em and dn:
        for hint, mapped in USER_NAME_HINTS.items():
            if hint in dn and mapped in user_emails:
                return mapped
    return ""


def _fmt_vn_time(iso_ts: str) -> tuple[str, str]:
    if not iso_ts:
        return "", ""
    try:
        dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00")).astimezone(VN_TZ)
        return dt.strftime("%Y-%m-%d"), dt.strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return iso_ts[:10], iso_ts


def _fmt_date_vi(iso_date: str) -> str:
    if len(iso_date) == 10 and iso_date[4] == "-":
        return f"{iso_date[8:10]}/{iso_date[5:7]}/{iso_date[0:4]}"
    return iso_date


def scan_colored_tabs(
    root: Path,
    user_emails_list: list[str],
    accounts: list[str | None],
) -> tuple[list[dict[str, Any]], list[ColoredTab], list[UserActivityEvent], list[str]]:
    user_emails = {e.strip().lower() for e in user_emails_list if e.strip()}
    local_stems = _collect_local_stems(root)
    spreadsheets, drive_meta, warnings = _discover_spreadsheets(accounts, user_emails)

    sheet_summaries: list[dict[str, Any]] = []
    colored_tabs: list[ColoredTab] = []
    user_activities: list[UserActivityEvent] = []

    for sid, comm, fallback_name in spreadsheets:
        info = None
        working_acc: str | None = None
        last_err = ""
        for acc in accounts:
            data, err = _run_gsheets_json(f"info {sid} --json", account=acc, retries=2)
            if data is not None:
                info = data
                working_acc = acc
                break
            last_err = err

        if info is None:
            warnings.append(f"Bỏ qua [{comm}] {fallback_name} ({sid}): {last_err}")
            continue

        sname = info.get("properties", {}).get("title") or fallback_name
        tabs = info.get("sheets", [])
        acc_label = working_acc or "ngomanhhung6666@gmail.com (mặc định)"

        meta = drive_meta.get(sid, {})
        owners: list[str] = list(meta.get("owners", []))
        owned_user_emails = [o for o in owners if o in user_emails]
        mod_date_vn, mod_ts_vn = _fmt_vn_time(str(meta.get("modifiedTime", "")))
        for oe in owned_user_emails:
            user_activities.append(
                UserActivityEvent(
                    date_vn=mod_date_vn or "-",
                    timestamp_vn=mod_ts_vn or "-",
                    email=oe,
                    display_name=oe,
                    role="Chủ sở hữu",
                    commune=comm,
                    spreadsheet_id=sid,
                    spreadsheet_name=sname,
                    queried_account=acc_label,
                )
            )

        # Kiểm tra lịch sử sửa đổi (list-revisions) trên từng Google Sheet Mục lục
        rev_by_email: dict[str, int] = defaultdict(int)
        rev_dates_by_email: dict[str, set[str]] = defaultdict(set)
        all_rev_dates: set[str] = set()
        revs_raw, rev_err = _run_gsheets_json(f"list-revisions {sid} --json", account=working_acc, retries=2)
        if revs_raw is None:
            warnings.append(f"Không đọc được revisions [{comm}] {sname} ({sid}): {rev_err}")
        else:
            rev_list = revs_raw.get("revisions", []) if isinstance(revs_raw, dict) else revs_raw
            if isinstance(rev_list, list):
                for rv in rev_list:
                    u = rv.get("lastModifyingUser", {}) or {}
                    raw_em = str(u.get("emailAddress", "") or "")
                    disp = str(u.get("displayName", "") or "")
                    matched_em = _match_user_email(raw_em, disp, user_emails)
                    if not matched_em:
                        continue
                    d_vn, ts_vn = _fmt_vn_time(str(rv.get("modifiedTime", "") or ""))
                    rev_by_email[matched_em] += 1
                    if d_vn:
                        rev_dates_by_email[matched_em].add(d_vn)
                        all_rev_dates.add(d_vn)
                    user_activities.append(
                        UserActivityEvent(
                            date_vn=d_vn or "-",
                            timestamp_vn=ts_vn or "-",
                            email=matched_em,
                            display_name=disp or matched_em,
                            role="Chỉnh sửa (Revision)",
                            commune=comm,
                            spreadsheet_id=sid,
                            spreadsheet_name=sname,
                            queried_account=acc_label,
                        )
                    )

        counts = defaultdict(int)
        matched_counts = defaultdict(int)
        total_data_tabs = 0

        for s in tabs:
            pr = s.get("properties", {})
            title = pr.get("title", "")
            if _is_system_tab(title):
                continue
            total_data_tabs += 1
            tcs = pr.get("tabColorStyle", {})
            rgb = tcs.get("rgbColor") if isinstance(tcs, dict) else None
            if not rgb:
                rgb = pr.get("tabColor")
            grp, hx = _classify_color(rgb)
            if not grp:
                continue

            is_match, local_code, note = _match_local_file(comm, title, sname, local_stems)
            counts[grp] += 1
            if is_match:
                matched_counts[grp] += 1

            colored_tabs.append(
                ColoredTab(
                    commune=comm,
                    spreadsheet_id=sid,
                    spreadsheet_name=sname,
                    title=title,
                    color_group=grp,
                    hex_code=hx,
                    matched_local=is_match,
                    local_code=local_code,
                    match_note=note,
                )
            )

        tot_c = counts["Đỏ"] + counts["Xanh dương"] + counts["Xanh lá"]
        tot_m = matched_counts["Đỏ"] + matched_counts["Xanh dương"] + matched_counts["Xanh lá"]
        sheet_summaries.append({
            "commune": comm,
            "spreadsheet_id": sid,
            "spreadsheet_name": sname,
            "total_tabs": len(tabs),
            "data_tabs": total_data_tabs,
            "red": counts["Đỏ"],
            "blue": counts["Xanh dương"],
            "green": counts["Xanh lá"],
            "total_colored": tot_c,
            "match_red": matched_counts["Đỏ"],
            "match_blue": matched_counts["Xanh dương"],
            "match_green": matched_counts["Xanh lá"],
            "match_total": tot_m,
            "owners": owners,
            "owned_by_user": owned_user_emails,
            "user_rev_count": sum(rev_by_email.values()),
            "user_rev_by_email": dict(sorted(rev_by_email.items())),
            "user_rev_dates": sorted(all_rev_dates),
            "user_rev_dates_by_email": {k: sorted(v) for k, v in sorted(rev_dates_by_email.items())},
            "queried_account": acc_label,
        })

    sheet_summaries.sort(key=lambda x: (_nkey(x["commune"]), _nkey(x["spreadsheet_name"])))
    color_order = {"Đỏ": 0, "Xanh dương": 1, "Xanh lá": 2}
    colored_tabs.sort(key=lambda x: (_nkey(x.commune), _nkey(x.spreadsheet_name), color_order.get(x.color_group, 9), _nkey(x.title)))
    user_activities.sort(key=lambda x: (x.timestamp_vn, _nkey(x.commune), _nkey(x.spreadsheet_name), x.email, x.role))
    return sheet_summaries, colored_tabs, user_activities, warnings


def export_excel(
    out_xlsx: Path,
    summaries: list[dict[str, Any]],
    tabs: list[ColoredTab],
    activities: list[UserActivityEvent],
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
    fl_red = PatternFill("solid", start_color="FCE4D6", end_color="FCE4D6")
    fl_blue = PatternFill("solid", start_color="DDEBF7", end_color="DDEBF7")
    fl_green = PatternFill("solid", start_color="E2EFDA", end_color="E2EFDA")
    color_fills = {"Đỏ": fl_red, "Xanh dương": fl_blue, "Xanh lá": fl_green}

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
        for ci, w in widths.items():
            ws.column_dimensions[get_column_letter(ci)].width = w

    # --- Sheet 1: Tong_hop_xa_phuong ---
    ws1 = wb.active
    ws1.title = "Tong_hop_xa_phuong"
    ws1.merge_cells("A1:P1")
    ws1["A1"] = "THỐNG KÊ TAB ĐỔI MÀU ĐỎ / XANH & HOẠT ĐỘNG 3 EMAIL TRÊN GOOGLE SHEETS"
    ws1["A1"].font = f_title
    ws1["A1"].alignment = al_c
    ws1.row_dimensions[1].height = 28

    hdr1 = [
        "STT",
        "Xã / Phường",
        "Tên Google Sheet",
        "Tổng tab HS",
        "Đỏ (Toàn sheet)",
        "Xanh dương (Toàn sheet)",
        "Xanh lá (Toàn sheet)",
        "Tổng Đỏ+Xanh",
        "Khớp máy: Đỏ",
        "Khớp máy: Xanh dương",
        "Khớp máy: Xanh lá",
        "Khớp máy: Tổng",
        "Giờ KPI rà soát [2] (Khớp máy / Toàn sheet)",
        "Chủ sở hữu",
        "Lượt sửa (3 mail)",
        "Ngày 3 mail thao tác",
    ]
    style_row(ws1, 3, hdr1, f_hdr, fl_hdr)
    ws1.row_dimensions[3].height = 36

    t_data = t_r = t_b = t_g = t_tot = t_mr = t_mb = t_mg = t_mt = t_revs = 0
    for idx, sm in enumerate(summaries, 1):
        kpi_m = sm["match_total"] * 0.1
        kpi_all = sm["total_colored"] * 0.1
        owners_str = ", ".join(sm.get("owners", [])) or "-"
        dates_str = ", ".join(_fmt_date_vi(d) for d in sm.get("user_rev_dates", [])) or "-"
        style_row(
            ws1,
            3 + idx,
            [
                idx,
                sm["commune"],
                sm["spreadsheet_name"],
                sm["data_tabs"],
                sm["red"],
                sm["blue"],
                sm["green"],
                sm["total_colored"],
                sm["match_red"],
                sm["match_blue"],
                sm["match_green"],
                sm["match_total"],
                f"{kpi_m:.2f}h / {kpi_all:.2f}h",
                owners_str,
                sm.get("user_rev_count", 0),
                dates_str,
            ],
            f_data,
            left_cols=(2, 3, 14, 16),
            right_cols=(4, 5, 6, 7, 8, 9, 10, 11, 12, 15),
            int_cols=(1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15),
        )
        t_data += sm["data_tabs"]
        t_r += sm["red"]
        t_b += sm["blue"]
        t_g += sm["green"]
        t_tot += sm["total_colored"]
        t_mr += sm["match_red"]
        t_mb += sm["match_blue"]
        t_mg += sm["match_green"]
        t_mt += sm["match_total"]
        t_revs += sm.get("user_rev_count", 0)

    style_row(
        ws1,
        4 + len(summaries),
        [
            "",
            "TỔNG CỘNG",
            f"{len(summaries)} Google Sheets",
            t_data,
            t_r,
            t_b,
            t_g,
            t_tot,
            t_mr,
            t_mb,
            t_mg,
            t_mt,
            f"{t_mt * 0.1:.2f}h / {t_tot * 0.1:.2f}h",
            "",
            t_revs,
            "",
        ],
        f_bold,
        fl_tot,
        left_cols=(2, 3, 14, 16),
        right_cols=(4, 5, 6, 7, 8, 9, 10, 11, 12, 15),
        int_cols=(4, 5, 6, 7, 8, 9, 10, 11, 12, 15),
    )
    set_widths(
        ws1,
        {1: 7, 2: 24, 3: 40, 4: 13, 5: 13, 6: 16, 7: 15, 8: 14, 9: 13, 10: 15, 11: 14, 12: 14, 13: 26, 14: 28, 15: 15, 16: 22},
    )

    # --- Sheet 2: Lich_su_3_mail ---
    ws_act = wb.create_sheet("Lich_su_3_mail")
    ws_act.merge_cells("A1:H1")
    ws_act["A1"] = "HOẠT ĐỘNG SỞ HỮU & CHỈNH SỬA GOOGLE SHEETS THEO 3 EMAIL CÁ NHÂN"
    ws_act["A1"].font = f_title
    ws_act["A1"].alignment = al_c
    ws_act.row_dimensions[1].height = 28
    hdr_act = ["STT", "Ngày (VN)", "Thời gian (VN)", "Email cá nhân", "Vai trò", "Xã / Phường", "Tên Google Sheet", "Tài khoản quét"]
    style_row(ws_act, 3, hdr_act, f_hdr, fl_hdr)
    ws_act.row_dimensions[3].height = 28
    for idx, ev in enumerate(activities, 1):
        style_row(
            ws_act,
            3 + idx,
            [
                idx,
                _fmt_date_vi(ev.date_vn),
                ev.timestamp_vn,
                ev.email,
                ev.role,
                ev.commune,
                ev.spreadsheet_name,
                ev.queried_account,
            ],
            f_data,
            fill=fl_blue if ev.role == "Chủ sở hữu" else None,
            left_cols=(4, 6, 7, 8),
            int_cols=(1,),
            text_cols=(2, 3),
        )
    set_widths(ws_act, {1: 7, 2: 13, 3: 18, 4: 28, 5: 22, 6: 24, 7: 40, 8: 28})

    def write_tab_sheet(ws, title_text: str, rows_data: list[ColoredTab], include_local_cols: bool = True):
        end_col = "H" if include_local_cols else "G"
        ws.merge_cells(f"A1:{end_col}1")
        ws["A1"] = title_text
        ws["A1"].font = f_title
        ws["A1"].alignment = al_c
        ws.row_dimensions[1].height = 28

        hdr = ["STT", "Xã / Phường", "Tên Google Sheet", "Tên tab / file", "Nhóm màu", "Mã HEX"]
        hdr.extend(["Mã file trên máy", "Trạng thái đối chiếu"] if include_local_cols else ["Khớp file trên máy"])
        style_row(ws, 3, hdr, f_hdr, fl_hdr)
        ws.row_dimensions[3].height = 28

        for idx, tb in enumerate(rows_data, 1):
            vals = [idx, tb.commune, tb.spreadsheet_name, tb.title, tb.color_group, tb.hex_code]
            if include_local_cols:
                vals.extend([tb.local_code or "-", tb.match_note])
            else:
                vals.append(f"Có ({tb.local_code})" if tb.matched_local else "Không")
            style_row(
                ws,
                3 + idx,
                vals,
                f_data,
                fill=color_fills.get(tb.color_group),
                left_cols=(2, 3, 4, 8) if include_local_cols else (2, 3, 4),
                int_cols=(1,),
                text_cols=(4, 7) if include_local_cols else (4,),
            )
        widths = {1: 7, 2: 24, 3: 38, 4: 28, 5: 14, 6: 12, 7: 18, 8: 34} if include_local_cols else {1: 7, 2: 24, 3: 38, 4: 28, 5: 14, 6: 12, 7: 22}
        set_widths(ws, widths)

    ws2 = wb.create_sheet("Chi_tiet_khop_may")
    write_tab_sheet(ws2, "DANH SÁCH TAB ĐỎ / XANH KHỚP VỚI HỒ SƠ TRÊN MÁY", [t for t in tabs if t.matched_local], include_local_cols=True)

    ws3 = wb.create_sheet("Toan_bo_Do_Xanh_Duong")
    write_tab_sheet(ws3, "TOÀN BỘ TAB MÀU ĐỎ VÀ XANH DƯƠNG TRÊN GOOGLE SHEETS", [t for t in tabs if t.color_group in ("Đỏ", "Xanh dương")], include_local_cols=True)

    ws4 = wb.create_sheet("Toan_bo_tab_Do_Xanh")
    write_tab_sheet(ws4, "TOÀN BỘ 100% TAB MÀU ĐỎ, XANH DƯƠNG, XANH LÁ TRÊN GOOGLE SHEETS", tabs, include_local_cols=False)

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_xlsx)


def export_markdown(
    out_md: Path,
    summaries: list[dict[str, Any]],
    tabs: list[ColoredTab],
    activities: list[UserActivityEvent],
    warnings: list[str],
    user_emails_list: list[str],
    accounts: list[str | None],
) -> None:
    acc_desc = ", ".join(a or "ngomanhhung6666@gmail.com (mặc định)" for a in accounts)
    lines: list[str] = [
        "# BÁO CÁO RÀ SOÁT CÁC TAB ĐỔI MÀU ĐỎ / XANH & HOẠT ĐỘNG 3 EMAIL TRÊN GOOGLE SHEETS",
        f"- Thời điểm quét: `{datetime.now().strftime('%d/%m/%Y %H:%M')}`",
        f"- 3 email cá nhân dùng thống kê: {', '.join(f'`{e}`' for e in user_emails_list)}",
        f"- Tài khoản `gsheets` đang kết nối khi quét: `{acc_desc}`",
        "- Định mức KPI rà soát / đối chiếu [2]: **80 file / ca 8h** (`6 phút/file` = `0,10h/file`).",
        "- Lưu ý: Google Sheets API không lưu lịch sử tên người bấm đổi màu từng tab lẻ, nhưng `list-revisions` và `owners` cho phép đối chiếu sở hữu & lượt chỉnh sửa cấp file của cả 3 email.",
        "",
        "## 1. Bảng tổng hợp theo Xã / Phường & Google Sheet",
        "| Xã / Phường | Google Sheet | Đỏ | Xanh dương | Xanh lá | Tổng Đỏ+Xanh | Khớp máy (Đỏ / XD / XL = Tổng) | Giờ KPI (Khớp máy / Toàn sheet) | Chủ sở hữu / Sửa (3 mail) |",
        "|---|---|---:|---:|---:|---:|---|---:|---|",
    ]
    for sm in summaries:
        m_str = f"{sm['match_red']} / {sm['match_blue']} / {sm['match_green']} = **{sm['match_total']}**"
        rev_parts = [f"{em} ({cnt})" for em, cnt in sm.get("user_rev_by_email", {}).items()]
        owner_parts = sm.get("owned_by_user", [])
        act_cell = []
        if owner_parts:
            act_cell.append("Owner: " + ", ".join(owner_parts))
        if rev_parts:
            dates_s = ", ".join(_fmt_date_vi(d) for d in sm.get("user_rev_dates", []))
            act_cell.append(f"Sửa: {', '.join(rev_parts)} [{dates_s}]")
        act_str = " ; ".join(act_cell) if act_cell else f"Owner khác ({', '.join(sm.get('owners', [])) or '?'})"
        lines.append(
            f"| {sm['commune']} | {sm['spreadsheet_name']} | {sm['red']} | {sm['blue']} | {sm['green']} | **{sm['total_colored']}** | {m_str} | {sm['match_total']*0.1:.2f}h / {sm['total_colored']*0.1:.2f}h | {act_str} |"
        )
    tot_r = sum(s["red"] for s in summaries)
    tot_b = sum(s["blue"] for s in summaries)
    tot_g = sum(s["green"] for s in summaries)
    tot_all = sum(s["total_colored"] for s in summaries)
    tot_mr = sum(s["match_red"] for s in summaries)
    tot_mb = sum(s["match_blue"] for s in summaries)
    tot_mg = sum(s["match_green"] for s in summaries)
    tot_m = sum(s["match_total"] for s in summaries)
    tot_revs = sum(s.get("user_rev_count", 0) for s in summaries)
    lines.append(
        f"| **TỔNG** | **{len(summaries)} sheets** | **{tot_r}** | **{tot_b}** | **{tot_g}** | **{tot_all}** | **{tot_mr} / {tot_mb} / {tot_mg} = {tot_m}** | **{tot_m*0.1:.2f}h / {tot_all*0.1:.2f}h** | **{tot_revs} lượt sửa** |"
    )

    lines.extend([
        "",
        "## 2. Hoạt động thống kê theo 3 email cá nhân",
        "| Email | Sheet sở hữu | Lượt sửa (Revisions) | Các ngày thao tác | Xã / Google Sheet liên quan |",
        "|---|---:|---:|---|---|",
    ])
    for em in user_emails_list:
        em_low = em.lower()
        owned_s = [s["spreadsheet_name"] for s in summaries if em_low in s.get("owned_by_user", [])]
        revs_s = [a for a in activities if a.email == em_low and a.role != "Chủ sở hữu"]
        dates_s = sorted({a.date_vn for a in revs_s if a.date_vn and a.date_vn != "-"})
        sheets_rel = sorted({f"{a.commune}: {a.spreadsheet_name}" for a in activities if a.email == em_low}, key=_nkey)
        lines.append(
            f"| `{em}` | {len(owned_s)} | {len(revs_s)} | {', '.join(_fmt_date_vi(d) for d in dates_s) or '-'} | {'; '.join(sheets_rel) or '-'} |"
        )

    if activities:
        lines.extend(["", "### Nhật ký sở hữu & chỉnh sửa (giờ Việt Nam UTC+7)"])
        for a in activities:
            d_disp = _fmt_date_vi(a.date_vn) if a.date_vn != "-" else "N/A"
            lines.append(f"- `{a.timestamp_vn}` (`{d_disp}`) | `{a.email}` | **{a.role}** | **{a.commune}** — {a.spreadsheet_name}")

    if warnings:
        lines.extend(["", "### Cảnh báo truy cập Google Sheet"])
        for w in warnings:
            lines.append(f"- {w}")

    lines.extend(["", "## 3. Danh sách đầy đủ 100% tên file theo Xã / Phường & Màu tab"])
    by_comm: dict[str, list[ColoredTab]] = defaultdict(list)
    for t in tabs:
        by_comm[t.commune].append(t)

    for comm in sorted(by_comm.keys(), key=_nkey):
        ctabs = by_comm[comm]
        lines.append(f"\n### {comm} ({len(ctabs)} tab Đỏ/Xanh)")
        for grp in ("Đỏ", "Xanh dương", "Xanh lá"):
            gtabs = [x for x in ctabs if x.color_group == grp]
            if not gtabs:
                continue
            matched = [x for x in gtabs if x.matched_local]
            lines.append(f"- **Màu {grp} ({len(gtabs)} tab | Khớp máy: {len(matched)}):**")
            if matched:
                m_list = ", ".join(f"`{x.title}`" if x.title == x.local_code else f"`{x.title}` (máy: `{x.local_code}`)" for x in matched)
                lines.append(f"  - *Khớp file trên máy ({len(matched)}):* {m_list}")
            all_list = ", ".join(f"`{x.title}`" for x in gtabs)
            lines.append(f"  - *Toàn bộ trên Sheet ({len(gtabs)}):* {all_list}")

    lines.extend(["", "## 4. Mẫu report nhanh (nhóm khớp hồ sơ trên máy & toàn bộ Đỏ + Xanh dương)"])
    lines.extend([
        "```text",
        "BÁO CÁO RÀ SOÁT TAB ĐỔI MÀU GOOGLE SHEET (Mục [2] - 80 file/8h)",
        f"- Tổng tab Đỏ + Xanh khớp hồ sơ trên máy: {tot_m} file ({tot_mr} Đỏ, {tot_mb} Xanh dương, {tot_mg} Xanh lá) -> {tot_m*0.1:.2f}h KPI",
    ])
    for comm in sorted(by_comm.keys(), key=_nkey):
        ctabs = by_comm[comm]
        m_tabs = [x for x in ctabs if x.matched_local]
        rb_tabs = [x for x in ctabs if x.color_group in ("Đỏ", "Xanh dương")]
        if not m_tabs and not rb_tabs:
            continue
        m_names = ", ".join(x.title for x in m_tabs[:25]) + (f" ... (+{len(m_tabs)-25})" if len(m_tabs) > 25 else "")
        lines.append(f"- {comm}: Khớp máy {len(m_tabs)} file ({len(m_tabs)*0.1:.2f}h) [{m_names}] | Tổng Đỏ+XD trên Sheet: {len(rb_tabs)} file")
    lines.append("```")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def export_summary_json(
    out_json: Path,
    user_emails_list: list[str],
    accounts: list[str | None],
    summaries: list[dict[str, Any]],
    activities: list[UserActivityEvent],
    warnings: list[str],
) -> None:
    by_date_comm: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for a in activities:
        if a.role != "Chủ sở hữu" and a.date_vn and a.date_vn != "-":
            by_date_comm[a.date_vn][a.commune].append(asdict(a))

    payload = {
        "generated_at": datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M"),
        "user_emails": user_emails_list,
        "queried_accounts": [a or "default" for a in accounts],
        "sheet_summaries": summaries,
        "user_activities": [asdict(a) for a in activities],
        "revisions_by_date_commune": {d: dict(cm) for d, cm in sorted(by_date_comm.items())},
        "warnings": warnings,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_copy_report(
    report_dir: Path,
    summaries: list[dict[str, Any]],
    tabs: list[ColoredTab],
    activities: list[UserActivityEvent],
    user_emails_list: list[str],
) -> Path:
    """Xuất `report/tong_hop_ra_soat_gsheet_do_xanh.md` với Mục 1 (chi tiết) và Mục 2 (text copy/paste)."""
    report_dir.mkdir(parents=True, exist_ok=True)
    by_comm: dict[str, list[ColoredTab]] = defaultdict(list)
    for t in tabs:
        by_comm[t.commune].append(t)

    tot_r = sum(s["red"] for s in summaries)
    tot_b = sum(s["blue"] for s in summaries)
    tot_g = sum(s["green"] for s in summaries)
    tot_all = sum(s["total_colored"] for s in summaries)
    tot_mr = sum(s["match_red"] for s in summaries)
    tot_mb = sum(s["match_blue"] for s in summaries)
    tot_mg = sum(s["match_green"] for s in summaries)
    tot_m = sum(s["match_total"] for s in summaries)

    lines: list[str] = [
        "# BÁO CÁO RÀ SOÁT TAB ĐỔI MÀU ĐỎ / XANH TRÊN GOOGLE SHEETS",
        f"- Thời điểm quét: `{datetime.now(VN_TZ).strftime('%d/%m/%Y %H:%M')}`",
        f"- 3 email đối chiếu: {', '.join(f'`{e}`' for e in user_emails_list)}",
        "",
        "## MỤC 1. BÁO CÁO CHI TIẾT",
        "",
        "### 1.1. Tổng hợp theo Xã / Phường & Google Sheet",
        "| Xã / Phường | Tên Google Sheet | Đỏ | Xanh dương | Xanh lá | Tổng Đỏ+Xanh | Khớp máy (Đỏ/XD/XL = Tổng) | Giờ KPI [2] (Khớp máy / Toàn sheet) |",
        "|---|---|---:|---:|---:|---:|---|---:|",
    ]
    for sm in summaries:
        m_str = f"{sm['match_red']}/{sm['match_blue']}/{sm['match_green']} = **{sm['match_total']}**"
        lines.append(
            f"| {sm['commune']} | {sm['spreadsheet_name']} | {sm['red']} | {sm['blue']} | {sm['green']} | **{sm['total_colored']}** | {m_str} | {sm['match_total']*0.1:.2f}h / {sm['total_colored']*0.1:.2f}h |"
        )
    lines.append(
        f"| **TỔNG** | **{len(summaries)} sheets** | **{tot_r}** | **{tot_b}** | **{tot_g}** | **{tot_all}** | **{tot_mr}/{tot_mb}/{tot_mg} = {tot_m}** | **{tot_m*0.1:.2f}h / {tot_all*0.1:.2f}h** |"
    )

    lines.extend([
        "",
        "### 1.2. Hoạt động theo 3 email cá nhân",
        "| Email | Sheet sở hữu | Lượt sửa | Ngày thao tác | Xã / Google Sheet liên quan |",
        "|---|---:|---:|---|---|",
    ])
    for em in user_emails_list:
        em_low = em.lower()
        owned_s = [s["spreadsheet_name"] for s in summaries if em_low in s.get("owned_by_user", [])]
        revs_s = [a for a in activities if a.email == em_low and a.role != "Chủ sở hữu"]
        dates_s = sorted({_fmt_date_vi(a.date_vn) for a in revs_s if a.date_vn and a.date_vn != "-"})
        rels = sorted({f"{a.commune}: {a.spreadsheet_name}" for a in activities if a.email == em_low}, key=_nkey)
        lines.append(f"| `{em}` | {len(owned_s)} | {len(revs_s)} | {', '.join(dates_s) or '-'} | {'; '.join(rels) or '-'} |")

    # Chuẩn bị Block A & Block B cho Mục 2
    lines.extend([
        "",
        "---",
        "",
        "## MỤC 2. MẪU TEXT COPY / PASTE (DÒ HỒ SƠ THEO TAB ĐỔI MÀU ĐỎ / XANH)",
        "",
        f"### Khối A — Tab Đỏ/Xanh khớp hồ sơ trên máy ({tot_m} file)",
        "```text",
        "Dò hồ sơ (Tab Đỏ/Xanh khớp hồ sơ trên máy)",
    ])
    for comm in sorted(by_comm.keys(), key=_nkey):
        matched = [x for x in by_comm[comm] if x.matched_local]
        if not matched:
            continue
        names = ", ".join(x.title.strip() for x in matched)
        lines.append("")
        lines.append(f"{short_commune(comm)}: {names}")
    lines.extend([
        "```",
        "",
        f"### Khối B — Toàn bộ tab màu Đỏ + Xanh dương trên Google Sheets ({tot_r + tot_b} tab)",
        "```text",
        "Dò hồ sơ (Toàn bộ tab Đỏ + Xanh dương trên Google Sheets)",
    ])
    for comm in sorted(by_comm.keys(), key=_nkey):
        rb = [x for x in by_comm[comm] if x.color_group in ("Đỏ", "Xanh dương")]
        if not rb:
            continue
        names = ", ".join(x.title.strip() for x in rb)
        lines.append("")
        lines.append(f"{short_commune(comm)}: {names}")
    lines.append("```")

    out_path = report_dir / "tong_hop_ra_soat_gsheet_do_xanh.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Thống kê tab tô màu Đỏ/Xanh trên Google Sheets Mục lục theo 3 email cá nhân.")
    ap.add_argument("--root", default=".", help="Thư mục gốc workspace")
    ap.add_argument("--out-dir", default="temp/bao_cao_kpi", help="Thư mục xuất báo cáo tổng hợp")
    ap.add_argument("--report-dir", default="report", help="Thư mục xuất bản report copy/paste")
    ap.add_argument("--emails", default=",".join(DEFAULT_USER_EMAILS), help="Danh sách email cá nhân phân tách bằng dấu phẩy")
    ap.add_argument("--accounts", default="", help="Danh sách AGY_ACCOUNT phân tách bằng dấu phẩy (để trống = tài khoản mặc định)")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out_dir) if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
    report_dir = (root / args.report_dir) if not Path(args.report_dir).is_absolute() else Path(args.report_dir)
    user_emails_list = [e.strip() for e in args.emails.split(",") if e.strip()]
    accounts: list[str | None] = [a.strip() for a in args.accounts.split(",") if a.strip()] or [None]

    summaries, tabs, activities, warnings = scan_colored_tabs(root, user_emails_list, accounts)
    out_xlsx = out_dir / "bao_cao_ra_soat_gsheet.xlsx"
    out_md = out_dir / "bao_cao_ra_soat_gsheet.md"
    out_json = out_dir / "gsheet_3emails_summary.json"
    export_excel(out_xlsx, summaries, tabs, activities)
    export_markdown(out_md, summaries, tabs, activities, warnings, user_emails_list, accounts)
    export_summary_json(out_json, user_emails_list, accounts, summaries, activities, warnings)
    out_copy = export_copy_report(report_dir, summaries, tabs, activities, user_emails_list)

    print("Đã xuất báo cáo tab Đỏ / Xanh & 3 email Google Sheets:")
    print(f"  - XLSX  : {out_xlsx}")
    print(f"  - MD    : {out_md}")
    print(f"  - JSON  : {out_json}")
    print(f"  - Report: {out_copy}")
    for sm in summaries:
        rev_str = ", ".join(f"{e}:{c}" for e, c in sm.get("user_rev_by_email", {}).items()) or "0"
        print(
            f"  [{sm['commune']}] {sm['spreadsheet_name']}: "
            f"Do={sm['red']}, XDuong={sm['blue']}, XLa={sm['green']} (Tong={sm['total_colored']}) | "
            f"KhopMay={sm['match_total']} | Revisions(3mail)={rev_str}"
        )
    if warnings:
        print("Cảnh báo:")
        for w in warnings:
            print(" ", w)


if __name__ == "__main__":
    main()
