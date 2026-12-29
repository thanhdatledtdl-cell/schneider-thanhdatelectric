#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quét toàn bộ sitemap local: file tồn tại, H1=1, alt rỗng 0, hotline/CTA đủ,
header CSS đầy đủ + đóng header, link nội bộ không hỏng, ảnh tồn tại."""
import os, re, sys
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://schneider.thanhdatelectric.com"

def main():
    tree = ET.parse(os.path.join(BASE, "sitemap.xml"))
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [e.text for e in tree.getroot().findall(".//s:loc", ns)]
    errors, titles, canonicals = [], set(), set()
    for url in urls:
        rel = url.replace(SITE, "").strip("/")
        path = os.path.join(BASE, rel, "index.html") if rel else os.path.join(BASE, "index.html")
        if not os.path.exists(path):
            errors.append(f"{url}: thiếu file {path}"); continue
        html_text = open(path, encoding="utf-8").read()
        if len(re.findall(r"<h1[ >]", html_text)) != 1:
            errors.append(f"{url}: H1 != 1")
        for m in re.finditer(r'<img[^>]*>', html_text):
            tag = m.group(0)
            alt = re.search(r'alt="([^"]*)"', tag)
            if not alt or not alt.group(1).strip():
                errors.append(f"{url}: alt rỗng {tag[:80]}")
            src = re.search(r'src="(/images/[^"]+)"', tag)
            if src and not os.path.exists(os.path.join(BASE, src.group(1).lstrip("/"))):
                errors.append(f"{url}: thiếu ảnh {src.group(1)}")
        if "0919931213" not in html_text: errors.append(f"{url}: thiếu hotline")
        if html_text.count('class="cta-set"') != 1: errors.append(f"{url}: bộ CTA != 1")
        for needle in ["Nhắn Zalo", "Gọi ngay", "Chat AI", "</header>", "<style>", "</style>",
                       "@media(max-width:820px)", "object-fit:contain", "-webkit-line-clamp:3"]:
            if needle not in html_text: errors.append(f"{url}: thiếu {needle}")
        t = re.search(r"<title>([^<]+)</title>", html_text)
        if t:
            if t.group(1) in titles: errors.append(f"{url}: trùng title")
            titles.add(t.group(1))
        c = re.search(r'rel="canonical" href="([^"]+)"', html_text)
        if not c: errors.append(f"{url}: thiếu canonical")
        elif c.group(1) in canonicals: errors.append(f"{url}: trùng canonical")
        else: canonicals.add(c.group(1))
        for href in re.findall(r'href="(/[^"#]*)"', html_text):
            target = href.strip("/")
            cand = os.path.join(BASE, target, "index.html") if target else os.path.join(BASE, "index.html")
            if not os.path.exists(cand) and not os.path.exists(os.path.join(BASE, target)):
                errors.append(f"{url}: link hỏng {href}")
    print(f"Sitemap: {len(urls)} URL, title duy nhất {len(titles)}, canonical duy nhất {len(canonicals)}")
    if errors:
        print(f"LỖI {len(errors)}:"); [print(" -", e) for e in errors[:60]]; sys.exit(1)
    print("ĐẠT: lỗi 0 (file/H1/alt/hotline/CTA/header CSS/link nội bộ/ảnh).")

if __name__ == "__main__":
    main()
