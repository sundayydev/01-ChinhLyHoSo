"""Fast PDF scan preparation: extract embedded images, auto-orient sideways pages,
build crisp top-crop montages, high-resolution header strips, shard manifests,
batch zoom sheets, and optional parallel OCR.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
import io
import json
import os
from pathlib import Path
import re
import sys
import time

import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageOps
import pytesseract


DEFAULT_TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
DEFAULT_TESSDATA_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "tessdata"

DOC_HEADER_PATTERNS = re.compile(
    r"(CỘNG\s*HÒA|ĐỘC\s*LẬP|ỦY\s*BAN\s*NHÂN\s*DÂN|UBND|HĐND|ĐẢNG\s*ỦY|"
    r"QUYẾT\s*ĐỊNH|KẾ\s*HOẠCH|BÁO\s*CÁO|TỜ\s*TRÌNH|THÔNG\s*BÁO|CÔNG\s*VĂN|"
    r"GIẤY\s*MỜI|BIÊN\s*BẢN|CHƯƠNG\s*TRÌNH|HƯỚNG\s*DẪN|NGHỊ\s*QUYẾT|"
    r"GIẤY\s*KHAI\s*SINH|GIẤY\s*KHAI\s*TỬ|GIẤY\s*CHỨNG\s*NHẬN|TRÍCH\s*LỤC|"
    r"SỐ\s*[:/]|/\s*(QĐ|KH|BC|TTr|TB|GM|BB|NQ|CT|CV|HD)-)",
    re.IGNORECASE,
)

VN_ORIENT_KW_RE = re.compile(
    r"(CỘNG\s*HÒA|ĐỘC\s*LẬP|ỦY\s*BAN|UBND|HĐND|ĐẢNG\s*ỦY|"
    r"QUYẾT\s*ĐỊNH|KẾ\s*HOẠCH|BÁO\s*CÁO|TỜ\s*TRÌNH|THÔNG\s*BÁO|CÔNG\s*VĂN|"
    r"CHỦ\s*TỊCH|PHÓ\s*CHỦ\s*TỊCH|TỔNG\s*CỘNG|GHI\s*CHÚ|KÈM\s*THEO|"
    r"DANH\s*SÁCH|BẢNG\s*KÊ|BIỂU|STT|HỌ\s*VÀ\s*TÊN|ĐỊA\s*CHỈ)",
    re.IGNORECASE,
)
VN_ACCENT_WORD_RE = re.compile(r"\b[A-Za-zÀ-ỹ]*[À-ỹ][A-Za-zÀ-ỹ]*\b")
CLEAN_WORD_RE = re.compile(r"\b(?:[A-ZÀ-Ỹ][a-zà-ỹ]{1,}|[a-zà-ỹ]{2,})\b")

PRESETS: dict[str, dict[str, object]] = {
    "fast": {
        "top_ratio": 1.0,
        "bottom_ratio": 0.0,
        "cols": 2,
        "rows": 2,
        "tile_w": 1000,
        "tile_h": 1420,
        "build_header_strips": False,
        "header_ratio": 0.25,
        "strip_w": 1500,
        "run_ocr": False,
        "quality": 85,
    },
    "hanh-chinh": {
        "top_ratio": 1.0,
        "bottom_ratio": 0.0,
        "cols": 2,
        "rows": 2,
        "tile_w": 1000,
        "tile_h": 1420,
        "build_header_strips": False,
        "header_ratio": 0.25,
        "strip_w": 1500,
        "run_ocr": False,
        "quality": 85,
    },
    "ho-tich": {
        "top_ratio": 1.0,
        "bottom_ratio": 0.0,
        "cols": 2,
        "rows": 2,
        "tile_w": 1000,
        "tile_h": 1420,
        "build_header_strips": False,
        "header_ratio": 0.25,
        "strip_w": 1500,
        "run_ocr": False,
        "quality": 85,
    },
    "legacy": {
        "top_ratio": 0.40,
        "bottom_ratio": 0.0,
        "cols": 2,
        "rows": 4,
        "tile_w": 900,
        "tile_h": 520,
        "build_header_strips": False,
        "header_ratio": 0.25,
        "strip_w": 1500,
        "run_ocr": True,
        "quality": 88,
    },
}


@dataclass
class PageMeta:
    page: int
    source: str
    width: int
    height: int
    applied_rotation: int = 0
    likely_doc_start: bool = False
    ocr_preview: str = ""
    ocr_lines: list[str] | None = None


def configure_tesseract() -> None:
    """Ensure pytesseract finds tesseract.exe and vie.traineddata even in fresh shells."""
    if Path(DEFAULT_TESSERACT_EXE).exists():
        pytesseract.pytesseract.tesseract_cmd = DEFAULT_TESSERACT_EXE
    if "TESSDATA_PREFIX" not in os.environ and (DEFAULT_TESSDATA_DIR / "vie.traineddata").exists():
        os.environ["TESSDATA_PREFIX"] = str(DEFAULT_TESSDATA_DIR)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load bold Arial font for crisp page labels, falling back to default."""
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        return ImageFont.load_default()


