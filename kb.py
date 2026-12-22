"""Local-first Markdown note checks, section export and simple lexical search."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
LINK = re.compile(r"(?<!\!)\[[^\]\n]+\]\(([^\s)]+)\)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def note_paths(root: Path) -> list[Path]:
    directory = root / "notes"
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("notes/ must be a real directory")
    files = []
    for path in sorted(directory.rglob("*.md")):
        if path.is_symlink() or any(
            parent.is_symlink() for parent in path.parents if parent != root and parent.is_relative_to(directory)
        ):
            continue
        if path.is_file() and path.resolve().is_relative_to(directory.resolve()):
            files.append(path)
    return files


def visible_lines(lines: list[str]):
    """Yield non-fenced lines together with their original line numbers."""
    fence = None
    for i, line in enumerate(lines, 1):
        match = FENCE.match(line)
        if match:
            mark = match.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield i, line


def sections(root: Path) -> list[dict]:
    records = []
    for path in note_paths(root):
        lines = path.read_text(encoding="utf-8").splitlines()
        heads = [(i, m.group(1)) for i, line in visible_lines(lines) if (m := HEADING.match(line))]
        if not heads:
            continue
        for pos, (start, title) in enumerate(heads):
            end = heads[pos + 1][0] - 1 if pos + 1 < len(heads) else len(lines)
            # Limit the final range to nonempty content.
            while end > start and not lines[end - 1].strip():
                end -= 1
            records.append({
                "source": path.relative_to(root).as_posix(),
                "heading": title,
                "line_start": start,
                "line_end": end,
                "text": "\n".join(lines[start - 1:end]),
            })
    return records


def audit(root: Path) -> list[str]:
    issues = []
    notes = root / "notes"
    paths = note_paths(root)
    if not paths:
        return ["notes/ contains no Markdown notes"]
    for path in paths:
        rel = path.relative_to(root).as_posix()
        lines = path.read_text(encoding="utf-8").splitlines()
        headings = False
        for i, line in visible_lines(lines):
            if HEADING.match(line):
                headings = True
            for raw in LINK.findall(line):
                if raw.startswith("#"):
                    continue
                link = urlsplit(raw)
                if link.scheme in ("http", "https", "mailto"):
                    continue
                if link.scheme or link.netloc or raw.startswith(("/", "\\")):
                    issues.append(f"{rel}:{i}: unsupported absolute link")
                    continue
                local = unquote(link.path)
                if not local:
                    continue
                target = path.parent / local
                resolved = target.resolve()
                if (
                    not resolved.is_relative_to(notes.resolve())
                    or not resolved.is_file()
                    or resolved not in {p.resolve() for p in paths}
                ):
                    issues.append(f"{rel}:{i}: broken or outside-notes link: {raw}")
        if not headings:
            issues.append(f"{rel}: missing heading")
    return issues


def search(records: list[dict], query: str, limit: int = 5) -> list[dict]:
    terms = set(query.casefold().split())
    if not terms:
        return []
    scored = []
    for row in records:
        heading = row["heading"].casefold()
        line_text = row["text"].casefold()
        score = sum((2 if term in heading else 0) + (1 if term in line_text else 0) for term in terms)
        if score:
            scored.append((-score, row["source"], row["line_start"], row))
    return [row for _, _, _, row in sorted(scored, key=lambda item: item[:3])[:limit]]


def write_index(root: Path, records: list[dict]) -> Path:
    cache = root / ".kb-cache"
    if cache.is_symlink():
        raise ValueError("Refusing symbolic-link cache directory")
    cache.mkdir(exist_ok=True)
    output = cache / "index.jsonl"
    if output.is_symlink():
        raise ValueError("Refusing symbolic-link index file")
    output.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    cli = parser.add_subparsers(dest="command", required=True)
    cli.add_parser("check", help="check basic in-notes Markdown links and headings")
    cli.add_parser("index", help="write a local JSONL section index")
    query = cli.add_parser("search", help="search note text locally (lexical baseline)")
    query.add_argument("query")
    query.add_argument("--limit", type=int, choices=range(1, 21), default=5)
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            issues = audit(ROOT)
            if issues:
                print("\n".join(issues), file=sys.stderr)
                return 1
            print("PASS: Markdown headings and relative links")
            return 0
        rows = sections(ROOT)
        if args.command == "index":
            output = write_index(ROOT, rows)
            print(f"Indexed {len(rows)} sections: {output.relative_to(ROOT)}")
            return 0
        matches = search(rows, args.query, args.limit)
        if not matches:
            print("No lexical matches. No answer was generated.")
            return 0
        for row in matches:
            print(f'{row["source"]}:{row["line_start"]}-{row["line_end"]} | {row["heading"]}')
        return 0
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
