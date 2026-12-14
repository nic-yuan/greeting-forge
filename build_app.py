#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把工具页构建成单文件（内联主题 + 自检）。

与 build_station.py 的区别：这里是**工具页**（无数据、无正文），
只需要把主题内联进 web/index.html，产物同样放 docs/。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "web" / "index.html"
THEME = ROOT / "web" / "themes" / "editorial.css"
DEFAULT_OUT = ROOT / "docs" / "index.html"

THEME_LINK = '<link rel="stylesheet" href="themes/editorial.css">'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    args = ap.parse_args(argv)
    out = Path(args.out)

    if not TEMPLATE.exists():
        raise SystemExit("[x] 缺少模板 %s" % TEMPLATE)
    if not THEME.exists():
        raise SystemExit("[x] 缺少主题 %s" % THEME)

    html = TEMPLATE.read_text(encoding="utf-8")
    if THEME_LINK not in html:
        raise SystemExit("[x] 模板里找不到主题引用标签")
    html = html.replace(THEME_LINK, "<style>\n%s\n</style>" % THEME.read_text(encoding="utf-8"))

    # 自检（剥离 style/script 后找外链，避免注释误报）
    problems = []
    outside = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.S | re.I)
    outside = re.sub(r"<script[^>]*>.*?</script>", "", outside, flags=re.S | re.I)
    if re.search(r"<script[^>]+src=", outside):
        problems.append("仍有外链脚本")
    if re.search(r"<link[^>]+rel=[\"']stylesheet", outside):
        problems.append("仍有外链样式表")
    for cdn in ("cdn.jsdelivr", "cdnjs.cloudflare", "unpkg.com", "googleapis"):
        if cdn in outside:
            problems.append("仍引用 CDN：%s" % cdn)
    for need in ('id="genBtn"', 'id="cv"', 'id="jd"', "buildVariants"):
        if need not in html:
            problems.append("缺少关键元素：%s" % need)
    size_kb = len(html.encode("utf-8")) / 1024
    if size_kb > 1.5 * 1024:
        problems.append("体积 %.0f KB 偏大" % size_kb)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    (out.parent / ".nojekyll").write_text("", encoding="utf-8")

    print("[*] 产物：%s（%.0f KB）" % (out, size_kb))
    if problems:
        print("[!] 自检未通过：")
        for p in problems:
            print("    - %s" % p)
        return 1
    print("[✓] 自检通过：无外链、无 CDN、关键元素齐全")
    print("    本地双击 %s 即可用；发布选 main /docs" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
