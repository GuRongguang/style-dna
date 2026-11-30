#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统计句长、分句长、段长、标点密度，并与 Style.md 的指标卡比对。

用法
    python check_style.py 稿子.md                     只量，不比对
    python check_style.py 稿子.md --style Style.md     量并和目标值比对
    python check_style.py --corpus 语料目录/           合并整个目录再量
    python check_style.py --chars 稿子.md              只输出字符数
    python check_style.py 稿子.md --style Style.md --json

口径（与 references/l1-rubric.md 一致）
    句    以 。？！ 为界
    分句  以 。？！；：，…… 为界
    计字  按字符，含标点，不含空格与换行；界符算在前一截里
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from statistics import median

SENT = set("。？！")
CLAUSE = set("。？！；：，…")

PUNCT = {
    "逗号": "，,",
    "句号": "。.",
    "顿号": "、",
    "分号": "；;",
    "冒号": "：:",
    "引号": "“”「」『』",
    "破折号": "—―",
    "省略号": "…",
    "问号": "？?",
    "感叹号": "！!",
    "括号": "（）()",
}

# 目标键 -> 实测键
TARGET_MAP = {
    "句长_均值": ("句长_均值", 0.10),
    "句长_中位": ("句长_中位", 0.10),
    "句长_短句占比": ("句长_短句占比", 5.0),
    "句长_长句占比": ("句长_长句占比", 5.0),
    "句长_超长句占比": ("句长_超长句占比", 5.0),
    "分句长_均值": ("分句长_均值", 0.10),
    "分句长_中位": ("分句长_中位", 0.10),
    "分句长_短分句占比": ("分句长_短分句占比", 5.0),
    "分句长_长分句占比": ("分句长_长分句占比", 5.0),
    "分句长_超长分句占比": ("分句长_超长分句占比", 5.0),
    "段_均句数": ("段_均句数", 0.15),
    "段_均字数": ("段_均字数", 0.15),
    "段_一句成段占比": ("段_一句成段占比", 5.0),
}
for _k in PUNCT:
    TARGET_MAP["每千字_" + _k] = ("每千字_" + _k, 0.20)

PRIORITY = ("分句长_均值", "分句长_中位", "分句长_短分句占比", "分句长_长分句占比", "分句长_超长分句占比")


def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def pad(s, width, right=False):
    gap = max(0, width - dwidth(s))
    return (" " * gap + s) if right else (s + " " * gap)


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def paragraphs_of(raw):
    """一段一行；去掉 markdown 的标题行、列表符号、引用符号。"""
    out = []
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("```"):
            continue
        s = re.sub(r"^(>\s*)+", "", s)
        s = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)
        s = re.sub(r"\s+", "", s)
        if s:
            out.append(s)
    return out


def split_units(text, delims):
    """按 delims 切分，界符算在前一截里；连续界符不重复切。"""
    segs, buf, pending = [], [], False
    for ch in text:
        if ch in delims:
            buf.append(ch)
            pending = True
        else:
            if pending:
                segs.append("".join(buf))
                buf = []
                pending = False
            buf.append(ch)
    if buf:
        segs.append("".join(buf))
    return [s for s in segs if s]


def ratio(seq, pred):
    return round(sum(1 for x in seq if pred(x)) / len(seq) * 100, 1) if seq else 0.0


def measure(raw):
    paras = paragraphs_of(raw)
    text = "".join(paras)
    n = len(text)
    if n == 0:
        return None

    sents = split_units(text, SENT)
    clauses = split_units(text, CLAUSE)
    slen = [len(s) for s in sents]
    clen = [len(c) for c in clauses]

    para_sent_counts = [len(split_units(p, SENT)) for p in paras]
    para_chars = [len(p) for p in paras]

    m = {
        "字符数": n,
        "句数": len(sents),
        "分句数": len(clauses),
        "段数": len(paras),
        "句长_均值": round(sum(slen) / len(slen), 1) if slen else 0.0,
        "句长_中位": round(float(median(slen)), 1) if slen else 0.0,
        "句长_短句占比": ratio(slen, lambda x: x <= 15),
        "句长_长句占比": ratio(slen, lambda x: x >= 50),
        "句长_超长句占比": ratio(slen, lambda x: x >= 100),
        "分句长_均值": round(sum(clen) / len(clen), 1) if clen else 0.0,
        "分句长_中位": round(float(median(clen)), 1) if clen else 0.0,
        "分句长_短分句占比": ratio(clen, lambda x: x <= 10),
        "分句长_长分句占比": ratio(clen, lambda x: x >= 15),
        "分句长_超长分句占比": ratio(clen, lambda x: x >= 22),
        "段_均句数": round(sum(para_sent_counts) / len(paras), 1) if paras else 0.0,
        "段_均字数": round(sum(para_chars) / len(paras), 1) if paras else 0.0,
        "段_一句成段占比": ratio(para_sent_counts, lambda x: x == 1),
        "段_最长段字数": max(para_chars) if para_chars else 0,
        "段_最短段字数": min(para_chars) if para_chars else 0,
        "最长句": max(slen) if slen else 0,
        "最长分句": max(clen) if clen else 0,
    }
    for name, chars in PUNCT.items():
        c = sum(text.count(ch) for ch in chars)
        m["每千字_" + name] = round(c / n * 1000, 2)
    return m


