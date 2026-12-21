"""scripts/figures/network_map.py: SIF/BNET reading, SBGN-ML, SVG framing, refusals; drawing when momapy is present."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/figures/network_map.py"
sys.path.insert(0, str(ROOT))

from scripts.figures import network_map  # noqa: E402

SBGN = "{http://sbgn.org/libsbgn/0.3}"
SVG = "{http://www.w3.org/2000/svg}"
SIF = (
    "# Reference PMID: 1\n"
    "# NeKo provenance: {\"origin\": \"resource\"}\n"
    "TNF\tstimulation\tTNFRSF1A\n"
    "TNFRSF1A\tstimulation\tRELA\n"
    "RELA\tinhibition\tCASP3\n"
    "COMPLEX:A_B\tform complex\tCASP3\n"
    "RELA\tstimulation\tRELA\n"
    "TNF\tstimulation\tTNFRSF1A\n"
)
BNET = "targets, factors\nTNF, 1\nRELA, (IKBKB | TRAF1) & !(CASP3 | NFKBIA)\nNFKBIA, RELA & !IKBKB\nX, (A & !B) | (B & !A)\nY, Y\n"
HAVE_TOOLS = all(importlib.util.find_spec(name) for name in ("momapy", "pygraphviz"))


def pinned_tools() -> bool:
    if not HAVE_TOOLS:
        return False
    import importlib.metadata
    return importlib.metadata.version("momapy") == network_map.MOMAPY


class Reading(unittest.TestCase):
    def test_sif_signs_comments_and_effects_as_written(self):
        nodes, edges, effects = network_map.read_sif(SIF)
        self.assertEqual(nodes, ["TNF", "TNFRSF1A", "RELA", "CASP3", "COMPLEX:A_B"])
        self.assertIn(("RELA", "negative", "CASP3"), edges)
        self.assertIn(("COMPLEX:A_B", "unknown", "CASP3"), edges)
        self.assertEqual(effects, {"stimulation": 4, "inhibition": 1, "form complex": 1})

    def test_sif_line_with_two_columns_is_refused(self):
        with self.assertRaisesRegex(network_map.FigureError, "SIF line 2"):
            network_map.read_sif("A\tstimulation\tB\nA\tB\n")

    def test_rule_regulators(self):
        self.assertEqual(network_map.rule_regulators("(IKBKB | TRAF1) & !(CASP3 | NFKBIA)"),
                         {"IKBKB": "positive", "TRAF1": "positive", "CASP3": "negative", "NFKBIA": "negative"})
        self.assertEqual(network_map.rule_regulators("!(!A) & !(B | !C)"), {"A": "positive", "B": "negative",
                                                                           "C": "positive"})
        self.assertEqual(network_map.rule_regulators("(A & !B) | (B & !A)"), {"A": "unknown", "B": "unknown"})
        self.assertEqual(network_map.rule_regulators("1"), {})
        self.assertEqual(network_map.rule_regulators("true | A"), {"A": "positive"})
        for bad in ("A & (B", "A &! ", "A ^ B", "A)"):
            with self.subTest(rule=bad), self.assertRaises(network_map.FigureError):
                network_map.rule_regulators(bad)

    def test_bnet(self):
        nodes, edges, _ = network_map.read_bnet(BNET)
        self.assertEqual(nodes[:5], ["TNF", "RELA", "NFKBIA", "X", "Y"])
        self.assertIn(("CASP3", "negative", "RELA"), edges)
        self.assertIn(("A", "unknown", "X"), edges)
        self.assertNotIn("targets", nodes)
        with self.assertRaisesRegex(network_map.FigureError, "defined twice"):
            network_map.read_bnet("A, B\nA, C\n")
        with self.assertRaisesRegex(network_map.FigureError, "BNET rule of A"):
            network_map.read_bnet("A, B & (C\n")

    def test_network_self_regulation_duplicates_and_suffix(self):
        with tempfile.TemporaryDirectory() as scratch:
            sif = Path(scratch) / "n.sif"
            sif.write_text(SIF)
            network = network_map.read_network(sif)
            self.assertEqual(network["self_regulating"], ["RELA"])
            self.assertEqual(network["duplicates"], 1)
            self.assertEqual(len(network["edges"]), 4)
            bnet = Path(scratch) / "m.bnet"
            bnet.write_text(BNET)
            self.assertEqual(network_map.read_network(bnet)["self_regulating"], ["Y"])
            for name, text, reason in (("n.txt", SIF, "a .sif or a .bnet"), ("empty.sif", "# nothing\n", "no node"),
                                       ("bad.sif", "A B\tstimulation\tC\n", "node name")):
                path = Path(scratch) / name
                path.write_text(text)
                with self.subTest(name=name), self.assertRaisesRegex(network_map.FigureError, reason):
                    network_map.read_network(path)

    def test_subnetwork(self):
        with tempfile.TemporaryDirectory() as scratch:
            sif = Path(scratch) / "n.sif"
            sif.write_text(SIF)
            network = network_map.read_network(sif)
        only = network_map.subnetwork(network, ["TNF", "RELA"], False)
        self.assertEqual((only["nodes"], only["edges"]), (["TNF", "RELA"], []))
        wide = network_map.subnetwork(network, ["TNF"], True)
        self.assertEqual(wide["nodes"], ["TNF", "TNFRSF1A"])
        self.assertEqual(wide["subset"]["source_arcs"], 4)
        self.assertIn("2 of 5 nodes and 1 of 4 arcs", network_map.caption(wide, "n.sif", [], "x"))
        with self.assertRaisesRegex(network_map.FigureError, "not in the source: NOPE"):
            network_map.subnetwork(network, ["NOPE"], False)


class Documents(unittest.TestCase):
    def setUp(self):
        self.network = {"format": "sif", "nodes": ["A", "B<&>", "C"], "self_regulating": [], "duplicates": 0,
                        "edges": [("A", "positive", "B<&>"), ("B<&>", "negative", "C"), ("A", "unknown", "C")],
                        "effects": {}}
        self.centres = {"A": (50.0, 20.0), "B<&>": (50.0, 120.0), "C": (50.0, 220.0)}
        self.routes = [[], [], [(150.0, 60.0), (150.0, 180.0)]]

    def test_sbgnml_is_an_activity_flow_map(self):
        document, ids = network_map.sbgnml(self.network, self.centres, self.routes)
        root = ET.fromstring(document.encode())
        map_ = root.find(f"{SBGN}map")
        self.assertEqual(map_.get("language"), "activity flow")
        glyphs = map_.findall(f"{SBGN}glyph")
        self.assertEqual([glyph.find(f"{SBGN}label").get("text") for glyph in glyphs], ["A", "B<&>", "C"])
        self.assertEqual({glyph.get("class") for glyph in glyphs}, {"biological activity"})
        arcs = map_.findall(f"{SBGN}arc")
        self.assertEqual([arc.get("class") for arc in arcs],
                         ["positive influence", "negative influence", "unknown influence"])
        self.assertEqual((arcs[0].get("source"), arcs[0].get("target")), (ids["A"], ids["B<&>"]))
        self.assertEqual([child.tag.removeprefix(SBGN) for child in arcs[2]], ["start", "next", "next", "end"])
        self.assertEqual(list(map_).index(arcs[0]), 3)  # the schema wants every glyph before the first arc
        self.assertEqual(document, network_map.sbgnml(self.network, self.centres, self.routes)[0])

    def test_caption_counts_and_says_what_it_is(self):
        text = network_map.caption({**self.network, "self_regulating": ["A"], "duplicates": 2}, "runs/x/n.sif",
                                   ["A"], "seed genes")
        for part in ("3 nodes and 3 arcs (1 activation, 1 inhibition, 1 of unknown or mixed sign)",
                     "1 self-regulating nodes have no arc drawn", "2 repeated arcs are drawn once",
                     "seed genes (A)", "carry no meaning", "not evidence"):
            self.assertIn(part, text)
        self.assertIn("AND/OR logic of a rule is not shown", network_map.caption({**self.network, "format": "bnet"},
                                                                               "m.bnet", [], "x"))

    def test_frame_paints_nodes_over_arcs_and_arrowheads_over_nodes(self):
        inner = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 300 200"><g id="map_layout" class="SBGNAFLayout">'
            '<g class="SBGNAFLayout_own"><path d="M 0 0"/></g>'
            '<g id="n0" class="BiologicalActivityLayout"><g id="6eb9afd1-f391-4561-ba07-202fe2ae4b81" class="TextLayout">'
            '<text>A</text></g></g>'
            '<g id="a0" class="PositiveInfluenceLayout"><g class="PositiveInfluenceLayout_own">'
            '<path id="a0_path" class="PositiveInfluenceLayout_path" d="M 0 0 L 1 1"/>'
            '<g id="a0_arrowhead" class="PositiveInfluenceLayout_arrowhead"><path d="M 1 1"/></g></g></g>'
            '</g></svg>')
        svg = network_map.decorate(inner, "A title", ["positive", "negative"], "seed genes", "the caption")
        root = ET.fromstring(svg.encode())
        self.assertEqual(root.find(f"{SVG}title").text, "the caption")
        layout = root.find(f"{SVG}g/{SVG}g")
        self.assertEqual([child.get("class") for child in layout],
                         ["SBGNAFLayout_own", "PositiveInfluenceLayout", "BiologicalActivityLayout",
                          "PositiveInfluenceLayout_arrowhead"])
        self.assertNotIn("6eb9afd1", svg)
        self.assertEqual(root.find(f"{SVG}g").get("transform"), "translate(6.0 30.0)")
        texts = [text.text for text in root.findall(f"{SVG}text")]
        self.assertEqual(texts, ["A title", network_map.LEGEND["positive"], network_map.LEGEND["negative"],
                                 "seed genes"])
        for text in root.findall(f"{SVG}text"):  # text wears the text ink, never the series colour
            self.assertEqual(text.get("fill"), network_map.INK)

    def test_spline_samples_end_on_the_last_control_point(self):
        points = network_map.sample_spline([(0, 0), (0, 10), (10, 10), (10, 0), (10, -10), (20, -10), (20, 0)], 4)
        self.assertEqual(len(points), 8)
        self.assertEqual((points[3], points[-1]), ((10.0, 0.0), (20.0, 0.0)))


class Refusals(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.project = Path(scratch.name).resolve()
        self.source = self.project / "inputs/n.sif"
        self.source.parent.mkdir()
        self.source.write_text(SIF)

    def refuse(self, reason, out="runs/orchestrator/report/figures", **options):
        with self.assertRaisesRegex(network_map.FigureError, reason):
            network_map.draw(self.source, self.project / out, project=self.project, **options)
        self.assertFalse((self.project / out).exists(), "a refusal writes nothing")

    def test_immutable_folders(self):
        self.refuse("not written into evidence/", out="evidence/reports/figures")
        self.refuse("specialist's run folder", out="runs/network-curator/abc/figures")

    def test_names(self):
        self.refuse("not in the figure: NOPE", highlight=["NOPE"])
        self.refuse("not in the figure: CASP3", nodes=["TNF", "RELA"], highlight=["CASP3"])
        self.refuse("--neighbours needs --nodes", neighbours=True)
        self.refuse("not a plain file stem", name="../escape")

    def test_existing_output_is_never_overwritten(self):
        out = self.project / "runs/orchestrator/report/figures"
        out.mkdir(parents=True)
        (out / "n.svg").write_text("mine")
        with self.assertRaisesRegex(network_map.FigureError, "refusing to overwrite"):
            network_map.draw(self.source, out, project=self.project)
        self.assertEqual(sorted(path.name for path in out.iterdir()), ["n.svg"])
        self.assertEqual((out / "n.svg").read_text(), "mine")

    @unittest.skipIf(pinned_tools(), "the pinned momapy and PyGraphviz are installed")
    def test_without_the_tools_the_command_is_given_and_nothing_is_written(self):
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.source), "--out", str(self.project / "figs")],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("uvx --from mcp-biomodelling-servers==", done.stderr)
        self.assertIn(f"momapy=={network_map.MOMAPY}", done.stderr)
        self.assertFalse((self.project / "figs").exists())


@unittest.skipUnless(pinned_tools(), "needs the pinned momapy and PyGraphviz (run inside the uvx command)")
class Drawing(unittest.TestCase):
    def test_draws_sbgn_svg_and_manifest_and_a_rerun_gives_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as scratch:
            project = Path(scratch).resolve()
            source = project / "runs/network-curator/s/exports/a/Network.sif"
            source.parent.mkdir(parents=True)
            source.write_text(SIF)
            before = source.read_bytes()
            outs = [project / f"runs/orchestrator/report-{index}/figures" for index in (1, 2)]
            manifests = [network_map.draw(source, out, title="T", highlight=["TNF"], highlight_label="input",
                                          project=project) for out in outs]
            self.assertEqual(source.read_bytes(), before)
            manifest = json.loads((outs[0] / "Network.figure.json").read_text())
            self.assertEqual(manifest["source"]["path"], "runs/network-curator/s/exports/a/Network.sif")
            self.assertEqual(manifest["source"]["sha256"], hashlib.sha256(before).hexdigest())
            self.assertEqual(manifest["counts"], {"nodes": 5, "arcs": 4, "positive": 2, "negative": 1, "unknown": 1,
                                                  "repeated_arcs_drawn_once": 1})
            self.assertEqual(manifest["self_regulating_not_drawn"], ["RELA"])
            self.assertEqual(manifest["effects_as_written"]["form complex"], 1)
            for entry in manifest["outputs"]:
                self.assertEqual(hashlib.sha256((outs[0] / entry["path"]).read_bytes()).hexdigest(), entry["sha256"])
            self.assertEqual(manifests[0]["outputs"], manifests[1]["outputs"])
            svg = ET.parse(outs[0] / "Network.svg").getroot()
            labels = {"".join(text.itertext()).strip() for text in svg.iter(f"{SVG}text")}
            self.assertTrue({"TNF", "COMPLEX:A_B", "T", "input"} <= labels)
            import momapy.io
            self.assertEqual(type(momapy.io.read(str(outs[0] / "Network.sbgn")).obj).__name__, "SBGNAFMap")


if __name__ == "__main__":
    unittest.main()
