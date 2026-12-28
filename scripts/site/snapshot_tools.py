#!/usr/bin/env python3
"""Write the tool list of the four modelling servers of the installed package, for the documentation site.

Usage (with the pinned backend, once per backend version):
  uvx --from mcp-biomodelling-servers==<version> --with biomass==<pin> --with cmaboss==<pin> \
      --with maboss==<pin> --with nekomata==<pin> --with physicell-settings==<pin> \
      python scripts/site/snapshot_tools.py scripts/site/data/tools-<version>.json

The output holds, per server, each tool's name and the first paragraph of its description.
"""

from __future__ import annotations

import asyncio
import importlib
import json
import os
import sys
import tempfile
from pathlib import Path


def summary(description: str | None) -> str:
    return " ".join((description or "").strip().split("\n\n")[0].split())


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    os.environ.setdefault("MCP_BIOMODELLING_ARTIFACT_ROOT", tempfile.mkdtemp(prefix="site-snapshot-"))
    out = {}
    for name in ("BioMASS", "MaBoSS", "NeKo", "PhysiCell"):
        module = importlib.import_module(f"mcp_biomodelling_servers.{name}.server")
        mcp = getattr(module, "mcp", None) or importlib.import_module(f"mcp_biomodelling_servers.{name}.app").mcp
        tools = asyncio.run(mcp.list_tools())
        out[name] = [{"name": tool.name, "summary": summary(tool.description)}
                     for tool in sorted(tools, key=lambda tool: tool.name)]
    Path(argv[0]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print({server: len(tools) for server, tools in out.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