def extract_page_image(doc: pymupdf.Document, page_index: int, render_dpi: int = 180) -> tuple[Image.Image, str, bytes | None]:
    """Return a PIL RGB image for the page, preferring lossless raw JPEG extraction when orientation matches."""
    page = doc[page_index]
    if page.rotation == 0:
        candidates = []
        for img_info in page.get_images(full=True):
            xref, _, width, height = img_info[0], img_info[1], img_info[2], img_info[3]
            if width >= 500 and height >= 500:
                candidates.append((width * height, xref))
        if len(candidates) == 1:
            xref = candidates[0][1]
            extracted = doc.extract_image(xref)
            raw_bytes = extracted["image"]
            pil_img = Image.open(io.BytesIO(raw_bytes))
            pil_img = ImageOps.exif_transpose(pil_img)
            if pil_img.mode != "RGB":
                pil_img = pil_img.convert("RGB")

            rect_ratio = float(page.rect.width) / max(1.0, float(page.rect.height))
            img_ratio = pil_img.width / max(1.0, pil_img.height)
            near_square = (0.92 <= rect_ratio <= 1.08) or (0.92 <= img_ratio <= 1.08)
            same_orient = (rect_ratio > 1.0 and img_ratio > 1.0) or (rect_ratio < 1.0 and img_ratio < 1.0)
            if near_square or same_orient:
                raw_jpeg = raw_bytes if extracted.get("ext", "").lower() in ("jpg", "jpeg") else None
                return pil_img, "raw_image", raw_jpeg

    pix = page.get_pixmap(dpi=render_dpi, alpha=False)
    pil_img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return pil_img, "rendered", None


def crop_vertical_band(img: Image.Image, start_ratio: float, end_ratio: float) -> Image.Image:
    """Crop a horizontal band [start_ratio, end_ratio] from a page image."""
    y0 = max(0, min(img.height - 1, int(img.height * start_ratio)))
    y1 = max(y0 + 1, min(img.height, int(img.height * end_ratio)))
    return img.crop((0, y0, img.width, y1))


def compute_hv_ratio(img: Image.Image) -> tuple[float, int]:
    """Compute column-vs-row ink modulation ratio; >1.4 strongly indicates sideways text."""
    gray = img.convert("L")
    max_dim = max(gray.size)
    if max_dim > 240:
        scale = 240.0 / max_dim
        gray = gray.resize(
            (max(1, int(gray.width * scale)), max(1, int(gray.height * scale))),
            Image.Resampling.BILINEAR,
        )
    w, h = gray.size
    data = gray.tobytes()
    row_counts = [0] * h
    col_counts = [0] * w
    total_dark = 0

    for y in range(h):
        off = y * w
        rc = 0
        for x in range(w):
            if data[off + x] < 180:
                rc += 1
                col_counts[x] += 1
        row_counts[y] = rc
        total_dark += rc

    if total_dark < 120:
        return 0.0, total_dark

    row_mod = sum((row_counts[i] - row_counts[i - 1]) ** 2 for i in range(1, h)) / max(1, h)
    col_mod = sum((col_counts[i] - col_counts[i - 1]) ** 2 for i in range(1, w)) / max(1, w)
    return col_mod / max(1.0, row_mod), total_dark


def apply_cw_rotation(img: Image.Image, cw_deg: int) -> Image.Image:
    """Rotate PIL image clockwise by 0, 90, 180, or 270 degrees."""
    if cw_deg == 90:
        return img.transpose(Image.Transpose.ROTATE_270)
    if cw_deg == 180:
        return img.transpose(Image.Transpose.ROTATE_180)
    if cw_deg == 270:
        return img.transpose(Image.Transpose.ROTATE_90)
    return img


def _score_text_crop(crop_gray: Image.Image) -> int:
    """Score upright Vietnamese readability of a grayscale image crop via Tesseract."""
    if crop_gray.width > 1600:
        sc = 1600.0 / crop_gray.width
        crop_gray = crop_gray.resize(
            (1600, max(1, int(crop_gray.height * sc))),
            Image.Resampling.BILINEAR,
        )
    txt = pytesseract.image_to_string(crop_gray, lang="vie", config="--psm 6")
    kw_hits = len(VN_ORIENT_KW_RE.findall(txt))
    vn_words = [w for w in VN_ACCENT_WORD_RE.findall(txt) if len(w) >= 2 and len(set(w.lower())) >= 2]
    clean_words = [w for w in CLEAN_WORD_RE.findall(txt) if len(set(w.lower())) >= 2]
    return kw_hits * 20 + len(vn_words) * 3 + len(clean_words)


def score_upright_vietnamese(img: Image.Image) -> int:
    """Score how likely a candidate orientation is upright Vietnamese text."""
    top_gray = crop_vertical_band(img, 0.0, 0.40).convert("L")
    score = _score_text_crop(top_gray)
    if score < 35:
        full_gray = img.convert("L")
        score = max(score, _score_text_crop(full_gray))
    return score


