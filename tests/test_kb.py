import tempfile
import unittest
from pathlib import Path

import kb


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "notes").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def note(self, name, text):
        p = self.root / "notes" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_segments_have_real_line_ranges(self):
        self.note("a.md", "# Alpha\n\nhello\n\n## Beta\nmore\n")
        rows = kb.sections(self.root)
        self.assertEqual([(r["line_start"], r["line_end"]) for r in rows], [(1, 3), (5, 6)])
        self.assertEqual(rows[1]["text"], "## Beta\nmore")

    def test_fenced_code_not_a_heading(self):
        self.note("a.md", "# Main\n\n```md\n# Not a heading\n```\n")
        self.assertEqual(len(kb.sections(self.root)), 1)

    def test_valid_relative_link(self):
        self.note("a.md", "# Alpha\n[go](inner/b.md)\n")
        self.note("inner/b.md", "# Beta\n[back](../a.md)\n")
        self.assertEqual(kb.audit(self.root), [])

    def test_invalid_and_outside_link(self):
        self.note("a.md", "# A\n[missing](missing.md)\n[out](../secret.md)\n")
        (self.root / "secret.md").write_text("# Private")
        self.assertEqual(len(kb.audit(self.root)), 2)

    def test_search_and_no_match(self):
        self.note("a.md", "# Handoff\nChecklist\n")
        self.note("b.md", "# Other\nWe discuss handoff")
        rows = kb.sections(self.root)
        self.assertEqual(kb.search(rows, "handoff")[0]["source"], "notes/a.md")
        self.assertEqual(kb.search(rows, "missing"), [])

    def test_ignored_files_not_indexed(self):
        self.note("a.md", "# Alpha\nVisible")
        (self.root / "private.md").write_text("# Private")
        (self.root / "notes" / "link.md").symlink_to(self.root / "private.md")
        self.assertEqual([r["source"] for r in kb.sections(self.root)], ["notes/a.md"])

    def test_index_cache_only(self):
        self.note("a.md", "# Alpha\nHello")
        output = kb.write_index(self.root, kb.sections(self.root))
        self.assertEqual(output.relative_to(self.root).as_posix(), ".kb-cache/index.jsonl")
        self.assertIn('"source": "notes/a.md"', output.read_text())

    def test_symlink_cache_refused(self):
        (self.root / ".kb-cache").symlink_to(self.root / "notes", target_is_directory=True)
        with self.assertRaises(ValueError):
            kb.write_index(self.root, [])


if __name__ == "__main__":
    unittest.main()
