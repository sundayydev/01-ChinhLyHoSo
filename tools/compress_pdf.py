"""Batch PDF compressor that reduces file size while preserving visual sharpness.

Supports both scanned PDFs (re-encoding oversized/unoptimized embedded images)
and vector/text PDFs (lossless garbage collection & stream compression).
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image, ImageOps


@dataclass(frozen=True)
class CompressionPreset:
    """Image compression parameters for a named preset."""

    max_dim: int
    quality: int
    description: str


PRESETS: dict[str, CompressionPreset] = {
    "lossless": CompressionPreset(
        max_dim=0,
        quality=0,
        description="Chi don rac & nen cau truc PDF, giu nguyen 100% anh goc",
    ),
    "high": CompressionPreset(
        max_dim=2200,
        quality=82,
        description="Sieu net (~180 DPI A4, JPEG Q82) - khuyen dung cho ho so luu tru",
    ),
    "balanced": CompressionPreset(
        max_dim=1800,
        quality=78,
        description="Can bang (~150 DPI A4, JPEG Q78) - nhe hon, doc van rat ro",
    ),
    "compact": CompressionPreset(
        max_dim=1500,
        quality=72,
        description="Nhe toi da (~125 DPI A4, JPEG Q72) - tiet kiem dung luong",
    ),
}

MIN_IMAGE_BYTES = 15 * 1024  # Skip tiny icons/watermarks (< 15 KB)
MIN_IMAGE_SIDE = 150


def _reencode_image(
    raw_bytes: bytes,
    max_dim: int,
    quality: int,
    grayscale: bool,
) -> bytes | None:
    """Re-encode an image to optimized JPEG if it reduces byte size."""
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img = ImageOps.exif_transpose(img)
            w, h = img.size
            if max(w, h) < MIN_IMAGE_SIDE:
                return None

            if max_dim > 0 and max(w, h) > max_dim:
                scale = max_dim / max(w, h)
                new_size = (max(1, round(w * scale)), max(1, round(h * scale)))
                img = img.resize(new_size, Image.Resampling.LANCZOS)

            if grayscale:
                if img.mode != "L":
                    img = img.convert("L")
            elif img.mode not in ("RGB", "L"):
                img = img.convert("RGB")

            buf = io.BytesIO()
            img.save(
                buf,
                format="JPEG",
                quality=quality,
                optimize=True,
                progressive=True,
            )
            new_bytes = buf.getvalue()
    except Exception:
        return None

    if len(new_bytes) >= len(raw_bytes):
        return None
    return new_bytes


def compress_pdf_file(
    src_path: Path,
    dst_path: Path,
    max_dim: int,
    quality: int,
    grayscale: bool = False,
    in_place: bool = False,
) -> tuple[int, int, int, str]:
    """Compress a single PDF file and return (orig_bytes, final_bytes, replaced_imgs, status)."""
    orig_size = src_path.stat().st_size
    replaced_count = 0
    processed_xrefs: set[int] = set()

    def _process_doc(doc: pymupdf.Document, target_path: Path) -> None:
        nonlocal replaced_count
        if quality > 0:
            for page in doc:
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    smask = img_info[1]
                    if xref in processed_xrefs or smask > 0:
                        continue
                    processed_xrefs.add(xref)

                    extracted = doc.extract_image(xref)
                    if not extracted:
                        continue
                    raw_bytes = extracted.get("image", b"")
                    if len(raw_bytes) < MIN_IMAGE_BYTES:
                        continue

                    new_bytes = _reencode_image(
                        raw_bytes=raw_bytes,
                        max_dim=max_dim,
                        quality=quality,
                        grayscale=grayscale,
                    )
                    if new_bytes is not None:
                        page.replace_image(xref, stream=new_bytes)
                        replaced_count += 1

        doc.save(
            target_path,
            garbage=4,
            deflate=True,
            clean=True,
        )

    if in_place:
        write_path = src_path.with_name(f".{src_path.stem}.compress_tmp_{os.getpid()}.pdf")
        try:
            with pymupdf.open(src_path) as doc:
                orig_pages = len(doc)
                _process_doc(doc, write_path)

            with pymupdf.open(write_path) as check_doc:
                if len(check_doc) != orig_pages:
                    raise ValueError(f"Page count mismatch: {len(check_doc)} != {orig_pages}")

            new_size = write_path.stat().st_size
            if new_size < orig_size:
                os.replace(write_path, src_path)
                return orig_size, new_size, replaced_count, "compressed"

            write_path.unlink(missing_ok=True)
            return orig_size, orig_size, 0, "skipped"
        finally:
            if write_path.exists():
                write_path.unlink(missing_ok=True)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(src_path) as doc:
        _process_doc(doc, dst_path)

    new_size = dst_path.stat().st_size
    return orig_size, new_size, replaced_count, "compressed"


def _collect_pdf_tasks(
    src: Path,
    dst: Path | None,
    in_place: bool,
    exclude_dirs: set[str],
) -> list[tuple[Path, Path]]:
    """Build list of (source_pdf, destination_pdf) pairs."""
    if src.is_file():
        if in_place:
            return [(src, src)]
        assert dst is not None
        out_file = dst / src.name if dst.is_dir() or str(dst).endswith(("/", "\\")) else dst
        return [(src, out_file)]

    pdfs: list[Path] = []
    for pdf in sorted(src.rglob("*.pdf")):
        if ".compress_tmp_" in pdf.name:
            continue
        rel_parts = {part.lower() for part in pdf.relative_to(src).parent.parts}
        if exclude_dirs and (rel_parts & exclude_dirs):
            continue
        pdfs.append(pdf)

    if in_place:
        return [(pdf, pdf) for pdf in pdfs]
    assert dst is not None
    return [(pdf, dst / pdf.relative_to(src)) for pdf in pdfs]


def _format_mb(num_bytes: int) -> str:
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _run_one_task(
    in_pdf: Path,
    out_pdf: Path,
    display_name: str,
    max_dim: int,
    quality: int,
    grayscale: bool,
    in_place: bool,
) -> tuple[str, int, int, int, float, str, str]:
    """Worker wrapper returning (display_name, orig_bytes, final_bytes, img_cnt, elapsed, status, error)."""
    t_file = time.perf_counter()
    orig_b = in_pdf.stat().st_size
    try:
        orig_b, new_b, img_cnt, status = compress_pdf_file(
            in_pdf,
            out_pdf,
            max_dim=max_dim,
            quality=quality,
            grayscale=grayscale,
            in_place=in_place,
        )
        return display_name, orig_b, new_b, img_cnt, time.perf_counter() - t_file, status, ""
    except Exception as exc:
        return (
            display_name,
            orig_b,
            orig_b,
            0,
            time.perf_counter() - t_file,
            "error",
            f"{type(exc).__name__}: {exc}",
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Nen file PDF giam dung luong ma khong vo chu / noi dung.",
    )
    parser.add_argument("input", type=Path, help="Duong dan file PDF hoac thu muc chua PDF")
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=None,
        help="Duong dan file dich hoac thu muc dich (bo trong neu dung --in-place)",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Ghi de truc tiep file goc (chi thay the khi file moi nho hon va du so trang)",
    )
    parser.add_argument(
        "--exclude-dir",
        action="append",
        default=[],
        help="Ten thu muc bo qua khi quet de quy (co the truyen nhieu lan, VD: --exclude-dir output)",
    )
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        default="high",
        help="Che do nen (mac dinh: high)",
    )
    parser.add_argument("--max-dim", type=int, default=None, help="Gioi han canh dai anh (px), 0 = giu nguyen")
    parser.add_argument("--quality", type=int, default=None, help="Chat luong JPEG (1-95), 0 = lossless")
    parser.add_argument("--grayscale", action="store_true", help="Chuyen anh sang den trang/xam (giam manh hon)")
    parser.add_argument(
        "--workers",
        type=int,
        default=min(4, os.cpu_count() or 1),
        help="So tien trinh chay song song (mac dinh: toi da 4)",
    )

    args = parser.parse_args(argv)
    src: Path = args.input.resolve()

    if not args.in_place and args.output is None:
        print("Loi: Can truyen thu muc/file 'output' hoac bat co '--in-place'.", file=sys.stderr)
        return 1

    if not src.exists():
        print(f"Loi: Khong tim thay '{src}'", file=sys.stderr)
        return 1

    dst: Path | None = None if args.in_place else args.output.resolve()
    exclude_dirs = {d.strip().lower() for d in args.exclude_dir if d.strip()}

    preset = PRESETS[args.preset]
    max_dim = preset.max_dim if args.max_dim is None else args.max_dim
    quality = preset.quality if args.quality is None else args.quality

    raw_tasks = _collect_pdf_tasks(src, dst, args.in_place, exclude_dirs)
    tasks = raw_tasks if args.in_place else [(i, o) for i, o in raw_tasks if i.resolve() != o.resolve()]
    if not tasks:
        print(f"Khong tim thay file .pdf hop le nao trong '{src}'.")
        return 0

    workers = max(1, min(args.workers, len(tasks)))
    print(
        f"Che do: {args.preset} (max_dim={max_dim}, quality={quality}, "
        f"grayscale={args.grayscale}, in_place={args.in_place}, "
        f"exclude={sorted(exclude_dirs)}, workers={workers}, files={len(tasks)})"
    )
    total_orig = 0
    total_new = 0
    compressed_count = 0
    skipped_count = 0
    error_files: list[tuple[str, str]] = []
    t0 = time.perf_counter()

    def _display_name(in_pdf: Path) -> str:
        return str(in_pdf.relative_to(src)) if src.is_dir() else in_pdf.name

    def _report(
        idx: int,
        name: str,
        orig_b: int,
        new_b: int,
        img_cnt: int,
        elapsed: float,
        status: str,
        error_msg: str,
    ) -> None:
        nonlocal total_orig, total_new, compressed_count, skipped_count
        total_orig += orig_b
        total_new += new_b
        if status == "error":
            error_files.append((name, error_msg))
            print(f"[{idx}/{len(tasks)}] {name}: LOI ({error_msg}) [{elapsed:.1f}s]", flush=True)
        elif status == "skipped":
            skipped_count += 1
            print(f"[{idx}/{len(tasks)}] {name}: GIU NGUYEN ({_format_mb(orig_b)}, {elapsed:.1f}s)", flush=True)
        else:
            compressed_count += 1
            pct = (1 - new_b / orig_b) * 100 if orig_b else 0.0
            print(
                f"[{idx}/{len(tasks)}] {name}: "
                f"{_format_mb(orig_b)} -> {_format_mb(new_b)} "
                f"(-{pct:.1f}%, {img_cnt} anh, {elapsed:.1f}s)",
                flush=True,
            )

    if workers == 1:
        for idx, (in_pdf, out_pdf) in enumerate(tasks, start=1):
            name, orig_b, new_b, img_cnt, elapsed, status, err = _run_one_task(
                in_pdf, out_pdf, _display_name(in_pdf), max_dim, quality, args.grayscale, args.in_place
            )
            _report(idx, name, orig_b, new_b, img_cnt, elapsed, status, err)
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(
                    _run_one_task,
                    in_pdf,
                    out_pdf,
                    _display_name(in_pdf),
                    max_dim,
                    quality,
                    args.grayscale,
                    args.in_place,
                ): in_pdf.name
                for in_pdf, out_pdf in tasks
            }
            for idx, fut in enumerate(as_completed(futures), start=1):
                name, orig_b, new_b, img_cnt, elapsed, status, err = fut.result()
                _report(idx, name, orig_b, new_b, img_cnt, elapsed, status, err)

    total_elapsed = time.perf_counter() - t0
    if total_orig > 0:
        saved_b = total_orig - total_new
        total_pct = (1 - total_new / total_orig) * 100
        print(
            f"\nHoan tat {len(tasks)} file trong {total_elapsed:.1f}s "
            f"(nen: {compressed_count}, giu nguyen: {skipped_count}, loi: {len(error_files)}): "
            f"{_format_mb(total_orig)} -> {_format_mb(total_new)} "
            f"(tiet kiem {_format_mb(saved_b)}, -{total_pct:.1f}%)"
        )
    if error_files:
        print("\nDanh sach file loi:", file=sys.stderr)
        for name, err in error_files:
            print(f"  - {name}: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
