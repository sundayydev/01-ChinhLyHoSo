"""Merge extracted chunk JSONs, run deterministic cross-check auto-audit,
and generate Google-Sheets-compliant Excel (.xlsx) matching sheet 01-01.
"""

from __future__ import annotations

import argparse
from collections import Counter
import datetime
import json
import os
from pathlib import Path
import re
import sys

import openpyxl

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from openpyxl.styles import PatternFill
from format_output_excel import (  # noqa: E402
    ALIGN_CENTER_WRAP,
    CELL_BORDER,
    FONT_BOLD_15,
    FONT_DATA_15,
    HEADERS_7,
    RED_FILL,
    apply_sheet_layout,
    check_xlsx_for_gsheet,
    clean_text,
    normalize_date_text,
    sanitize_sheet_title,
    write_title_header,
)

VALID_DATE_RE = re.compile(r"^(\d{2}/\d{2}/\d{4}|\d{2}/\d{4}|\d{4})$")
DOC_NUM_SPLIT_RE = re.compile(r"^\s*(\d+)\s*(/.*)$")
DOC_NUM_PARTS_RE = re.compile(r"^(\d+)([a-z]*)(?:/(\d{1,2}))?(/.*)?$")
TO_SO_SINGLE_RE = re.compile(r"^\s*(\d+)\s*$")
TO_SO_RANGE_RE = re.compile(r"^\s*(\d+)\s*[-–—]\s*(\d+)\s*$")
VV_START_RE = re.compile(r"(?i)^v/v\b\.?\s*")
VV_MID_RE = re.compile(r"(?i)\bv/v\b\.?")
KHAI_SINH_LAI_RE = re.compile(r"(?i)^(?:tờ\s+khai|về\s+việc)\s+đăng\s+ký\s+lại\s+(?:giấy\s+)?khai\s+sinh\b")
KHAI_SINH_QUA_HAN_RE = re.compile(r"(?i)^(?:tờ\s+khai|về\s+việc)\s+đăng\s+ký\s+(?:quá\s+hạn\s+(?:giấy\s+)?khai\s+sinh|(?:giấy\s+)?khai\s+sinh\s+quá\s+hạn)\b")
TO_KHAI_KHAI_SINH_RE = re.compile(r"(?i)^(?:tờ\s+khai\s+đăng\s+ký\s+(?:giấy\s+)?|về\s+việc\s+đăng\s+ký\s+giấy\s+)khai\s+sinh\b")
TO_KHAI_KET_HON_RE = re.compile(r"(?i)^tờ\s+khai\s+đăng\s+ký\s+kết\s+hôn\b")
PERSON_PARCEL_HINT_RE = re.compile(
    r"(?i)(ông\s|bà\s|hộ\s|cá nhân|thửa đất|tờ bản đồ|trợ cấp|mai táng|xử phạt|"
    r"khai sinh|khai tử|kết hôn|bồi thường|chuyển mục đích|cấp giấy|giám hộ|"
    r"nhân khẩu|công dân|đơn của|đơn kiến nghị)"
)
PARCEL_DISAMBIG_RE = re.compile(r"(?i)(thửa\s*(đất\s*)?số|tờ\s*bản\s*đồ)")
HO_TICH_RE = re.compile(
    r"(?i)(khai\s+sinh|kết\s+hôn|khai\s+tử|hộ\s+tịch|/ht[-.]?tp\b|/ht\b|"
    r"giám\s+hộ|nuôi\s+con\s+nuôi|thay\s+đổi\s+hộ\s+tịch|cải\s+chính\s+hộ\s+tịch)"
)


def is_ho_tich_dossier(rows: list[dict[str, object]]) -> bool:
    """Return True when >= 50% of rows indicate Tư pháp - Hộ tịch records."""
    if not rows:
        return False
    hits = 0
    for row in rows:
        combined = " ".join(
            str(row.get(k) or "") for k in ("so_ky_hieu", "trich_yeu", "ghi_chu")
        )
        if HO_TICH_RE.search(combined):
            hits += 1
    return (hits / len(rows)) >= 0.5
ATTACHMENT_TITLE_RE = re.compile(r"(?i)(kèm\s+theo|bảng\s+kê\s+số|phụ\s+lục\s+số|danh\s+sách\b.*kèm\s+theo)")
ORG_AUTHOR_RE = re.compile(
    r"\b(?:"
    r"ubnd|ủy\s*ban|uỷ\s*ban|hđnd|hội\s*đồng|ban|phòng|sở|bộ|cục|chi\s*cục|tổng\s*cục|"
    r"công\s*an|đảng|đoàn|chi\s*bộ|mặt\s*trận|mttq|ubmttq|hội|liên\s*đoàn|tổng\s*liên\s*đoàn|"
    r"văn\s*phòng|thanh\s*tra|tòa\s*án|toà\s*án|viện\s*kiểm\s*sát|thi\s*hành\s*án|"
    r"trạm|trường|trung\s*tâm|bệnh\s*viện|viện|nhà\s*hộ\s*sinh|phòng\s*khám|"
    r"công\s*ty|cty|doanh\s*nghiệp|hợp\s*tác\s*xã|htx|tập\s*đoàn|ngân\s*hàng|kho\s*bạc|"
    r"bch|chỉ\s*huy|quân\s*sự|cơ\s*quan|đơn\s*vị|tổ\s*công\s*tác|tổ\s*dân\s*phố|tổ\s*nhân\s*dân|"
    r"khu\s*phố|ấp|thôn|bản|buôn|xã|phường|thị\s*trấn|huyện|quận|thị\s*xã|thành\s*phố|tp\.?|tỉnh|"
    r"bưu\s*điện|điện\s*lực|bảo\s*hiểm|bhxh|thuế|chi\s*nhánh|công\s*đoàn|tư\s*pháp|đại\s*sứ\s*quán|lãnh\s*sự\s*quán"
    r")\b",
    flags=re.IGNORECASE,
)

ARRAY_ROW_KEYS = (
    "page",
    "so_ky_hieu",
    "ngay_thang",
    "trich_yeu",
    "tac_gia",
    "to_so",
    "ghi_chu",
    "mshskt",
    "review_reason",
)

EXCLUDED_JSON_NAMES = {
    "audit_flags.json",
    "manifest.json",
    "ocr_index.json",
    "merged.json",
}


