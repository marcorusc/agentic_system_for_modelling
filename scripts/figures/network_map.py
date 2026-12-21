#!/usr/bin/env python3
"""Draw a captured network (NeKo SIF) or Boolean model (BNET) as an SBGN activity-flow map.

  uvx --from mcp-biomodelling-servers==2.6.0 --with momapy==0.17.0 python scripts/figures/network_map.py \\
      SOURCE.sif|SOURCE.bnet --out DIR [--name STEM] [--title TEXT] [--nodes NODE ... [--neighbours]]
      [--highlight NODE ...] [--highlight-label TEXT]

A figure is a derived view for reading a report. It is not evidence, not a model artifact and not a handoff: it
changes nothing in the source file, and a gate or an approval never reads it.

What is drawn
  SIF   one node per name, one arc per line that is not a `#` comment: `stimulation` is an SBGN positive
        influence, `inhibition` a negative influence, any other effect an unknown influence (counted in the
        manifest under its own name).
  BNET  one node per target, one arc per regulator of its rule: positive when the regulator is never negated,
        negative when it is always negated, unknown when the rule uses it with both signs. The arcs show which
        nodes a rule reads and with what sign; they do not show the rule's AND/OR logic.
  A node that regulates itself has no arc; these nodes are listed in the manifest and counted in the caption.
  --nodes draws only the named nodes and the arcs between them (with --neighbours, also every node that shares
  an arc with a named node). A network of several hundred arcs is unreadable as one picture; the caption and
  the manifest say how much of the source the figure shows.

Outputs, in DIR (an existing file is never overwritten)
  <stem>.sbgn         SBGN-ML activity flow, editable in Newt, SBGN-ED or CellDesigner
  <stem>.svg          the same map rendered by momapy, with a title and a legend
  <stem>.figure.json  source path and sha256, counts, tool versions, caption, sha256 of the two files above

Positions come from Graphviz `dot` through PyGraphviz (bundled with the pinned backend); momapy reads the SBGN-ML,
moves the arc ends to the node borders, applies the colours and renders the SVG. Text metrics come from the
fonts installed on the machine, so the same source can give different bytes on another machine: the manifest
identifies the files it describes, it does not promise that a rerun reproduces them.

DIR must not be inside `evidence/` or a specialist's folder under `runs/` (those are immutable captures); for a
model, use `runs/orchestrator/<purpose>/figures/`.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

MOMAPY = "0.17.0"
COMMAND = ("uvx --from mcp-biomodelling-servers==2.6.0 --with momapy==" + MOMAPY
           + " python scripts/figures/network_map.py")
SBGN_NS = "http://sbgn.org/libsbgn/0.3"
SVG_NS = "http://www.w3.org/2000/svg"
AF_VERSION = "http://identifiers.org/combine.specifications/sbgn.af.level-1.version-1.2"
SIGNS = ("positive", "negative", "unknown")
ARC_CLASS = {"positive": "positive influence", "negative": "negative influence", "unknown": "unknown influence"}
SIF_SIGN = {"stimulation": "positive", "inhibition": "negative"}
LEGEND = {"positive": "activation (positive influence)", "negative": "inhibition (negative influence)",
          "unknown": "sign unknown or mixed"}
# Validated for a white surface (categorical slots 1 and 2; the arrowhead shape carries the sign too).
COLOUR = {"positive": "#2a78d6", "negative": "#eb6834", "unknown": "#666666"}
INK, MUTED, SURFACE, TINT = "#191919", "#666666", "#ffffff", "#e4e4e4"
NODE_HEIGHT, CHAR_WIDTH, NODE_PADDING, NODE_MIN_WIDTH = 28.0, 7.0, 18.0, 52.0
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")  # an output file stem
NODE = re.compile(r"[^\x00-\x20\x7f]{1,120}\Z")  # NeKo names complexes `COMPLEX:A_B_C`
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z")
TOKEN = re.compile(r"\s*(?:([A-Za-z_][A-Za-z_0-9]*)|([!&|()])|([01]))")
STYLE = """
SBGNAFLayout {{ fill: {surface}; }}
BiologicalActivityLayout {{ fill: {surface}; stroke: {ink}; stroke-width: 1.0; }}
PositiveInfluenceLayout {{ path-stroke: {positive}; arrowhead-stroke: {positive}; arrowhead-fill: {surface}; }}
NegativeInfluenceLayout {{ path-stroke: {negative}; arrowhead-stroke: {negative}; arrowhead-fill: {negative};
    arrowhead-stroke-width: 2.5; }}
