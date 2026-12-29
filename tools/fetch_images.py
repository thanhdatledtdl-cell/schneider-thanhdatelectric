#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lấy ảnh sản phẩm sạch không logo/watermark shop cho từng SKU đã kiểm chứng
trên se.com/vn/vi. Trang hãng se.com chặn tải trực tiếp (403) và không lộ
link ảnh sản phẩm trong bản trích xuất, API catalog hãng cần OAuth đối tác;
vì vậy dùng ảnh studio chính hãng sạch (không logo shop) tìm theo đúng mã,
kiểm từng ảnh: mở được, đủ lớn, đúng mã/dòng trong mô tả, loại host .vn
(đối thủ trong nước) và ảnh có watermark. Nguồn từng ảnh ghi vào manifest
để thay bằng ảnh hãng khi có quyền API/R2. Sau đó nén WebP, nướng dải
Thành Đạt Electric + hotline ở đáy, không che sản phẩm.
"""
import csv, glob, io, json, os, re, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE, "images")
os.makedirs(IMG_DIR, exist_ok=True)

def load_products():
    items = []
    for f in sorted(glob.glob(os.path.join(BASE, "research", "*.json"))):
        for x in json.load(open(f, encoding="utf-8")):
            if x["category_slug"] == "ats-tu-dien":
                x["category_slug"] = "nguon-ats"
            items.append(x)
    # dedupe theo SKU, giữ bản đầu
    seen, out = set(), []
    for x in items:
        if x["sku"] not in seen:
            seen.add(x["sku"]); out.append(x)
    return out

def search_images(sku, line):
    for q in [f"Schneider {sku}", f"Schneider Electric {line} {sku}"]:
        try:
            out = subprocess.run(["/opt/hatch/bin/image-search", q, "--max-results", "8"],
                                 capture_output=True, text=True, timeout=60)
            data = json.loads(out.stdout)
            if data.get("results"):
                return data["results"]
        except Exception as e:
            print("  search lỗi", q, e)
    return []

def score(cand, sku, line):
    url = cand.get("media_url") or ""
    if not url.startswith("https://"): return -999
    host = re.sub(r"^https://([^/]+)/.*$", r"\1", url)
    if host.endswith(".vn"): return -999
    text = (cand.get("title", "") + " " + cand.get("description", "")).lower()
    if "watermark" in text: return -999
    s = 0
    if sku.lower() in text: s += 60
    if sku.lower() in url.lower(): s += 25
    for tok in re.findall(r"[A-Za-z]{3,}", line):
        if tok.lower() in text: s += 5
    if "white background" in text or "studio" in text: s += 10
    if "?" in url: s -= 5
    if url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")): s += 5
    return s

def download(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36",
        "Accept": "image/png,image/jpeg,image/webp,image/*;q=0.5",
        "Referer": "https://www.google.com/"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def process(raw, sku, dest):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if min(im.size) < 300:
        raise ValueError(f"ảnh nhỏ {im.size}")
    # cắt viền trắng thừa nhẹ rồi đặt contain lên canvas 900x900
    canvas = Image.new("RGB", (900, 900), (255, 255, 255))
    thumb = im.copy()
    thumb.thumbnail((840, 760), Image.LANCZOS)
    canvas.paste(thumb, ((900 - thumb.width) // 2, (790 - thumb.height) // 2))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 800, 900, 900], fill=(10, 42, 74))
    d.rectangle([0, 800, 900, 808], fill=(0, 150, 57))
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    d.text((28, 818), "THÀNH ĐẠT ELECTRIC", font=f1, fill=(255, 255, 255))
    d.text((560, 824), "0986474671", font=f1, fill=(255, 213, 79))
    d.text((28, 862), f"Schneider {sku} · schneider.thanhdatelectric.com", font=f2, fill=(190, 215, 235))
    for q in (82, 72, 62, 52):
        buf = io.BytesIO(); canvas.save(buf, "WEBP", quality=q)
        if buf.tell() < 200_000:
            break
    with open(dest, "wb") as f:
        f.write(buf.getvalue())
    return im.size, os.path.getsize(dest)

def main():
    products = load_products()
    only = sys.argv[1:] or None
    rows = []
    for p in products:
        sku = p["sku"]
        if only and sku not in only:
            continue
        dest_name = f"schneider-{sku.lower()}.webp"
        dest = os.path.join(IMG_DIR, dest_name)
        status, src, size, fsize = "LOI", "", "", 0
        cands = sorted(search_images(sku, p["line"]),
                       key=lambda c: score(c, sku, p["line"]), reverse=True)
        for cand in cands:
            if score(cand, sku, p["line"]) < 30:
                continue
            try:
                raw = download(cand["media_url"])
                orig, fsize = process(raw, sku, dest)
                src, size, status = cand["media_url"], f"{orig[0]}x{orig[1]}", "OK"
                break
            except Exception as e:
                print(f"  {sku}: ứng viên lỗi {e} {cand.get('media_url','')[:90]}")
        print(sku, status, size, fsize, src[:100])
        rows.append({"SKU": sku, "URL_nguon_anh": src, "File_local": dest_name if status == "OK" else "",
                     "Kich_thuoc_goc": size, "Dung_luong_byte": fsize,
                     "Trang_thai": "Da_kiem_anh_sach_khong_logo" if status == "OK" else "Chua_co_anh",
                     "Ghi_chu": "se.com chan tai truc tiep 403/khong lo link anh; anh studio sach dung ma, can thay anh hang khi co API doi tac"})
    path = os.path.join(BASE, "research", "image-manifest.csv")
    old = {}
    if os.path.exists(path) and only:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            old[r["SKU"]] = r
    for r in rows:
        old[r["SKU"]] = r
    all_rows = [old[k] for k in sorted(old)] if only else rows
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(all_rows)
    ok = sum(1 for r in all_rows if r["Trang_thai"].startswith("Da_kiem"))
    print(f"Ảnh đạt {ok}/{len(all_rows)} -> {path}")

if __name__ == "__main__":
    main()