def parse_targets(style_path):
    """从 Style.md 的 <!-- metrics --> 块里取目标值。"""
    txt = read_text(style_path)
    m = re.search(r"<!--\s*metrics(.*?)-->", txt, re.S)
    if not m:
        return None, "未找到 <!-- metrics ... --> 指标卡"
    body, targets = m.group(1), {}
    for line in body.splitlines():
        line = line.strip().strip("-").strip()
        if not line or ":" not in line and "：" not in line:
            continue
        k, v = re.split(r"[:：]", line, maxsplit=1)
        k, v = k.strip(), v.strip()
        if not k:
            continue
        if k == "回避词":
            targets[k] = [w.strip() for w in re.split(r"[,，]", v) if w.strip()]
            continue
        v = v.replace("%", "").replace("字", "").strip()
        try:
            targets[k] = float(v)
        except ValueError:
            continue
    return targets, None


def compare(measured, targets):
    rows = []
    for key, (mkey, tol) in TARGET_MAP.items():
        if key not in targets or mkey not in measured:
            continue
        t, a = targets[key], measured[mkey]
        diff = a - t
        # 占比用百分点，其余按相对误差
        if key.endswith("占比"):
            ok, soft = abs(diff) <= tol, abs(diff) <= tol * 2
            dev = "%+.1fpp" % diff
        else:
            base = abs(t) if t else 1.0
            rel = abs(diff) / base
            ok, soft = rel <= tol, rel <= tol * 2
            dev = "%+.1f" % diff
        verdict = "✓" if ok else ("偏离" if soft else "FAIL")
        rows.append((key, t, a, dev, verdict))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", help="待测文本")
    ap.add_argument("--corpus", help="合并整个目录后统计")
    ap.add_argument("--style", help="Style.md，读取指标卡做比对")
    ap.add_argument("--chars", action="store_true", help="只输出字符数")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--strict", action="store_true", help="有 FAIL 时返回码 1")
    args = ap.parse_args()

    if args.corpus:
        if not os.path.isdir(args.corpus):
            sys.exit("目录不存在：%s" % args.corpus)
        chunks = []
        for fn in sorted(os.listdir(args.corpus)):
            if fn.lower().endswith((".md", ".txt")):
                chunks.append(read_text(os.path.join(args.corpus, fn)))
        if not chunks:
            sys.exit("目录里没有 .md / .txt：%s" % args.corpus)
        raw = "\n".join(chunks)
    elif args.path:
        if not os.path.isfile(args.path):
            sys.exit("文件不存在：%s" % args.path)
        raw = read_text(args.path)
    else:
        raw = sys.stdin.read()

    m = measure(raw)
    if m is None:
        sys.exit("没有可统计的文字（空文件，或整篇都是标题行）")

    if args.chars:
        print(m["字符数"])
        return

    targets, warn = (None, None)
    if args.style:
        targets, warn = parse_targets(args.style)

    if args.json:
        out = {"measured": m, "targets": targets, "warn": warn}
        if targets:
            out["rows"] = compare(m, targets)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    print("字符数 %d ｜ 段 %d ｜ 句 %d ｜ 分句 %d" % (m["字符数"], m["段数"], m["句数"], m["分句数"]))
    print("最长句 %d 字 ｜ 最长分句 %d 字 ｜ 段长 %d-%d 字"
          % (m["最长句"], m["最长分句"], m["段_最短段字数"], m["段_最长段字数"]))
    print()
    base_keys = ["句长_均值", "句长_中位", "句长_短句占比", "句长_长句占比", "句长_超长句占比",
                 "分句长_均值", "分句长_中位", "分句长_短分句占比", "分句长_长分句占比",
                 "分句长_超长分句占比", "段_均句数", "段_均字数", "段_一句成段占比"]
    for k in base_keys:
        if k.endswith("占比"):
            unit = "%"
        elif k == "段_均句数":
            unit = "句"
        else:
            unit = "字"
        print("  %s %s%s" % (pad(k, 20), pad(str(m[k]), 8, True), unit))
    print()
    print("  标点（每千字）：" + "  ".join("%s %.2f" % (k, m["每千字_" + k]) for k in PUNCT))
    print()

    if warn:
        print("⚠ " + warn + "（只输出实测，不比对）")
        return
    if not targets:
        return

    rows = compare(m, targets)
    if not rows:
        print("⚠ 指标卡里没有可识别的字段，检查字段名是否被改过")
        return

    print("%s %s %s %s %s" % (pad("指标", 20), pad("目标", 8, True), pad("实测", 8, True),
                              pad("差值", 10, True), "判定"))
    print("-" * 52)
    fails = []
    for key, t, a, dev, verdict in rows:
        print("%s %s %s %s %s" % (pad(key, 20), pad("%.2f" % t, 8, True), pad("%.2f" % a, 8, True),
                                  pad(dev, 10, True), verdict))
        if verdict != "✓":
            fails.append(key)

    hits = []
    if targets.get("回避词"):
        for w in targets["回避词"]:
            c = "".join(paragraphs_of(raw)).count(w)
            if c:
                hits.append((w, c))
    if hits:
        print()
        print("回避词命中：" + "，".join("%s×%d" % (w, c) for w, c in hits))

    print()
    if not fails:
        print("全部在容差内。")
        return
    pri = [k for k in fails if k in PRIORITY]
    other = [k for k in fails if k not in PRIORITY]
    print("偏离 %d 项。" % len(fails))
    if pri:
        print("先改分句长（优先级高于句长）：" + "，".join(pri))
    if other:
        print("再改：" + "，".join(other))
    if args.strict:
        sys.exit(1)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
