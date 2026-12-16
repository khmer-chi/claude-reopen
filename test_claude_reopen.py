import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

loader = importlib.machinery.SourceFileLoader("cc", str(Path(__file__).with_name("claude-reopen")))
cc = importlib.util.module_from_spec(importlib.util.spec_from_loader("cc", loader))
loader.exec_module(cc)


def s(sid, pid):
    return {"id": sid, "pid": pid, "cwd": "/tmp", "name": sid, "derived": False}


class Test(unittest.TestCase):
    def ids(self, *args, **kw):
        return [[x["id"] for x in g] for g in cc.classify(*args, **kw)]

    def test_reboot(self):
        st = cc.update({}, {"a": s("a", 1), "b": s("b", 2)}, "B1", 1000)
        cc.update(st, {"a": s("a", 1)}, "B1", 5000)      # b 早就關掉
        cc.update(st, {}, "B1", 5060)                    # 關機途中終端機先消失
        cc.update(st, {}, "B2", 5200)
        self.assertEqual(self.ids(st, {}, "B2", 5200), [["a"], ["b"]])

    def test_reopened_is_hidden_and_second_reboot_keeps_unrestored(self):
        st = cc.update({}, {"a": s("a", 1), "b": s("b", 2)}, "B1", 1000)
        live = {"a": s("a", 9)}
        cc.update(st, live, "B2", 2000)
        self.assertEqual(self.ids(st, live, "B2", 2000), [["b"], []])
        cc.update(st, {}, "B3", 3000)
        self.assertEqual(self.ids(st, {}, "B3", 3000), [["a", "b"], []])

    def test_clear_replaces_but_pid_reuse_after_reboot_does_not(self):
        st = cc.update({}, {"a": s("a", 1)}, "B1", 1000)
        cc.update(st, {"b": s("b", 1)}, "B1", 1060)
        self.assertEqual(list(st["sessions"]), ["b"])
        cc.update(st, {"c": s("c", 1)}, "B2", 2000)
        self.assertEqual(set(st["sessions"]), {"b", "c"})

    def test_expiry(self):
        st = cc.update({}, {"a": s("a", 1)}, "B1", 0)
        now = 10 * cc.DAY
        cc.update(st, {}, "B2", now)
        self.assertEqual(self.ids(st, {}, "B2", now), [[], []])
        self.assertEqual(self.ids(st, {}, "B2", now, show_all=True), [[], ["a"]])
        cc.update(st, {}, "B2", 31 * cc.DAY)
        self.assertEqual(st["sessions"], {})

    def test_choice(self):
        self.assertEqual(cc.parse_choice("１、3, 3", 3), ([1, 3], []))
        self.assertEqual(cc.parse_choice("a", 2), ([1, 2], []))
        self.assertEqual(cc.parse_choice("1 -2", 2), ([1], [2]))
        self.assertEqual(cc.parse_choice("", 2), ([], []))
        for bad in ("0", "4", "x"):
            with self.assertRaises(ValueError):
                cc.parse_choice(bad, 3)

    def test_quote_and_width(self):
        self.assertIn("'/tmp/it'\"'\"'s here'", cc.command(dict(s("a", 1), cwd="/tmp/it's here")))
        self.assertEqual(cc.fit("單字卡", 5), "單字 ")


if __name__ == "__main__":
    unittest.main()