def infer_temp_root(input_path: Path) -> Path:
    """Return the temp/<ten_ho_so> directory containing input_path."""
    if input_path.is_dir():
        return input_path.parent if input_path.name.lower() == "chunks" else input_path
    parent = input_path.parent
    return parent.parent if parent.name.lower() == "chunks" else parent


def coerce_row_dict(item: object) -> dict[str, object] | None:
    """Convert either a dict row or a compact positional array row into a normalized dict."""
    if isinstance(item, dict):
        return item
    if isinstance(item, list):
        row: dict[str, object] = {}
        for idx, key in enumerate(ARRAY_ROW_KEYS):
            if idx < len(item):
                row[key] = item[idx]
        raw_reason = row.get("review_reason")
        if raw_reason is True:
            row["needs_review"] = True
            row["review_reason"] = None
        elif clean_text(raw_reason) is not None:
            row["needs_review"] = True
        else:
            row["needs_review"] = False
            row["review_reason"] = None
        return row
    return None


def _append_payload_rows(
    payload: object,
    meta: dict[str, object],
    raw_rows: list[dict[str, object]],
    src_label: str,
) -> None:
    """Extract metadata and dict/array rows from a parsed JSON payload."""
    if isinstance(payload, dict):
        for key in ("so_ho_so", "nam"):
            if payload.get(key) and not meta.get(key):
                meta[key] = payload[key]
        items = payload.get("rows", [])
    elif isinstance(payload, list):
        items = payload
    else:
        raise ValueError(f"Định dạng JSON không hợp lệ trong {src_label}")

    for item in items:
        coerced = coerce_row_dict(item)
        if coerced is not None:
            raw_rows.append(coerced)


def load_input_payload(input_path: Path) -> tuple[dict[str, object], list[dict[str, object]], list[str]]:
    """Load rows from a chunks directory or a single JSON file."""
    meta: dict[str, object] = {}
    raw_rows: list[dict[str, object]] = []
    sources: list[str] = []

    if input_path.is_dir():
        chunk_files = sorted(input_path.glob("chunk_*.json"))
        if not chunk_files:
            chunk_files = sorted(
                p for p in input_path.glob("*.json") if p.name.lower() not in EXCLUDED_JSON_NAMES
            )
        if not chunk_files:
            raise FileNotFoundError(f"Không tìm thấy file JSON nào trong thư mục: {input_path}")
        for jf in chunk_files:
            sources.append(str(jf))
            payload = json.loads(jf.read_text(encoding="utf-8"))
            _append_payload_rows(payload, meta, raw_rows, str(jf))
    elif input_path.is_file():
        sources.append(str(input_path))
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        _append_payload_rows(payload, meta, raw_rows, str(input_path))
    else:
        raise FileNotFoundError(f"Không tìm thấy đường dẫn đầu vào: {input_path}")

    return meta, raw_rows, sources


def parse_page_num(val: object) -> int | None:
    """Extract an integer starting page number from row['page'] or fallback."""
    if isinstance(val, int) and not isinstance(val, bool):
        return val
    if isinstance(val, float) and val.is_integer():
        return int(val)
    if isinstance(val, str):
        m = re.match(r"^\s*(\d+)", val)
        if m:
            return int(m.group(1))
    return None


def normalize_vv(text: str | None) -> tuple[str | None, bool]:
    """Expand standalone V/v abbreviation into 'Về việc' / 'về việc'."""
    if not text:
        return text, False
    updated = VV_START_RE.sub("Về việc ", text)
    updated = VV_MID_RE.sub("về việc", updated)
    updated = re.sub(r"\s+", " ", updated).strip()
    return updated, (updated != text)


def normalize_to_khai_khai_sinh(text: str | None) -> tuple[str | None, bool]:
    """Normalize birth-registration titles (3 standard formats) and 'Tờ khai đăng ký kết hôn ...'."""
    if not text:
        return text, False
    if KHAI_SINH_LAI_RE.match(text):
        updated = KHAI_SINH_LAI_RE.sub("Về việc đăng ký lại khai sinh", text, count=1)
    elif KHAI_SINH_QUA_HAN_RE.match(text):
        updated = KHAI_SINH_QUA_HAN_RE.sub("Về việc đăng ký quá hạn khai sinh", text, count=1)
    elif TO_KHAI_KHAI_SINH_RE.match(text):
        updated = TO_KHAI_KHAI_SINH_RE.sub("Về việc đăng ký khai sinh", text, count=1)
    elif TO_KHAI_KET_HON_RE.match(text):
        updated = TO_KHAI_KET_HON_RE.sub("Về việc đăng ký kết hôn", text, count=1)
    else:
        return text, False
    updated = re.sub(r"\s+", " ", updated).strip()
    return updated, (updated != text)


