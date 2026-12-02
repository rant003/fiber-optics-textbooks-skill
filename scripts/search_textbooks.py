#!/usr/bin/env python3
"""Portable search and on-demand page renderer for local fiber-optics textbooks."""

import argparse
import os
import pathlib
import re
import string
import sys
import tempfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BOOK_DIRS = {
    "agrawal": "Agrawal_Nonlinear_Fiber_Optics_6th_2019",
    "kashyap": "Kashyap_FBG_2nd_2010",
    "liao": "Liao_Fiber_Optics_CN",
}
DEFAULT_RENDER_DIR = pathlib.Path(tempfile.gettempdir()) / "fiber_textbook_pages"


def is_textbook_root(p: pathlib.Path) -> bool:
    return p.is_dir() and any((p / d).is_dir() for d in BOOK_DIRS.values())


def resolve_textbook_root(cli_root: pathlib.Path | None = None) -> pathlib.Path:
    candidates: list[pathlib.Path] = []
    if cli_root is not None:
        candidates.append(cli_root.expanduser())
    env_root = os.environ.get("FIBER_TEXTBOOKS_DIR")
    if env_root:
        candidates.append(pathlib.Path(env_root).expanduser())

    cwd = pathlib.Path.cwd()
    candidates.extend([
        cwd / "textbooks",
        cwd / "Literature" / "textbooks",
    ])

    script_path = pathlib.Path(__file__).resolve()
    for parent in script_path.parents:
        candidates.append(parent / "textbooks")
        candidates.append(parent / "Literature" / "textbooks")

    if os.name == "nt":
        for drive in string.ascii_uppercase:
            root = pathlib.Path(f"{drive}:\\")
            if root.exists():
                candidates.extend([
                    root / "我的云端硬盘" / "Literature" / "textbooks",
                    root / "My Drive" / "Literature" / "textbooks",
                    root / "Literature" / "textbooks",
                ])
    else:
        home = pathlib.Path.home()
        candidates.extend([
            home / "Google Drive" / "My Drive" / "Literature" / "textbooks",
            home / "Google Drive" / "我的云端硬盘" / "Literature" / "textbooks",
            home / "Literature" / "textbooks",
        ])
        cloud = home / "Library" / "CloudStorage"
        if cloud.is_dir():
            for gdir in sorted(cloud.glob("GoogleDrive-*")):
                candidates.extend([
                    gdir / "My Drive" / "Literature" / "textbooks",
                    gdir / "我的云端硬盘" / "Literature" / "textbooks",
                ])

    seen: set[pathlib.Path] = set()
    for c in candidates:
        try:
            rc = c.resolve()
        except OSError:
            continue
        if rc in seen:
            continue
        seen.add(rc)
        if is_textbook_root(rc):
            return rc

    raise FileNotFoundError(
        "Could not locate the `textbooks` directory.\n"
        "Ensure Google Drive has synced `Literature/textbooks/`, run from a workspace containing `textbooks/`,\n"
        "or set the `FIBER_TEXTBOOKS_DIR` environment variable / pass `--root <path>`."
    )


def get_book_dirs(root: pathlib.Path) -> dict[str, pathlib.Path]:
    return {k: root / v for k, v in BOOK_DIRS.items()}


def collect_md_files(book: str, dirs: dict[str, pathlib.Path]) -> list[tuple[str, pathlib.Path]]:
    files: list[tuple[str, pathlib.Path]] = []
    if book in ("all", "agrawal"):
        md_dir = dirs["agrawal"] / "md"
        if md_dir.exists():
            for p in sorted(md_dir.glob("*.md")):
                files.append(("agrawal", p))
    if book in ("all", "kashyap"):
        md_dir = dirs["kashyap"] / "md"
        if md_dir.exists():
            for p in sorted(md_dir.glob("*.md")):
                files.append(("kashyap", p))
    if book in ("all", "liao"):
        liao_md = dirs["liao"] / "md"
        if liao_md.exists():
            for p in sorted(liao_md.glob("*.md")):
                files.append(("liao-md", p))
        idx = dirs["liao"] / "INDEX.md"
        if idx.exists():
            files.append(("liao-toc", idx))
    return files


