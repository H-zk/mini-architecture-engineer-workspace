#!/usr/bin/env python3
"""selfverify 分区测试：待验证项可自执行残留双层词形匹配。

provenance：分区形态对应「归因门禁三件」里的待验证项机检，
词形与豁免规则同源；本文件为 template 侧适配版测试。
"""

import importlib.util
import sys
import unittest
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TOOLS = Path(__file__).resolve().parent.parent

# workspace-check.py 文件名含连字符，用 importlib 加载
_spec = importlib.util.spec_from_file_location("_wc_under_test", TOOLS / "workspace-check.py")
wc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wc)
_selfverify_hits = wc._selfverify_hits

CONCLUSION_TPL = """# 结论

## 待验证项

{body}

## 其他
"""


class SelfverifyHitsTest(unittest.TestCase):
    def _run(self, body):
        errors, warnings = [], []
        _selfverify_hits(errors, warnings, "case/case-x/conclusion.md", CONCLUSION_TPL.format(body=body))
        return errors, warnings

    def test_layer_a_error(self):
        """恒可自执行词形 → error。"""
        for body in ("源码未读，待确认", "仓未 clone，先记着", "锚点未回源"):
            errors, _ = self._run(body)
            self.assertEqual(len(errors), 1, body)

    def test_layer_a_neg_guard(self):
        """命中词前紧邻 无/零/已 → 豁免。"""
        errors, warnings = self._run("已回源核对，无未回源锚点")
        self.assertEqual((len(errors), len(warnings)), (0, 0))

    def test_layer_b_warning_with_external(self):
        """条件词形 + 行内真外部标记 → 跳过。"""
        errors, warnings = self._run("待定位根因——等客户回流后复测")
        self.assertEqual((len(errors), len(warnings)), (0, 0))

    def test_layer_b_warning_no_external(self):
        """条件词形、无外部标记 → warning。"""
        errors, warnings = self._run("待定位问题行号")
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(warnings), 1)

    def test_code_span_stripped(self):
        """词形在 code span 里是 meta 提及 → 跳过。"""
        errors, warnings = self._run("自查词形如 `待clone` 类是否命中")
        self.assertEqual((len(errors), len(warnings)), (0, 0))

    def test_no_section_no_op(self):
        """无「## 待验证项」节 → 跳过。"""
        errors, warnings = [], []
        _selfverify_hits(errors, warnings, "case/case-x/conclusion.md", "# 无节\n正文源码未读\n")
        self.assertEqual((len(errors), len(warnings)), (0, 0))


if __name__ == "__main__":
    unittest.main()