def normalize_rows(
    raw_rows: list[dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    """Normalize rows, drop empty rows, track auto-fixes and pre-sanitization formula prefixes."""
    normalized: list[dict[str, object]] = []
    auto_fixes: list[dict[str, object]] = []
    formula_hits: list[dict[str, object]] = []

    fields = ("so_ky_hieu", "ngay_thang", "trich_yeu", "tac_gia", "to_so", "ghi_chu", "mshskt")

    for raw in raw_rows:
        page = parse_page_num(raw.get("page"))
        cleaned: dict[str, object] = {}
        for f in fields:
            val = clean_text(raw.get(f))
            if val is not None:
                val = re.sub(r"[ \t]+", " ", val).strip()
            cleaned[f] = val

        # Drop completely empty rows
        if all(cleaned[f] is None for f in fields):
            continue

        row_idx = len(normalized) + 1
        # Check formula prefixes before sanitizing
        for f in fields:
            v = cleaned[f]
            if isinstance(v, str) and v.startswith(("=", "+", "-", "@")):
                formula_hits.append(
                    {
                        "row_index": row_idx,
                        "page": page,
                        "field": f,
                        "value": v,
                    }
                )
                stripped = v.lstrip("=+-@ ").strip()
                cleaned[f] = stripped if stripped else None

        # Normalize date
        orig_date = cleaned["ngay_thang"]
        norm_date = normalize_date_text(orig_date)
        if norm_date != orig_date:
            auto_fixes.append(
                {
                    "row_index": row_idx,
                    "page": page,
                    "field": "ngay_thang",
                    "before": orig_date,
                    "after": norm_date,
                }
            )
        cleaned["ngay_thang"] = norm_date

        # Expand V/v abbreviation
        orig_title = cleaned["trich_yeu"]
        norm_title, title_changed = normalize_vv(orig_title if isinstance(orig_title, str) else None)
        if title_changed:
            auto_fixes.append(
                {
                    "row_index": row_idx,
                    "page": page,
                    "field": "trich_yeu",
                    "before": orig_title,
                    "after": norm_title,
                }
            )
            cleaned["trich_yeu"] = norm_title

        # Normalize birth-registration titles into the 3 standard formats
        orig_title_tk = cleaned["trich_yeu"]
        norm_title_tk, tk_changed = normalize_to_khai_khai_sinh(
            orig_title_tk if isinstance(orig_title_tk, str) else None,
        )
        if tk_changed:
            auto_fixes.append(
                {
                    "row_index": row_idx,
                    "page": page,
                    "field": "trich_yeu",
                    "before": orig_title_tk,
                    "after": norm_title_tk,
                }
            )
            cleaned["trich_yeu"] = norm_title_tk

        # Normalize to_so dash spacing (e.g. "24 – 28" -> "24-28")
        if isinstance(cleaned["to_so"], str):
            m_range = TO_SO_RANGE_RE.fullmatch(cleaned["to_so"])
            if m_range:
                cleaned["to_so"] = f"{m_range.group(1)}-{m_range.group(2)}"

        entry: dict[str, object] = {
            "stt": row_idx,
            "page": page,
            "so_ky_hieu": cleaned["so_ky_hieu"],
            "ngay_thang": cleaned["ngay_thang"],
            "trich_yeu": cleaned["trich_yeu"],
            "tac_gia": cleaned["tac_gia"],
            "to_so": cleaned["to_so"],
            "ghi_chu": cleaned["ghi_chu"],
            "mshskt": cleaned["mshskt"],
            "needs_review": bool(raw.get("needs_review", False)),
            "review_reason": clean_text(raw.get("review_reason")),
        }
        if raw.get("to_so_fixed"):
            entry["to_so_fixed"] = True
        for red_key in ("b_red", "c_red", "f_red"):
            if red_key in raw and raw.get(red_key) is not None:
                entry[red_key] = bool(raw.get(red_key))
        normalized.append(entry)

    expand_default_to_so_ranges(normalized, auto_fixes)
    return normalized, auto_fixes, formula_hits


def parse_to_so_value(val: object) -> tuple[int, int, bool] | None:
    """Parse to_so into (start, end, is_explicit_range) or return None if unparseable."""
    if not isinstance(val, str):
        return None
    s = val.strip()
    m_single = TO_SO_SINGLE_RE.fullmatch(s)
    if m_single:
        n = int(m_single.group(1))
        return n, n, False
    m_range = TO_SO_RANGE_RE.fullmatch(s)
    if m_range:
        return int(m_range.group(1)), int(m_range.group(2)), True
    return None


def expand_default_to_so_ranges(
    rows: list[dict[str, object]],
    auto_fixes: list[dict[str, object]],
) -> None:
    """Expand single-page to_so A into A-(B-1) when next row starts at B > A + 1 (unless B is an upward spike)."""
    for idx in range(len(rows) - 1):
        row = rows[idx]
        if row.get("to_so_fixed"):
            continue
        cur_parsed = parse_to_so_value(row.get("to_so"))
        if cur_parsed is None or cur_parsed[2]:
            continue
        a_start = cur_parsed[0]
        if a_start <= 0:
            continue

        next_parsed = parse_to_so_value(rows[idx + 1].get("to_so"))
        if next_parsed is None:
            continue
        b_start = next_parsed[0]
        if b_start <= a_start + 1:
            continue

        c_start: int | None = None
        for k in range(idx + 2, len(rows)):
            k_parsed = parse_to_so_value(rows[k].get("to_so"))
            if k_parsed is not None:
                c_start = k_parsed[0]
                break

        is_upward_spike = c_start is not None and a_start < c_start < b_start
        if is_upward_spike:
            continue

        old_val = row["to_so"]
        new_val = f"{a_start}-{b_start - 1}"
        row["to_so"] = new_val
        auto_fixes.append(
            {
                "row_index": row["stt"],
                "page": row["page"],
                "field": "to_so",
                "before": old_val,
                "after": new_val,
            }
        )


def _normalize_so_for_dup(so_kh: str) -> str:
    """Normalize Số, ký hiệu for duplicate comparison (e.g. 01/QĐ -> 1/qđ, 05 -> 5)."""
    compact = re.sub(r"\s+", "", so_kh).casefold()
    m = re.match(r"^(\d+)([a-z]*)(/.*)?$", compact)
    if m:
        return f"{int(m.group(1))}{m.group(2) or ''}{m.group(3) or ''}"
    return compact


def _parse_doc_num_parts(
    so_kh: str,
    seen_plain_nums: set[int] | None = None,
) -> tuple[int, str, str] | None:
    """Parse Số, ký hiệu into (main_num, sub_part, normalized_suffix)."""
    compact = re.sub(r"\s+", "", so_kh).casefold()
    m = DOC_NUM_PARTS_RE.fullmatch(compact)
    if not m:
        return None
    num_val = int(m.group(1))
    letter_sub = m.group(2) or ""
    slash_sub = m.group(3)
    rest = m.group(4) or ""
    if slash_sub is not None and not rest and not letter_sub:
        if seen_plain_nums and num_val in seen_plain_nums:
            return num_val, f"/{slash_sub}", ""
        return num_val, "", f"/{slash_sub}"
    sub_part = f"{letter_sub}/{slash_sub}" if slash_sub is not None else letter_sub
    return num_val, sub_part, rest


def _is_valid_sub_increment(prev_sub: str, cur_sub: str) -> bool:
    """Return True when cur_sub is a strictly advancing sub-number of the same main number."""
    if not cur_sub or cur_sub == prev_sub:
        return False
    if not prev_sub:
        return True
    if prev_sub.isalpha() and cur_sub.isalpha():
        return cur_sub > prev_sub
    if prev_sub.startswith("/") and cur_sub.startswith("/"):
        p_tail, c_tail = prev_sub[1:], cur_sub[1:]
        if p_tail.isdigit() and c_tail.isdigit():
            return int(c_tail) > int(p_tail)
    return cur_sub > prev_sub


def _is_incomplete_so_ky_hieu(so_kh: str) -> bool:
    """Return True when Số, ký hiệu is missing its numeric prefix or symbol suffix."""
    s = so_kh.strip()
    return s.startswith("/") or s.endswith(("/", "-"))


def merge_ghi_chu_with_red_reasons(existing_note: object, reasons: list[str]) -> str | None:
    """Append deduplicated red-cell reasons to Ghi chú using '; '."""
    base = clean_text(existing_note)
    parts = [p.strip() for p in base.split(";") if p.strip()] if base else []
    combined_low = "; ".join(parts).casefold()
    seen_low = {p.casefold() for p in parts}
    for reason in reasons:
        cleaned = clean_text(reason)
        if not cleaned:
            continue
        low = cleaned.casefold()
        if low in seen_low or low in combined_low:
            continue
        parts.append(cleaned)
        seen_low.add(low)
        combined_low = "; ".join(parts).casefold()
    return "; ".join(parts) if parts else None


def evaluate_cell_red_flags(
    rows: list[dict[str, object]],
    dossier_year: str = "",
) -> tuple[set[int], set[int], set[int], list[tuple[dict[str, object], str]], dict[int, dict[str, list[str]]]]:
    """Compute row STT sets requiring red fill in B, C, F, structured to_so issues, and reasons per cell."""
    b_red_rows: set[int] = set()
    c_red_rows: set[int] = set()
    f_red_rows: set[int] = set()
    to_so_issues: list[tuple[dict[str, object], str]] = []
    red_reasons_by_stt: dict[int, dict[str, list[str]]] = {}

    def _add_reason(stt_val: int, col_key: str, reason_text: str) -> None:
        col_reasons = red_reasons_by_stt.setdefault(stt_val, {}).setdefault(col_key, [])
        if reason_text not in col_reasons:
            col_reasons.append(reason_text)

    target_year = dossier_year.strip() if re.fullmatch(r"\d{4}", dossier_year.strip()) else ""
    if not target_year:
        target_year = infer_dominant_year(rows, min_ratio=0.70, min_count=5)

    doc_num_groups: dict[str, list[dict[str, object]]] = {}
    last_num_by_suffix: dict[str, tuple[int, str, str]] = {}
    seen_plain_nums: set[int] = set()
    prev_valid_end: int | None = None
    prev_row_was_valid_adjacent = False

    for idx, row in enumerate(rows):
        stt = int(row["stt"])
        trich_yeu = str(row.get("trich_yeu") or "")
        is_attachment = bool(ATTACHMENT_TITLE_RE.search(trich_yeu))

        # --- Column B evaluation ---
        so_kh = row.get("so_ky_hieu")
        b_has_issue = False
        if not isinstance(so_kh, str) or not so_kh.strip():
            b_has_issue = True
            _add_reason(stt, "B", "Khuyết Số, ký hiệu")
        else:
            so_clean = so_kh.strip()
            if _is_incomplete_so_ky_hieu(so_clean):
                b_has_issue = True
                _add_reason(stt, "B", f"Số, ký hiệu bị khuyết/sai quy cách ({so_clean})")
            elif not is_attachment:
                norm_so = _normalize_so_for_dup(so_clean)
                doc_num_groups.setdefault(norm_so, []).append(row)
                parsed_doc = _parse_doc_num_parts(so_clean, seen_plain_nums=seen_plain_nums)
                if parsed_doc is not None:
                    num_val, sub_part, suffix = parsed_doc
                    if suffix == "" and not sub_part:
                        seen_plain_nums.add(num_val)
                    if suffix in last_num_by_suffix:
                        prev_num, prev_sub, prev_raw = last_num_by_suffix[suffix]
                        if num_val == prev_num:
                            if sub_part != prev_sub and not _is_valid_sub_increment(prev_sub, sub_part):
                                b_has_issue = True
                                _add_reason(
                                    stt,
                                    "B",
                                    f"Số, ký hiệu không theo thứ tự ({so_clean} sau {prev_raw})",
                                )
                        elif num_val < prev_num:
                            b_has_issue = True
                            _add_reason(
                                stt,
                                "B",
                                f"Số, ký hiệu đi lùi/không theo thứ tự ({so_clean} sau {prev_raw})",
                            )
                        elif num_val > prev_num + 1:
                            b_has_issue = True
                            _add_reason(
                                stt,
                                "B",
                                f"Số, ký hiệu không liên tục/nhảy số ({prev_num} -> {num_val})",
                            )
                    last_num_by_suffix[suffix] = (num_val, sub_part, so_clean)

        if b_has_issue:
            b_red_rows.add(stt)

        # --- Column C evaluation ---
        ngay = row.get("ngay_thang")
        c_has_issue = False
        if not isinstance(ngay, str) or not ngay.strip():
            c_has_issue = True
            _add_reason(stt, "C", "Khuyết Ngày tháng văn bản")
        elif not is_valid_calendar_date(ngay):
            c_has_issue = True
            _add_reason(stt, "C", f"Ngày tháng sai định dạng/không hợp lệ ({ngay})")
        else:
            y = parse_year(ngay)
            if y is None:
                c_has_issue = True
                _add_reason(stt, "C", f"Ngày tháng khuyết năm ({ngay})")
            elif target_year and y != target_year:
                c_has_issue = True
                _add_reason(stt, "C", f"Ngày tháng lệch năm hồ sơ ({y} khác {target_year})")

        if row.get("c_red") is True:
            c_red_rows.add(stt)
            if not red_reasons_by_stt.get(stt, {}).get("C"):
                _add_reason(stt, "C", "Ngày tháng bất thường cần kiểm tra")
        elif row.get("c_red") is False:
            if stt in red_reasons_by_stt:
                red_reasons_by_stt[stt].pop("C", None)
        elif c_has_issue:
            c_red_rows.add(stt)

        # --- Column F evaluation ---
        to_so = row.get("to_so")
        parsed = parse_to_so_value(to_so)
        next_start: int | None = None
        for k in range(idx + 1, len(rows)):
            kp = parse_to_so_value(rows[k].get("to_so"))
            if kp is not None:
                next_start = kp[0]
                break

        issue_msg: str | None = None
        if not isinstance(to_so, str) or not to_so.strip():
            issue_msg = "Khuyết Tờ số/ Trang số."
            prev_row_was_valid_adjacent = False
        elif parsed is None:
            issue_msg = f"Tờ số không đúng định dạng ({to_so!r})."
            prev_row_was_valid_adjacent = False
        else:
            t_start, t_end, has_range = parsed
            if t_start <= 0 or t_end <= 0:
                issue_msg = f"Tờ số không hợp lệ ({to_so!r})."
                prev_row_was_valid_adjacent = False
            elif has_range and t_end <= t_start:
                issue_msg = f"Khoảng tờ số không hợp lệ ({to_so}: đầu >= cuối)."
                prev_row_was_valid_adjacent = False
            elif idx == 0 and t_start != 1:
                issue_msg = f"Dòng đầu tiên F5 không bắt đầu từ tờ số 1 ({to_so})."
                prev_valid_end = t_end
                prev_row_was_valid_adjacent = True
            elif prev_valid_end is not None and next_start is not None and prev_valid_end < next_start < t_start:
                issue_msg = f"Tờ số đánh nhầm vọt cao ({to_so} giữa {prev_valid_end} và {next_start})."
                prev_row_was_valid_adjacent = False
            elif prev_valid_end is not None and t_start <= prev_valid_end:
                issue_msg = f"Tờ số bị trùng/chồng hoặc đi lùi ({to_so} sau kết thúc tờ {prev_valid_end})."
                if t_end > prev_valid_end:
                    prev_valid_end = t_end
                prev_row_was_valid_adjacent = False
            elif prev_valid_end is not None and prev_row_was_valid_adjacent and t_start > prev_valid_end + 1:
                issue_msg = f"Tờ số đứt quãng sau khoảng cố định ({prev_valid_end} -> {to_so})."
                prev_valid_end = t_end
                prev_row_was_valid_adjacent = True
            else:
                prev_valid_end = t_end
                prev_row_was_valid_adjacent = True

        if issue_msg is not None:
            to_so_issues.append((row, issue_msg))

        f_red = issue_msg is not None
        if row.get("f_red") is True:
            f_red = True
            if issue_msg is not None:
                _add_reason(stt, "F", issue_msg.rstrip("."))
            else:
                _add_reason(stt, "F", "Tờ số bất thường cần kiểm tra")
        elif row.get("f_red") is False:
            f_red = False
            if stt in red_reasons_by_stt:
                red_reasons_by_stt[stt].pop("F", None)
        elif issue_msg is not None:
            _add_reason(stt, "F", issue_msg.rstrip("."))

        if f_red:
            f_red_rows.add(stt)

    for dup_rows in doc_num_groups.values():
        if len(dup_rows) > 1:
            for r in dup_rows:
                dup_stt = int(r["stt"])
                b_red_rows.add(dup_stt)
                _add_reason(dup_stt, "B", f"Trùng Số, ký hiệu ({r['so_ky_hieu']})")

    for row in rows:
        stt = int(row["stt"])
        if row.get("b_red") is True:
            b_red_rows.add(stt)
            if not red_reasons_by_stt.get(stt, {}).get("B"):
                _add_reason(stt, "B", "Số, ký hiệu bất thường cần kiểm tra")
        elif row.get("b_red") is False:
            b_red_rows.discard(stt)
            if stt in red_reasons_by_stt:
                red_reasons_by_stt[stt].pop("B", None)

    return b_red_rows, c_red_rows, f_red_rows, to_so_issues, red_reasons_by_stt


def parse_year(date_str: str | None) -> str | None:
    """Extract 4-digit year from normalized dd/mm/yyyy, mm/yyyy, or yyyy."""
    if not date_str:
        return None
    m = re.search(r"(\d{4})$", date_str)
    return m.group(1) if m else None


def is_valid_calendar_date(date_str: str) -> bool:
    """Verify format and calendar validity (e.g., reject 31/02/2022)."""
    if not VALID_DATE_RE.fullmatch(date_str):
        return False
    parts = date_str.split("/")
    if len(parts) == 3:
        d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        try:
            datetime.date(y, m, d)
            return True
        except ValueError:
            return False
    if len(parts) == 2:
        m = int(parts[0])
        return 1 <= m <= 12
    return True


def infer_dominant_year(rows: list[dict[str, object]], min_ratio: float = 0.60, min_count: int = 1) -> str:
    """Infer dominant 4-digit year across dated rows if threshold is met."""
    years = [y for r in rows if (y := parse_year(r.get("ngay_thang"))) is not None]  # type: ignore[arg-type]
    if len(years) < min_count:
        return ""
    year_counts = Counter(years)
    top_year, top_cnt = year_counts.most_common(1)[0]
    if top_cnt / len(years) >= min_ratio:
        return top_year
    return ""


def make_flag(
    row: dict[str, object],
    severity: str,
    code: str,
    message: str,
) -> dict[str, object]:
    """Build a structured audit flag dictionary."""
    return {
        "row_index": row["stt"],
        "page": row["page"],
        "severity": severity,
        "code": code,
        "message": message,
        "row_snapshot": {
            "so_ky_hieu": row["so_ky_hieu"],
            "ngay_thang": row["ngay_thang"],
            "trich_yeu": (str(row["trich_yeu"])[:90] if row["trich_yeu"] else None),
            "to_so": row["to_so"],
            "ghi_chu": row["ghi_chu"],
        },
    }


def _to_so_bounds(value: object) -> tuple[int, int] | None:
    """Parse 'A' or 'A-B' into (start, end) integers; None if not parseable."""
    m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+))?\s*", str(value or ""))
    if not m:
        return None
    a = int(m.group(1))
    b = int(m.group(2)) if m.group(2) else a
    return a, b


