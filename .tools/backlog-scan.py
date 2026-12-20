#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BACKLOG 候选扫描辅助：90 天超时 + 日期提取（只读）。引进自外部实战工作区稳定版（适配）。

计时口径 = 条目内最近活动日期（全部日期最大值）距今 > 90 天——对齐本仓 BACKLOG「怎么用」
第 10 条信号行续期语义：信号行、素材增补、裁决、评估任一发生即自动续期，尚无活动记录的
按登记日起算（登记日本身也是条目内日期，取最大值天然覆盖）。消费位 = sprint-iteration
结束批销账段（超时名单进 workspace-grill 判死呈报）+ 总量护栏 50 动作线（活候选计数）。
节锚点 = `## 候选清单` 起至下一二级节或文件尾（本仓候选清单是末节；BACKLOG 结构变更后同步本脚本）。
"""
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today()


def days_ago(d_str: str) -> int:
    d = datetime.strptime(d_str, "%Y-%m-%d").date()
    return (TODAY - d).days


def main():
    text = (ROOT / "BACKLOG.md").read_text(encoding="utf-8")
    try:
        start = text.index("## 候选清单")
    except ValueError:
        print("BACKLOG.md 节缺失（## 候选清单）——结构变更后同步本脚本")
        sys.exit(2)
    # 候选清单至下一二级节；本仓为末节时到文件尾
    m = re.search(r"^## ", text[start + 1 :], flags=re.M)
    end = start + 1 + m.start() if m else len(text)
    section = text[start:end]

    blocks = re.split(r"^### (B\d+)\.", section, flags=re.M)
    aged = []
    no_date = []
    all_count = 0
    for i in range(1, len(blocks), 2):
        bid, body = blocks[i], blocks[i + 1]
        all_count += 1
        title = body.strip().split("\n")[0][:50]
        dates = re.findall(r"20\d\d-\d\d-\d\d", body)
        if not dates:
            no_date.append((bid, title))
            continue
        latest = max(dates)
        gap = days_ago(latest)
        if gap > 90:
            aged.append((bid, latest, gap, title))

    aged.sort(key=lambda x: -x[2])
    print(f"活候选总数: {all_count}")
    print(f"无日期候选: {len(no_date)} -> {[b for b, _ in no_date]}")
    print(f"90 天超时（最近活动日期距今 > 90 天）: {len(aged)}")
    for bid, d, gap, t in aged:
        print(f"  {bid}  最近{d}（{gap}天前）  {t}")


if __name__ == "__main__":
    main()
