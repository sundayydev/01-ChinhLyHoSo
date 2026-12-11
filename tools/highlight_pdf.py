"""Highlight printed document titles and body targets (Điều 1 / thân văn bản) on PDF scans
for manual review of column D ("Tên loại và trích yếu nội dung văn bản").

Supports:
- `--spec <json>`: Explicit per-page title & body targets (recommended for Option 1 & Option 2).
- `--from-xlsx <xlsx>`: Auto-derive title & body targets from an exported output .xlsx file.
- `--auto`: Auto-detect clear printed document start headers and highlight their titles (Option 1).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import json
import os
from pathlib import Path
import re
import statistics
import sys
import time
import unicodedata

import openpyxl
import pymupdf
from PIL import Image
import pytesseract


DEFAULT_TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
DEFAULT_TESSDATA_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "tessdata"

TITLE_COLOR = (1.0, 0.92, 0.15)  # Yellow for original document title / abstract
BODY_COLOR = (0.45, 0.95, 0.55)  # Light green for person/org extracted from Điều 1 / body
DEFAULT_OPACITY = 0.55

DOC_HEADER_PATTERNS = re.compile(
    r"(CỘNG\s*HÒA|ĐỘC\s*LẬP|ỦY\s*BAN\s*NHÂN\s*DÂN|UBND|HĐND|ĐẢNG\s*ỦY|"
    r"QUYẾT\s*ĐỊNH|KẾ\s*HOẠCH|BÁO\s*CÁO|TỜ\s*TRÌNH|THÔNG\s*BÁO|CÔNG\s*VĂN|"
    r"GIẤY\s*MỜI|BIÊN\s*BẢN|CHƯƠNG\s*TRÌNH|HƯỚNG\s*DẪN|NGHỊ\s*QUYẾT|"
    r"GIẤY\s*KHAI\s*SINH|GIẤY\s*KHAI\s*TỬ|GIẤY\s*CHỨNG\s*NHẬN|TRÍCH\s*LỤC|"
    r"SỐ\s*[:/]|/\s*(QĐ|KH|BC|TTr|TB|GM|BB|NQ|CT|CV|HD)-)",
    re.IGNORECASE,
)

DOC_TYPE_BANNER_RE = re.compile(
    r"^(QUYẾT\s*ĐỊNH|THÔNG\s*BÁO|BÁO\s*CÁO|KẾ\s*HOẠCH|TỜ\s*TRÌNH|CÔNG\s*VĂN|"
    r"NGHỊ\s*QUYẾT|CHỈ\s*THỊ|CHƯƠNG\s*TRÌNH|HƯỚNG\s*DẪN|BIÊN\s*BẢN|GIẤY\s*MỜI|"
    r"PHƯƠNG\s*ÁN|ĐỀ\s*ÁN|DỰ\s*ÁN|KẾT\s*LUẬN|QUY\s*CHẾ|QUY\s*ĐỊNH)\b",
    re.IGNORECASE,
)

DOC_TYPE_PREFIXES = (
    "Giấy chứng nhận",
    "Giấy giới thiệu",
    "Giấy xác nhận",
    "Giấy ủy quyền",
    "Quyết định",
    "Công văn",
    "Thông báo",
    "Kế hoạch",
    "Báo cáo",
    "Tờ trình",
    "Nghị quyết",
    "Chỉ thị",
    "Chương trình",
    "Phương án",
    "Đề án",
    "Dự án",
    "Hướng dẫn",
    "Biên bản",
    "Kết luận",
    "Giấy mời",
    "Giấy phép",
    "Quy chế",
    "Hợp đồng",
    "Quy định",
)

HEADER_NOISE_PATTERNS = (
    "cong hoa xa hoi",
    "chu nghia viet nam",
    "doc lap tu do",
    "tu do hanh phuc",
)

AUTO_STOP_RE = re.compile(
    r"^(căn\s*cứ|xét\s*đề\s*nghị|kính\s*gửi|chủ\s*tịch|điều\s*1|nơi\s*nhận|"
    r"ủy\s*ban\s*nhân\s*dân\s+xã|ủy\s*ban\s*nhân\s*dân\s+phường|quyết\s*định\s*:)\b",
    re.IGNORECASE,
)


@dataclass
class WordBox:
    """Single OCR or embedded text word with pixel-space bounding box."""

    text: str
    tokens: list[str]
    conf: float
    x0: float
    y0: float
    x1: float
    y1: float
    block: int = 0
    par: int = 0
    line: int = 0


@dataclass
class PageOCRResult:
    """OCR word boxes and readability diagnostics for a single PDF page."""

    page_num: int
    pix_w: int
    pix_h: int
    source: str
    words: list[WordBox] = field(default_factory=list)
    med_conf: float = 0.0
    good_ratio: float = 0.0
    unreadable: bool = False
    unreadable_reason: str = ""
    likely_doc_start: bool = False


def configure_tesseract() -> None:
    """Ensure pytesseract finds tesseract.exe and vie.traineddata even in fresh shells."""
    if Path(DEFAULT_TESSERACT_EXE).exists():
        pytesseract.pytesseract.tesseract_cmd = DEFAULT_TESSERACT_EXE
    if "TESSDATA_PREFIX" not in os.environ and (DEFAULT_TESSDATA_DIR / "vie.traineddata").exists():
        os.environ["TESSDATA_PREFIX"] = str(DEFAULT_TESSDATA_DIR)


def normalize_vi(text: str) -> str:
    """Normalize Vietnamese text by stripping accents and lowercasing."""
    replaced = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", replaced)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped.lower()


def tokenize_vi(text: str) -> list[str]:
    """Tokenize normalized Vietnamese text into alphanumeric words."""
    norm = normalize_vi(text)
    norm = re.sub(r"\bv\s*/\s*v\b", "vv", norm)
    return re.findall(r"[a-z0-9]+", norm)


def parse_page_selection(spec: str, total_pages: int) -> set[int]:
    """Parse 1-based page ranges like '1,5,10-12' into a set of 1-based page numbers."""
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = max(1, int(start_s))
            end = min(total_pages, int(end_s))
            pages.update(range(start, end + 1))
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                pages.add(p)
    return pages


def _extract_body_from_parens(inner: str) -> list[str]:
    """Extract target person/org names from trailing parentheses when not a count summary."""
    inner_clean = inner.strip()
    if not inner_clean:
        return []
    inner_norm = normalize_vi(inner_clean)
    # Skip summary counts like "(04 tập thể và 06 cá nhân)" or "(4.211 hộ gia đình...)"
    if re.match(r"^\d[\d.,]*\s*(tap the|ca nhan|ho gia dinh|ho\b)", inner_norm):
        return []

    m_do = re.match(r"^do\s+(.+?)\s+lap$", inner_clean, flags=re.IGNORECASE)
    if m_do:
        return [m_do.group(1).strip()]

    target_markers = (
        "ong ",
        "ba ",
        "ho ",
        "cong ty",
        "doanh nghiep",
        "trung tam",
        "ban quan ly",
        "cua hang",
        "hop tac xa",
        "chi nhanh",
        "xi nghiep",
        "don vi",
        "giua ",
    )
    if not any(marker in f" {inner_norm} " for marker in target_markers):
        return []

    if re.search(r"\bgiám\s+sát\b", inner_clean, flags=re.IGNORECASE):
        parts = [p.strip(" ,;") for p in re.split(r"\bgiám\s+sát\b", inner_clean, flags=re.IGNORECASE) if p.strip()]
        if parts:
            return parts

    cleaned = re.sub(r"^giữa\s+", "", inner_clean, flags=re.IGNORECASE).strip()
    return [cleaned] if cleaned else []


def split_trich_yeu(trich_yeu: str) -> tuple[list[str], list[str]]:
    """Split a column-D string into title matching candidates and body targets."""
    raw = re.sub(r"\s+", " ", trich_yeu).strip()
    if not raw:
        return [], []

    core = raw
    body_targets: list[str] = []

    # 1. Check trailing parentheses "(...)"
    m_paren = re.match(r"^(.+?)\s*\(([^()]+)\)\s*$", core)
    if m_paren:
        extracted = _extract_body_from_parens(m_paren.group(2))
        if extracted:
            core = m_paren.group(1).strip()
            body_targets.extend(extracted)

    # 2. Check trailing "đối với <target>" or "cho [hộ] ông/bà <target>"
    m_doi_voi = re.match(
        r"^(.+?)\s+đối\s+với\s+((?:hộ\s+)?(?:ông|bà|công\s+ty|doanh\s+nghiệp|trung\s+tâm|"
        r"ban\s+quản\s+lý|cửa\s+hàng|hợp\s+tác\s+xã|chi\s+nhánh|xí\s+nghiệp|trường|tổ\s+chức).+)$",
        core,
        flags=re.IGNORECASE,
    )
    if m_doi_voi:
        core = m_doi_voi.group(1).strip()
        target = re.split(r",\s*(?:thường\s+trú|địa\s+chỉ)\b", m_doi_voi.group(2), maxsplit=1, flags=re.IGNORECASE)[0]
        body_targets.append(target.strip())
    else:
        m_cho = re.match(
            r"^(.+?)\s+cho\s+((?:hộ\s+)?(?:ông|bà)\s+.+)$",
            core,
            flags=re.IGNORECASE,
        )
        if m_cho:
            core = m_cho.group(1).strip()
            target = re.split(r",\s*(?:thường\s+trú|địa\s+chỉ)\b", m_cho.group(2), maxsplit=1, flags=re.IGNORECASE)[0]
            body_targets.append(target.strip())

    # 3. Build title candidates (with/without document-type prefix and V/v variant)
    candidates: list[str] = []
    stripped_core = core
    has_prefix = False
    for prefix in DOC_TYPE_PREFIXES:
        m_pref = re.match(rf"^{re.escape(prefix)}\s+(.+)$", core, flags=re.IGNORECASE)
        if m_pref:
            stripped_core = m_pref.group(1).strip()
            has_prefix = True
            break

    if has_prefix and stripped_core:
        candidates.append(stripped_core)
        if re.match(r"^về\s+việc\b", stripped_core, flags=re.IGNORECASE):
            candidates.append(re.sub(r"^về\s+việc\b", "V/v", stripped_core, count=1, flags=re.IGNORECASE))
    candidates.append(core)

    dedup_titles: list[str] = []
    seen_t: set[str] = set()
    for item in candidates:
        key = normalize_vi(item)
        if key and key not in seen_t:
            seen_t.add(key)
            dedup_titles.append(item)

    dedup_bodies: list[str] = []
    seen_b: set[str] = set()
    for item in body_targets:
        key = normalize_vi(item)
        if key and key not in seen_b:
            seen_b.add(key)
            dedup_bodies.append(item)

    return dedup_titles, dedup_bodies


def _group_visual_lines(words: list[WordBox]) -> list[list[WordBox]]:
    """Group word boxes into horizontal visual lines based on vertical overlap."""
    if not words:
        return []
    ordered = sorted(words, key=lambda w: ((w.y0 + w.y1) * 0.5, w.x0))
    lines: list[list[WordBox]] = []
    line_bounds: list[tuple[float, float]] = []

    for w in ordered:
        placed = False
        wh = max(1.0, w.y1 - w.y0)
        wy_mid = (w.y0 + w.y1) * 0.5
        for idx, (ly0, ly1) in enumerate(line_bounds):
            lh = max(1.0, ly1 - ly0)
            ly_mid = (ly0 + ly1) * 0.5
            overlap = min(w.y1, ly1) - max(w.y0, ly0)
            min_h = min(wh, lh)
            if overlap >= 0.35 * min_h or abs(wy_mid - ly_mid) <= 0.45 * min_h:
                lines[idx].append(w)
                line_bounds[idx] = (min(ly0, w.y0), max(ly1, w.y1))
                placed = True
                break
        if not placed:
            lines.append([w])
            line_bounds.append((w.y0, w.y1))

    for ln in lines:
        ln.sort(key=lambda w: w.x0)
    lines.sort(key=lambda ln: min(w.y0 for w in ln))
    return lines


def ocr_page_worker(args: tuple[int, str, int, float, str, float, float]) -> PageOCRResult:
    """Run OCR (or read embedded text layer) for a single page and assess readability."""
    page_idx, pdf_path_str, dpi, top_ratio, lang, min_page_conf, min_good_ratio = args
    page_num = page_idx + 1
    configure_tesseract()

    doc = pymupdf.open(pdf_path_str)
    try:
        page = doc[page_idx]
        rect = page.rect
        raw_words = page.get_text("words")
        if len(raw_words) >= 15:
            words: list[WordBox] = []
            for item in raw_words:
                x0, y0, x1, y1, txt, blk, par, ln = item[:8]
                if top_ratio < 1.0 and ((y0 - rect.y0) / max(1.0, rect.height)) > top_ratio:
                    continue
                toks = tokenize_vi(txt)
                if not toks:
                    continue
                words.append(
                    WordBox(
                        text=txt,
                        tokens=toks,
                        conf=99.0,
                        x0=float(x0 - rect.x0),
                        y0=float(y0 - rect.y0),
                        x1=float(x1 - rect.x0),
                        y1=float(y1 - rect.y0),
                        block=int(blk),
                        par=int(par),
                        line=int(ln),
                    )
                )
            joined_top = " ".join(w.text for w in words[:40])
            return PageOCRResult(
                page_num=page_num,
                pix_w=max(1, int(round(rect.width))),
                pix_h=max(1, int(round(rect.height))),
                source="embedded",
                words=words,
                med_conf=99.0,
                good_ratio=1.0,
                unreadable=False,
                likely_doc_start=bool(DOC_HEADER_PATTERNS.search(joined_top)),
            )

        pix = page.get_pixmap(dpi=dpi, alpha=False)
        pix_w, pix_h = pix.width, pix.height
        img = Image.frombytes("RGB", (pix_w, pix_h), pix.samples)
    finally:
        doc.close()

    if top_ratio < 1.0:
        crop_h = max(1, int(pix_h * top_ratio))
        img = img.crop((0, 0, pix_w, crop_h))

    data = pytesseract.image_to_data(img, lang=lang, config="--psm 6", output_type=pytesseract.Output.DICT)
    words = []
    n_items = len(data["text"])
    for i in range(n_items):
        txt = data["text"][i].strip()
        if not txt:
            continue
        w = float(data["width"][i])
        h = float(data["height"][i])
        if w <= 0 or h <= 0 or w > 0.65 * pix_w or h > 0.12 * pix_h:
            continue
        toks = tokenize_vi(txt)
        if not toks:
            continue
        conf = float(data["conf"][i])
        x0 = float(data["left"][i])
        y0 = float(data["top"][i])
        words.append(
            WordBox(
                text=txt,
                tokens=toks,
                conf=conf,
                x0=x0,
                y0=y0,
                x1=x0 + w,
                y1=y0 + h,
                block=int(data["block_num"][i]),
                par=int(data["par_num"][i]),
                line=int(data["line_num"][i]),
            )
        )

    alnum_words = [w for w in words if any(len(t) >= 2 for t in w.tokens) and w.conf >= 0]
    med_conf = statistics.median(w.conf for w in alnum_words) if alnum_words else 0.0
    good_ratio = (
        sum(1 for w in alnum_words if w.conf >= 45.0) / len(alnum_words)
        if alnum_words
        else 0.0
    )
    min_words = 8 if top_ratio < 1.0 else 12

    unreadable = False
    reason = ""
    if len(alnum_words) < min_words:
        unreadable = True
        reason = f"Trang viết tay hoặc ít chữ in nhận diện được ({len(alnum_words)} từ)"
    elif med_conf < min_page_conf or good_ratio < min_good_ratio:
        unreadable = True
        reason = (
            f"Trang viết tay hoặc scan mờ/khó đọc "
            f"(med_conf={med_conf:.1f}, good_ratio={good_ratio:.2f})"
        )

    joined_top = " ".join(w.text for w in words[:40])
    return PageOCRResult(
        page_num=page_num,
        pix_w=pix_w,
        pix_h=pix_h,
        source="ocr",
        words=words,
        med_conf=round(med_conf, 2),
        good_ratio=round(good_ratio, 3),
        unreadable=unreadable,
        unreadable_reason=reason,
        likely_doc_start=bool(DOC_HEADER_PATTERNS.search(joined_top)),
    )


def _filter_candidate_words(
    words: list[WordBox],
    pix_h: int,
    y_min_frac: float,
    y_max_frac: float,
    exclude_header: bool,
) -> list[WordBox]:
    """Filter words within vertical bounds and optionally drop national motto header lines."""
    in_band = [
        w for w in words
        if y_min_frac <= ((w.y0 + w.y1) * 0.5) / pix_h <= y_max_frac and w.tokens
    ]
    if not exclude_header or not in_band:
        return in_band

    lines = _group_visual_lines(in_band)
    kept: list[WordBox] = []
    for ln in lines:
        line_y_frac = ((ln[0].y0 + ln[0].y1) * 0.5) / pix_h
        if line_y_frac < 0.22:
            line_norm = " ".join(tok for w in ln for tok in w.tokens)
            if any(pat in line_norm for pat in HEADER_NOISE_PATTERNS):
                continue
        kept.extend(ln)
    return kept


def _span_has_vertical_jump(span_words: list[WordBox]) -> bool:
    """Reject spans that jump abruptly across unrelated paragraphs."""
    lines = _group_visual_lines(span_words)
    if len(lines) <= 1:
        return False
    line_heights = [max(1.0, max(w.y1 for w in ln) - min(w.y0 for w in ln)) for ln in lines]
    med_h = statistics.median(line_heights)
    for idx in range(len(lines) - 1):
        prev_y1 = max(w.y1 for w in lines[idx])
        next_y0 = min(w.y0 for w in lines[idx + 1])
        if (next_y0 - prev_y1) > 3.5 * med_h:
            return True
    return False


def find_best_span(
    query_text: str,
    words: list[WordBox],
    pix_h: int,
    y_min_frac: float = 0.0,
    y_max_frac: float = 1.0,
    min_score: float = 0.68,
    exclude_header: bool = False,
    prefer_first: bool = False,
) -> tuple[list[WordBox], float] | None:
    """Locate the contiguous word span matching query_text above strict safety thresholds."""
    q_tokens = tokenize_vi(query_text)
    if not q_tokens:
        return None
    m = len(q_tokens)
    q_str = " ".join(q_tokens)
    q_set = set(q_tokens)

    cand_words = _filter_candidate_words(words, pix_h, y_min_frac, y_max_frac, exclude_header)
    if not cand_words:
        return None

    flat_tokens: list[tuple[str, int]] = []
    for idx, w in enumerate(cand_words):
        for tok in w.tokens:
            flat_tokens.append((tok, idx))

    n = len(flat_tokens)
    if n == 0:
        return None

    if m >= 5:
        req_score = min_score
        req_conf = 40.0
    elif m >= 2:
        req_score = max(min_score, 0.78)
        req_conf = 45.0
    else:
        req_score = 0.90
        req_conf = 55.0

    min_win = max(1, int(m * 0.72)) if m >= 4 else max(1, m - 1)
    max_win = int(m * 1.35) + 2 if m >= 3 else m + 1
    min_overlap = 0.30 if m >= 4 else 0.0

    candidates: list[tuple[float, float, int, int]] = []
    for i in range(n):
        hi_limit = min(n, i + max_win)
        if hi_limit - i < min_win:
            continue
        for j in range(i + min_win, hi_limit + 1):
            win_toks = [flat_tokens[k][0] for k in range(i, j)]
            if min_overlap > 0.0:
                overlap = len(set(win_toks) & q_set) / len(q_set)
                if overlap < min_overlap:
                    continue

            w_start = flat_tokens[i][1]
            w_end = flat_tokens[j - 1][1]
            span_words = cand_words[w_start : w_end + 1]
            confs = [w.conf for w in span_words if w.conf >= 0]
            mean_conf = (sum(confs) / len(confs)) if confs else 0.0
            if mean_conf < req_conf:
                continue

            win_str = " ".join(win_toks)
            seq_ratio = SequenceMatcher(None, q_str, win_str).ratio()

            tok_hits = 0.0
            for qt in q_tokens:
                if qt in win_toks:
                    tok_hits += 1.0
                elif len(qt) >= 4:
                    best_tok = max((SequenceMatcher(None, qt, wt).ratio() for wt in win_toks), default=0.0)
                    if best_tok >= 0.75:
                        tok_hits += best_tok
            tok_ratio = tok_hits / m
            score = 0.55 * seq_ratio + 0.45 * tok_ratio
            if score < req_score:
                continue
            if _span_has_vertical_jump(span_words):
                continue

            top_y = min(w.y0 for w in span_words)
            candidates.append((score, top_y, w_start, w_end))

    if not candidates:
        return None

    best_score = max(c[0] for c in candidates)
    if prefer_first:
        near_best = [c for c in candidates if c[0] >= max(req_score, best_score - 0.04)]
        chosen = min(near_best, key=lambda c: (c[1], -c[0], c[3] - c[2]))
    else:
        chosen = max(candidates, key=lambda c: (c[0], -(c[3] - c[2])))

    return cand_words[chosen[2] : chosen[3] + 1], round(chosen[0], 4)


def find_best_title_match(
    title_candidates: list[str],
    words: list[WordBox],
    pix_h: int,
    min_score: float,
) -> tuple[list[WordBox], float] | None:
    """Try title candidates in priority order and return the strongest match."""
    best: tuple[list[WordBox], float] | None = None
    for cand in title_candidates:
        hit = find_best_span(
            cand,
            words,
            pix_h=pix_h,
            y_min_frac=0.06,
            y_max_frac=0.68,
            min_score=min_score,
            exclude_header=True,
            prefer_first=False,
        )
        if hit is not None:
            if best is None or hit[1] > best[1] + 0.03:
                best = hit
            if hit[1] >= 0.86:
                return hit
    return best


def add_span_highlights(
    page: pymupdf.Page,
    span_words: list[WordBox],
    pix_w: int,
    pix_h: int,
    color: tuple[float, float, float],
    opacity: float,
    label: str,
) -> int:
    """Draw clean per-line PDF highlight annotations over span_words."""
    if not span_words:
        return 0
    heights = [max(1.0, w.y1 - w.y0) for w in span_words]
    med_h = statistics.median(heights)
    clean_words = [w for w in span_words if (w.y1 - w.y0) <= 3.5 * med_h]
    if not clean_words:
        clean_words = span_words

    lines = _group_visual_lines(clean_words)
    sx = page.rect.width / max(1, pix_w)
    sy = page.rect.height / max(1, pix_h)
    preview = " ".join(w.text for w in clean_words)[:200]

    count = 0
    for ln in lines:
        lx0 = min(w.x0 for w in ln)
        ly0 = min(w.y0 for w in ln)
        lx1 = max(w.x1 for w in ln)
        ly1 = max(w.y1 for w in ln)
        rect = pymupdf.Rect(
            page.rect.x0 + lx0 * sx - 1.5,
            page.rect.y0 + ly0 * sy - 1.0,
            page.rect.x0 + lx1 * sx + 1.5,
            page.rect.y0 + ly1 * sy + 1.0,
        ) & page.rect
        if rect.is_empty or rect.width < 2.0 or rect.height < 2.0:
            continue
        annot = page.add_highlight_annot(rect)
        annot.set_colors(stroke=color)
        annot.set_opacity(opacity)
        annot.set_info(title=label, content=preview)
        annot.update()
        count += 1
    return count


def detect_auto_title_span(ocr_res: PageOCRResult) -> list[WordBox]:
    """Heuristically extract the printed title block on a clear [MOI] page for --auto mode."""
    lines = _group_visual_lines(ocr_res.words)
    if not lines:
        return []
    top_lines = [ln for ln in lines if ((ln[0].y0 + ln[0].y1) * 0.5) / ocr_res.pix_h <= 0.60]
    if not top_lines:
        return []

    start_idx: int | None = None
    for idx, ln in enumerate(top_lines):
        line_text = " ".join(w.text for w in ln)
        y_frac = ((ln[0].y0 + ln[0].y1) * 0.5) / ocr_res.pix_h
        if y_frac < 0.08:
            continue
        if DOC_TYPE_BANNER_RE.search(line_text):
            start_idx = idx + 1 if idx + 1 < len(top_lines) else idx
            break
        if re.match(r"^(?:v/v|vv|về\s+việc)\b", line_text, flags=re.IGNORECASE):
            start_idx = idx
            break

    if start_idx is None:
        return []

    selected_words: list[WordBox] = []
    prev_y1: float | None = None
    heights = [max(1.0, max(w.y1 for w in ln) - min(w.y0 for w in ln)) for ln in top_lines[start_idx:]]
    med_h = statistics.median(heights) if heights else 20.0

    for ln in top_lines[start_idx:]:
        line_text = " ".join(w.text for w in ln)
        if AUTO_STOP_RE.search(line_text):
            break
        cur_y0 = min(w.y0 for w in ln)
        cur_y1 = max(w.y1 for w in ln)
        if prev_y1 is not None and (cur_y0 - prev_y1) > 2.2 * med_h:
            break
        selected_words.extend(ln)
        prev_y1 = cur_y1
        if len(selected_words) >= 60:
            break
    return selected_words


def build_specs_from_xlsx(
    xlsx_path: Path,
    pdf_path: Path,
    dpi: int,
    workers: int,
    min_page_conf: float,
    min_good_ratio: float,
    selected_pages: set[int] | None,
) -> list[dict]:
    """Read column B/D from an output .xlsx file and align rows to PDF start pages."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    try:
        ws = wb.active
        rows: list[tuple[str, str]] = []
        for row in ws.iter_rows(min_row=5, values_only=True):
            if not row or len(row) < 4:
                continue
            trich_yeu = str(row[3]).strip() if row[3] is not None else ""
            if not trich_yeu:
                continue
            so_kh = str(row[1]).strip() if row[1] is not None else ""
            rows.append((so_kh, trich_yeu))
    finally:
        wb.close()

    if not rows:
        return []

    with pymupdf.open(pdf_path) as doc:
        total_pages = len(doc)

    if len(rows) == total_pages:
        items = [{"page": idx + 1, "trich_yeu": ty} for idx, (_, ty) in enumerate(rows)]
    else:
        # Multi-page documents: scan top 55% of all pages to find [MOI] start pages
        jobs = [
            (idx, str(pdf_path), dpi, 0.55, "vie", min_page_conf, min_good_ratio)
            for idx in range(total_pages)
        ]
        results: dict[int, PageOCRResult] = {}
        max_w = workers if workers > 0 else min(len(jobs), max(2, (os.cpu_count() or 4)))
        with ProcessPoolExecutor(max_workers=max_w) as pool:
            for res in pool.map(ocr_page_worker, jobs):
                results[res.page_num] = res

        start_pages = [p for p in range(1, total_pages + 1) if results[p].likely_doc_start]
        if len(start_pages) < len(rows):
            # Supplement with readable pages that contain "Số:" or doc headers if OCR missed a tag
            for p in range(1, total_pages + 1):
                if p in start_pages:
                    continue
                txt = " ".join(w.text for w in results[p].words[:35])
                if re.search(r"\bsố\s*[:/]", txt, flags=re.IGNORECASE):
                    start_pages.append(p)
            start_pages.sort()

        items = []
        cursor = 0
        for so_kh, ty in rows:
            if cursor >= len(start_pages):
                break
            chosen_page = start_pages[cursor]
            if so_kh:
                so_num = tokenize_vi(so_kh.split("/", 1)[0])
                # Look ahead briefly if an intermediate stray page got tagged [MOI]
                for probe_idx in range(cursor, min(len(start_pages), cursor + 3)):
                    p_num = start_pages[probe_idx]
                    p_toks = [tok for w in results[p_num].words[:45] for tok in w.tokens]
                    if so_num and all(t in p_toks for t in so_num):
                        chosen_page = p_num
                        cursor = probe_idx
                        break
            items.append({"page": chosen_page, "trich_yeu": ty})
            cursor += 1

    if selected_pages is not None:
        items = [it for it in items if int(it["page"]) in selected_pages]
    return items