def _is_78_confusion(expected: int, actual: int) -> bool:
    """True when two numbers differ only by a 7<->8 digit swap (same length)."""
    es, as_ = str(expected), str(actual)
    if len(es) != len(as_) or es == as_:
        return False
    diffs = [(e, a) for e, a in zip(es, as_) if e != a]
    return len(diffs) == 1 and {diffs[0][0], diffs[0][1]} == {"7", "8"}


def check_seven_eight_confusion(rows: list[dict[str, object]]) -> list[tuple[dict[str, object], str]]:
    """Flag 'Tờ số' that may be a misread 7<->8 (handwritten 7 looks like 8).

    Triggers when the actual start differs from the expected start (prev end + 1),
    or repeats the previous end, only by a 7<->8 digit swap. Also triggers on
    consecutive identical '...8' starts (8 -> 8) which are a common 7-vs-8 signature.
    """
    issues: list[tuple[dict[str, object], str]] = []
    prev_end: int | None = None
    prev_start: int | None = None
    for row in rows:
        bounds = _to_so_bounds(row.get("to_so"))
        if bounds is None:
            continue
        start, end = bounds
        if prev_end is not None:
            expected = prev_end + 1
            if _is_78_confusion(expected, start):
                issues.append((row, f"Nghi nhầm 7/8 tờ số: kỳ vọng {expected}, đọc {start} — soi zoom đỉnh số 7 để xác nhận"))
            elif prev_start is not None and start <= prev_end and _is_78_confusion(prev_start, start):
                issues.append((row, f"Tờ số {start} gần giống tờ trước {prev_start} chỉ khác 7/8 — soi zoom"))
            elif prev_start is not None and str(prev_start)[-1:] == "8" and str(start)[-1:] == "8" and start != prev_start and start - prev_start <= 2:
                issues.append((row, f"Hai tờ số liên tiếp đều tận cùng 8 ({prev_start} → {start}) — nghi nhầm 7/8, soi zoom"))
        prev_start, prev_end = start, end
    return issues


