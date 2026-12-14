"""Check, push missing .xlsx tabs, sort tabs naturally, and print comma-separated dossier lists for Google Sheets."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import openpyxl

REPO_ROOT = Path(__file__).resolve().parents[4]
PUSH_SCRIPT = REPO_ROOT / "tools" / "push_to_gsheet.py"


def extract_spreadsheet_id(url_or_id: str) -> str:
    """Extract spreadsheet ID from a Google Sheets URL or return raw ID."""
    m = re.search(r"/d/([a-zA-Z0-9_-]+)", url_or_id)
    return m.group(1) if m else url_or_id.strip()


def normalize_name(text: str) -> str:
    """Normalize Unicode NFC and strip whitespace for reliable title matching."""
    return unicodedata.normalize("NFC", text).strip()


def natural_key(title: str) -> tuple:
    """Natural numeric sort key keeping 'Mẫu scan văn bản' first and normalizing [-_.] separators."""
    norm_title = normalize_name(title)
    if norm_title.casefold() == "mẫu scan văn bản":
        return ((-1, 0, ""),)
    segs = re.split(r"[-_.]+", norm_title)
    parts: list[tuple[int, int, str]] = [(0, 0, "")]
    for seg in segs:
        if not seg:
            continue
        if seg.isdigit():
            parts.append((0, int(seg), ""))
        else:
            sub = re.split(r"(\d+)", seg)
            for tok in sub:
                if not tok:
                    continue
                if tok.isdigit():
                    parts.append((0, int(tok), ""))
                else:
                    parts.append((1, 0, tok.casefold()))
    return tuple(parts)


def is_rate_limit_error(err_text: str) -> bool:
    """Detect Google Sheets API 429 / quota rate-limit messages case-insensitively."""
    lower = err_text.lower()
    return any(tok in lower for tok in ("429", "rate_limit", "ratelimitexceeded", "quotaexceeded", "quota exceeded"))


def run_gsheets(args: list[str], capture: bool = True, retries: int = 3) -> str:
    """Execute gsheets CLI command with automatic rate-limit retry and raise RuntimeError on failure."""
    gsheets_bin = shutil.which("gsheets") or "gsheets"
    for attempt in range(retries + 1):
        res = subprocess.run([gsheets_bin, *args], text=True, encoding="utf-8", capture_output=capture, check=False)
        if res.returncode == 0:
            return res.stdout if capture else ""
        detail = (res.stderr or res.stdout or "").strip() if capture else f"exit code {res.returncode}"
        if attempt < retries and is_rate_limit_error(detail):
            time.sleep(20 * (attempt + 1))
            continue
        raise RuntimeError(f"gsheets {' '.join(args)} failed: {detail}")
    return ""


def get_sheet_list(spreadsheet_id: str) -> list[dict]:
    """Return sorted sheet property dicts from gsheets readonly info (safe when index=0 is omitted)."""
    raw = run_gsheets(["readonly", "info", spreadsheet_id, "--json"])
    start = raw.index("{")
    info, _ = json.JSONDecoder().raw_decode(raw, start)
    props_list = [s["properties"] for s in info.get("sheets", [])]
    props_list.sort(key=lambda p: int(p.get("index", 0)))
    return props_list


def list_output_xlsx(output_dir: Path) -> list[Path]:
    """Return natural-sorted .xlsx paths in output_dir, skipping Excel lock files (~$*)."""
    files = [
        p
        for p in output_dir.glob("*.xlsx")
        if p.is_file() and not p.name.startswith("~$")
    ]
    return sorted(files, key=lambda p: natural_key(p.stem))


def count_xlsx_data_rows(xlsx_path: Path) -> int:
    """Count non-empty data rows (row 5+) in an output .xlsx file."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb.active
    count = 0
    for row in ws.iter_rows(min_row=5, max_col=8, values_only=True):
        if any(v is not None and str(v).strip() for v in row[1:]):
            count += 1
    wb.close()
    return count


def parse_read_all_sections(raw_text: str) -> dict[str, list[list[str]]]:
    """Parse 'gsheets readonly read-all --json' multi-section output into {title: rows}."""
    parts = re.split(r"^--- (.+?) ---\r?\n", raw_text, flags=re.MULTILINE)
    sections: dict[str, list[list[str]]] = {}
    for i in range(1, len(parts), 2):
        title = normalize_name(parts[i])
        body = parts[i + 1].strip()
        sections[title] = json.loads(body) if body else []
    return sections


