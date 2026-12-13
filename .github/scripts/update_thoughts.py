"""handwritten-thoughts 피드에서 최근 글 5편을 README의 THOUGHTS 칸에 넣는다.

글이 없으면 칸을 비운다. 피드를 못 읽으면 README를 건드리지 않는다.
"""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SITE = "https://gary5876.github.io/handwritten-thoughts/"
FEED = SITE + "feed.xml"
NS = "{http://www.w3.org/2005/Atom}"
README = Path("README.md")

try:
    data = urllib.request.urlopen(FEED, timeout=20).read()
    root = ET.fromstring(data)
except Exception as e:
    print("피드를 못 읽어서 그대로 둠:", e)
    sys.exit(0)


def md_escape(s):
    return re.sub(r"([\\\[\]*_`<>])", r"\\\1", s)


entries = root.findall(NS + "entry")[:5]
if entries:
    lines = ["## ✍️ [handwritten-thoughts](%s)" % SITE, ""]
    for e in entries:
        title = md_escape(e.findtext(NS + "title", "").strip())
        href = e.find(NS + "link").get("href")
        day = e.findtext(NS + "updated", "")[:10]
        lines.append("- %s [%s](%s)" % (day, title, href))
    block = "\n" + "\n".join(lines) + "\n"
else:
    block = "\n"

text = README.read_text(encoding="utf-8")
new = re.sub(
    r"(<!-- THOUGHTS:START -->).*?(<!-- THOUGHTS:END -->)",
    lambda m: m.group(1) + block + m.group(2),
    text,
    flags=re.S,
)
README.write_text(new, encoding="utf-8")
print("글 %d편" % len(entries))