def run_audit(
    rows: list[dict[str, object]],
    formula_hits: list[dict[str, object]],
    dossier_year: str = "",
) -> dict[str, object]:
    """Run deterministic cross-checks over normalized rows and return audit report."""
    flags: list[dict[str, object]] = []
    row_by_idx = {int(r["stt"]): r for r in rows}

    for hit in formula_hits:
        row = row_by_idx.get(int(hit["row_index"]))
        if row:
            flags.append(
                make_flag(
                    row,
                    "high",
                    "FORMULA_PREFIX",
                    f"Trường {hit['field']} bắt đầu bằng ký tự công thức ({hit['value']!r}), đã tự làm sạch.",
                )
            )

    # Dominant year check (>=70% share, >=5 dated rows)
    dominant_year = (
        dossier_year.strip()
        if re.fullmatch(r"\d{4}", dossier_year.strip())
        else infer_dominant_year(rows, min_ratio=0.70, min_count=5)
    )

    _, _, _, to_so_issues, _ = evaluate_cell_red_flags(rows, dossier_year=dominant_year)
    for row, issue_msg in to_so_issues:
        flags.append(make_flag(row, "high", "TO_SO_ANOMALY", issue_msg))
    for row, issue_msg in check_seven_eight_confusion(rows):
        flags.append(make_flag(row, "high", "CHECK_7_8", issue_msg))

    # Duplicate tracking
    doc_num_seen: dict[str, list[dict[str, object]]] = {}
    title_seen: dict[str, list[dict[str, object]]] = {}
    last_num_by_suffix: dict[str, tuple[int, str]] = {}  # suffix -> (num, raw)
    seen_plain_nums_audit: set[int] = set()

    for row in rows:
        ghi_chu = str(row["ghi_chu"] or "")
        ghi_chu_low = ghi_chu.casefold()

        if row["needs_review"]:
            reason = row["review_reason"] or "Worker gắn cờ cần soi lại"
            flags.append(make_flag(row, "high", "WORKER_FLAGGED", reason))

        if not row["trich_yeu"]:
            flags.append(make_flag(row, "high", "MISSING_TRICH_YEU", "Thiếu Tên loại và trích yếu nội dung văn bản."))

        if (not row["tac_gia"] or not row["to_so"]) and not ghi_chu:
            missing_parts = [name for name, key in (("Tác giả", "tac_gia"), ("Tờ số", "to_so")) if not row[key]]
            flags.append(
                make_flag(
                    row,
                    "high",
                    "MISSING_REQUIRED_NO_NOTE",
                    f"Thiếu {', '.join(missing_parts)} nhưng chưa có Ghi chú.",
                )
            )

        tac_gia = row["tac_gia"]
        if isinstance(tac_gia, str) and not ORG_AUTHOR_RE.search(tac_gia):
            flags.append(
                make_flag(
                    row,
                    "high",
                    "SUSPECT_PERSON_AUTHOR",
                    f"Tác giả {tac_gia!r} nghi là tên cá nhân (bắt buộc là cơ quan/đơn vị như UBND xã/phường..., Ban... xã/phường...).",
                )
            )

        if (not row["so_ky_hieu"] or not row["ngay_thang"]) and not ghi_chu:
            missing_parts = [name for name, key in (("Số, ký hiệu", "so_ky_hieu"), ("Ngày tháng", "ngay_thang")) if not row[key]]
            flags.append(
                make_flag(
                    row,
                    "medium",
                    "MISSING_NUM_OR_DATE_NO_NOTE",
                    f"Thiếu {', '.join(missing_parts)} nhưng chưa có Ghi chú.",
                )
            )

        ngay = row["ngay_thang"]
        if isinstance(ngay, str):
            if not is_valid_calendar_date(ngay):
                flags.append(
                    make_flag(row, "high", "BAD_DATE_FORMAT", f"Ngày tháng không hợp lệ hoặc sai định dạng: {ngay!r}")
                )
            elif dominant_year:
                y = parse_year(ngay)
                if y and y != dominant_year and y not in ghi_chu and "năm" not in ghi_chu_low:
                    flags.append(
                        make_flag(
                            row,
                            "high",
                            "YEAR_OUTLIER",
                            f"Năm {y} lệch so với năm chủ đạo {dominant_year} của hồ sơ (chưa có Ghi chú).",
                        )
                    )

        # Document number duplicates & sequence order
        so_kh = row["so_ky_hieu"]
        is_attachment = bool(ATTACHMENT_TITLE_RE.search(str(row["trich_yeu"] or "")))
        if isinstance(so_kh, str):
            norm_so = _normalize_so_for_dup(so_kh)
            doc_num_seen.setdefault(norm_so, []).append(row)
            parsed_doc = _parse_doc_num_parts(so_kh, seen_plain_nums=seen_plain_nums_audit)
            if parsed_doc is not None and not is_attachment:
                num_val, sub_part, suffix = parsed_doc
                if suffix == "" and not sub_part:
                    seen_plain_nums_audit.add(num_val)
                if suffix in last_num_by_suffix:
                    prev_num, prev_raw = last_num_by_suffix[suffix]
                    note_explains = any(
                        kw in ghi_chu_low for kw in ("trùng", "thứ tự", "nhầm", "thiếu", "nhảy", "lùi", "lộn")
                    )
                    if not note_explains:
                        if num_val < prev_num:
                            flags.append(
                                make_flag(
                                    row,
                                    "medium",
                                    "DOC_NUM_ORDER",
                                    f"Số văn bản đi lùi ({so_kh} sau {prev_raw}).",
                                )
                            )
                        elif num_val - prev_num > 25:
                            flags.append(
                                make_flag(
                                    row,
                                    "medium",
                                    "DOC_NUM_ORDER",
                                    f"Số văn bản nhảy cóc > 25 ({prev_num} -> {num_val} ở {so_kh}).",
                                )
                            )
                last_num_by_suffix[suffix] = (num_val, so_kh)

        # Duplicate trich yeu tracking
        trich_yeu = row["trich_yeu"]
        if isinstance(trich_yeu, str):
            norm_title = re.sub(r"\s+", " ", trich_yeu).strip().casefold()
            title_seen.setdefault(norm_title, []).append(row)

    # Emit duplicate doc number & duplicate title flags
    for _, dup_rows in doc_num_seen.items():
        if len(dup_rows) > 1:
            non_attachment_rows = [
                r for r in dup_rows if not ATTACHMENT_TITLE_RE.search(str(r["trich_yeu"] or ""))
            ]
            if len(non_attachment_rows) <= 1:
                continue
            for r in dup_rows:
                if "trùng" not in str(r["ghi_chu"] or "").casefold():
                    pages_csv = ", ".join(str(x["page"] or x["stt"]) for x in dup_rows)
                    flags.append(
                        make_flag(
                            r,
                            "high",
                            "DOC_NUM_DUPLICATE",
                            f"Trùng Số, ký hiệu {r['so_ky_hieu']!r} tại trang/dòng [{pages_csv}].",
                        )
                    )

    for _, dup_rows in title_seen.items():
        if len(dup_rows) > 1:
            pages_csv = ", ".join(str(x["page"] or x["stt"]) for x in dup_rows)
            sample_title = str(dup_rows[0]["trich_yeu"] or "")
            needs_disambig = bool(PERSON_PARCEL_HINT_RE.search(sample_title)) and not bool(
                PARCEL_DISAMBIG_RE.search(sample_title)
            )
            sev = "medium" if needs_disambig else "info"
            msg = (
                f"Trùng trích yếu tại trang/dòng [{pages_csv}] — kiểm tra phân biệt thửa đất/Điều 1."
                if sev == "medium"
                else f"Trùng tiêu đề văn bản thông thường tại trang/dòng [{pages_csv}]."
            )
            for r in dup_rows:
                flags.append(make_flag(r, sev, "DUPLICATE_TRICH_YEU", msg))

    sev_rank = {"high": 0, "medium": 1, "info": 2}
    flags.sort(key=lambda f: (int(f["row_index"]), sev_rank.get(str(f["severity"]), 3), str(f["code"])))
    high_flagged_pages = sorted({int(f["page"]) for f in flags if f["page"] is not None and f["severity"] == "high"})
    flagged_pages = sorted(
        {int(f["page"]) for f in flags if f["page"] is not None and f["severity"] in ("high", "medium")}
    )
    flagged_rows = sorted({int(f["row_index"]) for f in flags if f["severity"] in ("high", "medium")})
    by_code = Counter(str(f["code"]) for f in flags)

    return {
        "total_rows": len(rows),
        "dominant_year": dominant_year,
        "flag_count": len(flags),
        "flagged_row_count": len(flagged_rows),
        "flagged_rows": flagged_rows,
        "high_flagged_pages": high_flagged_pages,
        "flagged_pages": flagged_pages,
        "counts_by_code": dict(sorted(by_code.items())),
        "flags": flags,
    }


