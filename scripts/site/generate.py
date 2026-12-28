#!/usr/bin/env python3
"""Fill the generated regions of the documentation site from the repository files.

Pages under website/ that describe repository files carry regions between
`<!-- BEGIN GENERATED: key -->` and `<!-- END GENERATED: key -->`. This script rewrites
those regions from the agent definitions, the skills, the hook configuration, the script
docstrings and the tool snapshot under scripts/site/data/.

Usage:
  python3 scripts/site/generate.py            rewrite the regions
  python3 scripts/site/generate.py --check    exit 1 and list the pages that are stale

The `mcpServers` block of an agent definition is never read: setup rewrites it with
machine-local paths, and the pages must not depend on that.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GITHUB = "https://github.com/marcorusc/agentic_system_for_modelling/blob/main/"
IGNORED_KEYS = {"mcpServers", "hooks"}
SERVERS = {"neko": "NeKo", "maboss": "MaBoSS", "physicell": "PhysiCell", "biomass": "BioMASS"}
BEGIN = "<!-- BEGIN GENERATED: {key} -->"
END = "<!-- END GENERATED: {key} -->"


# ---------------------------------------------------------------- reading


def split_frontmatter(text: str) -> tuple[str, str]:
    """(frontmatter without its fences, body); ("", text) when there is none."""
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---\n", 4)
    if end == -1:
        return "", text
    return text[4:end + 1], text[end + 5:]


def _clean(value: str) -> str:
    value = re.sub(r"\s+#.*$", "", value.strip())
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return value


def parse_frontmatter(text: str) -> dict[str, str | list[str]]:
    """Top-level scalars and plain lists of a frontmatter block; nested blocks are skipped."""
    front, _ = split_frontmatter(text)
    meta: dict[str, str | list[str]] = {}
    lines = front.splitlines()
    i = 0
    while i < len(lines):
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        i += 1
        if not match:
            continue
        key, value = match.group(1), match.group(2)
        block = []
        while i < len(lines) and (lines[i].startswith(" ") or not lines[i].strip()):
            if lines[i].strip():
                block.append(lines[i])
            i += 1
        if key in IGNORED_KEYS:
            continue
        if value:
            meta[key] = _clean(value)
            continue
        items = [re.match(r"^  - (.+)$", line) for line in block]
        if block and all(items) and not any(_clean(item.group(1)).endswith(":") for item in items):
            meta[key] = [_clean(item.group(1)) for item in items]
    return meta


def agent_names(root: Path) -> list[str]:
    return sorted(path.stem for path in (root / ".claude" / "agents").glob("*.md"))


def _agent_text(root: Path, name: str) -> str:
    return (root / ".claude" / "agents" / f"{name}.md").read_text(encoding="utf-8")


def _tool_snapshot(root: Path) -> tuple[str, dict[str, list[dict[str, str]]]]:
    """(server package version, {server: [{name, summary}]}) from the newest snapshot file."""
    files = sorted((root / "scripts" / "site" / "data").glob("tools-*.json"))
    if not files:
        return "", {}
    newest = files[-1]
    return newest.stem.removeprefix("tools-"), json.loads(newest.read_text(encoding="utf-8"))


def _server_of(tools: list[str]) -> tuple[str, str]:
    """(display name, tool prefix) of the MCP server an agent's tool list grants."""
    for tool in tools:
        match = re.match(r"^mcp__(\w+)-agent__", tool)
        if match and match.group(1) in SERVERS:
            return SERVERS[match.group(1)], f"mcp__{match.group(1)}-agent__"
    if any(tool.startswith("mcp__pubmed__") for tool in tools):
        return "PubMed", "mcp__pubmed__"
    return "", ""


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _code_list(items: list[str]) -> str:
    return ", ".join(f"`{item}`" for item in items) if items else "none"


def _first_doc_line(path: Path) -> str:
    try:
        doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8")))
    except (SyntaxError, UnicodeDecodeError, OSError):
        return ""
    for line in (doc or "").splitlines():
        if line.strip():
            return _cell(line)
    return ""


# ---------------------------------------------------------------- agent regions


