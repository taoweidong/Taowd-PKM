# -*- coding: utf-8 -*-
import os, re, json

BASE = r"E:\陶伟东-知识库\20-技术积累\编程语言\Python"
RESEARCH = r"E:\陶伟东-知识库\90-待整理与临时笔记\知识库补全100篇\调研\Python.md"

def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

def split_fence_aware(lines):
    """Return list of (is_in_fence, line)"""
    out = []
    in_fence = False
    marker = None
    fence_re = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')
    for raw in lines:
        m = fence_re.match(raw)
        if m:
            indent, mk, rest = m.group(1), m.group(2), m.group(3)
            if not in_fence:
                in_fence = True
                marker = mk
                out.append((True, raw))
            else:
                if mk == marker:
                    in_fence = False
                    marker = None
                out.append((True, raw))
            continue
        out.append((in_fence, raw))
    return out

def strip_inline_and_links(line):
    """Remove inline code spans and markdown link targets; return cleaned line."""
    # remove inline code spans
    tmp = re.sub(r'`[^`\n]*`', ' ', line)
    # remove markdown links: keep text, drop (url)
    tmp = re.sub(r'\[([^\]]*)\]\(([^)]*)\)', r'\1', tmp)
    return tmp

def check_urls(lines):
    issues = []
    for idx, (in_fence, raw) in enumerate(split_fence_aware(lines), start=1):
        if in_fence:
            continue
        cleaned = strip_inline_and_links(raw)
        for um in re.finditer(r'https?://[^\s<>)\]"\'`]+', cleaned):
            issues.append("L%d: 裸 URL %s" % (idx, um.group(0)))
    return issues

def extract_versions_prose(lines):
    vers = set()
    dates = set()
    for in_fence, raw in split_fence_aware(lines):
        if in_fence:
            continue
        cleaned = strip_inline_and_links(raw)
        for v in re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?(?:[a-z]\d+)?)(?![\d.])', cleaned):
            vers.add(v)
        for d in re.findall(r'(20\d{2}-\d{2}-\d{2})', cleaned):
            dates.add(d)
    return vers, dates

# research tokens (full text)
res_text = read(RESEARCH)
rv = set(re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?(?:[a-z]\d+)?)(?![\d.])', res_text))
rd = set(re.findall(r'(20\d{2}-\d{2}-\d{2})', res_text))

print("=== URL CHECK ===")
url_total = 0
for name in sorted(os.listdir(BASE)):
    if not name.endswith(".md"):
        continue
    path = os.path.join(BASE, name)
    lines = read(path).split("\n")
    ui = check_urls(lines)
    if ui:
        url_total += len(ui)
        print("%s: %d bare-url issues" % (name, len(ui)))
        for it in ui:
            print("   " + it)
if url_total == 0:
    print("NO BARE URLS (outside code blocks / inline code / links)")
print("URL issues total: %d" % url_total)

print("\n=== VERSION/DATE DIFF (prose only, outside code) ===")
diff_total = 0
for name in sorted(os.listdir(BASE)):
    if not name.endswith(".md"):
        continue
    path = os.path.join(BASE, name)
    lines = read(path).split("\n")
    v, d = extract_versions_prose(lines)
    extra_v = sorted(v - rv)
    extra_d = sorted(d - rd)
    if extra_v or extra_d:
        diff_total += len(extra_v) + len(extra_d)
        print("%s:" % name)
        if extra_v:
            print("   V:", " ".join(extra_v))
        if extra_d:
            print("   D:", " ".join(extra_d))
if diff_total == 0:
    print("ALL PROSE VERSION/DATE TOKENS GROUNDED IN RESEARCH")
print("version/date extras total: %d" % diff_total)
