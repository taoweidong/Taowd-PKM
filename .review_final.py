# -*- coding: utf-8 -*-
import os, re, glob

BASE = r"E:\陶伟东-知识库\20-技术积累\编程语言\Python"
VROOT = r"E:\陶伟东-知识库"
RESEARCH = r"E:\陶伟东-知识库\90-待整理与临时笔记\知识库补全100篇\调研\Python.md"

REQUIRED = ["最新动态", "基础概念", "核心机制", "实践步骤", "最佳实践与常见坑",
            "核心要点速查", "学习资源", "关联笔记", "变更记录"]

# build vault index: basename(without .md) -> full path
vault = {}
for p in glob.glob(os.path.join(VROOT, "**", "*.md"), recursive=True):
    vault.setdefault(os.path.splitext(os.path.basename(p))[0], p)

def read(p):
    return open(p, encoding="utf-8").read()

def analyze(path):
    lines = read(path).split("\n")
    issues = []

    # frontmatter
    if not lines or lines[0].strip() != "---":
        issues.append("缺少 frontmatter")
        fm_end = 0
    else:
        fm_end = None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                fm_end = i
                break
        if fm_end is None:
            issues.append("frontmatter 未闭合")
        title = None
        for l in lines[1:(fm_end or len(lines))]:
            m = re.match(r'^title\s*:\s*(.+?)\s*$', l)
            if m:
                title = m.group(1)

    # fence-aware
    fence_re = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')
    in_fence = False; marker = None; unclosed = None
    open_lang = []
    headings = []
    for i, raw in enumerate(lines, 1):
        m = fence_re.match(raw)
        if m:
            mk = m.group(2)
            if not in_fence:
                in_fence = True; marker = mk; unclosed = i
                if not m.group(3).strip():
                    issues.append("L%d: 代码块未标注语言" % i)
            else:
                if mk == marker:
                    in_fence = False; marker = None
                unclosed = None
            continue
        if in_fence:
            continue
        h = re.match(r'^(#{1,6})\s+(.*?)\s*$', raw)
        if h:
            headings.append((i, len(h.group(1)), h.group(2)))
    if in_fence:
        issues.append("代码块未闭合 (L%d 起)" % unclosed)

    # H1
    h1 = [h for h in headings if h[1] == 1]
    if not h1:
        issues.append("缺少 H1")
    elif len(h1) > 1:
        issues.append("多个 H1: L%s" % ",".join(str(x[0]) for x in h1))

    # callout
    callouts = [l for l in lines if re.match(r'^\s*>\s*\[!', l)]
    if not any('摘要' in c for c in callouts):
        issues.append("缺少摘要 callout")

    # sections
    h2 = [h for h in headings if h[1] == 2]
    txts = [h[2] for h in h2]
    for key in REQUIRED:
        if not any(key in t for t in txts):
            issues.append("缺少章节: %s" % key)
    dup = [t for t in set(txts) if txts.count(t) > 1]
    for t in dup:
        issues.append("重复章节: %s" % t)

    # empty ## sections
    for i, h in enumerate(h2):
        end = h2[i+1][0] if i + 1 < len(h2) else len(lines) + 1
        body = lines[h[0]:end]
        nonempty_nonheading = [l for l in body
                               if l.strip() and not re.match(r'^\s*#{1,6}\s', l)]
        if not nonempty_nonheading:
            issues.append("空章节: %s (L%d)" % (h[2], h[0]))

    # wikilinks (fence-aware)
    fence_re2 = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')
    in_f2 = False; mk2 = None
    for raw in lines:
        m = fence_re2.match(raw)
        if m:
            if not in_f2:
                in_f2 = True; mk2 = m.group(2)
            else:
                if m.group(2) == mk2:
                    in_f2 = False; mk2 = None
            continue
        if in_f2:
            continue
        for um in re.finditer(r'\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]', raw):
            name = um.group(1).strip()
            if name not in vault:
                issues.append("失效 wikilink: [[%s]]" % name)

    # version/date tokens (prose only, excluding heading lines)
    res = read(RESEARCH)
    rv = set(re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?(?:[a-z]\d+)?)(?![\d.])', res))
    rd = set(re.findall(r'(20\d{2}-\d{2}-\d{2})', res))
    in_fence = False; marker = None
    for raw in lines:
        m = fence_re.match(raw)
        if m:
            if not in_fence:
                in_fence = True; marker = m.group(2)
            else:
                if m.group(2) == marker:
                    in_fence = False; marker = None
            continue
        if in_fence:
            continue
        if re.match(r'^\s*#{1,6}\s', raw):
            continue
        cleaned = re.sub(r'`[^`\n]*`', ' ', raw)
        cleaned = re.sub(r'\[([^\]]*)\]\(([^)]*)\)', r'\1', cleaned)
        for v in set(re.findall(r'(?<![\d.])(\d+\.\d+(?:\.\d+)?(?:[a-z]\d+)?)(?![\d.])', cleaned)):
            if v not in rv:
                issues.append("未溯源版本号: %s (L: %s)" % (v, raw.strip()[:60]))
        for d in set(re.findall(r'(20\d{2}-\d{2}-\d{2})', cleaned)):
            if d not in rd:
                issues.append("未溯源日期: %s (L: %s)" % (d, raw.strip()[:60]))

    return {"file": os.path.basename(path), "title": title, "issues": issues}

print("=== COMPREHENSIVE REVIEW ===")
total = 0
for name in sorted(os.listdir(BASE)):
    if not name.endswith(".md"):
        continue
    r = analyze(os.path.join(BASE, name))
    if r["issues"]:
        total += len(r["issues"])
        print("\n## %s (title=%s)" % (r["file"], r["title"]))
        for it in r["issues"]:
            print("   - " + it)
    else:
        print("OK  %s (title=%s)" % (r["file"], r["title"]))
print("\nTOTAL FLAGGED: %d" % total)
