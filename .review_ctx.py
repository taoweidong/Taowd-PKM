# -*- coding: utf-8 -*-
import os, re

BASE = r"E:\陶伟东-知识库\20-技术积累\编程语言\Python"
FILES = ["Python数据类型与内置函数.md", "Python异常处理与日志.md",
         "Python类型注解与静态检查.md", "Python虚拟环境与包管理.md"]
PAT = re.compile(r'(?<![\d.])(3\.1|3\.2|3\.4|3\.5|3\.6|4\.1|4\.2|4\.3|4\.4|2\.3)(?![\d.])')
fence_re = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')

def show(name):
    path = os.path.join(BASE, name)
    lines = open(path, encoding="utf-8").read().split("\n")
    in_fence = False
    marker = None
    print("\n==== %s ====" % name)
    for i, raw in enumerate(lines, 1):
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
        cleaned = re.sub(r'`[^`\n]*`', ' ', raw)
        cleaned = re.sub(r'\[([^\]]*)\]\(([^)]*)\)', r'\1', cleaned)
        if PAT.search(cleaned):
            print("L%d: %s" % (i, cleaned.strip()))

for f in FILES:
    show(f)
