#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 reference.md 的分区配额：C 区按文体分块、每块段数与段长、A/B/D/E 条数。

用法
    python check_reference.py reference.md
    python check_reference.py reference.md --strict

C 区块头格式（必须一致，否则解析不到）
    ### C-1 讲演（共 6 篇，取 4 篇）

每个子块的标注行格式
    - 段长 268 字 ｜ 全文 3200 字 ｜《反对党八股》1942
    - 整篇 288 字 ｜ 全文 288 字 ｜《星星之火，可以燎原》1930

规则（与 assets/reference.md 的配额表一致）
    N=1-3    取 N 篇，共 N+1 段
    N=4-10   取 ceil(N*0.6) 篇，共 +1 段
    N>10     取 6 篇，共 7 段
    每篇 220-300 字；另有一段 450-500 字，取自该文体字数最多的那篇。
"""

import argparse
import math
import os
import re
import sys

RANGE_SHORT = (220, 300)
RANGE_LONG = (450, 500)


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def expected_m(n):
    if n <= 3:
        return n
    if n <= 10:
        return math.ceil(n * 0.6)
    return 6


def section_text(txt, letter, require=None):
    """取以该字母开头的二级章节。同名标题可能不止一个（如 C 区的规则与 C 区正文），
    用 require 指定必须出现的标记来选中正文那一个。"""
    for m in re.finditer(r"^##\s*" + letter + r"\b.*?$", txt, re.M):
        start = m.end()
        nxt = re.search(r"^##\s+[A-Z]", txt[start:], re.M)
        body = txt[start:start + nxt.start()] if nxt else txt[start:]
        if require is None or require in body:
            return body
    return None


def count_items(sec):
    items = 0
    for line in sec.splitlines():
        s = line.strip()
        if s.startswith("- ") and "{{" not in s:
            items += 1
    return items


def parse_blocks(sec):
    blocks = []
    head_re = re.compile(r"^###\s+C-(\d+)\s*(.+?)\s*[（(]\s*共\s*(\d+)\s*篇[，,]\s*取\s*(\d+)\s*篇\s*[）)]", re.M)
    heads = list(head_re.finditer(sec))
    for i, h in enumerate(heads):
        body = sec[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(sec)]
        subs = []
        parts = re.split(r"^####\s+", body, flags=re.M)[1:]
        for p in parts:
            title = p.splitlines()[0].strip() if p.strip() else ""
            lm = re.search(r"(?:段长|整篇)\s*(\d+)\s*字", p)
            fm = re.search(r"全文\s*(\d+)\s*字", p)
            subs.append({
                "title": title,
                "len": int(lm.group(1)) if lm else None,
                "whole": ("整篇" in (lm.group(0) if lm else "")),
                "full": int(fm.group(1)) if fm else None,
            })
        blocks.append({
            "name": h.group(2).strip(),
            "n": int(h.group(3)),
            "m": int(h.group(4)),
            "subs": subs,
        })
    return blocks


def check(path):
    txt = read_text(path)
    problems, notes = [], []

    if "{{" in txt:
        problems.append("文件里还有 {{...}} 占位符，没填完")

    for letter, lo, hi in (("A", 10, 12), ("B", 4, 6), ("D", 12, 18), ("E", 6, 8)):
        sec = section_text(txt, letter)
        if sec is None:
            problems.append("%s 区缺失" % letter)
            continue
        c = count_items(sec)
        flag = "✓" if lo <= c <= hi else "FAIL"
        notes.append("%s 区 %d 条（要求 %d-%d）%s" % (letter, c, lo, hi, flag))
        if not (lo <= c <= hi):
            problems.append("%s 区条数 %d 不在 %d-%d" % (letter, c, lo, hi))

    csec = section_text(txt, "C", require="### C-")
    if csec is None:
        csec = section_text(txt, "C")
    if csec is None:
        problems.append("C 区缺失")
        return notes, problems

    blocks = parse_blocks(csec)
    if not blocks:
        problems.append("C 区没有解析到任何文体分块（块头格式不对？）")
        return notes, problems

    for b in blocks:
        exp = expected_m(b["n"])
        tag = "[%s]" % b["name"]

        if b["m"] != exp:
            problems.append("%s 块头写取 %d 篇，按 N=%d 应为 %d 篇" % (tag, b["m"], b["n"], exp))

        want_subs = b["m"] + 1
        if len(b["subs"]) != want_subs:
            problems.append("%s 应有 %d 个子块（%d 常规 + 1 长段），实际 %d"
                            % (tag, want_subs, b["m"], len(b["subs"])))

        missing = [s["title"] for s in b["subs"] if s["len"] is None]
        if missing:
            problems.append("%s 这些子块缺 `段长 N 字`：%s" % (tag, "、".join(missing)))

        longs = [s for s in b["subs"] if s["len"] is not None and RANGE_LONG[0] <= s["len"] <= RANGE_LONG[1]]
        if len(longs) != 1:
            problems.append("%s 需要且只能有 1 段 450-500 字，实际 %d 段" % (tag, len(longs)))

        fulls = [s["full"] for s in b["subs"] if s["full"] is not None]
        if longs and fulls and longs[0]["full"] is not None and longs[0]["full"] != max(fulls):
            problems.append("%s 长段不是取自字数最多的那篇（长段全文 %s，最大 %d）"
                            % (tag, longs[0]["full"], max(fulls)))

        for s in b["subs"]:
            if s["len"] is None:
                continue
            if longs and s is longs[0]:
                continue
            if s["whole"]:
                if s["len"] > RANGE_SHORT[1]:
                    problems.append("%s 标了整篇但 %d 字，超过 %d 字上限，应改为选段"
                                    % (tag, s["len"], RANGE_SHORT[1]))
                continue
            if not (RANGE_SHORT[0] <= s["len"] <= RANGE_SHORT[1]):
                problems.append("%s 「%s」段长 %d 字，不在 220-300" % (tag, s["title"], s["len"]))

        notes.append("%s %d 段（应 %d）：段长 %s"
                     % (tag, len(b["subs"]), want_subs,
                        "、".join(str(s["len"]) for s in b["subs"])))

    return notes, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="reference.md")
    ap.add_argument("--strict", action="store_true", help="有问题时返回码 1")
    args = ap.parse_args()

    if not os.path.isfile(args.path):
        sys.exit("文件不存在：%s" % args.path)

    notes, problems = check(args.path)
    for line in notes:
        print("  " + line)
    print()
    if problems:
        print("FAIL %d 项：" % len(problems))
        for p in problems:
            print("  - " + p)
        if args.strict:
            sys.exit(1)
    else:
        print("分区配额全部通过。")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
