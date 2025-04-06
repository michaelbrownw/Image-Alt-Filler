#!/usr/bin/env python3
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

IMG_MD = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^\)\s]+)(?:\s+\"(?P<title>[^\"]*)\")?\)")
IMG_HTML = re.compile(r"<img\s+([^>]*?)>", re.IGNORECASE)
ALT_ATTR = re.compile(r"\balt\s*=\s*\"([^\"]*)\"", re.IGNORECASE)
SRC_ATTR = re.compile(r"\bsrc\s*=\s*\"([^\"]+)\"", re.IGNORECASE)

IMAGE_EXTS = {".png",".jpg",".jpeg",".gif",".webp",".svg"}
TEXT_EXTS = {".md",".markdown",".html",".htm"}


def filename_to_alt(p: str) -> str:
    name = Path(p).name
    name = re.sub(r"\.[a-zA-Z0-9]+$","", name)
    name = re.sub(r"@[0-9]+x$","", name)
    name = re.sub(r"[_-]+"," ", name)
    name = re.sub(r"\s+"," ", name).strip()
    if not name:
        return "image"
    return name[:120]


def gen_alt_from_src(src: str, title: str | None = None) -> str:
    base = filename_to_alt(src)
    if title and title.strip() and title.strip().lower() != base.lower():
        return f"{title.strip()} – {base}"
    return base


def fix_markdown(line: str) -> str:
    def repl(m: re.Match[str]) -> str:
        alt, src, title = m.group("alt"), m.group("src"), m.group("title")
        if alt and alt.strip():
            return m.group(0)
        alt_new = gen_alt_from_src(src, title)
        return f"![{alt_new}]({src}{' \"'+title+'\"' if title else ''})"
    return IMG_MD.sub(repl, line)


def fix_html(line: str) -> str:
    def repl(tag: re.Match[str]) -> str:
        full = tag.group(0)
        attrs = tag.group(1)
        src_m = SRC_ATTR.search(attrs)
        if not src_m:
            return full
        alt_m = ALT_ATTR.search(attrs)
        # If alt explicitly empty, still fill; if non-empty, keep.
        if alt_m and alt_m.group(1).strip():
            return full
        alt_val = gen_alt_from_src(src_m.group(1))
        if alt_m:
            new_attrs = ALT_ATTR.sub(lambda _: f'alt="{alt_val}"', attrs)
        else:
            new_attrs = attrs.rstrip()
            new_attrs = (new_attrs + ' ' if new_attrs and not new_attrs.endswith(' ') else new_attrs) + f'alt="{alt_val}"'
        return f"<img {new_attrs}>"
    return IMG_HTML.sub(repl, line)


def process_text(s: str) -> str:
    out_lines = []
    for line in s.splitlines(keepends=True):
        fixed = fix_markdown(line)
        fixed = fix_html(fixed)
        out_lines.append(fixed)
    return "".join(out_lines)


def should_process(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTS


def run(paths: list[Path], write: bool) -> int:
    changed = 0
    for p in paths:
        if p.is_dir():
            for sub in p.rglob('*'):
                if sub.is_file() and should_process(sub):
                    changed += handle_file(sub, write)
        elif p.is_file() and should_process(p):
            changed += handle_file(p, write)
    return changed


def handle_file(p: Path, write: bool) -> int:
    original = p.read_text(encoding='utf-8', errors='ignore')
    fixed = process_text(original)
    if fixed != original:
        if write:
            p.write_text(fixed, encoding='utf-8')
        return 1
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Fill missing/empty image alt text in Markdown/HTML")
    ap.add_argument('paths', nargs='+', type=Path)
    ap.add_argument('--write', action='store_true', help='Write changes back to files')
    args = ap.parse_args(argv)
    changed = run(args.paths, args.write)
    print(f"changed: {changed}")
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