def detect_cw_rotation(img: Image.Image, mode: str, hv_hint: tuple[float, int] | None = None) -> tuple[int, str]:
    """Return clockwise rotation (0, 90, 180, 270) to make the page upright, plus reason."""
    if mode == "off":
        return 0, "off"

    hv, dark = compute_hv_ratio(img) if hv_hint is None else hv_hint
    if dark < 120:
        return 0, "blank"
    if mode == "sideways" and hv < 1.40:
        return 0, f"upright(hv={hv:.2f})"

    configure_tesseract()
    gray = img.convert("L")
    max_dim = max(gray.size)
    if max_dim > 1400:
        sc = 1400.0 / max_dim
        gray = gray.resize(
            (max(1, int(gray.width * sc)), max(1, int(gray.height * sc))),
            Image.Resampling.BILINEAR,
        )

    osd_rot: int | None = None
    osd_conf = 0.0
    try:
        osd = pytesseract.image_to_osd(gray, output_type=pytesseract.Output.DICT)
        osd_rot = int(osd.get("rotate", 0))
        osd_conf = float(osd.get("orientation_conf", 0.0))
    except Exception:
        osd_rot = None

    if mode == "all" and hv < 1.40:
        if osd_rot == 180 and osd_conf >= 4.0:
            return 180, f"osd(180,conf={osd_conf:.1f},hv={hv:.2f})"
        return 0, f"upright(hv={hv:.2f})"

    if osd_rot == 0 and osd_conf >= 4.0:
        return 0, f"osd_upright(0,conf={osd_conf:.1f},hv={hv:.2f})"

    if osd_rot in (90, 270) and osd_conf >= 3.0:
        return osd_rot, f"osd({osd_rot},conf={osd_conf:.1f},hv={hv:.2f})"

    s270 = score_upright_vietnamese(apply_cw_rotation(img, 270))
    s90 = score_upright_vietnamese(apply_cw_rotation(img, 90))
    s0 = score_upright_vietnamese(img)

    if s90 > s270 * 1.15 and s90 >= s270 + 15:
        best_rot, best_score, other_score = 90, s90, s270
    else:
        best_rot, best_score, other_score = 270, s270, s90

    if best_score > s0 * 1.2 or (hv >= 2.5 and best_score >= s0):
        return best_rot, f"ocr_fallback({best_rot}:{best_score} vs {90 if best_rot == 270 else 270}:{other_score} vs 0:{s0}, hv={hv:.2f})"
    return 0, f"upright_fallback(0:{s0} vs {best_rot}:{best_score}, hv={hv:.2f})"


def parse_rotate_overrides(spec: str | None, total_pages: int) -> dict[int, int]:
    """Parse '--rotate-pages' like '12:270,48:90,10-11:180' or 'all:90' into {page_num: cw_deg}."""
    overrides: dict[int, int] = {}
    if not spec:
        return overrides
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" not in part:
            raise ValueError(f"Định dạng --rotate-pages không hợp lệ (cần <trang>:<góc>): {part!r}")
        pages_part, angle_part = part.rsplit(":", 1)
        angle = int(angle_part.strip())
        if angle not in (0, 90, 180, 270):
            raise ValueError(f"Góc xoay chỉ hỗ trợ 0, 90, 180, 270 (nhận {angle})")
        pages_part = pages_part.strip()
        if pages_part.lower() == "all":
            for pnum in range(1, total_pages + 1):
                overrides[pnum] = angle
        else:
            for idx in parse_page_selection(pages_part, total_pages):
                overrides[idx + 1] = angle
    return overrides


def resolve_batch_orientations(
    batch_pages: list[tuple[int, Image.Image, str, bytes | None]],
    auto_orient: str,
    rotate_overrides: dict[int, int],
) -> list[tuple[int, Image.Image, str, bytes | None, int, str]]:
    """Detect and apply upright orientation for a batch of pages in parallel."""
    results: dict[int, tuple[int, str]] = {}
    need_detect: list[tuple[int, Image.Image, tuple[float, int] | None]] = []

    for page_num, img, _, _ in batch_pages:
        if page_num in rotate_overrides:
            results[page_num] = (rotate_overrides[page_num], "manual")
        elif auto_orient == "off":
            results[page_num] = (0, "off")
        else:
            hv_hint = compute_hv_ratio(img)
            hv, dark = hv_hint
            if dark < 120:
                results[page_num] = (0, "blank")
            elif auto_orient == "sideways" and hv < 1.40:
                results[page_num] = (0, f"upright(hv={hv:.2f})")
            else:
                need_detect.append((page_num, img, hv_hint))

    if need_detect:
        max_workers = min(len(need_detect), max(2, min(8, os.cpu_count() or 4)))
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            fut_map = {
                pool.submit(detect_cw_rotation, img, auto_orient, hv_hint): page_num
                for page_num, img, hv_hint in need_detect
            }
            for fut in as_completed(fut_map):
                pnum = fut_map[fut]
                results[pnum] = fut.result()

    oriented: list[tuple[int, Image.Image, str, bytes | None, int, str]] = []
    for page_num, img, source, raw_jpeg in batch_pages:
        cw_deg, reason = results[page_num]
        if cw_deg != 0:
            img = apply_cw_rotation(img, cw_deg)
            raw_jpeg = None
        oriented.append((page_num, img, source, raw_jpeg, cw_deg, reason))
    return oriented


