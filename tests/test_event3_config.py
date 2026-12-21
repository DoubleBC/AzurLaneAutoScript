"""Offline checks for the additional event task. No game or device required."""
import ast
import copy
import json
from pathlib import Path
import unittest

from module.config.config_updater import ConfigUpdater, EVENTS

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class Event3Tests(unittest.TestCase):
    def test_generated_config(self):
        menu = read_json("module/config/argument/menu.json")
        tasks = menu["Event"]["tasks"]
        self.assertEqual(tasks[tasks.index("Event"):tasks.index("Event")+3],
                         ["Event", "Event2", "Event3"])
        args = read_json("module/config/argument/args.json")
        third = copy.deepcopy(args["Event3"])
        self.assertEqual(third["Scheduler"]["Command"]["value"], "Event3")
        third["Scheduler"]["Command"]["value"] = "Event2"
        self.assertEqual(third, args["Event2"])
        self.assertFalse(args["Event3"]["Scheduler"]["Enable"]["value"])
        for lang in ("zh-CN", "zh-TW", "en-US", "ja-JP"):
            strings = read_json("module/config/i18n/"+lang+".json")
            self.assertTrue(any("Event3" in group for group in strings.values()
                                if isinstance(group, dict)), lang)

    def test_existing_config_migration(self):
        old = read_json("config/template.json")
        old.pop("Event3", None)
        old["Event"]["Fleet"]["Fleet1"] = 5
        old["Event2"]["Fleet"]["Fleet1"] = 6
        old["Event"]["Scheduler"]["Enable"] = True
        updated = ConfigUpdater().config_update(copy.deepcopy(old))
        self.assertEqual(updated["Event"]["Fleet"]["Fleet1"], 5)
        self.assertEqual(updated["Event2"]["Fleet"]["Fleet1"], 6)
        self.assertTrue(updated["Event"]["Scheduler"]["Enable"])
        self.assertEqual(updated["Event3"]["Scheduler"]["Command"], "Event3")
        self.assertFalse(updated["Event3"]["Scheduler"]["Enable"])

    def test_task_registration(self):
        self.assertIn("Event3", EVENTS)
        tree = ast.parse((ROOT/"alas.py").read_text(encoding="utf-8"))
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        self.assertIn("event3", methods)
        manual = (ROOT/"module/config/config_manual.py").read_text(encoding="utf-8")
        self.assertIn("> Event > Event2 > Event3 >", manual)
        status = (ROOT/"module/campaign/campaign_status.py").read_text(encoding="utf-8")
        self.assertIn("'Event3'", status)


if __name__ == "__main__":
    unittest.main()