UnknownInfluenceLayout {{ path-stroke: {unknown}; arrowhead-stroke: {unknown}; arrowhead-fill: {surface}; }}
"""


class FigureError(ValueError):
    """The figure cannot be drawn; nothing was written."""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_sif(text: str) -> tuple[list[str], list[tuple[str, str, str]], dict[str, int]]:
    """(nodes, [(source, sign, target)], {effect as written: count}) of a SIF; `#` lines are comments."""
    nodes: dict[str, None] = {}
    edges: list[tuple[str, str, str]] = []
    effects: dict[str, int] = {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t") if "\t" in line else line.split()
        parts = [part.strip() for part in parts]
        if len(parts) == 1:  # an isolated node
            nodes.setdefault(parts[0])
            continue
        if len(parts) != 3 or not all(parts):
            raise FigureError(f"SIF line {number}: expected `source<TAB>effect<TAB>target`, found {line[:80]!r}")
        source, effect, target = parts
        nodes.setdefault(source)
        nodes.setdefault(target)
        effects[effect] = effects.get(effect, 0) + 1
        edges.append((source, SIF_SIGN.get(effect.lower(), "unknown"), target))
    return list(nodes), edges, effects


def rule_regulators(rule: str) -> dict[str, str]:
    """{regulator: "positive" | "negative" | "unknown"} of one Boolean rule over !, &, | and parentheses."""
    found: dict[str, set[bool]] = {}
    negated, pending, stack, position = False, False, [], 0
    rule = rule.strip()
    while position < len(rule):
        match = TOKEN.match(rule, position)
        if match is None:
            raise FigureError(f"unsupported rule syntax at {rule[position:position + 12]!r}")
        position = match.end()
        name, operator, constant = match.groups()
        if operator == "!":
            pending = not pending
        elif operator == "(":
            stack.append(negated)
            negated, pending = negated ^ pending, False
        elif operator == ")":
            if not stack or pending:
                raise FigureError("unbalanced rule")
            negated = stack.pop()
        elif operator:
            if pending:
                raise FigureError("unsupported rule syntax: operator after !")
        else:
            if constant is None and name.lower() not in ("true", "false"):
                found.setdefault(name, set()).add(negated ^ pending)
            pending = False
    if stack or pending:
        raise FigureError("unbalanced rule")
    return {name: "unknown" if len(signs) == 2 else ("negative" if True in signs else "positive")
            for name, signs in found.items()}


def read_bnet(text: str) -> tuple[list[str], list[tuple[str, str, str]], dict[str, int]]:
    """(nodes, [(regulator, sign, target)], {}) of a BNET file, in file order."""
    rules: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#") or "," not in line:
            continue
        target, rule = (part.strip() for part in line.split(",", 1))
        if target.lower() == "targets":
            continue
        if target in rules:
            raise FigureError(f"BNET target {target} is defined twice")
        rules[target] = rule
    nodes: dict[str, None] = dict.fromkeys(rules)
    edges = []
    for target, rule in rules.items():
        try:
            found = rule_regulators(rule)
        except FigureError as error:
            raise FigureError(f"BNET rule of {target}: {error}") from None
        for regulator, sign in found.items():
            nodes.setdefault(regulator)
            edges.append((regulator, sign, target))
    return list(nodes), edges, {}


def read_network(path: Path) -> dict:
    """The network of a `.sif` or `.bnet` file: nodes, drawn edges, self-regulating nodes and counts."""
    suffix = path.suffix.lower()
    if suffix not in (".sif", ".bnet"):
        raise FigureError(f"{path.name}: a figure is drawn from a .sif or a .bnet file")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise FigureError(f"{path}: cannot be read ({error})") from None
    nodes, edges, effects = (read_sif if suffix == ".sif" else read_bnet)(text)
    for node in nodes:
        if not NODE.match(node):
            raise FigureError(f"node name {node[:40]!r} is empty, longer than 120 characters or has a space or "
                              "control character")
    if not nodes:
        raise FigureError(f"{path.name}: no node found")
    loops = sorted({source for source, _, target in edges if source == target})
    drawn = list(dict.fromkeys(edge for edge in edges if edge[0] != edge[2]))
    return {"format": suffix[1:], "nodes": nodes, "edges": drawn, "self_regulating": loops, "effects": effects,
            "duplicates": len([edge for edge in edges if edge[0] != edge[2]]) - len(drawn)}


def subnetwork(network: dict, named: list[str], neighbours: bool) -> dict:
    """The named nodes (and, with `neighbours`, the nodes sharing an arc with one) and the arcs between them."""
    missing = [node for node in named if node not in network["nodes"]]
    if missing:
        raise FigureError("--nodes names nodes that are not in the source: " + ", ".join(missing))
    keep = set(named)
    if neighbours:
        for source, _, target in network["edges"]:
            if source in named or target in named:
                keep.update((source, target))
    edges = [edge for edge in network["edges"] if edge[0] in keep and edge[2] in keep]
    return {**network, "nodes": [node for node in network["nodes"] if node in keep], "edges": edges,
            "self_regulating": [node for node in network["self_regulating"] if node in keep], "duplicates": 0,
            "subset": {"named": named, "neighbours": neighbours, "source_nodes": len(network["nodes"]),
                       "source_arcs": len(network["edges"])}}


def node_width(name: str) -> float:
    return max(NODE_MIN_WIDTH, CHAR_WIDTH * len(name) + NODE_PADDING)


def layout(nodes: list[str], edges: list[tuple[str, str, str]]) -> tuple[dict, list[list[tuple[float, float]]]]:
    """Graphviz `dot` positions: {node: (centre x, centre y)} and the bends of each edge, y growing downwards."""
    import pygraphviz

    graph = pygraphviz.AGraph(directed=True, strict=False, rankdir="TB", nodesep="0.35", ranksep="0.75",
                              splines="true", outputorder="edgesfirst")
    graph.node_attr.update(shape="box", fixedsize="true", height=str(NODE_HEIGHT / 72), label="")
    for node in nodes:
        graph.add_node(node, width=str(node_width(node) / 72))
    for index, (source, _, target) in enumerate(edges):
        graph.add_edge(source, target, key=str(index))
    graph.layout(prog="dot")
    top = float(graph.graph_attr["bb"].split(",")[3])
    centres = {}
    for node in nodes:
        x, y = (float(value) for value in graph.get_node(node).attr["pos"].split(","))
        centres[node] = (x, top - y)
    routes = []
    for index, (source, _, target) in enumerate(edges):
        parts = graph.get_edge(source, target, key=str(index)).attr["pos"].split()
        control = [tuple(float(value) for value in part.split(","))
                   for part in parts if not part.startswith(("e,", "s,"))]
        along = [(x, top - y) for x, y in sample_spline(control)]
        # Bends only: the arc starts and ends at the node centres and momapy clips it at the borders. A bend
        # closer to either node than an arrowhead is dropped, so the last segment gives the arrowhead its direction.
        routes.append([point for point in along
                       if not near(point, centres[source], source) and not near(point, centres[target], target)])
    return centres, routes


def near(point: tuple[float, float], centre: tuple[float, float], node: str, margin: float = 16.0) -> bool:
    return (abs(point[0] - centre[0]) <= node_width(node) / 2 + margin
            and abs(point[1] - centre[1]) <= NODE_HEIGHT / 2 + margin)


def sample_spline(control: list[tuple[float, float]], steps: int = 6) -> list[tuple[float, float]]:
    """Points along a Graphviz spline (a chain of cubic Bezier segments), so a polyline follows its route."""
    points = []
    for start in range(0, len(control) - 3, 3):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = control[start:start + 4]
        for step in range(1, steps + 1):
            t = step / steps
            a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
            points.append((a * x0 + b * x1 + c * x2 + d * x3, a * y0 + b * y1 + c * y2 + d * y3))
    return points


def sbgnml(network: dict, centres: dict, routes: list) -> tuple[str, dict[str, str]]:
    """The SBGN-ML activity-flow document and {node: glyph id}."""
    ET.register_namespace("", SBGN_NS)
    root = ET.Element(f"{{{SBGN_NS}}}sbgn")
    map_ = ET.SubElement(root, f"{{{SBGN_NS}}}map", {"id": "map", "language": "activity flow", "version": AF_VERSION})
    ids = {node: f"n{index}" for index, node in enumerate(network["nodes"])}
    for node in network["nodes"]:
        x, y = centres[node]
        width = node_width(node)
        glyph = ET.SubElement(map_, f"{{{SBGN_NS}}}glyph", {"class": "biological activity", "id": ids[node]})
        ET.SubElement(glyph, f"{{{SBGN_NS}}}label", {"text": node})
        ET.SubElement(glyph, f"{{{SBGN_NS}}}bbox", {"x": f"{x - width / 2:.2f}", "y": f"{y - NODE_HEIGHT / 2:.2f}",
                                                    "w": f"{width:.2f}", "h": f"{NODE_HEIGHT:.2f}"})
    for index, ((source, sign, target), route) in enumerate(zip(network["edges"], routes)):
        arc = ET.SubElement(map_, f"{{{SBGN_NS}}}arc", {"class": ARC_CLASS[sign], "id": f"a{index}",
                                                       "source": ids[source], "target": ids[target]})
        points = [centres[source], *route, centres[target]]
        for tag, (x, y) in zip(["start", *["next"] * (len(points) - 2), "end"], points):
            ET.SubElement(arc, f"{{{SBGN_NS}}}{tag}", {"x": f"{x:.2f}", "y": f"{y:.2f}"})
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n", ids


def caption(network: dict, source: str, highlight: list[str], highlight_label: str) -> str:
    counts = {sign: sum(1 for edge in network["edges"] if edge[1] == sign) for sign in SIGNS}
    kind = ("Interaction network" if network["format"] == "sif"
            else "Regulators read by each Boolean rule (the AND/OR logic of a rule is not shown)")
    text = (f"{kind} drawn from {source} as an SBGN activity-flow map: {len(network['nodes'])} nodes and "
            f"{len(network['edges'])} arcs ({counts['positive']} activation, {counts['negative']} inhibition, "
            f"{counts['unknown']} of unknown or mixed sign). Positions are an automatic Graphviz layout and "
            "carry no meaning.")
    subset = network.get("subset")
    if subset:
        text += (f" Subnetwork of the {len(subset['named'])} named nodes"
                 + (" and their direct neighbours" if subset["neighbours"] else "")
                 + f": {len(network['nodes'])} of {subset['source_nodes']} nodes and {len(network['edges'])} of "
                   f"{subset['source_arcs']} arcs of the source.")
    if network["self_regulating"]:
        text += f" {len(network['self_regulating'])} self-regulating nodes have no arc drawn."
    if network["duplicates"]:
        text += f" {network['duplicates']} repeated arcs are drawn once."
    if highlight:
        text += f" Grey-filled nodes with a thick border: {highlight_label} ({', '.join(highlight)})."
    return text + " Derived view of the source file; not evidence."


def decorate(svg: str, title: str | None, signs: list[str], highlight_label: str | None, label: str) -> str:
    """momapy's SVG inside a frame with a title above and a legend below (plain SVG, text in the text ink)."""
    ET.register_namespace("", SVG_NS)
    inner = ET.fromstring(svg)
    x0, y0, width, height = (float(value) for value in inner.attrib["viewBox"].split())
    pad, head, foot = 16.0, (34.0 if title else 0.0), 40.0
    entries = len(signs) + (1 if highlight_label else 0)
    total_width = max(width + 2 * pad, 250.0 * entries + 2 * pad)
    total_height = height + 2 * pad + head + foot
    root = ET.Element(f"{{{SVG_NS}}}svg", {"viewBox": f"0 0 {total_width:.1f} {total_height:.1f}", "role": "img",
                                          "font-family": "system-ui, 'DejaVu Sans', Arial, sans-serif"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = label
    ET.SubElement(root, f"{{{SVG_NS}}}rect", {"width": f"{total_width:.1f}", "height": f"{total_height:.1f}",
                                              "fill": SURFACE})
    if title:
        ET.SubElement(root, f"{{{SVG_NS}}}text", {"x": f"{pad}", "y": "26", "font-size": "16", "font-weight": "600",
                                                  "fill": INK}).text = title
    frame = ET.SubElement(root, f"{{{SVG_NS}}}g", {"transform": f"translate({pad - x0:.1f} {pad + head - y0:.1f})"})
    for layout_group in inner.iter(f"{{{SVG_NS}}}g"):
        children = list(layout_group)
        nodes = [child for child in children if child.get("class") == "BiologicalActivityLayout"]
        if nodes:  # painted in this order: arc paths, nodes, arrowheads; no arc strikes through a label
            heads = []
            for arc in children:
                for parent in list(arc.iter()):
                    for part in list(parent):
                        if (part.get("class") or "").endswith("InfluenceLayout_arrowhead"):
                            parent.remove(part)
                            heads.append(part)
            for child in nodes:
                layout_group.remove(child)
            layout_group.extend(nodes)
            layout_group.extend(heads)
            break
    for element in inner.iter():  # momapy gives labels a random id; without it a rerun gives the same bytes
        if UUID.match(element.get("id", "")):
            del element.attrib["id"]
    frame.extend(list(inner))
    y, x = total_height - foot / 2, pad
    for sign in signs:
        colour = COLOUR[sign]
        ET.SubElement(root, f"{{{SVG_NS}}}line", {"x1": f"{x}", "y1": f"{y}", "x2": f"{x + 30}", "y2": f"{y}",
                                                  "stroke": colour, "stroke-width": "1.5"})
        if sign == "negative":
            ET.SubElement(root, f"{{{SVG_NS}}}line", {"x1": f"{x + 32}", "y1": f"{y - 6}", "x2": f"{x + 32}",
                                                      "y2": f"{y + 6}", "stroke": colour, "stroke-width": "2"})
        else:
            shape = (f"{x + 30},{y - 5} {x + 40},{y} {x + 30},{y + 5}" if sign == "positive"
                     else f"{x + 28},{y} {x + 34},{y - 5} {x + 40},{y} {x + 34},{y + 5}")
            ET.SubElement(root, f"{{{SVG_NS}}}polygon", {"points": shape, "fill": SURFACE, "stroke": colour,
                                                         "stroke-width": "1.5"})
        ET.SubElement(root, f"{{{SVG_NS}}}text", {"x": f"{x + 48}", "y": f"{y + 4}", "font-size": "12",
                                                  "fill": INK}).text = LEGEND[sign]
        x += 250.0
    if highlight_label:
        ET.SubElement(root, f"{{{SVG_NS}}}rect", {"x": f"{x}", "y": f"{y - 8}", "width": "40", "height": "16",
                                                  "fill": TINT, "stroke": INK, "stroke-width": "2.5"})
        ET.SubElement(root, f"{{{SVG_NS}}}text", {"x": f"{x + 48}", "y": f"{y + 4}", "font-size": "12",
                                                  "fill": INK}).text = highlight_label
    ET.indent(root)
    return ET.tostring(root, encoding="unicode") + "\n"


def render(sbgn_path: Path, glyph_ids: list[str]) -> str:
    """momapy: read the SBGN-ML, move arc ends to the node borders, style, render to an SVG string."""
    import momapy.io
    import momapy.rendering
    import momapy.sbgn.utils
    import momapy.styling
    import tempfile

    map_ = momapy.io.read(str(sbgn_path)).obj
    map_ = momapy.sbgn.utils.set_arcs_to_borders(map_)
    css = STYLE.format(surface=SURFACE, ink=INK, **COLOUR)
    css += "".join(f"#{glyph} {{ fill: {TINT}; stroke-width: 2.5; }}\n" for glyph in glyph_ids)
    styled = momapy.styling.apply_style_sheet(map_.layout, momapy.styling.StyleSheet.from_string(css))
    with tempfile.TemporaryDirectory(prefix="network-map-") as scratch:
        target = Path(scratch) / "map.svg"
        momapy.rendering.render_layout_element(styled, str(target), renderer="svg-native")
        return target.read_text(encoding="utf-8")


def check_tools() -> dict[str, str]:
    versions = {}
    for package in ("momapy", "pygraphviz"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            raise FigureError(f"{package} is not installed in this Python. Run the figure with:\n  {COMMAND} ...") \
                from None
    if versions["momapy"] != MOMAPY:
        raise FigureError(f"momapy {versions['momapy']} is installed; figures are drawn with the pinned momapy "
                          f"{MOMAPY}. Run the figure with:\n  {COMMAND} ...")
    return versions


def check_destination(project: Path, out: Path) -> None:
    try:
        relative = out.resolve().relative_to(project.resolve()).parts
    except ValueError:
        return
    if relative[:1] == ("evidence",) or (relative[:1] == ("runs",) and relative[1:2] != ("orchestrator",)):
        raise FigureError(f"{out}: figures are not written into evidence/ or a specialist's run folder; "
                          "use runs/orchestrator/<purpose>/figures/")


def draw(source: Path, out: Path, *, name: str | None = None, title: str | None = None,
         highlight: list[str] | None = None, highlight_label: str = "highlighted",
         nodes: list[str] | None = None, neighbours: bool = False, project: Path | None = None) -> dict:
    """Write <stem>.sbgn, <stem>.svg and <stem>.figure.json into `out`; returns the manifest."""
    project = project or Path(__file__).resolve().parents[2]
    highlight = list(dict.fromkeys(highlight or []))
    stem = name or source.stem
    if not NAME.match(stem):
        raise FigureError(f"--name {stem[:40]!r} is not a plain file stem (letters, digits, . _ -)")
    check_destination(project, out)
    network = read_network(source)
    if neighbours and not nodes:
        raise FigureError("--neighbours needs --nodes")
    if nodes:
        network = subnetwork(network, list(dict.fromkeys(nodes)), neighbours)
    unknown = [node for node in highlight if node not in network["nodes"]]
    if unknown:
        raise FigureError(f"--highlight names nodes that are not in the figure: {', '.join(unknown)}")
    targets = {kind: out / f"{stem}.{kind}" for kind in ("sbgn", "svg", "figure.json")}
    existing = [str(path) for path in targets.values() if path.exists() or path.is_symlink()]
    if existing:
        raise FigureError("refusing to overwrite: " + ", ".join(existing))
    versions = check_tools()
    centres, routes = layout(network["nodes"], network["edges"])
    document, ids = sbgnml(network, centres, routes)
    try:
        shown = str(source.resolve().relative_to(project.resolve()))
    except ValueError:
        shown = source.name
    text = caption(network, shown, highlight, highlight_label)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    try:
        with open(targets["sbgn"], "x", encoding="utf-8") as handle:
            handle.write(document)
        written.append(targets["sbgn"])
        signs = [sign for sign in SIGNS if any(edge[1] == sign for edge in network["edges"])]
        svg = decorate(render(targets["sbgn"], [ids[node] for node in highlight]), title, signs,
                       highlight_label if highlight else None, text)
        with open(targets["svg"], "x", encoding="utf-8") as handle:
            handle.write(svg)
        written.append(targets["svg"])
        manifest = {
            "kind": "network_figure", "schema_version": 1,
            "note": "Derived view of the source file for reading a report; not evidence, not a model artifact.",
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": {"path": shown, "sha256": sha256(source), "format": network["format"]},
            "title": title, "caption": text,
            "counts": {"nodes": len(network["nodes"]), "arcs": len(network["edges"]),
                       **{sign: sum(1 for edge in network["edges"] if edge[1] == sign) for sign in SIGNS},
                       "repeated_arcs_drawn_once": network["duplicates"]},
            "effects_as_written": network["effects"],
            "self_regulating_not_drawn": network["self_regulating"],
            "subset": network.get("subset"),
            "highlight": {"label": highlight_label, "nodes": highlight} if highlight else None,
            "layout": "Graphviz dot through PyGraphviz; positions carry no meaning",
            "tools": {**versions, "python": sys.version.split()[0]},
            "outputs": [{"path": path.name, "sha256": sha256(path)} for path in (targets["sbgn"], targets["svg"])],
        }
        with open(targets["figure.json"], "x", encoding="utf-8") as handle:
            handle.write(json.dumps(manifest, indent=2) + "\n")
    except BaseException:
        for path in written:  # only the files this call created
            path.unlink(missing_ok=True)
        raise
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, metavar="SOURCE.sif|SOURCE.bnet")
    parser.add_argument("--out", type=Path, required=True, metavar="DIR")
    parser.add_argument("--name", metavar="STEM", help="file stem of the outputs (default: the source's stem)")
    parser.add_argument("--title")
    parser.add_argument("--nodes", nargs="+", default=[], metavar="NODE",
                        help="draw only these nodes and the arcs between them")
    parser.add_argument("--neighbours", action="store_true",
                        help="with --nodes: also the nodes that share an arc with a named node")
    parser.add_argument("--highlight", nargs="+", default=[], metavar="NODE")
    parser.add_argument("--highlight-label", default="highlighted", metavar="TEXT",
                        help="what the highlighted nodes are, for the legend and the caption (e.g. 'seed genes')")
    args = parser.parse_args(argv)
    try:
        manifest = draw(args.source, args.out, name=args.name, title=args.title, highlight=args.highlight,
                        highlight_label=args.highlight_label, nodes=args.nodes, neighbours=args.neighbours)
    except FigureError as error:
        print(f"network_map: {error}", file=sys.stderr)
        return 1
    stem = args.name or args.source.stem
    print(f"figure written: {args.out / (stem + '.svg')} ({manifest['counts']['nodes']} nodes, "
          f"{manifest['counts']['arcs']} arcs); manifest {args.out / (stem + '.figure.json')}")
    print(manifest["caption"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
