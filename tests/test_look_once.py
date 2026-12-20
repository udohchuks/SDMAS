# D015 T012 W013
import unittest
from look_once import ACT_NOW, RULE, adapt


def tool(name):
    return {"type": "function", "function": {"name": name, "parameters": {}}}


def feature(pictures):
    user = [{"type": "image"} for _ in range(pictures)] + [{"type": "text", "text": "Task: prepare coffee"}]
    return {"messages": [{"role": "system", "content": [{"type": "text", "text": "You are a robot task planner."}]},
                         {"role": "user", "content": user},
                         {"role": "assistant", "content": ""}],
            "image_paths": [f"/tmp/v{i}.png" for i in range(pictures)],
            "tool_schemas": [tool("get_image"), tool("communicate"), tool("pick_up_object")]}


def names(f):
    return [t["function"]["name"] for t in f["tool_schemas"]]


def text(message):
    return " ".join(i["text"] for i in message["content"] if i.get("type") == "text")


class TestLookOnce(unittest.TestCase):
    def test_rule_added(self):
        f = adapt(feature(0))
        self.assertIn("You are a robot task planner.", text(f["messages"][0]))
        self.assertIn(RULE, text(f["messages"][0]))

    def test_no_look_after_pictures(self):
        f = adapt(feature(1))
        self.assertEqual(names(f), ["communicate", "pick_up_object"])
        self.assertIn(ACT_NOW, text(f["messages"][1]))

    def test_look_allowed_without_pictures(self):
        f = adapt(feature(0))
        self.assertIn("get_image", names(f))
        self.assertNotIn(ACT_NOW, text(f["messages"][1]))

    def test_picture_cap(self):
        f = adapt(feature(5))
        self.assertEqual(len(f["image_paths"]), 3)
        slots = [i for i in f["messages"][1]["content"] if i.get("type") == "image"]
        self.assertEqual(len(slots), 3)
        self.assertEqual(f["image_paths"], ["/tmp/v0.png", "/tmp/v1.png", "/tmp/v2.png"])

    def test_input_unchanged(self):
        original = feature(5)
        adapt(original)
        self.assertEqual(original, feature(5))


if __name__ == "__main__":
    unittest.main()
