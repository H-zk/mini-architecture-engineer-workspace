#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_write_file.py — write-file.py 安全写入器单测。

覆盖：写入/追加换行保持、替换断言（唯一/零命中失败/expect N）、hex 二进制形态、
占用重试、--text 非 UTF-8 校验。subprocess 直跑脚本形态（隔离最真实）。
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SCRIPT = Path(__file__).resolve().parents[1] / "write-file.py"


def run(argv, stdin=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT)] + argv,
        input=stdin,
        capture_output=True,
    )


class WriteFileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_write_normalizes_crlf_to_lf(self):
        # .editorconfig end_of_line=lf：新写入内容默认 LF 规范化
        f = self.dir / "a.md"
        r = run(["write", str(f), "--stdin"], stdin=b"x\r\ny\r\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_bytes(), b"x\ny\n")

    def test_write_raw_keeps_bytes(self):
        # --raw 逃生（真二进制场景）字节原样
        f = self.dir / "a.bin"
        r = run(["write", str(f), "--stdin", "--raw"], stdin=b"x\r\ny\r\n\x00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_bytes(), b"x\r\ny\r\n\x00")

    def test_append(self):
        f = self.dir / "a.md"
        f.write_bytes(b"head\n")
        r = run(["append", str(f), "--stdin"], stdin=b"tail\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_bytes(), b"head\ntail\n")

    def test_replace_unique_ok(self):
        f = self.dir / "a.md"
        f.write_text("（版本增量 a → b）", encoding="utf-8")
        r = run(["replace", str(f), "--old", "（版本增量 a → b）", "--new", "（a → b）"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_text(encoding="utf-8"), "（a → b）")

    def test_replace_zero_hit_fails_without_write(self):
        f = self.dir / "a.md"
        original = b"original"
        f.write_bytes(original)
        r = run(["replace", str(f), "--old", "absent", "--new", "x"])
        self.assertEqual(r.returncode, 2)
        self.assertEqual(f.read_bytes(), original)  # 断言失败不写入

    def test_replace_expect_n(self):
        f = self.dir / "a.md"
        f.write_text("a a a", encoding="utf-8")
        r = run(["replace", str(f), "--old", "a", "--new", "b", "--expect", "3"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_text(encoding="utf-8"), "b b b")

    def test_replace_hex_binary_safe(self):
        f = self.dir / "a.md"
        f.write_bytes("（a1）".encode("utf-8"))
        old = "（a1）".encode("utf-8").hex()
        new = "（v2）".encode("utf-8").hex()
        r = run(["replace-b", str(f), "--old-hex", old, "--new-hex", new])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_text(encoding="utf-8"), "（v2）")

    def test_retry_on_permission(self):
        f = self.dir / "a.md"
        f.write_bytes(b"old-data")
        real_replace = __import__("os").replace
        calls = {"n": 0}

        def flaky(tmp, dst):
            calls["n"] += 1
            if calls["n"] == 1:
                raise PermissionError("locked")
            return real_replace(tmp, dst)

        # 经模块直测占用重试（连字符文件名走 importlib 按路径加载；subprocess 内 monkeypatch 不可达）
        import importlib.util

        spec = importlib.util.spec_from_file_location("write_file_under_test", SCRIPT)
        wf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wf)
        with mock.patch.object(__import__("os"), "replace", flaky):
            wf._atomic_write(str(f), b"new-data", retries=3)
        self.assertEqual(f.read_bytes(), b"new-data")
        self.assertEqual(calls["n"], 2)

    def test_text_flag_rejects_non_utf8(self):
        r = run(["write", str(self.dir / "a.md"), "--stdin", "--text"], stdin=b"\xd6\xd0\xce\xc4")
        self.assertEqual(r.returncode, 2)
        self.assertIn(b"utf", r.stderr.lower())
        self.assertFalse((self.dir / "a.md").exists())  # 校验失败不带病写入

    def test_retries_zero_fails_closed(self):
        # --retries ≤ 0：占用时首试失败即 raise，不静默返回假成功
        import importlib.util

        def always_locked(*a, **k):
            raise PermissionError("locked")

        spec = importlib.util.spec_from_file_location("write_file_retries", SCRIPT)
        wf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wf)
        f = self.dir / "locked.md"
        f.write_bytes(b"old")
        with mock.patch.object(__import__("os"), "replace", always_locked):
            with self.assertRaises(PermissionError):
                wf._atomic_write(str(f), b"new", retries=0)
        self.assertEqual(f.read_bytes(), b"old")  # 未落位，原内容不动


if __name__ == "__main__":
    unittest.main()