def cmd_where(root: pathlib.Path) -> int:
    dirs = get_book_dirs(root)
    print(f"TEXTBOOK_ROOT: {root}")
    for key, bdir in dirs.items():
        if key == "agrawal":
            detail = f"md_files={len(list((bdir / 'md').glob('*.md'))) if (bdir / 'md').exists() else 0}, epub={(bdir / 'source.epub').exists()}"
        elif key == "kashyap":
            detail = f"md_files={len(list((bdir / 'md').glob('*.md'))) if (bdir / 'md').exists() else 0}, pdfs={len(list((bdir / 'pdfs').glob('*.pdf'))) if (bdir / 'pdfs').exists() else 0}"
        else:
            detail = f"index={(bdir / 'INDEX.md').exists()}, source_pdf={(bdir / 'source.pdf').exists()}"
        print(f"  - {key}: {'OK' if bdir.exists() else 'MISSING'} ({detail}) -> {bdir}")
    return 0


def cmd_toc(book: str, dirs: dict[str, pathlib.Path]) -> int:
    printed = False
    if book in ("all", "agrawal") and (dirs["agrawal"] / "INDEX.md").exists():
        printed = True
        print("=== Agrawal: Nonlinear Fiber Optics (6th Ed., 2019) ===")
        for ln in (dirs["agrawal"] / "INDEX.md").read_text(encoding="utf-8").splitlines():
            if ln.startswith("|"):
                print(ln)
        print()
    if book in ("all", "kashyap") and (dirs["kashyap"] / "INDEX.md").exists():
        printed = True
        print("=== Kashyap: Fiber Bragg Gratings (2nd Ed., 2010) ===")
        for ln in (dirs["kashyap"] / "INDEX.md").read_text(encoding="utf-8").splitlines():
            if ln.startswith("|"):
                print(ln)
        print()
    if book in ("all", "liao") and (dirs["liao"] / "INDEX.md").exists():
        printed = True
        print("=== 廖延彪《光纤光学原理与应用》(2010) | PDF 页码 = 印刷页 + 20 ===")
        for ln in (dirs["liao"] / "INDEX.md").read_text(encoding="utf-8").splitlines():
            if ln.startswith("|"):
                print(ln)
        print()
    if not printed:
        print("No INDEX.md files found under resolved textbook root.", file=sys.stderr)
        return 1
    return 0


def clip_line(s: str, limit: int = 220) -> str:
    s = s.strip()
    return s if len(s) <= limit else s[: limit - 3] + "..."


def cmd_search(query: str, book: str, max_hits: int, context_lines: int, dirs: dict[str, pathlib.Path]) -> int:
    try:
        pattern = re.compile(query, re.IGNORECASE)
    except re.error:
        pattern = re.compile(re.escape(query), re.IGNORECASE)

    files = collect_md_files(book, dirs)
    if not files:
        print(f"No searchable files found for book={book}.", file=sys.stderr)
        return 1

    hits = 0
    for tag, fpath in files:
        lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
        cur_heading = ""
        cur_page = ""
        for idx, line in enumerate(lines):
            if line.startswith("#"):
                cur_heading = line.strip()
            m_pg = re.search(r"<!--\s*(?:p\.|Page\s+)([^\s>]+)\s*-->", line)
            if m_pg:
                cur_page = m_pg.group(1)

            if pattern.search(line):
                hits += 1
                meta = f"L{idx + 1}"
                if cur_page:
                    meta += f" (p.{cur_page})"
                if cur_heading:
                    meta += f" | {cur_heading}"
                print(f"{hits}. [{tag}] {fpath}:{meta}")
                lo = max(0, idx - context_lines)
                hi = min(len(lines), idx + context_lines + 1)
                for j in range(lo, hi):
                    prefix = ">> " if j == idx else "   "
                    if lines[j].strip():
                        print(f"   L{j + 1} {prefix}{clip_line(lines[j])}")
                if hits >= max_hits:
                    print(f"\n[Reached --max {max_hits}; refine query or raise --max if needed]")
                    return 0
    if hits == 0:
        print(f"No matches for '{query}' in book='{book}'. Try broader English/Chinese keywords or run `toc`.")
    return 0


def parse_pages(spec: str) -> list[int]:
    pages: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            start, end = int(a), int(b)
            if end < start or (end - start) > 12:
                raise ValueError(f"Invalid or overly wide page range '{part}' (max 12 pages per call).")
            pages.extend(range(start, end + 1))
        else:
            pages.append(int(part))
    if len(pages) > 12:
        raise ValueError("Refusing to render > 12 pages at once to save context/tokens.")
    return pages