def cmd_check(args: argparse.Namespace) -> None:
    sid = extract_spreadsheet_id(args.spreadsheet)
    output_dir = Path(args.output_dir)
    xlsx_files = list_output_xlsx(output_dir)
    sheets = get_sheet_list(sid)
    sheet_map = {normalize_name(p["title"]): p for p in sheets}

    missing = [p for p in xlsx_files if normalize_name(p.stem) not in sheet_map]
    present = [p for p in xlsx_files if normalize_name(p.stem) in sheet_map]

    low_grid: list[tuple[str, int, int]] = []
    empty_tabs: list[str] = []
    row_diffs: list[tuple[str, int, int]] = []

    if args.verify_content:
        raw_all = run_gsheets(["readonly", "read-all", sid, "--json"])
        gs_data = parse_read_all_sections(raw_all)
        for p in present:
            stem = normalize_name(p.stem)
            local_rows = count_xlsx_data_rows(p)
            rows = gs_data.get(stem, [])
            gs_rows = sum(1 for r in rows[4:] if any(c is not None and str(c).strip() for c in r[1:8])) if len(rows) > 4 else 0
            if gs_rows == 0 and local_rows > 0:
                empty_tabs.append(stem)
            elif gs_rows != local_rows:
                row_diffs.append((stem, local_rows, gs_rows))
    else:
        for p in present:
            stem = normalize_name(p.stem)
            local_rows = count_xlsx_data_rows(p)
            rc = int(sheet_map[stem].get("gridProperties", {}).get("rowCount", 0))
            if rc < local_rows + 4:
                low_grid.append((stem, local_rows + 4, rc))

    print(f"Total output .xlsx: {len(xlsx_files)}")
    print(f"Total GSheet tabs: {len(sheets)}")
    print(f"Present on GSheet: {len(present)}")
    print(f"Missing on GSheet ({len(missing)}): {', '.join(p.stem for p in missing) if missing else '(none)'}")
    if args.verify_content:
        print(f"Present but 0 data rows ({len(empty_tabs)}): {', '.join(empty_tabs) if empty_tabs else '(none)'}")
        print(f"Present with row count diff ({len(row_diffs)}): {row_diffs}")
    elif low_grid:
        print(f"Present with grid rowCount < expected ({len(low_grid)}): {low_grid}")


def cmd_push(args: argparse.Namespace) -> None:
    sid = extract_spreadsheet_id(args.spreadsheet)
    output_dir = Path(args.output_dir)
    xlsx_files = list_output_xlsx(output_dir)
    sheets = get_sheet_list(sid)
    existing_titles = {normalize_name(p["title"]) for p in sheets}

    if args.only:
        wanted = [normalize_name(x) for x in args.only.split(",") if x.strip()]
        by_name = {normalize_name(p.stem): p for p in xlsx_files}
        missing_only = [w for w in wanted if w not in by_name]
        if missing_only:
            raise FileNotFoundError(f"Requested --only file(s) not found in {output_dir}: {missing_only}")
        targets = [by_name[w] for w in wanted]
    else:
        targets = [p for p in xlsx_files if normalize_name(p.stem) not in existing_titles]

    if not targets:
        print("No files to push.")
        return

    to_create = [p.stem for p in targets if normalize_name(p.stem) not in existing_titles]
    batch_dir = REPO_ROOT / "temp" / "gsheet_sync_batch"
    if to_create:
        batch_dir.mkdir(parents=True, exist_ok=True)
        add_file = batch_dir / "add_sheets.json"
        try:
            for start in range(0, len(to_create), 300):
                chunk = to_create[start : start + 300]
                add_payload = {"requests": [{"addSheet": {"properties": {"title": name}}} for name in chunk]}
                add_file.write_text(json.dumps(add_payload, ensure_ascii=False, indent=2), encoding="utf-8")
                run_gsheets(["mutate", "raw-batch", sid, "-f", str(add_file)], capture=True)
        finally:
            add_file.unlink(missing_ok=True)

    pushed: list[str] = []
    failed: list[tuple[str, str]] = []
    for idx, xlsx_path in enumerate(targets, 1):
        tab_name = xlsx_path.stem
        ok = False
        last_err = ""
        for attempt in range(4):
            res = subprocess.run(
                [sys.executable, str(PUSH_SCRIPT), str(xlsx_path.resolve()), sid, tab_name, "--include-header"],
                cwd=str(REPO_ROOT),
                text=True,
                encoding="utf-8",
                capture_output=True,
                check=False,
            )
            if res.returncode == 0:
                print(f"[{idx}/{len(targets)}] OK: {tab_name}")
                pushed.append(tab_name)
                ok = True
                break
            last_err = (res.stderr or res.stdout or "").strip()
            if attempt < 3 and is_rate_limit_error(last_err):
                wait_sec = 20 * (attempt + 1)
                print(f"[{idx}/{len(targets)}] Rate limit on {tab_name}, waiting {wait_sec}s...")
                time.sleep(wait_sec)
            else:
                break
        if not ok:
            failed.append((tab_name, last_err))
            print(f"[{idx}/{len(targets)}] FAIL: {tab_name} -> {last_err}")

        # Clean push_to_gsheet temp JSONs if folder only contains gsheets_*.json
        stem_temp = REPO_ROOT / "temp" / tab_name
        if stem_temp.is_dir():
            entries = {f.name for f in stem_temp.iterdir()}
            if entries.issubset({"gsheets_write.json", "gsheets_format.json", "gsheets_expand.json"}):
                shutil.rmtree(stem_temp)

        if idx < len(targets) and args.delay > 0:
            time.sleep(args.delay)

    if batch_dir.is_dir() and not any(batch_dir.iterdir()):
        batch_dir.rmdir()

    if args.sort and pushed:
        sort_tabs(sid)

    print("\nPushed list:")
    print(", ".join(pushed))
    if failed:
        raise RuntimeError(f"{len(failed)} file(s) failed: {failed}")


