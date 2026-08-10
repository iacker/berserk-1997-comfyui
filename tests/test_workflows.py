import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("generate", ROOT / "scripts/generate.py")
generate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate)


class WorkflowTests(unittest.TestCase):
    def test_all_scenes_build_valid_graphs(self):
        scenes = json.loads((ROOT / "prompts/scenes.json").read_text())
        for name, scene in scenes.items():
            workflow = generate.graph(scene, name)
            self.assertEqual(workflow["1"]["class_type"], "CheckpointLoaderSimple")
            self.assertEqual(workflow["2"]["class_type"], "LoraLoader")
            self.assertEqual(workflow["5"]["inputs"]["width"] % 8, 0)
            self.assertEqual(workflow["5"]["inputs"]["height"] % 8, 0)
            self.assertEqual(workflow["8"]["inputs"]["filename_prefix"], name)

    def test_expected_characters_are_present(self):
        scenes = json.loads((ROOT / "prompts/scenes.json").read_text())
        self.assertIn("guts", scenes["guts"]["prompt"])
        self.assertIn("griffith", scenes["griffith"]["prompt"])
        self.assertIn("guts", scenes["castle-battle"]["prompt"])
        self.assertIn("griffith", scenes["castle-battle"]["prompt"])


if __name__ == "__main__":
    unittest.main()
