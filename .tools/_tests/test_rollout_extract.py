#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_rollout_extract.py — rollout-extract 回归测试（链式拼接/压缩分链/消息分类）

合成 fixture 直测（不依赖真实 rollout 文件）。覆盖：① 滑窗重叠去重拼接；
② 旁路小窗仍归一链；③ 压缩 offset 归零开新链且主链选取正确；④ user 消息
system-reminder 剥离分类；⑤ assistant 多块文本抽取 + toolCalls 注记；
⑥ 端到端 CLI --json 纯净 stdout。"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "rollout-extract.py"


def load_module():
    spec = importlib.util.spec_from_file_location("rollout_extract", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def msg(role, content, **extra):
    m = {"role": role, "content": content}
    m.update(extra)
    return m


def rec(offset, msgs, t="2026-10-11T00:00:00"):
    return {"offset": offset, "msgs": msgs, "time": t}


def write_rollout(path, records):
    with open(path, "w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps({"completedAt": r["time"] + "Z", "request": {
                "messageOffset": r["offset"], "messages": r["msgs"]}}, ensure_ascii=False) + "\n")


class TestChains(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_sliding_windows_dedup(self):
        msgs = [msg("user", f"m{i}") if i % 2 == 0 else msg("assistant", f"a{i}") for i in range(8)]
        chains = self.mod.build_chains([rec(0, msgs[:5]), rec(3, msgs[3:])])
        self.assertEqual(len(chains), 1)
        self.assertEqual(chains[0].min_off, 0)
        self.assertEqual(chains[0].max_end, 8)
        self.assertEqual(len(chains[0].msgs), 8)

    def test_side_call_window_stays_one_chain(self):
        main1 = [msg("assistant", f"x{i}") for i in range(5)]          # [0,5) 主窗
        side = [msg("user", "问"), msg("assistant", "x5")]              # [5,7) 小窗（内容属主流）
        main2 = [msg("assistant", f"x{i}") for i in range(2, 5)] + side + [msg("tool", "r7")]  # [2,8)
        chains = self.mod.build_chains([rec(0, main1), rec(5, side), rec(2, main2)])
        self.assertEqual(len(chains), 1)
        self.assertEqual(chains[0].max_end, 8)
        self.assertEqual(chains[0].msgs[5][0]["content"], "问")

    def test_foreign_stream_same_offsets_splits(self):
        # 同 offset 段内容不同的外来流（撞号）不得并链
        a = [msg("assistant", f"a{i}") for i in range(3)]
        b = [msg("assistant", f"b{i}") for i in range(3)]
        chains = self.mod.build_chains([rec(0, a), rec(0, b)])
        self.assertEqual(len(chains), 2)

    def test_compaction_reset_splits_chains(self):
        pre = [msg("user", f"u{i}") for i in range(6)]              # [0,6) 压缩前主链
        post1 = [msg("system", "sys"), msg("user", "摘要"), msg("user", "新指令")]  # [0,3) 归零纪元
        post2 = [msg("system", "sys"), msg("user", "摘要"), msg("user", "新指令"),
                 msg("assistant", "答")]                            # [0,4) 纪元续长
        chains = self.mod.build_chains([rec(0, pre), rec(0, post1), rec(0, post2)])
        self.assertEqual(len(chains), 2)
        dominant = max(chains, key=lambda c: len(c.msgs))
        self.assertEqual(len(dominant.msgs), 6)  # 压缩前主链消息更多
        self.assertEqual(dominant.msgs[5][0]["content"], "u5")


class TestClassify(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_user_real_strips_reminder(self):
        m = msg("user", "<system-reminder>系统提醒</system-reminder>\n可以让 subAgent 试一下")
        kind, text, calls = self.mod.classify(m)
        self.assertEqual(kind, "user-real")
        self.assertEqual(text, "可以让 subAgent 试一下")
        self.assertEqual(calls, [])

    def test_pure_reminder_classified(self):
        kind, _, _ = self.mod.classify(msg("user", "<system-reminder>只有提醒</system-reminder>"))
        self.assertEqual(kind, "user-reminder")

    def test_assistant_blocks_and_toolcalls(self):
        m = msg("assistant", [{"type": "reasoning", "text": "思考"}, {"type": "text", "text": "结论"}],
                toolCalls=[{"id": "1", "name": "Bash", "input": {}}])
        kind, text, calls = self.mod.classify(m)
        self.assertEqual(kind, "assistant")
        self.assertEqual(text, "结论")
        self.assertEqual(calls, ["Bash"])

    def test_assistant_reasoning_only(self):
        kind, text, _ = self.mod.classify(msg("assistant", [{"type": "reasoning", "text": "只想"}]))
        self.assertEqual(kind, "reasoning")
        self.assertEqual(text, "只想")

    def test_tool_result(self):
        kind, text, _ = self.mod.classify(msg("tool", "命令输出"))
        self.assertEqual((kind, text), ("tool-result", "命令输出"))


class TestCliEndToEnd(unittest.TestCase):
    def test_json_stdout_pure(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "model-io-sess_test.jsonl")
            write_rollout(path, [rec(0, [msg("system", "s"), msg("user", "问"), msg("assistant", "答")])])
            proc = subprocess.run(
                [sys.executable, str(TOOL), "--rollout", path, "--json"],
                capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)  # stdout 必须纯 JSON 可直读
            self.assertEqual(data["records"], 1)
            self.assertEqual(data["chains"][0]["messages"], 3)
            self.assertEqual(data["chains"][0]["breakdown"]["user-real"], 1)

    def test_empty_rollout_dir_exit_1(self):
        # rollout 目录为空 = 数据源失效，退出码 1（对齐 context-usage 同场景形态）
        with tempfile.TemporaryDirectory() as td:
            empty = os.path.join(td, "empty")
            os.mkdir(empty)
            env = dict(os.environ, ROLLOUT_DIR=empty)
            proc = subprocess.run(
                [sys.executable, str(TOOL), "--list"],
                capture_output=True, text=True, encoding="utf-8", env=env)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("未找到 rollout 文件", proc.stderr)


if __name__ == "__main__":
    unittest.main()
