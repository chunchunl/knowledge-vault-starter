# Knowledge Vault Starter

[繁體中文](README.md)

A small, local-first Markdown knowledge base template for learning notes, project handoffs, and decision records. Use it in Obsidian, VS Code, or any Markdown editor. No account, paid service, or AI API key is required.

## Get started

Use this GitHub template (or download/clone it) and open [the notes index](notes/README.md). Create a **private** repository before adding real personal or workplace data. Copy a note, project, or decision template from `templates/`.

Optional tooling (Python 3.10+, standard library only):

```bash
python3 kb.py check
python3 kb.py search "handoff checklist"
python3 kb.py index
python3 -m unittest discover -s tests -v
```

- `check` validates headings and relative Markdown links in notes/.
- `search` performs simple local lexical matching and displays headings and source line ranges.
- `index` exports section records to a git-ignored JSONL file. It can be used as input to your own RAG experiment.

This is a transparent lexical baseline, not semantic retrieval, a hosted AI service, or a production RAG implementation. All bundled notes are fictional examples. Never commit secrets, private documents, or company data to a public repository. Review the exported data before sending it anywhere. The tool is not a data-loss prevention or access-control system.

Licensed under MIT. Contributions welcome.
