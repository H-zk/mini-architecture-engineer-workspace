#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_repo_family.py — repo-family.py 隔离测试

用临时本地 Git 仓库覆盖判定核心路径：四家族信号、新近度破歧、多产品线旗标、
monorepo 子包版本（ref 上读取）、覆盖表、master-only 兜底、pom parent 块跳过。
不访问真实 src/、不联网、不读取凭证。运行：python .tools/_tests/test_repo_family.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

_spec = importlib.util.spec_from_file_location("_repo_family_under_test", TOOLS / "repo-family.py")
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)


def _git(repo: Path, *args, date=None):
    env = dict(os.environ)
    if date:
        env["GIT_COMMITTER_DATE"] = f"{date}T12:00:00"
        env["GIT_AUTHOR_DATE"] = f"{date}T12:00:00"
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, env=env, timeout=10)


class RepoFamilyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _make_repo(self, name, ns="frontend", initial=None, branches=()):
        """initial: dict(path→content)；branches: list of (branch, date, {path: content})。
        首提交落在 master（date=2026-01-01），各分支从 master 切出并各自提交。"""
        repo = self.src / ns / name
        repo.mkdir(parents=True)
        _git(repo, "init", "-q", "-b", "master")
        _git(repo, "config", "user.email", "t@t")
        _git(repo, "config", "user.name", "t")
        for p, c in (initial or {"README.md": "x"}).items():
            (repo / p).parent.mkdir(parents=True, exist_ok=True)
            (repo / p).write_text(c, encoding="utf-8")
        _git(repo, "add", "-A", date="2026-01-01")
        _git(repo, "commit", "-qm", "init", date="2026-01-01")
        for branch, date, files in branches:
            _git(repo, "checkout", "-qb", branch)
            for p, c in files.items():
                (repo / p).parent.mkdir(parents=True, exist_ok=True)
                (repo / p).write_text(c, encoding="utf-8")
            _git(repo, "add", "-A", date=date)
            _git(repo, "commit", "-qm", branch, date=date)
        return repo

    def _classify(self, repo):
        d = rf.classify(repo)
        return d

    def test_java_family_a(self):
        repo = self._make_repo("live-xxx", ns="live",
                               initial={"pom.xml": "<project><artifactId>x</artifactId>"
                                                   "<version>3.84.3-SNAPSHOT</version></project>"},
                               branches=[("develop-3", "2026-08-10", {})])
        d = self._classify(repo)
        self.assertEqual(d["lang"], "java")
        self.assertEqual(d["base"], "develop-3")
        self.assertIn("SNAPSHOT", d["duty"])
        self.assertEqual(d["confidence"], "高")

    def test_fe_upstream_b(self):
        repo = self._make_repo("app-xxx", initial={"package.json": '{"version":"1.0.0"}'},
                               branches=[("develop-3", "2026-08-10",
                                          {"package.json": '{"version":"1.0.0"}'})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop-3")
        self.assertIn("应用部署型", d["duty"])

    def test_fe_sdk_c_release_sprint(self):
        repo = self._make_repo(
            "sdk-xxx",
            initial={"package.json": '{"version":"1.0.0"}'},
            branches=[("release-20260827", "2026-08-10",
                       {"package.json": '{"version":"2.8.0-dev-20260827.4"}'})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "release-20260827")
        self.assertTrue(("dev-${sprint}.N" in d["duty"]) or ("迭代日期版" in d["duty"]))
        self.assertTrue(any("新切" in f for f in d["flags"]))

    def test_fe_low_sdk_d(self):
        repo = self._make_repo(
            "base-xxx",
            initial={"package.json": '{"version":"2.8.0"}'},
            branches=[("develop", "2026-08-10",
                       {"package.json": '{"version":"2.8.0-dev.11"}'})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop")
        self.assertTrue(("dev.N" in d["duty"]) or ("递增号版" in d["duty"]))

    def test_recency_resolves_stale_d3(self):
        """rtc-web-SDK 案：develop-3 停更、develop 活跃 → base=develop，置信中。"""
        repo = self._make_repo(
            "rtc-xxx",
            initial={"package.json": '{"version":"1.0.0"}'},
            branches=[("develop-3", "2026-02-04", {"package.json": '{"version":"1.36.0-dev.12"}'}),
                      ("develop", "2026-06-04", {"package.json": '{"version":"1.39.0"}'})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop")
        self.assertEqual(d["confidence"], "中")
        self.assertTrue(any("落选" in f for f in d["flags"]))

    def test_multi_product_line_flag(self):
        """reg-login 案：develop-1 距 develop-3 <30 天 → 多产品线旗标。"""
        repo = self._make_repo(
            "reg-xxx",
            initial={"package.json": '{"version":"1.50.0"}'},
            branches=[("develop-3", "2026-07-29", {"d3.txt": "1"}),
                      ("develop-1", "2026-07-23", {"d1.txt": "1"}),
                      ("develop", "2023-06-15", {"d0.txt": "1"})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop-3")
        self.assertTrue(any("多产品线" in f for f in d["flags"]))

    def test_monorepo_version_from_ref(self):
        """vue-components 案：根 1.0.0 静态，packages/main 的 dev 版本只在分支 ref 上。"""
        repo = self._make_repo(
            "mono-xxx",
            initial={"package.json": '{"version":"1.0.0"}',
                     "packages/main/package.json": '{"version":"1.15.0"}'},
            branches=[("develop", "2026-08-10",
                       {"packages/main/package.json": '{"version":"1.16.0-dev-20260827.2"}'})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop")
        self.assertEqual(d["sample"], "1.16.0-dev-20260827.2")
        self.assertTrue(("dev-${sprint}.N" in d["duty"]) or ("迭代日期版" in d["duty"]))
        self.assertTrue(any("monorepo" in f for f in d["flags"]))

    def test_rc_version_same_scheme(self):
        """rc-YYYYMMDD.N 与 dev-YYYYMMDD.N 同体系，也算 dev-sprint 职责。"""
        repo = self._make_repo(
            "rc-xxx",
            initial={"package.json": '{"version":"1.0.0"}'},
            branches=[("release-20260806", "2026-08-05",
                       {"package.json": '{"version":"1.30.0-rc-20260806.1"}'})])
        d = self._classify(repo)
        self.assertTrue(("dev-${sprint}.N" in d["duty"]) or ("迭代日期版" in d["duty"]))

    def test_master_only_low_confidence(self):
        repo = self._make_repo("only-master", initial={"package.json": '{"version":"1.0.1"}'})
        d = self._classify(repo)
        self.assertEqual(d["base"], "")
        self.assertEqual(d["confidence"], "低")
        self.assertTrue(any("咨询操作者" in f for f in d["flags"]))

    def test_override_host_repo(self):
        """覆盖表机制：宿主型版本职责覆盖信号判定（模板态空表 → 测试内临时注入条目）。"""
        repo = self._make_repo("live-watch-sdk",
                               initial={"package.json": '{"version":"1.0.0"}'},
                               branches=[("develop-3", "2026-08-10", {})])
        saved = dict(rf.OVERRIDES)
        rf.OVERRIDES["live-watch-sdk"] = {
            "duty": "宿主型：按迭代 bump 依赖版本",
            "note": "宿主型仓：base=develop-3，自身 package.json 静态不动",
        }
        try:
            d = self._classify(repo)
        finally:
            rf.OVERRIDES.clear()
            rf.OVERRIDES.update(saved)
        self.assertEqual(d["base"], "develop-3")
        self.assertIn("宿主型", d["duty"])
        self.assertTrue(any("覆盖表" in f for f in d["flags"]))

    def test_pom_parent_block_skipped(self):
        """vod-console 案：parent 块的版本不采，取项目自身版本。"""
        repo = self._make_repo(
            "vod-xxx", ns="vod",
            initial={"pom.xml": "<project><parent><version>9.9.9.RELEASE</version></parent>"
                                "<artifactId>vod-xxx</artifactId>"
                                "<version>2.3.8.RELEASE</version></project>"},
            branches=[("develop-3", "2026-08-10",
                       {"pom.xml": "<project><parent><version>9.9.9.RELEASE</version></parent>"
                                   "<artifactId>vod-xxx</artifactId>"
                                   "<version>2.4.3-SNAPSHOT</version></project>"})])
        d = self._classify(repo)
        self.assertEqual(d["sample"], "2.4.3-SNAPSHOT")

    def test_named_branch_alias_like_develop_material(self):
        """material-player 案：develop-<别名>（非数字）也是候选线。"""
        repo = self._make_repo(
            "mat-xxx", ns="scope-web-player",
            initial={"package.json": '{"version":"1.0.0"}'},
            branches=[("develop-material", "2026-08-06", {})])
        d = self._classify(repo)
        self.assertEqual(d["base"], "develop-material")


if __name__ == "__main__":
    unittest.main(verbosity=2)
