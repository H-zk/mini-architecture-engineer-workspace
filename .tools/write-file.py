#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""write-file.py — 安全文件写入器（治转义 / 编码 / 占用三坑）。引进自外部实战工作区稳定版（适配）。

定位：**脚本与命令行写文件场景的唯一入口**（AGENTS「终端操作」节：inline heredoc、
`python -c` 拼字符串写文件禁用，一律走本工具）；Write/Edit 工具仍为文件编辑主通道。

三坑对位：
  - 转义：内容走 stdin 字节流或 argv 直传，不经 shell 拼接；二进制安全形态走 hex
  - 编码：文本显式 utf-8；stdin 内容默认 LF 规范化（.editorconfig end_of_line=lf，
    真二进制场景 --raw 关闭）
  - 占用：写同目录临时文件后 os.replace 原子落位；PermissionError 自动重试

用法：
  写入（stdin 全量，覆盖）：
    ... | python .tools/write-file.py write <file> --stdin
  追加：
    ... | python .tools/write-file.py append <file> --stdin
  替换（断言次数，防静默漏替换）：
    python .tools/write-file.py replace <file> --old <s> --new <s> [--expect N]   # 默认期望 1 次
    python .tools/write-file.py replace-b <file> --old-hex <h> --new-hex <h> [--expect N]  # 二进制安全

选项：--retries N（占用重试次数，默认 5 × 0.3s）；--expect N（替换期望次数，默认 1）；
      --raw（关闭 LF 规范化，真二进制；replace 的匹配串恒字节精确不受影响）
退出码：0 成功 / 2 失败（参数、断言、IO——原因打印，不静默吞）
"""

import argparse
import os
import sys
import time

try:  # Windows 控制台默认 GBK（工作区惯例，见 AGENTS 终端节）
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def _atomic_write(path: str, data: bytes, retries: int) -> None:
    """同目录临时文件 + os.replace 原子落位；占用（PermissionError）重试。"""
    tmp = path + ".write-file.tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    for i in range(max(1, retries)):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if i >= retries - 1:  # --retries ≤ 0 时首试失败即 raise（fail-closed，不静默返回）
                raise
            time.sleep(0.3)
    raise PermissionError(f"原子落位重试耗尽（{max(1, retries)} 次）：{path}")  # 兜底：防御性 fail-closed


def _read_stdin_data(text: bool) -> bytes:
    raw = sys.stdin.buffer.read()
    if text and raw:
        raw.decode("utf-8")  # 显式校验：非 UTF-8 内容在此报错，不带病写入
    return raw


def _normalize_lf(data: bytes) -> bytes:
    """新写入内容 CRLF→LF（.editorconfig end_of_line=lf；--raw 逃生）。"""
    return data.replace(b"\r\n", b"\n")


def main() -> int:
    ap = argparse.ArgumentParser(description="安全文件写入器（utf-8 / LF 规范化 / 原子写 / 占用重试 / 断言替换）")
    ap.add_argument("mode", choices=["write", "append", "replace", "replace-b"])
    ap.add_argument("file")
    ap.add_argument("--stdin", action="store_true", help="write/append 从 stdin 取内容")
    ap.add_argument("--text", action="store_true", help="stdin 内容按 utf-8 校验（默认字节直传）")
    ap.add_argument("--old")
    ap.add_argument("--new")
    ap.add_argument("--old-hex")
    ap.add_argument("--new-hex")
    ap.add_argument("--expect", type=int, default=1, help="替换期望次数（默认 1；0 表示仅报告不写）")
    ap.add_argument("--retries", type=int, default=5, help="占用重试次数（默认 5）")
    ap.add_argument("--raw", action="store_true", help="关闭 LF 规范化（真二进制场景）")
    args = ap.parse_args()

    try:
        if args.mode in ("write", "append"):
            if not args.stdin:
                ap.error(f"{args.mode} 需要 --stdin（内容经管道传入，不经 shell 转义）")
            data = _read_stdin_data(args.text)
            if not args.raw:
                data = _normalize_lf(data)
            if args.mode == "append" and os.path.exists(args.file):
                with open(args.file, "rb") as f:
                    data = f.read() + data
            _atomic_write(args.file, data, args.retries)
            print(f"ok: {args.mode} {args.file}（{len(data)} 字节）")
            return 0

        # replace / replace-b（匹配串恒字节精确；替换新内容默认 LF 规范化）
        if args.mode == "replace":
            if args.old is None or args.new is None:
                ap.error("replace 需要 --old 与 --new")
            old, new = args.old.encode("utf-8"), args.new.encode("utf-8")
        else:
            if not args.old_hex or not args.new_hex:
                ap.error("replace-b 需要 --old-hex 与 --new-hex")
            old, new = bytes.fromhex(args.old_hex), bytes.fromhex(args.new_hex)
        if not args.raw:
            new = _normalize_lf(new)

        with open(args.file, "rb") as f:
            data = f.read()
        n = data.count(old)
        if n != args.expect:
            print(
                f"fail: 期望 {args.expect} 处、实得 {n} 处（--expect 对齐或检查内容），未写入",
                file=sys.stderr,
            )
            return 2
        if n:
            _atomic_write(args.file, data.replace(old, new), args.retries)
        print(f"ok: replace {args.file}（{n} 处，{len(old)} → {len(new)} 字节）")
        return 0
    except PermissionError as e:
        print(f"fail: 文件占用或权限不足（占用重试口径见 --retries）：{e}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print(f"fail: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
