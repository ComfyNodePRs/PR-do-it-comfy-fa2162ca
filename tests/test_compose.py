import json
import unittest
from pathlib import Path

from comfyui_harness import recipes
from comfyui_harness.compose import (
    ComposeError,
    compose,
    compute_dimensions,
    compute_frames,
    fill_template,
    inject_loras,
    workflow_canvas,
)

FIXTURES = json.loads((Path(__file__).parent / "fixtures" / "parity.json").read_text())


class Parity(unittest.TestCase):
    """The Python port gives the sizes and frame counts Fuobe's TypeScript gives (fixtures made from it)."""

    def test_canvas(self):
        bad = []
        for case in FIXTURES["canvas"]:
            got = workflow_canvas(recipes.card(case["id"]), case["aspect_ratio"], case["resolution"])
            if got != case["expect"]:
                bad.append((case, got))
        self.assertEqual(bad[:5], [], f"{len(bad)} of {len(FIXTURES['canvas'])} canvases differ")

    def test_frames(self):
        for c in FIXTURES["frames"]:
            self.assertEqual(compute_frames(c["duration"], c["fps"], c["step"], c["max"]), c["expect"], c)

    def test_dimensions(self):
        for c in FIXTURES["dims"]:
            self.assertEqual(compute_dimensions(c["aspect_ratio"], c["resolution"], c["defaults"], c["multiple"]), c["expect"], c)


class Compose(unittest.TestCase):
    def setUp(self):
        self.card = recipes.card("flux1-schnell-t2i")
        self.wf = recipes.workflow("flux1-schnell-t2i")

    def test_binds_prompt_seed_and_size(self):
        out = compose(self.card, self.wf, {"prompt": "a red fox", "aspect_ratio": "16:9", "seed": 7}, job="j1")
        g = out.workflow
        for node, inp in self.card["bind"]["prompt"]:
            self.assertEqual(g[node]["inputs"][inp], "a red fox")
        for node, inp in self.card["bind"]["seed"]:
            self.assertEqual(g[node]["inputs"][inp], 7)
        w = g[self.card["bind"]["width"][0][0]]["inputs"]["width"]
        h = g[self.card["bind"]["height"][0][0]]["inputs"]["height"]
        self.assertAlmostEqual(w / h, 16 / 9, delta=0.05)
        for node, inp in self.card["bind"]["filenamePrefix"]:
            self.assertEqual(g[node]["inputs"][inp], "harness/flux1-schnell-t2i/j1")

    def test_leaves_the_card_graph_alone(self):
        before = json.dumps(self.wf, sort_keys=True)
        compose(self.card, self.wf, {"prompt": "x"})
        self.assertEqual(json.dumps(self.wf, sort_keys=True), before)

    def test_random_seed_when_left_out(self):
        a = compose(self.card, self.wf, {"prompt": "x"}).values["seed"]
        b = compose(self.card, self.wf, {"prompt": "x"}).values["seed"]
        self.assertNotEqual(a, b)

    def test_refusals(self):
        cases = [
            ({}, "Missing inputs: prompt"),
            ({"prompt": "x", "colour": "red"}, "Unknown inputs colour"),
            ({"prompt": "x", "width": 99999}, "at most"),
            ({"prompt": "x", "steps": 2.5}, "whole number"),
            ({"prompt": "x", "aspect_ratio": "wide"}, "aspect_ratio"),
            ({"prompt": "x", "resolution": "8K"}, "resolution"),
            ({"prompt": "x", "width": 512, "aspect_ratio": "1:1"}, "either width and height"),
        ]
        for inputs, words in cases:
            with self.assertRaises(ComposeError) as e:
                compose(self.card, self.wf, inputs)
            self.assertIn(words, str(e.exception), inputs)

    def test_rounds_to_the_grid(self):
        out = compose(self.card, self.wf, {"prompt": "x", "width": 1000, "height": 1000})
        self.assertEqual(out.values["width"], 1008)
        self.assertTrue(any("rounded" in n for n in out.notes))

    def test_media_must_be_a_bare_name(self):
        card = recipes.card("wan22-i2v-14b")
        wf = recipes.workflow("wan22-i2v-14b")
        for bad in ["../../etc/passwd", "/abs/file.png", "http://x/y.png", "a/b.png"]:
            with self.assertRaises(ComposeError):
                compose(card, wf, {"prompt": "x", "image": bad})
        out = compose(card, wf, {"prompt": "x", "image": "harness_abc.png", "duration": 3})
        self.assertEqual(out.values["frames"], compute_frames(3, 16, 4, card["limits"].get("maxFrames")))

    def test_auto_aspect_from_the_picture(self):
        card = recipes.card("wan22-i2v-14b")
        out = compose(card, recipes.workflow("wan22-i2v-14b"), {"prompt": "x", "image": "p.png", "aspect_ratio": "auto", "resolution": "480p"}, media_sizes={"image": (1080, 1920)})
        self.assertLess(out.values["width"], out.values["height"])

    def test_unready_recipes_refuse(self):
        unready = next(r for r in recipes.index() if r["status"] != "ready")
        with self.assertRaises(ComposeError) as e:
            compose(recipes.card(unready["id"]), recipes.workflow(unready["id"]), {})
        self.assertIn("can't run from the harness", str(e.exception))

    def test_loras_chain_after_the_loader(self):
        wf = recipes.workflow("wan22-i2v-14b")
        out = inject_loras(wf, [{"file": "style.safetensors", "strength": 0.7}])
        added = [n for n in out.values() if n["class_type"] == "LoraLoaderModelOnly" and n["inputs"]["lora_name"] == "style.safetensors"]
        loaders = [n for n in wf.values() if n["class_type"] in ("UNETLoader", "CheckpointLoaderSimple")]
        self.assertEqual(len(added), len(loaders))

    def test_fill_template(self):
        self.assertEqual(fill_template("{prompt}. The camera dollies in", "A fox"), "A fox. The camera dollies in")
        self.assertEqual(fill_template("{prompt}. The camera dollies in", None), "The camera dollies in")
        self.assertEqual(fill_template("Fix the faces", "ignored?"), "ignored?. Fix the faces")


class Cards(unittest.TestCase):
    def test_every_card_is_whole(self):
        for r in recipes.index():
            c = recipes.card(r["id"])
            wf = recipes.workflow(r["id"])
            for name, targets in c["bind"].items():
                for node, _ in targets:
                    self.assertIn(node, wf, f"{r['id']}: {name} -> {node}")
            for name in c["required"]:
                self.assertIn(name, c["inputs"])

    def test_presets_point_at_cards(self):
        ids = {r["id"] for r in recipes.index()}
        for kind in ("motions", "effects", "apps"):
            for p in recipes.presets(kind):
                self.assertIn(p["recipe"], ids, p["id"])

    def test_search(self):
        hits = recipes.search("image to video", limit=5)
        self.assertTrue(hits)
        self.assertTrue(all(h["status"] == "ready" for h in hits))
        self.assertIn(hits[0]["does"], ("i2v", "flf2v"))
        self.assertTrue(all(h["vramGb"] <= 12 for h in recipes.search(does="t2i", max_vram_gb=12, limit=50) if isinstance(h["vramGb"], (int, float))))


if __name__ == "__main__":
    unittest.main()