def cmd_render(book: str, pages_spec: str, pdf_filter: str | None, printed: bool, dpi: int, out_dir: pathlib.Path, dirs: dict[str, pathlib.Path]) -> int:
    try:
        import pymupdf
    except ImportError:
        print("Missing optional PDF renderer `pymupdf`. Install on this machine with: pip install pymupdf", file=sys.stderr)
        return 1

    if book == "liao":
        pdf_path = dirs["liao"] / "source.pdf"
        if not pdf_path.exists():
            print(f"Missing PDF: {pdf_path}", file=sys.stderr)
            return 1
        tag = "liao"
    elif book == "kashyap":
        pdfs_dir = dirs["kashyap"] / "pdfs"
        if not pdf_filter:
            print("For `render kashyap`, pass `--pdf <filename_substring>` (e.g. Chapter-11 or Chapter-4).", file=sys.stderr)
            return 1
        matches = sorted(p for p in pdfs_dir.glob("*.pdf") if pdf_filter.lower() in p.name.lower())
        if not matches:
            print(f"No Kashyap PDF matching '{pdf_filter}' in {pdfs_dir}", file=sys.stderr)
            return 1
        if len(matches) > 1:
            print(f"Multiple PDFs matched '{pdf_filter}', using first: {[m.name for m in matches]}")
        pdf_path = matches[0]
        tag = re.sub(r"[^A-Za-z0-9_-]+", "_", pdf_path.stem)[:32]
    else:
        print("render only supports `liao` or `kashyap` (Agrawal is already lossless LaTeX Markdown).", file=sys.stderr)
        return 1

    raw_pages = parse_pages(pages_spec)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf_path)

    rendered = []
    for pno in raw_pages:
        pdf_pno = (pno + 20) if (book == "liao" and printed) else pno
        if pdf_pno < 1 or pdf_pno > len(doc):
            print(f"Page {pdf_pno} out of range (1..{len(doc)}) in {pdf_path.name}", file=sys.stderr)
            return 1
        pix = doc[pdf_pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
        out_file = out_dir / f"{tag}_p{pdf_pno:03d}.png"
        pix.save(str(out_file))
        note = f" (printed p.{pno})" if (book == "liao" and printed) else ""
        rendered.append(f"{out_file}  <- {pdf_path.name} PDF p.{pdf_pno}{note}")

    for line in rendered:
        print(line)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Portable search & page renderer for local fiber-optics textbooks.")
    parser.add_argument("--root", type=pathlib.Path, default=None, help="Explicit path to `textbooks/` (overrides FIBER_TEXTBOOKS_DIR and auto-discovery)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("where", help="Print resolved textbooks directory and book availability")

    p_toc = sub.add_parser("toc", help="Print chapter-level overview tables")
    p_toc.add_argument("--book", choices=["all", "agrawal", "kashyap", "liao"], default="all")

    p_search = sub.add_parser("search", help="Keyword/regex search across Markdown chapters & Liao TOC")
    p_search.add_argument("query", help="Keyword or regex pattern")
    p_search.add_argument("--book", choices=["all", "agrawal", "kashyap", "liao"], default="all")
    p_search.add_argument("--max", type=int, default=12, dest="max_hits")
    p_search.add_argument("--context", type=int, default=1)

    p_render = sub.add_parser("render", help="Render 1-4 specific PDF pages to grayscale PNG for inspection")
    p_render.add_argument("book", choices=["liao", "kashyap"])
    p_render.add_argument("pages", help="Page number or range, e.g. 310 or 310-312")
    p_render.add_argument("--pdf", default=None, help="Kashyap chapter PDF filename substring")
    p_render.add_argument("--printed", action="store_true", help="For Liao only: treat page numbers as printed book pages (+20 -> PDF page)")
    p_render.add_argument("--dpi", type=int, default=150)
    p_render.add_argument("--out-dir", type=pathlib.Path, default=DEFAULT_RENDER_DIR)

    args = parser.parse_args()
    try:
        root = resolve_textbook_root(args.root)
    except FileNotFoundError as e:
        print(str(e), file=sys.stderr)
        return 1

    dirs = get_book_dirs(root)
    if args.cmd == "where":
        return cmd_where(root)
    if args.cmd == "toc":
        return cmd_toc(args.book, dirs)
    if args.cmd == "search":
        return cmd_search(args.query, args.book, args.max_hits, args.context, dirs)
    if args.cmd == "render":
        return cmd_render(args.book, args.pages, args.pdf, args.printed, args.dpi, args.out_dir, dirs)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
