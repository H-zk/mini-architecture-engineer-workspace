#!/usr/bin/env python3
"""kbindex 分区测试：TRIGGERS 台账-INDEX 计数同步（毕业滞留点名 + 反向超标）。

provenance：形态与分区实现 check_exps_triggers_sync 同源，
适配 template 侧 exps 子域（tooling/workflow）。
"""

import importlib.util
import sys
import tempfile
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

INDEX_TPL = """# 经验沉淀索引

| 标题 | 摘要 | 关键词 | 场景 | 文件 | 毕业去向 |
| ---- | ---- | ------ | ---- | ---- | -------- |
| 甲 | 摘要 | a, b | build | workflow/alpha.md | {dest_a} |
| 乙 | 摘要 | c, d |  | tooling/beta.md | {dest_b} |
"""

TRIGGERS_TPL = """# 台账

| 日期 | 条目/教训 | 触发源 | 一句话证据 | 状态 |
| --- | --- | --- | --- | --- |
{rows}
"""


class KbindexSyncTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._old_root = wc.ROOT
        wc.ROOT = Path(self._tmp.name)

    def tearDown(self):
        wc.ROOT = self._old_root
        self._tmp.cleanup()

    def _write(self, dest_a="", dest_b="", rows=""):
        (wc.ROOT / "exps").mkdir(parents=True, exist_ok=True)
        (wc.ROOT / "exps" / "INDEX.md").write_text(
            INDEX_TPL.format(dest_a=dest_a, dest_b=dest_b), encoding="utf-8"
        )
        (wc.ROOT / "exps" / "TRIGGERS.md").write_text(
            TRIGGERS_TPL.format(rows=rows), encoding="utf-8"
        )

    def test_count_ge2_no_marker(self):
        """确认计数 ≥2 未标候选/毕业 → 滞留点名 warning。"""
        self._write(rows="| 2026-11-01 | workflow/alpha.md | 案A | 证据 | 确认 |\n| 2026-11-20 | workflow/alpha.md | 案B | 证据 | 确认 |")
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertTrue(any("workflow/alpha.md" in w and "≥ 2" in w for w in warnings))

    def test_count_ge2_with_marker_clean(self):
        """计数 =2（1 行确认 + 首次沉淀）已标候选 → 无滞留告警。"""
        self._write(
            dest_a="候选：升 checklist 待 A 段复核",
            rows="| 2026-11-20 | workflow/alpha.md | 案B | 证据 | 确认 |",
        )
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertFalse(any("alpha" in w for w in warnings))

    def test_graduated_but_in_main_table(self):
        """INDEX 标「已毕业」但行驻主表 → 移行 warning。"""
        self._write(dest_a="已毕业：进 WORKFLOW")
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertTrue(any("仍驻主表" in w for w in warnings))

    def test_candidate_overdue(self):
        """标「候选」但计数 ≥3 → 必毕业 warning。"""
        self._write(
            dest_a="候选：待复核",
            rows="| 2026-11-01 | workflow/alpha.md | 案A | 证据 | 确认 |\n| 2026-11-10 | workflow/alpha.md | 案B | 证据 | 确认 |\n| 2026-11-20 | workflow/alpha.md | 案C | 证据 | 确认 |",
        )
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertTrue(any("≥ 3" in w for w in warnings))

    def test_scene_enum(self):
        """场景列非枚举值 → warning。"""
        self._write(dest_a="", dest_b="", rows="")
        (wc.ROOT / "exps" / "INDEX.md").write_text(
            INDEX_TPL.format(dest_a="", dest_b="").replace("| build |", "| deploy |"), encoding="utf-8"
        )
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertTrue(any("deploy" in w and "枚举集" in w for w in warnings))

    def test_excluded_status_not_counted(self):
        """「剔除」状态行不计数。"""
        self._write(rows="| 2026-11-01 | workflow/alpha.md | 案A | 证据 | 确认后剔除 |")
        warnings = []
        wc.check_exps_triggers_sync(warnings)
        self.assertFalse(any("alpha" in w and "≥ 2" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