def write_compliant_excel(
    rows: list[dict[str, object]],
    output_xlsx: Path,
    so_ho_so: str,
    nam: str,
    with_mshskt: bool,
    ho_tich: bool = False,
    col8_header: str | None = None,
    auto_red: bool = True,
) -> tuple[int, int]:
    """Write an .xlsx workbook strictly compliant with sheet 01-01 & Google Sheets rules."""
    resolved_col8: str | None = None
    if col8_header:
        resolved_col8 = col8_header
    elif ho_tich or (not with_mshskt and is_ho_tich_dossier(rows)):
        resolved_col8 = "Hồ sơ kèm theo"
    elif with_mshskt or any(r.get("mshskt") is not None for r in rows):
        resolved_col8 = "MSHSKT"

    col_count = 8 if resolved_col8 else 7
    headers = HEADERS_7 + ([resolved_col8] if resolved_col8 else [])

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sanitize_sheet_title(output_xlsx.stem)

    apply_sheet_layout(ws, col_count)
    write_title_header(ws, so_ho_so, nam, col_count)

    for c_idx, title in enumerate(headers, start=1):
        cell = ws.cell(4, c_idx, title)
        cell.font = FONT_BOLD_15
        cell.alignment = ALIGN_CENTER_WRAP
        cell.border = CELL_BORDER

    keys_order = ["stt", "so_ky_hieu", "ngay_thang", "trich_yeu", "tac_gia", "to_so", "ghi_chu"]
    if col_count == 8:
        keys_order.append("mshskt")

    if auto_red:
        b_red_rows, c_red_rows, f_red_rows, _, red_reasons_by_stt = evaluate_cell_red_flags(rows, dossier_year=nam)
    else:
        b_red_rows, c_red_rows, f_red_rows, red_reasons_by_stt = set(), set(), set(), {}

    for r_offset, row in enumerate(rows, start=5):
        stt = int(row["stt"])
        row_red_reasons = red_reasons_by_stt.get(stt, {})
        ordered_red_reasons = (
            row_red_reasons.get("B", [])
            + row_red_reasons.get("C", [])
            + row_red_reasons.get("F", [])
        )
        for c_idx, key in enumerate(keys_order, start=1):
            val = row.get(key)
            if key == "ghi_chu" and ordered_red_reasons:
                val = merge_ghi_chu_with_red_reasons(val, ordered_red_reasons)
            cell = ws.cell(r_offset, c_idx, val)
            cell.font = FONT_DATA_15
            cell.alignment = ALIGN_CENTER_WRAP
            cell.border = CELL_BORDER
            cell.number_format = "@"
            if (
                (c_idx == 2 and stt in b_red_rows)
                or (c_idx == 3 and stt in c_red_rows)
                or (c_idx == 6 and stt in f_red_rows)
            ):
                cell.fill = RED_FILL

    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_xlsx.with_name(f".~tmp_{output_xlsx.name}")
    wb.save(tmp_path)
    wb.close()
    os.replace(tmp_path, output_xlsx)
    return len(rows), col_count


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Merge extracted JSON chunks, run cross-check auto-audit, and write compliant .xlsx."
    )
    parser.add_argument("input_path", type=Path, help="Path to chunks/ directory or a single JSON file")
    parser.add_argument("output_xlsx", nargs="?", type=Path, default=None, help="Output .xlsx path (required unless --audit-only)")
    parser.add_argument("--so-ho-so", default=None, help="Override Số, ký hiệu hồ sơ in A1")
    parser.add_argument("--nam", default=None, help="Override Năm in A1")
    parser.add_argument("--with-mshskt", action="store_true", help="Force 8-column mode with MSHSKT")
    parser.add_argument("--ho-tich", action="store_true", help="Force 8-column mode with column H = 'Hồ sơ kèm theo'")
    parser.add_argument("--col8-header", default=None, help="Explicit column H header (e.g. 'Hồ sơ kèm theo' or 'MSHSKT')")
    parser.add_argument("--audit-only", action="store_true", help="Merge, normalize, and print audit flags without building Excel")
    parser.add_argument("--merged-out", type=Path, default=None, help="Where to save normalized merged JSON")
    parser.add_argument("--audit-out", type=Path, default=None, help="Where to save audit flags JSON")
    parser.add_argument("--pdf", type=Path, default=None, help="Source PDF path for zoom helper command")
    parser.add_argument("--no-auto-red", action="store_true", help="Disable automatic red cell fills on columns B, C, F")
    args = parser.parse_args()

    if not args.audit_only and args.output_xlsx is None:
        parser.error("output_xlsx là bắt buộc trừ khi bật --audit-only.")

    meta, raw_rows, sources = load_input_payload(args.input_path)
    rows, auto_fixes, formula_hits = normalize_rows(raw_rows)
    if not rows:
        raise SystemExit("Lỗi: Không có dòng dữ liệu nào sau khi chuẩn hóa.")

    temp_root = infer_temp_root(args.input_path)
    inferred_stem = temp_root.name if temp_root.name not in (".", "") else args.input_path.stem
    so_ho_so = (
        args.so_ho_so
        or (args.output_xlsx.stem if args.output_xlsx else None)
        or clean_text(meta.get("so_ho_so"))
        or inferred_stem
    )
    nam = (
        args.nam
        if args.nam is not None
        else (clean_text(meta.get("nam")) or infer_dominant_year(rows, min_ratio=0.60, min_count=1))
    )

    audit = run_audit(rows, formula_hits, dossier_year=str(nam or ""))
    audit["sources"] = sources
    audit["auto_fixes_count"] = len(auto_fixes)
    audit["auto_fixes"] = auto_fixes

    merged_out = args.merged_out
    if merged_out is None and args.input_path.is_dir():
        merged_out = temp_root / "merged.json"
    if merged_out is not None:
        merged_out.parent.mkdir(parents=True, exist_ok=True)
        merged_payload = {
            "so_ho_so": so_ho_so,
            "nam": nam,
            "rows": rows,
        }
        merged_out.write_text(json.dumps(merged_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    audit_out = args.audit_out
    if audit_out is None:
        audit_out = temp_root / "audit_flags.json"
    audit_out.parent.mkdir(parents=True, exist_ok=True)
    audit_out.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

    # Resolve PDF path for zoom command convenience
    pdf_path = args.pdf
    if pdf_path is None:
        manifest_file = temp_root / "manifest.json"
        if manifest_file.is_file():
            try:
                manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
                if manifest_data.get("pdf"):
                    pdf_path = Path(str(manifest_data["pdf"]))
            except Exception:
                pass

    actionable_flags = [f for f in audit["flags"] if f["severity"] in ("high", "medium")]
    print(
        f"Merged {len(rows)} rows from {len(sources)} file(s) | "
        f"auto_fixes={len(auto_fixes)} | actionable_flags={len(actionable_flags)} "
        f"(high_pages={len(audit['high_flagged_pages'])}, medium_plus_high_pages={len(audit['flagged_pages'])})"
    )
    if audit["counts_by_code"]:
        print("Flag breakdown:", json.dumps(audit["counts_by_code"], ensure_ascii=False))
    for flag in actionable_flags[:25]:
        p_txt = f"P{flag['page']:03d}" if flag["page"] is not None else "P???"
        print(f"  - [{flag['severity'].upper()}] STT {flag['row_index']} ({p_txt}) {flag['code']}: {flag['message']}")
    if len(actionable_flags) > 25:
        print(f"  ... và {len(actionable_flags) - 25} cờ khác (xem {audit_out})")

    pdf_arg = f'"{pdf_path}"' if pdf_path else "<input.pdf>"
    if audit["high_flagged_pages"]:
        pages_csv = ",".join(str(p) for p in audit["high_flagged_pages"])
        print(f'Zoom command: python tools/fast_pdf_prep.py {pdf_arg} "{temp_root}" --zoom-pages {pages_csv}')
    elif audit["flagged_pages"]:
        pages_csv = ",".join(str(p) for p in audit["flagged_pages"])
        print(f'Zoom command (medium-only): python tools/fast_pdf_prep.py {pdf_arg} "{temp_root}" --zoom-pages {pages_csv}')

    if args.audit_only:
        return

    assert args.output_xlsx is not None
    row_count, col_count = write_compliant_excel(
        rows=rows,
        output_xlsx=args.output_xlsx,
        so_ho_so=str(so_ho_so),
        nam=str(nam or ""),
        with_mshskt=args.with_mshskt,
        ho_tich=args.ho_tich,
        col8_header=args.col8_header,
        auto_red=not args.no_auto_red,
    )
    errs = check_xlsx_for_gsheet(args.output_xlsx)
    if errs:
        print(f"ERROR: File Excel vừa xuất có {len(errs)} lỗi định dạng:")
        for e in errs[:10]:
            print(f"  - {e}")
        raise SystemExit(1)

    print(f"Built OK: {args.output_xlsx} (rows={row_count}, cols={col_count}, 0 format errors)")


if __name__ == "__main__":
    main()