def agent_card(root: Path, name: str) -> str:
    meta = parse_frontmatter(_agent_text(root, name))
    tools = list(meta.get("tools") or [])
    server, prefix = _server_of(tools)
    version, _ = _tool_snapshot(root)
    plain = [tool for tool in tools if not tool.startswith("mcp__")]
    model = str(meta.get("model") or "inherit")
    model_text = "the model of the main session" if model == "inherit" else f"`{model}`"
    if server == "PubMed":
        server_text = "PubMed (the `pubmed` server configured for the project)"
    elif server:
        server_text = f"{server}, started inline with this agent only (`mcp-biomodelling-servers` {version})"
    else:
        server_text = "none"
    skills = list(meta.get("skills") or [])
    rows = [
        ("Role", _cell(str(meta.get("description") or ""))),
        ("MCP server", server_text),
        ("Model", model_text),
        ("Turn limit", str(meta.get("maxTurns") or "not set")),
        ("Other tools", _code_list(plain)),
        ("Removed tools", _code_list([t for t in meta.get("disallowedTools") or [] if not t.startswith(prefix or "\0")])),
        ("Preloaded skill", _code_list(skills)),
        ("Definition", f"[`.claude/agents/{name}.md`]({GITHUB}.claude/agents/{name}.md)"),
    ]
    lines = ["| | |", "|---|---|"] + [f"| **{label}** | {value} |" for label, value in rows]
    return "\n".join(lines)


def agent_tools(root: Path, name: str) -> str:
    meta = parse_frontmatter(_agent_text(root, name))
    tools = list(meta.get("tools") or [])
    removed = set(meta.get("disallowedTools") or [])
    server, prefix = _server_of(tools)
    version, snapshot = _tool_snapshot(root)
    if not server:
        plain = _code_list([tool for tool in tools if not tool.startswith("mcp__")])
        return f"This agent has no MCP tools. It works with {plain}."
    if server == "PubMed":
        names = [tool.removeprefix(prefix) for tool in tools if tool.startswith(prefix)]
        lines = [f'??? abstract "PubMed tools this agent may call ({len(names)})"', "",
                 "    | Tool |", "    |---|"]
        lines += [f"    | `{tool}` |" for tool in names]
        return "\n".join(lines)
    entries = snapshot.get(server, [])
    gone = sum(1 for entry in entries if prefix + entry["name"] in removed)
    title = f"MCP tools of the {server} server ({len(entries)}, as listed by server {version}"
    title += f"; {gone} removed for this agent)" if gone else ")"
    lines = [f'??? abstract "{title}"', "", "    | Tool | What it does | Available |", "    |---|---|---|"]
    for entry in entries:
        available = "no, removed in the definition" if prefix + entry["name"] in removed else "yes"
        lines.append(f"    | `{entry['name']}` | {_cell(entry['summary'])} | {available} |")
    return "\n".join(lines)


def agent_definition(root: Path, name: str) -> str:
    _, body = split_frontmatter(_agent_text(root, name))
    lines = [f'??? note "Full agent definition (`.claude/agents/{name}.md`, the instructions without the frontmatter)"',
             "", "    ````markdown"]
    lines += [("    " + line) if line.strip() else "" for line in body.strip("\n").splitlines()]
    lines.append("    ````")
    return "\n".join(lines)


# ---------------------------------------------------------------- reference tables


def skills_table(root: Path) -> str:
    claude = {path.parent.name: parse_frontmatter(path.read_text(encoding="utf-8"))
              for path in sorted((root / ".claude" / "skills").glob("*/SKILL.md"))}
    codex = {path.parent.name: parse_frontmatter(path.read_text(encoding="utf-8"))
             for path in sorted((root / "skills").glob("*/SKILL.md"))}
    users: dict[str, list[str]] = {}
    for agent in agent_names(root):
        for skill in parse_frontmatter(_agent_text(root, agent)).get("skills") or []:
            users.setdefault(skill, []).append(agent)
    lines = ["| Skill | Preloaded into | Claude Code | Codex | Purpose |", "|---|---|---|---|---|"]
    for name in sorted(set(claude) | set(codex)):
        meta = claude.get(name) or codex[name]
        loaded = _code_list(users.get(name, [])) if users.get(name) else "the main session, on demand"
        lines.append(f"| `{name}` | {loaded} | {'yes' if name in claude else 'no'} | "
                     f"{'yes' if name in codex else 'no'} | {_cell(str(meta.get('description') or ''))} |")
    return "\n".join(lines)


