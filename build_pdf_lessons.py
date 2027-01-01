"""Render the authored PDF lessons into the study room's static page."""
import argparse
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "references/junkman-ict-pdf-lessons.md"
PAGE = ROOT / "study-room/index.html"
START = "<!-- BEGIN ICT PDF LESSONS -->"
END = "<!-- END ICT PDF LESSONS -->"


def inline(text):
    parts = re.split(r"(\[[^\]]+\]\(https://[^)]+\)|\*\*[^*]+\*\*)", text)
    result = []
    for part in parts:
        link = re.fullmatch(r"\[([^\]]+)\]\((https://[^)]+)\)", part)
        if link:
            label, url = map(html.escape, link.groups())
            result.append(f'<a href="{url}">{label}</a> <code>{url}</code>')
        elif part.startswith("**") and part.endswith("**"):
            result.append("<strong>" + html.escape(part[2:-2]) + "</strong>")
        else:
            result.append(html.escape(part))
    return "".join(result)


def render():
    lines = SOURCE.read_text().splitlines()
    out = [START, '<details id="junkmanPdfLessons">',
           "<summary>垃圾老师 ICT PDF · 12 课图文教学与自测</summary>"]
    lesson = False
    answers = False
    for line in lines:
        if not line or line.startswith("# "):
            continue
        if line.startswith("## "):
            if lesson:
                if answers:
                    out.append("</details>")
                out.append("</details>")
            title = line[3:]
            out.extend(["<details>", "<summary>" + inline(title) + "</summary>"])
            lesson, answers = True, False
            if title.startswith("02"):
                out.append('<figure><img src="comparative-assets/ict-pdf-lessons/sweep-run.svg" loading="lazy" alt="合成图比较扫高后收回与突破延续"><figcaption>合成路径，后续走势仅用于揭晓。</figcaption></figure>')
            if title.startswith("03"):
                out.append('<figure><img src="comparative-assets/ict-pdf-lessons/fvg-paths.svg" loading="lazy" alt="合成图比较缺口形成、回踩收回与收穿后反测"><figcaption>合成示意。先遮住右侧，逐步检查收线。</figcaption></figure>')
            if title.startswith("09"):
                out.append('<figure><img src="comparative-assets/junkman-review-20261225/v-retest-guide.png" loading="lazy" alt="V 型回踩合成示意"><figcaption>合成示意，分别核对影线深度和收盘位置。</figcaption></figure>')
        elif line.startswith("解析  "):
            out.extend(["<details><summary>展开自测解析</summary>", "<p>" + inline(line[4:]) + "</p>"])
            answers = True
        elif answers and line.startswith("来源  "):
            out.append("</details>")
            answers = False
            out.append("<p>" + inline(line) + "</p>")
        elif answers:
            out.append("<p>" + inline(line) + "</p>")
        elif line.startswith("- "):
            out.append("<p>" + inline(line[2:]) + "</p>")
        else:
            out.append("<p>" + inline(line) + "</p>")
    if lesson:
        if answers:
            out.append("</details>")
        out.append("</details>")
    out.extend(["</details>", END])
    return "\n".join(out)


def update(page):
    block = render()
    if START in page:
        if page.count(START) != 1 or page.count(END) != 1:
            raise ValueError("Invalid lesson markers")
        before, rest = page.split(START, 1)
        _, after = rest.split(END, 1)
        return before + block + after
    anchor = '<details id="junkmanPdfGuide">'
    if page.count(anchor) != 1:
        raise ValueError("PDF guide anchor missing or repeated")
    return page.replace(anchor, block + "\n          " + anchor, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    current = PAGE.read_text()
    updated = update(current)
    if args.check:
        if current != updated:
            raise SystemExit("PDF lessons are out of date")
    else:
        PAGE.write_text(updated)