def crop_top_bytes(pil_img: Image.Image, top_ratio: float, max_ocr_width: int = 1400) -> bytes:
    """Crop the top region of a page and encode as fast in-memory JPEG for OCR workers."""
    top_img = crop_vertical_band(pil_img, 0.0, top_ratio).convert("L")
    if top_img.width > max_ocr_width:
        scale = max_ocr_width / top_img.width
        top_img = top_img.resize((max_ocr_width, max(1, int(top_img.height * scale))), Image.Resampling.BILINEAR)
    buf = io.BytesIO()
    top_img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def run_ocr_task(args: tuple[int, bytes, str]) -> tuple[int, list[str], bool]:
    """Worker function to run Tesseract OCR on a single cropped page buffer."""
    page_num, img_bytes, lang = args
    configure_tesseract()
    img = Image.open(io.BytesIO(img_bytes))
    text = pytesseract.image_to_string(img, lang=lang, config="--psm 6")
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]
    joined = " | ".join(lines[:10])
    likely_start = bool(DOC_HEADER_PATTERNS.search(joined))
    return page_num, lines, likely_start


def paste_top_and_optional_bottom(
    sheet: Image.Image,
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    slot_w: int,
    slot_h: int,
    top_img: Image.Image,
    bottom_img: Image.Image | None,
    divider_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    """Resize and paste a top crop (and optional bottom crop with crimson divider) into a box."""
    if bottom_img is None:
        thumb = top_img.copy()
        thumb.thumbnail((slot_w, slot_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x0 + (slot_w - thumb.width) // 2, y0))
        return

    divider_h = 20
    avail_h = max(20, slot_h - divider_h)
    max_src_w = max(top_img.width, bottom_img.width)
    total_src_h = top_img.height + bottom_img.height
    scale = min(slot_w / max_src_w, avail_h / total_src_h)

    top_resized = top_img.resize(
        (max(1, int(top_img.width * scale)), max(1, int(top_img.height * scale))),
        Image.Resampling.LANCZOS,
    )
    bot_resized = bottom_img.resize(
        (max(1, int(bottom_img.width * scale)), max(1, int(bottom_img.height * scale))),
        Image.Resampling.LANCZOS,
    )

    top_x = x0 + (slot_w - top_resized.width) // 2
    sheet.paste(top_resized, (top_x, y0))

    div_y = y0 + top_resized.height
    draw.rectangle([x0, div_y, x0 + slot_w - 1, div_y + 3], fill=(185, 28, 28))
    draw.rectangle([x0, div_y + 4, x0 + slot_w - 1, div_y + divider_h - 1], fill=(120, 20, 24))
    draw.text((x0 + 8, div_y + 4), "CUỐI TRANG (CHỮ KÝ / NGÀY ĐĂNG KÝ)", fill=(255, 245, 220), font=divider_font)

    bot_x = x0 + (slot_w - bot_resized.width) // 2
    sheet.paste(bot_resized, (bot_x, div_y + divider_h))


def format_page_label(page_num: int, cw_deg: int) -> str:
    """Format banner label for a page tile."""
    return f"TRANG {page_num:03d} [XOAY {cw_deg}°]" if cw_deg else f"TRANG {page_num:03d}"


def build_montage_sheet(
    chunk: list[tuple[int, Image.Image, Image.Image | None, int]],
    out_path: Path,
    cols: int,
    rows: int,
    tile_w: int,
    tile_h: int,
    quality: int = 88,
) -> Path:
    """Stitch up to cols*rows page crops into one crisp JPEG montage sheet."""
    header_h = 34
    cell_h = tile_h + header_h
    font = load_font(22)
    divider_font = load_font(12)

    sheet = Image.new("RGB", (cols * tile_w, rows * cell_h), (235, 235, 235))
    draw = ImageDraw.Draw(sheet)

    for pos, (page_num, top_img, bottom_img, cw_deg) in enumerate(chunk):
        c = pos % cols
        r = pos // cols
        x0 = c * tile_w
        y0 = r * cell_h

        draw.rectangle([x0, y0, x0 + tile_w - 1, y0 + header_h - 1], fill=(24, 24, 28))
        draw.text((x0 + 12, y0 + 5), format_page_label(page_num, cw_deg), fill=(255, 224, 66), font=font)

        paste_top_and_optional_bottom(
            sheet=sheet,
            draw=draw,
            x0=x0 + 2,
            y0=y0 + header_h + 2,
            slot_w=tile_w - 4,
            slot_h=tile_h - 4,
            top_img=top_img,
            bottom_img=bottom_img,
            divider_font=divider_font,
        )
        draw.rectangle([x0, y0, x0 + tile_w - 1, y0 + cell_h - 1], outline=(160, 160, 160), width=1)

    sheet.save(out_path, format="JPEG", quality=quality, optimize=False)
    return out_path


def build_vertical_strip_sheet(
    items: list[tuple[int, Image.Image, Image.Image | None, int]],
    out_path: Path,
    target_w: int = 1500,
    quality: int = 90,
) -> Path:
    """Stack cropped strips vertically in a 1-column high-res sheet with page headers."""
    header_h = 34
    divider_h = 22
    gap_h = 4
    font = load_font(22)
    divider_font = load_font(13)

    rendered_blocks: list[tuple[int, int, Image.Image, Image.Image | None, int]] = []
    total_h = 0
    for page_num, top_img, bottom_img, cw_deg in items:
        top_scale = target_w / top_img.width
        top_resized = top_img.resize(
            (target_w, max(1, int(top_img.height * top_scale))),
            Image.Resampling.LANCZOS,
        )
        bot_resized: Image.Image | None = None
        block_h = header_h + top_resized.height + gap_h
        if bottom_img is not None:
            bot_scale = target_w / bottom_img.width
            bot_resized = bottom_img.resize(
                (target_w, max(1, int(bottom_img.height * bot_scale))),
                Image.Resampling.LANCZOS,
            )
            block_h += divider_h + bot_resized.height
        rendered_blocks.append((page_num, cw_deg, top_resized, bot_resized, block_h))
        total_h += block_h

    sheet = Image.new("RGB", (target_w, max(1, total_h)), (242, 242, 242))
    draw = ImageDraw.Draw(sheet)

    y_cursor = 0
    for page_num, cw_deg, top_resized, bot_resized, block_h in rendered_blocks:
        draw.rectangle([0, y_cursor, target_w - 1, y_cursor + header_h - 1], fill=(24, 24, 28))
        draw.text((14, y_cursor + 5), format_page_label(page_num, cw_deg), fill=(255, 224, 66), font=font)
        sheet.paste(top_resized, (0, y_cursor + header_h))

        if bot_resized is not None:
            div_y = y_cursor + header_h + top_resized.height
            draw.rectangle([0, div_y, target_w - 1, div_y + 3], fill=(185, 28, 28))
            draw.rectangle([0, div_y + 4, target_w - 1, div_y + divider_h - 1], fill=(120, 20, 24))
            draw.text((14, div_y + 4), "CUỐI TRANG (CHỮ KÝ / NGÀY ĐĂNG KÝ)", fill=(255, 245, 220), font=divider_font)
            sheet.paste(bot_resized, (0, div_y + divider_h))

        draw.rectangle([0, y_cursor, target_w - 1, y_cursor + block_h - 1], outline=(160, 160, 160), width=1)
        y_cursor += block_h

    sheet.save(out_path, format="JPEG", quality=quality, optimize=False)
    return out_path


def parse_page_selection(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page ranges like '1,5,10-12' into sorted 0-based indices."""
    indices: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = max(1, int(start_s))
            end = min(total_pages, int(end_s))
            indices.update(range(start - 1, end))
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                indices.add(p - 1)
    return sorted(indices)


def run_zoom_pages(
    doc: pymupdf.Document,
    out_dir: Path,
    zoom_spec: str,
    zoom_region: str,
    strip_w: int = 1500,
    auto_orient: str = "sideways",
    rotate_overrides: dict[int, int] | None = None,
) -> dict:
    """Create crisp 1-column stacked zoom-review JPEGs for flagged pages (auto-oriented)."""
    t0 = time.perf_counter()
    selected = parse_page_selection(zoom_spec, len(doc))
    raw_batch = [(idx + 1, *extract_page_image(doc, idx)) for idx in selected]
    oriented = resolve_batch_orientations(raw_batch, auto_orient, rotate_overrides or {})

    blocks: list[tuple[int, Image.Image, Image.Image | None, int]] = []
    rotated_list: list[dict[str, object]] = []
    for pnum, img, _, _, cw_deg, reason in oriented:
        if cw_deg != 0:
            rotated_list.append({"page": pnum, "cw_rotate": cw_deg, "reason": reason})
        if zoom_region == "top":
            blocks.append((pnum, crop_vertical_band(img, 0.0, 0.32), None, cw_deg))
        elif zoom_region == "bottom":
            blocks.append((pnum, crop_vertical_band(img, 0.70, 1.0), None, cw_deg))
        elif zoom_region == "both":
            blocks.append((pnum, crop_vertical_band(img, 0.0, 0.32), crop_vertical_band(img, 0.72, 1.0), cw_deg))
        else:  # "full"
            blocks.append((pnum, img, None, cw_deg))

    per_zoom_sheet = 4 if zoom_region in ("top", "bottom") else 2
    saved: list[str] = []
    for s_idx in range(0, len(blocks), per_zoom_sheet):
        chunk = blocks[s_idx : s_idx + per_zoom_sheet]
        out_path = out_dir / f"zoom-review-{s_idx // per_zoom_sheet + 1:02d}.jpg"
        build_vertical_strip_sheet(chunk, out_path, target_w=strip_w, quality=92)
        saved.append(str(out_path))

    return {
        "mode": "zoom_pages",
        "region": zoom_region,
        "pages": [idx + 1 for idx in selected],
        "rotated_pages": rotated_list,
        "files": saved,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }


def build_shards(
    total_pages: int,
    per_sheet: int,
    shard_pages: int,
    montage_manifest: list[dict[str, object]],
    strip_manifest: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Group montages and header strips into balanced page shards."""
    if not montage_manifest:
        return []
    sheets_per_shard = max(1, round(shard_pages / per_sheet))
    shards: list[dict[str, object]] = []
    for s_idx in range(0, len(montage_manifest), sheets_per_shard):
        m_slice = montage_manifest[s_idx : s_idx + sheets_per_shard]
        h_slice = strip_manifest[s_idx : s_idx + sheets_per_shard] if strip_manifest else []
        p_start = min(p for item in m_slice for p in item["pages"])  # type: ignore[arg-type]
        p_end = max(p for item in m_slice for p in item["pages"])  # type: ignore[arg-type]
        shard_num = len(shards) + 1
        shards.append(
            {
                "shard_id": shard_num,
                "chunk_file": f"chunks/chunk_{shard_num:02d}.json",
                "page_start": p_start,
                "page_end": min(total_pages, p_end),
                "montages": [item["file"] for item in m_slice],
                "header_strips": [item["file"] for item in h_slice],
            }
        )
    return shards


def process_pdf(
    pdf_path: Path,
    out_dir: Path,
    preset: str = "fast",
    top_ratio: float | None = None,
    bottom_ratio: float | None = None,
    cols: int | None = None,
    rows: int | None = None,
    tile_w: int | None = None,
    tile_h: int | None = None,
    build_header_strips: bool | None = None,
    header_ratio: float | None = None,
    strip_w: int | None = None,
    run_ocr: bool | None = None,
    ocr_lang: str = "vie",
    workers: int = 0,
    shard_pages: int = 16,
    save_pages: bool = False,
    save_crops: bool = False,
    extract_pages_spec: str | None = None,
    zoom_pages_spec: str | None = None,
    zoom_region: str = "top",
    auto_orient: str = "sideways",
    rotate_pages_spec: str | None = None,
) -> dict:
    """Process a PDF into upright montages, header strips, shard manifest, and optional OCR."""
    t0 = time.perf_counter()
    cfg = PRESETS[preset]
    eff_top_ratio = float(cfg["top_ratio"]) if top_ratio is None else top_ratio
    eff_bottom_ratio = float(cfg["bottom_ratio"]) if bottom_ratio is None else bottom_ratio
    eff_cols = int(cfg["cols"]) if cols is None else cols
    eff_rows = int(cfg["rows"]) if rows is None else rows
    eff_tile_w = int(cfg["tile_w"]) if tile_w is None else tile_w
    eff_tile_h = int(cfg["tile_h"]) if tile_h is None else tile_h
    eff_headers = bool(cfg["build_header_strips"]) if build_header_strips is None else build_header_strips
    eff_header_ratio = float(cfg["header_ratio"]) if header_ratio is None else header_ratio
    eff_strip_w = int(cfg["strip_w"]) if strip_w is None else strip_w
    eff_run_ocr = bool(cfg["run_ocr"]) if run_ocr is None else run_ocr
    eff_quality = int(cfg.get("quality", 85))

    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    rotate_overrides = parse_rotate_overrides(rotate_pages_spec, total_pages)

    if extract_pages_spec:
        pages_dir = out_dir / "pages"
        pages_dir.mkdir(parents=True, exist_ok=True)
        selected = parse_page_selection(extract_pages_spec, total_pages)
        raw_batch = [(idx + 1, *extract_page_image(doc, idx)) for idx in selected]
        oriented = resolve_batch_orientations(raw_batch, auto_orient, rotate_overrides)
        exported = []
        rotated_list = []
        for page_num, img, _, raw_jpeg, cw_deg, reason in oriented:
            if cw_deg != 0:
                rotated_list.append({"page": page_num, "cw_rotate": cw_deg, "reason": reason})
            p_path = pages_dir / f"page-{page_num:03d}.jpg"
            if raw_jpeg:
                p_path.write_bytes(raw_jpeg)
            else:
                img.save(p_path, format="JPEG", quality=90)
            exported.append(str(p_path))
        doc.close()
        return {
            "mode": "extract_pages",
            "rotated_pages": rotated_list,
            "exported": exported,
            "elapsed_sec": round(time.perf_counter() - t0, 2),
        }

    if zoom_pages_spec:
        result = run_zoom_pages(
            doc,
            out_dir,
            zoom_pages_spec,
            zoom_region,
            strip_w=eff_strip_w,
            auto_orient=auto_orient,
            rotate_overrides=rotate_overrides,
        )
        doc.close()
        return result

    pages_dir = out_dir / "pages"
    crops_dir = out_dir / "crops"
    if save_pages:
        pages_dir.mkdir(parents=True, exist_ok=True)
    if save_crops:
        crops_dir.mkdir(parents=True, exist_ok=True)

    per_sheet = eff_cols * eff_rows
    meta_list: list[PageMeta] = []
    montage_manifest: list[dict[str, object]] = []
    strip_manifest: list[dict[str, object]] = []
    rotated_pages: list[dict[str, object]] = []
    ocr_jobs: list[tuple[int, bytes, str]] = []
    embedded_text_pages: dict[int, str] = {}
    sheet_idx = 0
    orient_sec = 0.0

    for batch_start in range(0, total_pages, per_sheet):
        batch_end = min(total_pages, batch_start + per_sheet)
        raw_batch = [(idx + 1, *extract_page_image(doc, idx)) for idx in range(batch_start, batch_end)]

        t_ori0 = time.perf_counter()
        oriented_batch = resolve_batch_orientations(raw_batch, auto_orient, rotate_overrides)
        orient_sec += time.perf_counter() - t_ori0

        montage_batch: list[tuple[int, Image.Image, Image.Image | None, int]] = []
        strip_batch: list[tuple[int, Image.Image, Image.Image | None, int]] = []

        for page_num, img, source, raw_jpeg, cw_deg, reason in oriented_batch:
            if cw_deg != 0:
                rotated_pages.append({"page": page_num, "cw_rotate": cw_deg, "reason": reason})

            if save_pages:
                p_path = pages_dir / f"page-{page_num:03d}.jpg"
                if raw_jpeg:
                    p_path.write_bytes(raw_jpeg)
                else:
                    img.save(p_path, format="JPEG", quality=90)

            top_img = crop_vertical_band(img, 0.0, eff_top_ratio)
            bottom_img = crop_vertical_band(img, max(0.0, 1.0 - eff_bottom_ratio), 1.0) if eff_bottom_ratio > 0 else None

            if save_crops:
                top_img.save(crops_dir / f"top-{page_num:03d}.jpg", format="JPEG", quality=90)

            montage_batch.append((page_num, top_img, bottom_img, cw_deg))
            if eff_headers:
                header_img = crop_vertical_band(img, 0.0, eff_header_ratio)
                strip_batch.append((page_num, header_img, None, cw_deg))

            meta_list.append(
                PageMeta(
                    page=page_num,
                    source=source,
                    width=img.width,
                    height=img.height,
                    applied_rotation=cw_deg,
                )
            )

            if eff_run_ocr:
                embedded = doc[page_num - 1].get_text("text").strip()
                if embedded:
                    embedded_text_pages[page_num] = embedded
                else:
                    ocr_jobs.append((page_num, crop_top_bytes(img, eff_top_ratio), ocr_lang))

        sheet_idx += 1
        m_name = f"montage-{sheet_idx:02d}.jpg"
        build_montage_sheet(
            montage_batch,
            out_dir / m_name,
            cols=eff_cols,
            rows=eff_rows,
            tile_w=eff_tile_w,
            tile_h=eff_tile_h,
            quality=eff_quality,
        )
        montage_manifest.append({"file": m_name, "pages": [p for p, _, _, _ in montage_batch]})

        if eff_headers and strip_batch:
            s_name = f"header-strip-{sheet_idx:02d}.jpg"
            build_vertical_strip_sheet(strip_batch, out_dir / s_name, target_w=eff_strip_w, quality=90)
            strip_manifest.append({"file": s_name, "pages": [p for p, _, _, _ in strip_batch]})

    doc.close()
    t_prep = time.perf_counter()

    if eff_run_ocr:
        ocr_results: dict[int, tuple[list[str], bool]] = {}
        for page_num, txt in embedded_text_pages.items():
            lines = [re.sub(r"\s+", " ", ln).strip() for ln in txt.splitlines() if ln.strip()]
            ocr_results[page_num] = (lines, bool(DOC_HEADER_PATTERNS.search(" | ".join(lines[:10]))))

        if ocr_jobs:
            max_workers = workers if workers > 0 else min(len(ocr_jobs), max(2, (os.cpu_count() or 4)))
            with ProcessPoolExecutor(max_workers=max_workers) as pool:
                futures = [pool.submit(run_ocr_task, job) for job in ocr_jobs]
                for fut in as_completed(futures):
                    p_num, lines, likely_start = fut.result()
                    ocr_results[p_num] = (lines, likely_start)

        summary_lines = []
        for meta in meta_list:
            if meta.page in ocr_results:
                lines, likely_start = ocr_results[meta.page]
                meta.likely_doc_start = likely_start
                meta.ocr_lines = lines
                meta.ocr_preview = " | ".join(lines[:6])
            tag = "[MOI]" if meta.likely_doc_start else "[---]"
            summary_lines.append(f"P{meta.page:03d} {tag} {meta.ocr_preview}")

        (out_dir / "ocr_index.json").write_text(
            json.dumps([asdict(m) for m in meta_list], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (out_dir / "ocr_index.txt").write_text("\n".join(summary_lines), encoding="utf-8")

    shards = build_shards(total_pages, per_sheet, shard_pages, montage_manifest, strip_manifest)
    manifest_data = {
        "pdf": str(pdf_path),
        "stem": pdf_path.stem,
        "total_pages": total_pages,
        "preset": preset,
        "per_sheet": per_sheet,
        "ocr_enabled": eff_run_ocr,
        "auto_orient": auto_orient,
        "rotated_pages": rotated_pages,
        "montages": montage_manifest,
        "header_strips": strip_manifest,
        "shards": shards,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8")

    t_end = time.perf_counter()
    return {
        "pdf": str(pdf_path),
        "preset": preset,
        "auto_orient": auto_orient,
        "pages": total_pages,
        "rotated_pages_count": len(rotated_pages),
        "montages": len(montage_manifest),
        "header_strips": len(strip_manifest),
        "shards": len(shards),
        "orient_sec": round(orient_sec, 2),
        "extract_montage_sec": round(t_prep - t0, 2),
        "ocr_sec": round(t_end - t_prep, 2),
        "total_sec": round(t_end - t0, 2),
        "manifest": str(manifest_path),
        "out_dir": str(out_dir),
    }


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Fast PDF image extraction, auto-orientation, crisp montages, high-res header strips, batch zoom, and optional OCR."
    )
    parser.add_argument("pdf", type=Path, help="Path to input PDF file")
    parser.add_argument("out", type=Path, help="Output directory (e.g., temp/28-132)")
    parser.add_argument(
        "--preset",
        choices=sorted(PRESETS.keys()),
        default="fast",
        help="Preparation preset: fast/hanh-chinh/ho-tich (2x2 full page, default), or legacy (2x4 + OCR)",
    )
    parser.add_argument(
        "--auto-orient",
        choices=["sideways", "all", "off"],
        default="sideways",
        help="Auto-flip rotated pages upright: sideways (default, fast), all (checks 180 deg too), or off",
    )
    parser.add_argument(
        "--rotate-pages",
        default=None,
        help="Manual CW rotation overrides (e.g., '12:270,48:90,50-51:180' or 'all:90')",
    )
    parser.add_argument("--top-ratio", type=float, default=None, help="Override top crop ratio")
    parser.add_argument("--bottom-ratio", type=float, default=None, help="Override bottom crop ratio")
    parser.add_argument("--cols", type=int, default=None, help="Override montage columns")
    parser.add_argument("--rows", type=int, default=None, help="Override montage rows")
    parser.add_argument("--tile-w", type=int, default=None, help="Override montage tile width in px")
    parser.add_argument("--tile-h", type=int, default=None, help="Override montage tile height in px")
    parser.add_argument("--header-ratio", type=float, default=None, help="Override header strip top ratio (default: 0.25)")
    parser.add_argument("--strip-w", type=int, default=None, help="Override header/zoom strip width in px (default: 1500)")
    parser.add_argument("--with-header-strips", action="store_true", help="Enable high-res header-strip-XX.jpg generation")
    parser.add_argument("--no-header-strips", action="store_true", help="Disable high-res header-strip-XX.jpg generation")
    parser.add_argument("--ocr", "--with-ocr", dest="with_ocr", action="store_true", help="Enable parallel Tesseract OCR")
    parser.add_argument("--no-ocr", action="store_true", help="Skip Tesseract OCR step")
    parser.add_argument("--lang", default="vie", help="Tesseract language (default: vie)")
    parser.add_argument("--workers", type=int, default=0, help="Parallel OCR workers (0 = auto)")
    parser.add_argument("--shard-pages", type=int, default=16, help="Target pages per shard in manifest.json (default: 16)")
    parser.add_argument("--save-pages", action="store_true", help="Also save full-page JPEGs into out/pages/")
    parser.add_argument("--save-crops", action="store_true", help="Also save individual top-crop JPEGs into out/crops/")
    parser.add_argument("--pages", default=None, help="Only export specific full pages (e.g., '1,5,10-12') to out/pages/")
    parser.add_argument("--zoom-pages", default=None, help="Stitch specific pages (e.g., '3,14,27') into zoom-review-*.jpg")
    parser.add_argument(
        "--zoom-region",
        choices=["top", "bottom", "both", "full"],
        default="top",
        help="Region to capture for --zoom-pages (default: top)",
    )
    args = parser.parse_args()

    run_ocr_override: bool | None = None
    if args.no_ocr:
        run_ocr_override = False
    elif args.with_ocr:
        run_ocr_override = True

    build_headers_override: bool | None = None
    if args.no_header_strips:
        build_headers_override = False
    elif args.with_header_strips:
        build_headers_override = True

    if run_ocr_override or (run_ocr_override is None and PRESETS[args.preset]["run_ocr"]):
        configure_tesseract()

    stats = process_pdf(
        pdf_path=args.pdf,
        out_dir=args.out,
        preset=args.preset,
        top_ratio=args.top_ratio,
        bottom_ratio=args.bottom_ratio,
        cols=args.cols,
        rows=args.rows,
        tile_w=args.tile_w,
        tile_h=args.tile_h,
        build_header_strips=build_headers_override,
        header_ratio=args.header_ratio,
        strip_w=args.strip_w,
        run_ocr=run_ocr_override,
        ocr_lang=args.lang,
        workers=args.workers,
        shard_pages=args.shard_pages,
        save_pages=args.save_pages,
        save_crops=args.save_crops,
        extract_pages_spec=args.pages,
        zoom_pages_spec=args.zoom_pages,
        zoom_region=args.zoom_region,
        auto_orient=args.auto_orient,
        rotate_pages_spec=args.rotate_pages,
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