def sort_tabs(sid: str) -> list[str]:
    """Reorder all tabs on Google Sheet in natural order (keeping 'Mẫu scan văn bản' first)."""
    current = get_sheet_list(sid)
    desired = sorted(current, key=lambda p: natural_key(p["title"]))
    sim_ids = [int(p.get("sheetId", 0)) for p in current]
    reqs: list[dict] = []
    for target_idx, props in enumerate(desired):
        sheet_id = int(props.get("sheetId", 0))
        cur_idx = sim_ids.index(sheet_id)
        if cur_idx != target_idx:
            reqs.append(
                {
                    "updateSheetProperties": {
                        "properties": {"sheetId": sheet_id, "index": target_idx},
                        "fields": "index",
                    }
                }
            )
            sim_ids.pop(cur_idx)
            sim_ids.insert(target_idx, sheet_id)

    if reqs:
        batch_dir = REPO_ROOT / "temp" / "gsheet_sync_batch"
        batch_dir.mkdir(parents=True, exist_ok=True)
        req_file = batch_dir / "reorder_sheets.json"
        try:
            for start in range(0, len(reqs), 300):
                chunk = reqs[start : start + 300]
                req_file.write_text(json.dumps({"requests": chunk}, ensure_ascii=False, indent=2), encoding="utf-8")
                run_gsheets(["mutate", "raw-batch", sid, "-f", str(req_file)], capture=True)
        finally:
            req_file.unlink(missing_ok=True)
            if batch_dir.is_dir() and not any(batch_dir.iterdir()):
                batch_dir.rmdir()

    after = get_sheet_list(sid)
    expected_titles = [p["title"] for p in desired]
    actual_titles = [p["title"] for p in after]
    if actual_titles != expected_titles:
        raise RuntimeError("Tab order verification failed after reorder.")
    print(f"Sorted {len(actual_titles)} tabs ({len(reqs)} move requests).")
    return actual_titles


def cmd_sort(args: argparse.Namespace) -> None:
    sid = extract_spreadsheet_id(args.spreadsheet)
    sort_tabs(sid)


def cmd_list(args: argparse.Namespace) -> None:
    output_dir = Path(args.output_dir)
    if args.spreadsheet:
        sid = extract_spreadsheet_id(args.spreadsheet)
        sheets = get_sheet_list(sid)
        existing = {normalize_name(p["title"]) for p in sheets}
        xlsx_files = list_output_xlsx(output_dir)
        if args.mode == "missing":
            items = [p.stem for p in xlsx_files if normalize_name(p.stem) not in existing]
        elif args.mode == "pushed":
            items = [p.stem for p in xlsx_files if normalize_name(p.stem) in existing]
        else:
            items = [p.stem for p in xlsx_files]
    else:
        items = [p.stem for p in list_output_xlsx(output_dir)]
    print(", ".join(items))


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync output .xlsx files to Google Sheet, sort tabs, and emit lists.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Compare output/*.xlsx against Google Sheet tabs")
    p_check.add_argument("output_dir", help="Path to commune output/ directory")
    p_check.add_argument("spreadsheet", help="Google Sheet URL or ID")
    p_check.add_argument("--verify-content", action="store_true", help="Also read all tab rows via read-all to detect empty/mismatched tabs")
    p_check.set_defaults(func=cmd_check)

    p_push = sub.add_parser("push", help="Create missing tabs and push .xlsx files to Google Sheet")
    p_push.add_argument("output_dir", help="Path to commune output/ directory")
    p_push.add_argument("spreadsheet", help="Google Sheet URL or ID")
    p_push.add_argument("--only", help="Comma-separated tab stems to push (default: all missing tabs)")
    p_push.add_argument("--sort", action="store_true", help="Also sort all tabs naturally after pushing")
    p_push.add_argument("--delay", type=float, default=2.1, help="Seconds to pause between tabs to avoid 60 writes/min quota")
    p_push.set_defaults(func=cmd_push)

    p_sort = sub.add_parser("sort", help="Reorder all Google Sheet tabs in natural numeric order")
    p_sort.add_argument("spreadsheet", help="Google Sheet URL or ID")
    p_sort.set_defaults(func=cmd_sort)

    p_list = sub.add_parser("list", help="Print natural-sorted comma-separated list (e.g. '37-195, 37-196, ...')")
    p_list.add_argument("output_dir", help="Path to commune output/ directory")
    p_list.add_argument("--spreadsheet", help="Optional Google Sheet URL or ID for missing/pushed filtering")
    p_list.add_argument("--mode", choices=("all", "missing", "pushed"), default="all")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