def _hook_rows(where: str, event: str, matcher: str, command: str, root: Path) -> list[str]:
    tools = _code_list(matcher.split("|")) if matcher else "every tool"
    match = re.search(r"\.claude/scripts/([\w-]+\.py)\\?\"?\s*([^|]*)", command)
    if not match:
        return [f"| {where} | `{event}` | {tools} | {_cell(command)} |  |"]
    script, args = match.group(1), match.group(2).strip().strip('"').strip()
    call = f"`{script}`" + (f" `{args}`" if args else "")
    purpose = _first_doc_line(root / ".claude" / "scripts" / script)
    return [f"| {where} | `{event}` | {tools} | {call} | {purpose} |"]


def hooks_table(root: Path) -> str:
    lines = ["| Applies to | Event | Tool matcher | Script | What the script does |", "|---|---|---|---|---|"]
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    for event, groups in (settings.get("hooks") or {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                lines += _hook_rows("the main session", event, group.get("matcher", ""), hook.get("command", ""), root)
    for agent in agent_names(root):
        front, _ = split_frontmatter(_agent_text(root, agent))
        block = front.split("\nhooks:\n", 1)[1] if "\nhooks:\n" in front else ""
        event = matcher = ""
        for line in block.splitlines():
            if re.match(r"^\S", line):
                break
            found = re.match(r"^  (\w+):\s*$", line)
            if found:
                event, matcher = found.group(1), ""
                continue
            found = re.match(r"^\s*- matcher:\s*(.+)$", line)
            if found:
                matcher = _clean(found.group(1))
                continue
            found = re.match(r"^\s*command:\s*(.+)$", line)
            if found:
                lines += _hook_rows(f"`{agent}`", event, matcher, found.group(1), root)
    return "\n".join(lines)


def scripts_table(root: Path) -> str:
    groups: dict[str, list[Path]] = {}
    for path in sorted((root / "scripts").rglob("*.py")):
        if path.name == "__init__.py" or "__pycache__" in path.parts:
            continue
        groups.setdefault(path.parent.relative_to(root).as_posix(), []).append(path)
    guards = [path for path in sorted((root / ".claude" / "scripts").glob("*.py")) if not path.name.startswith("test_")]
    if guards:
        groups[".claude/scripts"] = guards
    lines: list[str] = []
    for folder in sorted(groups):
        lines += [f"### `{folder}/`", "", "| Script | Purpose |", "|---|---|"]
        lines += [f"| `{path.relative_to(root).as_posix()}` | {_first_doc_line(path)} |" for path in groups[folder]]
        lines.append("")
    return "\n".join(lines).rstrip("\n")


# ---------------------------------------------------------------- writing


def replace_region(text: str, key: str, body: str) -> str:
    begin, end = BEGIN.format(key=key), END.format(key=key)
    start = text.find(begin)
    stop = text.find(end)
    if start == -1 or stop == -1 or stop < start:
        raise KeyError(f"region {key}")
    return text[:start] + begin + "\n" + body + "\n" + text[stop:]


def render_all(root: Path) -> dict[Path, str]:
    """{page: text with every generated region refreshed}; KeyError names a page or region that is missing."""
    site = root / "website"
    plan: list[tuple[Path, list[tuple[str, str]]]] = []
    for name in agent_names(root):
        plan.append((site / "agents" / f"{name}.md", [
            ("card", agent_card(root, name)), ("tools", agent_tools(root, name)),
            ("definition", agent_definition(root, name))]))
    plan.append((site / "contribute" / "skills.md", [("table", skills_table(root))]))
    plan.append((site / "contribute" / "hooks.md", [("table", hooks_table(root))]))
    plan.append((site / "contribute" / "scripts.md", [("table", scripts_table(root))]))
    pages: dict[Path, str] = {}
    for page, regions in plan:
        if not page.is_file():
            raise KeyError(f"{page.relative_to(root).as_posix()}: page missing")
        text = page.read_text(encoding="utf-8")
        for key, body in regions:
            try:
                text = replace_region(text, key, body)
            except KeyError as error:
                raise KeyError(f"{page.relative_to(root).as_posix()}: {error.args[0]} not found") from None
        pages[page] = text
    return pages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when a page is stale")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this checkout)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        pages = render_all(root)
    except KeyError as error:
        print(f"generate: {error.args[0]}", file=sys.stderr)
        return 2
    stale = [page for page, text in pages.items() if page.read_text(encoding="utf-8") != text]
    for page in stale:
        if not args.check:
            page.write_text(pages[page], encoding="utf-8")
        print(("stale: " if args.check else "written: ") + page.relative_to(root).as_posix())
    if not stale:
        print("generated regions are current")
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