def _normalize_list_field(val: object) -> list[str]:
    if val is None:
        return []
    if isinstance(val, str):
        s = val.strip()
        return [s] if s else []
    if isinstance(val, list):
        return [str(x).strip() for x in val if x is not None and str(x).strip()]
    return [str(val).strip()]


def load_spec_items(spec_path: Path, selected_pages: set[int] | None) -> list[dict]:
    """Load spec items from a JSON list or {'items': [...]} object."""
    raw = json.loads(spec_path.read_text(encoding="utf-8"))
    items = raw["items"] if isinstance(raw, dict) and "items" in raw else raw
    if not isinstance(items, list):
        raise ValueError("Spec JSON phải là list hoặc object có khóa 'items'.")
    if selected_pages is not None:
        items = [it for it in items if int(it["page"]) in selected_pages]
    return items


def run_highlight(
    input_pdf: Path,
    output_pdf: Path,
    spec_path: Path | None = None,
    from_xlsx: Path | None = None,
    auto_mode: bool = False,
    dpi: int = 180,
    workers: int = 0,
    pages_spec: str | None = None,
    min_page_conf: float = 55.0,
    min_good_ratio: float = 0.45,
    min_match_score: float = 0.68,
    opacity: float = DEFAULT_OPACITY,
    report_path: Path | None = None,
) -> dict:
    """Execute OCR matching and write the highlighted copy to output_pdf."""
    t0 = time.perf_counter()
    if output_pdf.resolve() == input_pdf.resolve():
        raise ValueError("output_pdf không được trùng input_pdf (phải giữ nguyên PDF gốc).")
    if not input_pdf.is_file():
        raise FileNotFoundError(f"Không tìm thấy PDF đầu vào: {input_pdf}")

    with pymupdf.open(input_pdf) as doc:
        total_pages = len(doc)

    selected_pages = parse_page_selection(pages_spec, total_pages) if pages_spec else None

    if spec_path:
        items = load_spec_items(spec_path, selected_pages)
    elif from_xlsx:
        items = build_specs_from_xlsx(
            from_xlsx,
            input_pdf,
            dpi=dpi,
            workers=workers,
            min_page_conf=min_page_conf,
            min_good_ratio=min_good_ratio,
            selected_pages=selected_pages,
        )
    elif auto_mode:
        target_list = sorted(selected_pages) if selected_pages is not None else list(range(1, total_pages + 1))
        items = [{"page": p, "_auto": True} for p in target_list]
    else:
        raise ValueError("Cần chỉ định một trong các chế độ: --spec, --from-xlsx hoặc --auto.")

    skipped_pages: list[dict] = []
    ocr_jobs: list[tuple[int, str, int, float, str, float, float]] = []
    parsed_items: list[dict] = []

    for item in items:
        page_num = int(item["page"])
        if not (1 <= page_num <= total_pages):
            continue
        if item.get("skip"):
            skipped_pages.append({"page": page_num, "reason": item.get("reason") or "Được đánh dấu bỏ qua (skip=true)"})
            continue

        if item.get("_auto"):
            parsed_items.append({"page": page_num, "auto": True, "title_cands": [], "body_targets": []})
            ocr_jobs.append((page_num - 1, str(input_pdf), dpi, 0.60, "vie", min_page_conf, min_good_ratio))
            continue

        explicit_titles = _normalize_list_field(item.get("title"))
        explicit_bodies = _normalize_list_field(item.get("body"))
        trich_yeu = str(item.get("trich_yeu") or "").strip()

        if explicit_titles:
            title_cands = explicit_titles
            body_targets = explicit_bodies
        elif trich_yeu:
            title_cands, derived_bodies = split_trich_yeu(trich_yeu)
            body_targets = explicit_bodies or derived_bodies
        else:
            title_cands = []
            body_targets = explicit_bodies

        parsed_items.append(
            {
                "page": page_num,
                "auto": False,
                "title_cands": title_cands,
                "body_targets": body_targets,
            }
        )
        top_ratio = 1.0 if body_targets else 0.70
        ocr_jobs.append((page_num - 1, str(input_pdf), dpi, top_ratio, "vie", min_page_conf, min_good_ratio))

    # Deduplicate OCR jobs per page (keep the larger top_ratio if same page appears twice)
    dedup_jobs: dict[int, tuple[int, str, int, float, str, float, float]] = {}
    for job in ocr_jobs:
        p_idx = job[0]
        if p_idx not in dedup_jobs or job[3] > dedup_jobs[p_idx][3]:
            dedup_jobs[p_idx] = job

    ocr_map: dict[int, PageOCRResult] = {}
    if dedup_jobs:
        job_list = list(dedup_jobs.values())
        max_w = workers if workers > 0 else min(len(job_list), max(2, (os.cpu_count() or 4)))
        with ProcessPoolExecutor(max_workers=max_w) as pool:
            futures = [pool.submit(ocr_page_worker, job) for job in job_list]
            for fut in as_completed(futures):
                res = fut.result()
                ocr_map[res.page_num] = res

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(input_pdf)
    highlighted_page_set: set[int] = set()
    title_highlights = 0
    body_highlights = 0
    unmatched_items: list[dict] = []
    skipped_page_nums = {s["page"] for s in skipped_pages}

    try:
        for entry in parsed_items:
            p_num = entry["page"]
            ocr_res = ocr_map.get(p_num)
            if ocr_res is None:
                continue
            if ocr_res.unreadable:
                if p_num not in skipped_page_set:
                    skipped_pages.append({"page": p_num, "reason": ocr_res.unreadable_reason})
                    skipped_page_set.add(p_num)
                continue

            page = doc[p_num - 1]
            if entry["auto"]:
                if not ocr_res.likely_doc_start:
                    continue
                auto_words = detect_auto_title_span(ocr_res)
                if auto_words:
                    cnt = add_span_highlights(
                        page, auto_words, ocr_res.pix_w, ocr_res.pix_h, TITLE_COLOR, opacity, "Tiêu đề (Auto)"
                    )
                    if cnt > 0:
                        title_highlights += 1
                        highlighted_page_set.add(p_num)
                continue

            title_bottom_frac = 0.20
            if entry["title_cands"]:
                t_hit = find_best_title_match(entry["title_cands"], ocr_res.words, ocr_res.pix_h, min_match_score)
                if t_hit is not None:
                    span_words, _ = t_hit
                    cnt = add_span_highlights(
                        page, span_words, ocr_res.pix_w, ocr_res.pix_h, TITLE_COLOR, opacity, "Tiêu đề (Cột D)"
                    )
                    if cnt > 0:
                        title_highlights += 1
                        highlighted_page_set.add(p_num)
                    title_bottom_frac = max(w.y1 for w in span_words) / max(1, ocr_res.pix_h)
                else:
                    unmatched_items.append({"page": p_num, "kind": "title", "text": entry["title_cands"][0]})

            for b_query in entry["body_targets"]:
                y_min = max(0.18, title_bottom_frac - 0.01)
                b_hit = find_best_span(
                    b_query,
                    ocr_res.words,
                    pix_h=ocr_res.pix_h,
                    y_min_frac=y_min,
                    y_max_frac=1.0,
                    min_score=min_match_score,
                    exclude_header=False,
                    prefer_first=True,
                )
                if b_hit is None and y_min > 0.25:
                    # Retry wider upper bound in case body target sits near top of a continuation page
                    b_hit = find_best_span(
                        b_query,
                        ocr_res.words,
                        pix_h=ocr_res.pix_h,
                        y_min_frac=0.10,
                        y_max_frac=1.0,
                        min_score=min_match_score,
                        exclude_header=False,
                        prefer_first=True,
                    )
                if b_hit is not None:
                    span_words, _ = b_hit
                    cnt = add_span_highlights(
                        page, span_words, ocr_res.pix_w, ocr_res.pix_h, BODY_COLOR, opacity, "Đối tượng Điều 1 (Cột D)"
                    )
                    if cnt > 0:
                        body_highlights += 1
                        highlighted_page_set.add(p_num)
                else:
                    unmatched_items.append({"page": p_num, "kind": "body", "text": b_query})

        doc.save(output_pdf, garbage=3, deflate=True)
    finally:
        doc.close()

    skipped_pages.sort(key=lambda x: x["page"])
    summary = {
        "input_pdf": str(input_pdf),
        "output_pdf": str(output_pdf),
        "total_pages": total_pages,
        "targeted_pages": len({entry["page"] for entry in parsed_items}) + len(
            [s for s in skipped_pages if "skip=true" in s["reason"]]
        ),
        "highlighted_pages": len(highlighted_page_set),
        "title_highlights": title_highlights,
        "body_highlights": body_highlights,
        "skipped_pages": skipped_pages,
        "unmatched_items": unmatched_items,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Highlight printed document titles and body targets (Điều 1) on PDF scans for manual review."
    )
    parser.add_argument("input_pdf", type=Path, help="Path to original input PDF")
    parser.add_argument("output_pdf", type=Path, help="Path to highlighted output PDF (e.g., output/9-41_highlight.pdf)")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--spec", type=Path, help="JSON spec listing per-page title & body targets")
    mode_group.add_argument("--from-xlsx", type=Path, help="Derive title & body targets from an exported .xlsx file")
    mode_group.add_argument("--auto", action="store_true", help="Auto-detect printed document headers and highlight titles")
    parser.add_argument("--dpi", type=int, default=180, help="OCR render DPI (default: 180)")
    parser.add_argument("--workers", type=int, default=0, help="Parallel OCR workers (0 = auto)")
    parser.add_argument("--pages", default=None, help="Filter 1-based pages, e.g. '1-6,10'")
    parser.add_argument("--min-page-conf", type=float, default=55.0, help="Min median OCR confidence (default: 55.0)")
    parser.add_argument("--min-good-ratio", type=float, default=0.45, help="Min ratio of words with conf >= 45 (default: 0.45)")
    parser.add_argument("--min-match-score", type=float, default=0.68, help="Min fuzzy match score (default: 0.68)")
    parser.add_argument("--opacity", type=float, default=DEFAULT_OPACITY, help="Highlight opacity 0..1 (default: 0.55)")
    parser.add_argument("--report", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args()

    configure_tesseract()
    summary = run_highlight(
        input_pdf=args.input_pdf,
        output_pdf=args.output_pdf,
        spec_path=args.spec,
        from_xlsx=args.from_xlsx,
        auto_mode=args.auto,
        dpi=args.dpi,
        workers=args.workers,
        pages_spec=args.pages,
        min_page_conf=args.min_page_conf,
        min_good_ratio=args.min_good_ratio,
        min_match_score=args.min_match_score,
        opacity=args.opacity,
        report_path=args.report,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
