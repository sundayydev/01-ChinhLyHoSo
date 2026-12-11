"""Kiểm tra quy tắc bôi đỏ (C: lệch năm, B: trùng/ngược số ký hiệu, F: sai thứ tự tờ số) và tô đỏ tab trên Google Sheets.

Hỗ trợ:
- Đọc dữ liệu trực tiếp qua `gsheets readonly` hoặc từ file dump `read-all --json` có sẵn.
- Chế độ `--dry-run` để kiểm tra trước khi ghi lên Google Sheets.
- Chế độ `--apply` để tô đỏ ô vi phạm (`#FF0000`) và tô đỏ màu tab (`#FF0000`) cho các tab có ô đỏ.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKIP_TAB_KEYWORDS = (
    "mẫu",
    "mau",
    "danh mục",
    "danh muc",
    "tiến độ",
    "tien do",
    "thống kê",
    "thong ke",
    "chú thích",
    "báo cáo",
    "bao_cao",
)

ATTACHMENT_TITLE_RE = re.compile(
    r"^(?:phụ\s*lục|bảng\s*kê|danh\s*sách|biểu\s*mẫu|biểu\s*thống\s*kê|kèm\s*theo)\b|\bkèm\s+theo\b",
    re.IGNORECASE,
)

# Match leading number (optionally with trailing letter like 25A) and optional slash suffix
DOC_NUM_RE = re.compile(r"^\s*0*(\d+)([a-zA-Z]?)(?:\s*(/.*))?$")
YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")
TITLE_YEAR_RE = re.compile(r"năm\s*[:\-]?\s*(19\d{2}|20\d{2})\b", re.IGNORECASE)
TO_SO_SINGLE_RE = re.compile(r"^\s*0*(\d+)([a-zA-Z]?)\s*$")
TO_SO_RANGE_RE = re.compile(r"^\s*0*(\d+)([a-zA-Z]?)\s*[-–—]\s*0*(\d+)([a-zA-Z]?)\s*$")

CIVIL_REGISTRY_PREFIXES = ("ks", "kt", "ht", "htub", "gks", "gkt")


def _gsheets_bin() -> str:
    return shutil.which("gsheets") or "gsheets"


def _run_gsheets(args: list[str], capture: bool = False) -> str:
    cmd = [_gsheets_bin(), *args]
    res = subprocess.run(cmd, text=True, encoding="utf-8", capture_output=capture, check=False)
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip() if capture else f"exit code {res.returncode}"
        raise RuntimeError(f"Lệnh {' '.join(cmd)} thất bại: {detail}")
    return res.stdout if capture else ""


def parse_read_all_dump(path: Path) -> dict[str, list[list[str]]]:
    """Parse output of `gsheets readonly read-all <id> --json` (UTF-8 or UTF-16)."""
    raw_bytes = path.read_bytes()
    if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        raw = raw_bytes.decode("utf-16")
    else:
        raw = raw_bytes.decode("utf-8-sig")
    parts = re.split(r"(?m)^--- (.+?) ---\r?\n", raw)
    tabs: dict[str, list[list[str]]] = {}
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        body = parts[i + 1].strip()
        if not body:
            tabs[name] = []
            continue
        tabs[name] = json.loads(body)
    return tabs


def load_spreadsheet_info(spreadsheet_id: str, info_path: Path | None = None) -> dict[str, Any]:
    if info_path is not None and info_path.exists():
        raw = info_path.read_text(encoding="utf-8-sig")
        return json.loads(raw[raw.index("{") :])
    raw = _run_gsheets(["readonly", "info", spreadsheet_id, "--json"], capture=True)
    return json.loads(raw[raw.index("{") :])


def is_skip_tab(title: str) -> bool:
    low = title.strip().casefold()
    return any(kw in low for kw in SKIP_TAB_KEYWORDS)


def normalize_so_for_dup(so_kh: str) -> str:
    compact = re.sub(r"\s+", "", so_kh).casefold()
    m = DOC_NUM_RE.match(compact)
    if m:
        num = int(m.group(1))
        letter = m.group(2)
        suffix = m.group(3) or ""
        return f"{num}{letter}{suffix}"
    return compact


def doc_series_key(so_kh: str) -> tuple[int, str] | None:
    """Return (numeric_value, series_group) for ordering check, or None if non-numeric."""
    compact = re.sub(r"\s+", "", so_kh).casefold()
    m = DOC_NUM_RE.match(compact)
    if not m:
        return None
    num = int(m.group(1))
    suffix = (m.group(3) or "").lstrip("/")
    if not suffix:
        return num, "NUM_OR_HT"
    # Extract doc type prefix before '-', '.', '_'
    first_tok = re.split(r"[-._/]", suffix)[0]
    if first_tok in CIVIL_REGISTRY_PREFIXES or suffix.startswith(("ks", "ht")):
        return num, "NUM_OR_HT"
    return num, first_tok or suffix


def parse_to_so(val: str) -> tuple[tuple[int, str], tuple[int, str], bool] | None:
    s = val.strip()
    if not s:
        return None
    m = TO_SO_SINGLE_RE.match(s)
    if m:
        p = (int(m.group(1)), m.group(2).lower())
        return p, p, False
    m = TO_SO_RANGE_RE.match(s)
    if m:
        p1 = (int(m.group(1)), m.group(2).lower())
        p2 = (int(m.group(3)), m.group(4).lower())
        return p1, p2, True
    return None


def find_backward_order_rows(items: list[tuple[int, int]]) -> set[int]:
    """Given [(row_1based, doc_num), ...] in sheet order, flag rows involved in backward inversions.

    Uses non-decreasing Longest Increasing Subsequence (LIS) to identify out-of-order elements cleanly:
    - Example [1, 2, 10, 3, 4] -> flags only row with 10 (not 3, 4).
    - Example [2, 1] -> flags BOTH rows (since 2-1 is a 2-element inversion).
    - Example [27, 28, 27, 28, 29] -> flags the out-of-order row(s).
    """
    n = len(items)
    if n < 2:
        return set()
    nums = [num for _, num in items]
    # Check if already non-decreasing
    if all(nums[i] <= nums[i + 1] for i in range(n - 1)):
        return set()

    # Standard O(n^2) LNDS (longest non-decreasing subsequence) with predecessor tracking
    dp = [1] * n
    prev = [-1] * n
    for i in range(n):
        for j in range(i):
            if nums[j] <= nums[i] and dp[j] + 1 >= dp[i]:
                dp[i] = dp[j] + 1
                prev[i] = j

    best_len = max(dp)
    best_end = max(range(n), key=lambda i: (dp[i], i))
    keep_idx: set[int] = set()
    cur = best_end
    while cur != -1:
        keep_idx.add(cur)
        cur = prev[cur]

    flagged: set[int] = set()
    # Special case: if an adjacent pair is strictly inverted (a > b) and neither is kept or only one is kept
    # Flag all elements not in LNDS; additionally if n == 2 and nums[0] > nums[1], flag both.
    if n == 2 and nums[0] > nums[1]:
        return {items[0][0], items[1][0]}

    for i in range(n):
        if i not in keep_idx:
            flagged.add(items[i][0])
            # If this is a 2-element local swap (e.g. ..., 10, 12, 11, 13, ...),
            # also check whether the immediately adjacent element that caused the swap should be flagged.
            # Keep it clean: flag the exact displaced element(s) outside LNDS.
    return flagged


def evaluate_tab(
    tab_name: str,
    rows: list[list[str]],
    flag_empty_c: bool = True,
    flag_empty_f: bool = True,
) -> dict[str, Any]:
    """Evaluate a single tab and return red cells (1-based row numbers) and detailed reasons."""
    if not rows:
        return {"tab": tab_name, "data_rows": 0, "b_red": [], "c_red": [], "f_red": [], "reasons": []}

    # Locate header row
    header_idx = 3
    for idx, r in enumerate(rows[:10]):
        if r and str(r[0]).strip().upper() == "STT":
            header_idx = idx
            break

    # Extract title year if present
    title_year: str | None = None
    for r in rows[:header_idx]:
        for cell in r:
            m = TITLE_YEAR_RE.search(str(cell))
            if m:
                title_year = m.group(1)

    # Collect non-empty data rows (1-based sheet row index)
    data_rows: list[tuple[int, list[str]]] = []
    for idx in range(header_idx + 1, len(rows)):
        r = rows[idx]
        if not any(str(c).strip() for c in r[1:7]):
            continue
        data_rows.append((idx + 1, r))

    if not data_rows:
        return {"tab": tab_name, "data_rows": 0, "b_red": [], "c_red": [], "f_red": [], "reasons": []}

    # Determine dominant / target year for Column C
    years_found: list[str] = []
    for _, r in data_rows:
        c_val = str(r[2]).strip() if len(r) > 2 else ""
        ym = YEAR_RE.findall(c_val)
        if ym:
            years_found.append(ym[-1])

    target_year: str | None = None
    if years_found:
        counts = Counter(years_found)
        top_year, _ = counts.most_common(1)[0]
        if title_year and title_year in counts:
            # Prefer title_year only if it's actually the majority (or >= 50%), else top_year
            target_year = title_year if counts[title_year] * 2 >= len(years_found) else top_year
        else:
            target_year = top_year
    elif title_year:
        target_year = title_year

    b_red: set[int] = set()
    c_red: set[int] = set()
    f_red: set[int] = set()
    reasons: list[dict[str, Any]] = []

    # --- Column C: Not the same year (or empty/missing year) ---
    for rnum, r in data_rows:
        c_val = str(r[2]).strip() if len(r) > 2 else ""
        if not c_val:
            if flag_empty_c:
                c_red.add(rnum)
                reasons.append({"row": rnum, "col": "C", "code": "C_EMPTY", "val": c_val, "msg": "Trống ngày tháng"})
            continue
        ym = YEAR_RE.findall(c_val)
        if not ym:
            c_red.add(rnum)
            reasons.append({"row": rnum, "col": "C", "code": "C_NO_YEAR", "val": c_val, "msg": "Không có năm hợp lệ"})
        elif target_year and ym[-1] != target_year:
            c_red.add(rnum)
            reasons.append(
                {
                    "row": rnum,
                    "col": "C",
                    "code": "C_DIFF_YEAR",
                    "val": c_val,
                    "msg": f"Lệch năm ({ym[-1]} != {target_year})",
                }
            )

    # --- Column B: Duplicate Số, ký hiệu & Backward order vs row/Tờ số ---
    dup_groups: dict[str, list[tuple[int, str]]] = {}
    series_items: dict[str, list[tuple[int, int, str]]] = {}

    for rnum, r in data_rows:
        b_val = str(r[1]).strip() if len(r) > 1 else ""
        d_val = str(r[3]).strip() if len(r) > 3 else ""
        is_att = bool(ATTACHMENT_TITLE_RE.search(d_val))
        if not b_val or is_att:
            continue
        # Skip incomplete leading slash like "/BB-UBND" from duplicate grouping?
        # Wait: "/BB-UBND" is a missing number, not a true duplicate number; flag incomplete separately or skip dup
        if b_val.startswith("/"):
            continue
        norm = normalize_so_for_dup(b_val)
        dup_groups.setdefault(norm, []).append((rnum, b_val))

        parsed_series = doc_series_key(b_val)
        if parsed_series is not None:
            num, series = parsed_series
            series_items.setdefault(series, []).append((rnum, num, b_val))

    for norm_key, occurrences in dup_groups.items():
        if len(occurrences) > 1:
            rows_str = ",".join(str(rn) for rn, _ in occurrences)
            for rn, raw_b in occurrences:
                b_red.add(rn)
                reasons.append(
                    {
                        "row": rn,
                        "col": "B",
                        "code": "B_DUP",
                        "val": raw_b,
                        "msg": f"Trùng số ký hiệu ({raw_b}) tại các dòng [{rows_str}]",
                    }
                )

    for series, items in series_items.items():
        bad_rows = find_backward_order_rows([(rn, num) for rn, num, _ in items])
        if bad_rows:
            item_map = {rn: (num, raw_b) for rn, num, raw_b in items}
            for rn in sorted(bad_rows):
                num, raw_b = item_map[rn]
                b_red.add(rn)
                reasons.append(
                    {
                        "row": rn,
                        "col": "B",
                        "code": "B_ORDER",
                        "val": raw_b,
                        "msg": f"Số ký hiệu ngược thứ tự trong nhóm {series} ({raw_b})",
                    }
                )

    # --- Column F: Tờ số/ Trang số ordering, overlap, inverted range, empty ---
    valid_f_items: list[tuple[int, str, tuple[int, str], tuple[int, str]]] = []
    for rnum, r in data_rows:
        f_val = str(r[5]).strip() if len(r) > 5 else ""
        if not f_val:
            if flag_empty_f:
                f_red.add(rnum)
                reasons.append({"row": rnum, "col": "F", "code": "F_EMPTY", "val": f_val, "msg": "Trống tờ số"})
            continue

        p = parse_to_so(f_val)
        if p is None:
            f_red.add(rnum)
            reasons.append({"row": rnum, "col": "F", "code": "F_FORMAT", "val": f_val, "msg": f"Sai định dạng tờ số ({f_val})"})
            continue

        t_start, t_end, has_range = p
        if t_start[0] <= 0 or t_end[0] <= 0:
            f_red.add(rnum)
            reasons.append({"row": rnum, "col": "F", "code": "F_INVALID", "val": f_val, "msg": f"Tờ số <= 0 ({f_val})"})
            continue
        if has_range and t_end <= t_start:
            f_red.add(rnum)
            reasons.append({"row": rnum, "col": "F", "code": "F_INVERTED", "val": f_val, "msg": f"Khoảng tờ số ngược ({f_val})"})
            continue

        valid_f_items.append((rnum, f_val, t_start, t_end))

    # Find longest strictly non-overlapping increasing chain of F ranges: t_end[j] < t_start[i]
    m_f = len(valid_f_items)
    if m_f >= 2:
        dp = [1] * m_f
        prev = [-1] * m_f
        for i in range(m_f):
            _, _, si, _ = valid_f_items[i]
            for j in range(i):
                _, _, _, ej = valid_f_items[j]
                if ej < si and dp[j] + 1 >= dp[i]:
                    dp[i] = dp[j] + 1
                    prev[i] = j
        best_end = max(range(m_f), key=lambda i: (dp[i], i))
        keep_f: set[int] = set()
        cur = best_end
        while cur != -1:
            keep_f.add(cur)
            cur = prev[cur]
        for i in range(m_f):
            if i not in keep_f:
                rnum, f_val, _, _ = valid_f_items[i]
                f_red.add(rnum)
                reasons.append(
                    {
                        "row": rnum,
                        "col": "F",
                        "code": "F_ORDER_OR_OVERLAP",
                        "val": f_val,
                        "msg": f"Tờ số sai thứ tự / trùng / chồng ({f_val})",
                    }
                )

    return {
        "tab": tab_name,
        "target_year": target_year,
        "data_rows": len(data_rows),
        "b_red": sorted(b_red),
        "c_red": sorted(c_red),
        "f_red": sorted(f_red),
        "reasons": reasons,
    }


def build_raw_batch_requests(
    sheet_id_map: dict[str, int],
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    red = {"red": 1.0, "green": 0.0, "blue": 0.0}
    col_map = {"b_red": 1, "c_red": 2, "f_red": 5}
    requests: list[dict[str, Any]] = []

    for res in results:
        tab = res["tab"]
        has_red = bool(res["b_red"] or res["c_red"] or res["f_red"])
        if not has_red:
            continue
        sheet_id = sheet_id_map.get(tab)
        if sheet_id is None:
            continue

        # Highlight violating cells in B, C, F
        for key, col_idx in col_map.items():
            for r_1based in res[key]:
                requests.append(
                    {
                        "repeatCell": {
                            "range": {
                                "sheetId": sheet_id,
                                "startRowIndex": r_1based - 1,
                                "endRowIndex": r_1based,
                                "startColumnIndex": col_idx,
                                "endColumnIndex": col_idx + 1,
                            },
                            "cell": {
                                "userEnteredFormat": {
                                    "backgroundColor": red,
                                }
                            },
                            "fields": "userEnteredFormat.backgroundColor",
                        }
                    }
                )

        # Color the tab itself red
        requests.append(
            {
                "updateSheetProperties": {
                    "properties": {
                        "sheetId": sheet_id,
                        "tabColorStyle": {"rgbColor": red},
                    },
                    "fields": "tabColorStyle",
                }
            }
        )

    return requests


def apply_requests_in_chunks(spreadsheet_id: str, requests: list[dict[str, Any]], chunk_size: int = 300) -> int:
    """Send raw-batch requests in chunks to avoid payload size limits."""
    total_batches = 0
    for i in range(0, len(requests), chunk_size):
        chunk = requests[i : i + chunk_size]
        payload = {"requests": chunk}
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tf:
            json.dump(payload, tf, ensure_ascii=False)
            tmp_path = Path(tf.name)
        try:
            _run_gsheets(["mutate", "raw-batch", spreadsheet_id, "-f", str(tmp_path)])
            total_batches += 1
        finally:
            tmp_path.unlink(missing_ok=True)
    return total_batches


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra quy tắc bôi đỏ B/C/F và tô đỏ tab trên Google Sheets.")
    parser.add_argument("spreadsheet_id", help="Google Spreadsheet ID")
    parser.add_argument("--dump-file", type=Path, default=None, help="File dump từ `gsheets readonly read-all --json`")
    parser.add_argument("--info-file", type=Path, default=None, help="File dump từ `gsheets readonly info --json`")
    parser.add_argument("--report-out", type=Path, default=None, help="Đường dẫn xuất báo cáo JSON")
    parser.add_argument("--apply", action="store_true", help="Thực thi tô đỏ ô lỗi và tô đỏ tab lên Google Sheets")
    parser.add_argument("--no-empty-c", action="store_true", help="Không bôi đỏ ô C trống")
    parser.add_argument("--no-empty-f", action="store_true", help="Không bôi đỏ ô F trống")
    args = parser.parse_args()

    info = load_spreadsheet_info(args.spreadsheet_id, args.info_file)
    title = info.get("properties", {}).get("title", args.spreadsheet_id)
    sheet_id_map: dict[str, int] = {}
    existing_colors: dict[str, str] = {}
    for s in info.get("sheets", []):
        props = s.get("properties", {})
        t = props.get("title", "")
        sheet_id_map[t] = int(props.get("sheetId", 0))
        tc = props.get("tabColor") or props.get("tabColorStyle", {}).get("rgbColor") or {}
        if tc.get("red", 0) > 0.8 and tc.get("green", 0) < 0.2:
            existing_colors[t] = "red"
        elif tc.get("green", 0) > 0.8 and tc.get("red", 0) < 0.2:
            existing_colors[t] = "green"
        else:
            existing_colors[t] = "none"

    if args.dump_file is not None and args.dump_file.exists():
        tabs = parse_read_all_dump(args.dump_file)
    else:
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tf:
            tmp_dump = Path(tf.name)
        try:
            out = _run_gsheets(["readonly", "read-all", args.spreadsheet_id, "--json"], capture=True)
            tmp_dump.write_text(out, encoding="utf-8")
            tabs = parse_read_all_dump(tmp_dump)
        finally:
            tmp_dump.unlink(missing_ok=True)

    results: list[dict[str, Any]] = []
    for tab_name, rows in tabs.items():
        if is_skip_tab(tab_name):
            continue
        res = evaluate_tab(
            tab_name,
            rows,
            flag_empty_c=not args.no_empty_c,
            flag_empty_f=not args.no_empty_f,
        )
        res["existing_tab_color"] = existing_colors.get(tab_name, "none")
        results.append(res)

    red_tabs = [r for r in results if r["b_red"] or r["c_red"] or r["f_red"]]
    code_counts = Counter(reason["code"] for r in red_tabs for reason in r["reasons"])

    print(f"=== {title} ===")
    print(f"Tổng tab dữ liệu đã kiểm tra: {len(results)}")
    print(f"Số tab có lỗi (sẽ tô đỏ tab): {len(red_tabs)}")
    print(f"  - Tổng ô B đỏ: {sum(len(r['b_red']) for r in red_tabs)}")
    print(f"  - Tổng ô C đỏ: {sum(len(r['c_red']) for r in red_tabs)}")
    print(f"  - Tổng ô F đỏ: {sum(len(r['f_red']) for r in red_tabs)}")
    print(f"Chi tiết mã lỗi: {dict(code_counts)}")

    if args.report_out is not None:
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(
            json.dumps(
                {
                    "spreadsheet_id": args.spreadsheet_id,
                    "title": title,
                    "total_checked_tabs": len(results),
                    "red_tab_count": len(red_tabs),
                    "code_counts": dict(code_counts),
                    "red_tabs": red_tabs,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Đã lưu báo cáo: {args.report_out}")

    if args.apply:
        reqs = build_raw_batch_requests(sheet_id_map, results)
        print(f"Đang gửi {len(reqs)} thao tác tô đỏ lên Google Sheets...")
        batches = apply_requests_in_chunks(args.spreadsheet_id, reqs, chunk_size=300)
        print(f"Hoàn tất! Đã gửi {batches} batch ({len(reqs)} requests) cho {len(red_tabs)} tab đỏ.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
