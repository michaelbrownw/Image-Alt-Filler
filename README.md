Image Alt Filler

Small solo utility that scans HTML or Markdown files and fills missing or empty image alt attributes using simple filename heuristics and optional front‑matter titles. No runtime dependencies; just a tiny Python script and a couple of helpers.

Usage

- Basic: `python3 tools/alt_filler.py path/to/file.md`
- Directory: `python3 tools/alt_filler.py content/` (recurses)
- Write in place: add `--write` to update files
- Wrapper: `tools/alt_filler_cli.sh --write content/`

Notes

- Designed as a weekend side project; commits reflect sporadic bursts.
- Heuristics: filename to words, dashes/underscores to spaces, strip hashes and sizes like `@2x`.
 - HTML `<img>` tags: injects `alt` if missing/empty based on `src`.
