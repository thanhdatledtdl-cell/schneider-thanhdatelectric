#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dựng data/san_pham.csv + danh_muc.csv + kho_anh.csv từ research/*.json
(SKU đã mở kiểm chứng trên se.com/vn/vi) và research/image-manifest.csv.
Chỉ đưa SKU có ảnh đã kiểm vào đợt đăng đầu. Giá trống = Liên hệ báo giá.
"""
import csv, datetime, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from generate import CATEGORIES

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VN = {
 "mcb": ("MCB aptomat tép", "mcb-aptomat-tep"),
 "rccb-rcbo": ("RCCB RCBO chống rò", "rccb-rcbo-chong-ro"),
 "mccb": ("MCCB aptomat khối", "mccb-aptomat-khoi"),
 "acb": ("ACB máy cắt không khí", "acb-may-cat-khong-khi"),
 "contactor": ("Contactor khởi động từ", "contactor-khoi-dong-tu"),
 "bao-ve-dong-co": ("Bảo vệ động cơ", "bao-ve-dong-co"),
 "nut-nhan-den-bao": ("Nút nhấn đèn báo", "nut-nhan-den-bao"),
 "cam-bien": ("Cảm biến", "cam-bien"),
 "bien-tan": ("Biến tần", "bien-tan"),
 "khoi-dong-mem": ("Khởi động mềm", "khoi-dong-mem"),
 "plc-hmi": ("PLC HMI", "plc-hmi"),
 "nguon-ats": ("Nguồn ATS", "nguon-ats"),
}
# Dịch cụm kỹ thuật trong tiêu đề hãng sang tiếng Việt (không thêm thông số)
TRANS = [
 ("miniature circuit breaker", "MCB"), ("Miniature circuit breaker", "MCB"),
 ("circuit breaker", "aptomat"), ("Circuit breaker", "Aptomat"),
 ("variable speed drive", "biến tần"), ("Variable speed drive", "Biến tần"),
 ("soft starter for asynchronous motor", "khởi động mềm động cơ không đồng bộ"),
 ("Soft starter", "Khởi động mềm"), ("soft starter", "khởi động mềm"),
 ("logic controller", "bộ điều khiển logic PLC"), ("processor", "CPU PLC"),
 ("touch panel screen", "màn hình cảm ứng HMI"), ("advanced touchscreen panel", "màn hình cảm ứng HMI"),
 ("Regulated switch power supply", "nguồn xung ổn áp"), ("modicon power supply", "nguồn Modicon"),
 ("active automatic transfer switch", "bộ chuyển nguồn tự động ATS"),
 ("Thermal overload relay", "rơ-le nhiệt"), ("Motor circuit breaker", "CB bảo vệ động cơ"),
 ("Push button", "nút nhấn"), ("Monolithic push button", "nút nhấn nguyên khối"),
 ("Contactor", "contactor"), ("curve", "đường cong"), ("Curve", "đường cong"),
 ("poles", "cực"), ("pole", "cực"), ("phase", "pha"), ("coil", "cuộn hút"),
 ("screw clamp terminals", "đầu nối vít"), ("screw terminals", "đầu nối vít"),
 ("flush", "phẳng"), ("green", "xanh lá"), ("red", "đỏ"), ("metal", "kim loại"),
 ("plastic", "nhựa"), ("spring return", "nhấn nhả"), ("unmarked", "không ký hiệu"),
 ("heavy duty", "tải nặng"), ("normal duty", "tải thường"), ("without EMC", "không lọc EMC"),
 ("with heat sink", "có tản nhiệt"), ("compact", "dạng compact"),
 ("drawout", "kéo ra được"), ("without Micrologic", "chưa gồm Micrologic"),
 ("trip unit", "bộ cắt"), ("frame", "frame"), ("type AC", "loại AC"),
 ("relay", "rơ-le"), ("transistor", "transistor"),
]

def vi_title(p):
    t = p["title_source"].strip()
    t = re.sub(rf"^{re.escape(p['sku'])}\s*-\s*", "", t)
    for en, vi in TRANS:
        t = t.replace(en, vi)
    t = re.sub(r"\s+", " ", t).strip(" ,-")
    return t

def main():
    manifest = {r["SKU"]: r for r in csv.DictReader(open(
        os.path.join(BASE, "research", "image-manifest.csv"), encoding="utf-8"))}
    items, seen = [], set()
    for f in sorted(glob.glob(os.path.join(BASE, "research", "*.json"))):
        for x in json.load(open(f, encoding="utf-8")):
            if x["category_slug"] == "ats-tu-dien":
                x["category_slug"] = "nguon-ats"
            if x["sku"] not in seen:
                seen.add(x["sku"]); items.append(x)
    rows, kho, excluded = [], [], []
    start = datetime.date(2026, 12, 29)
    for i, p in enumerate(items):
        m = manifest.get(p["sku"], {})
        if not m.get("File_local"):
            excluded.append(p["sku"]); continue
        cat = p["category_slug"]; vn, slug_pre = VN[cat]
        title_vi = vi_title(p)
        name = f"{vn} Schneider {p['line']} {p['sku']}"
        slug = f"{slug_pre}-schneider-{p['sku'].lower()}"
        date = (start - datetime.timedelta(days=len(rows))).isoformat()
        specs = (f"Mã hãng Schneider: {p['sku']}; Dòng sản phẩm: {p['line']}; "
                 f"Mô tả hãng: {title_vi}; "
                 f"Lưu ý: kiểm tra datasheet chính hãng đúng mã {p['sku']} trước khi lắp đặt")
        faq = [
            {"q": f"{p['sku']} giá bao nhiêu tại Thành Đạt Electric?",
             "a": f"Giá {p['sku']} báo theo số lượng và thời điểm đặt. Gửi mã {p['sku']} qua Zalo hoặc gọi 0919931213 để nhận báo giá."},
            {"q": f"Chọn {p['sku']} cần kiểm tra thông tin gì?",
             "a": "Kiểm tra dòng tải, điện áp, số cực hoặc điện áp điều khiển và phụ kiện đi kèm theo datasheet chính hãng đúng mã trước khi đặt."},
            {"q": f"{p['sku']} có phải hàng Schneider chính hãng không?",
             "a": f"Sản phẩm bán theo mã hãng Schneider {p['sku']}, khách đối chiếu nhãn và mã trên thiết bị khi nhận hàng."},
            {"q": "Thành Đạt Electric giao hàng ở đâu?",
             "a": "Thành Đạt Electric tại Hà Đông, Hà Nội, giao hàng toàn quốc cho nhà xưởng, công trình và tủ điện."},
        ]
        rows.append({
            "Ma_TDL": f"TDL-SE-{p['sku']}", "Ma_hang": p["sku"], "Ten_san_pham": name,
            "Danh_muc": cat, "Dong_san_pham": p["line"], "Gia": "",
            "Mo_ta_ngan": f"{name} - {title_vi}. Thiết bị điện công nghiệp Schneider Electric chính hãng theo mã hãng, tư vấn và báo giá tại Thành Đạt Electric, hotline 0919931213.",
            "Thong_so": specs, "Anh_chinh": m["File_local"], "Anh_phu": "",
            "Alt": f"{name} chính hãng Schneider Electric",
            "YouTube": "", "URL_nguon": p["source_url"], "Trang_thai": "Dang",
            "Ngay_dang": date, "Slug": slug,
            "SEO_title": f"{name} | Thành Đạt Electric",
            "Meta_description": f"{name}: {title_vi}. Giá liên hệ báo giá theo số lượng, hotline/Zalo 0919931213, giao toàn quốc.",
            "FAQ": json.dumps(faq, ensure_ascii=False),
        })
        kho.append({
            "Ma_TDL": f"TDL-SE-{p['sku']}", "Ma_hang": p["sku"], "File_anh": m["File_local"],
            "URL_R2_du_kien": f"kho-anh-tdl/schneider-thanhdatelectric/{m['File_local']}",
            "URL_nguon": m["URL_nguon_anh"], "Alt": f"{name} chính hãng Schneider Electric",
            "Trang_thai": m["Trang_thai"],
        })
    def dump(name, data):
        path = os.path.join(BASE, "data", name)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
        print(len(data), "->", path)
    dump("san_pham.csv", rows)
    dump("kho_anh.csv", kho)
    dump("danh_muc.csv", [{"Slug": s, "Ten_danh_muc": n, "Mo_ta": d, "Thu_tu": i + 1,
                           "Trang_thai": "Dang"} for i, (s, n, d) in enumerate(CATEGORIES)])
    # Gán ảnh hero cho bài viết xoay vòng từ ảnh sản phẩm đã kiểm
    art_path = os.path.join(BASE, "data", "bai_viet.csv")
    arts = list(csv.DictReader(open(art_path, encoding="utf-8")))
    for i, a in enumerate(arts):
        if rows:
            a["Anh_hero"] = rows[i % len(rows)]["Anh_chinh"]
    with open(art_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(arts[0].keys())); w.writeheader(); w.writerows(arts)
    print("Loại khỏi đợt đầu vì chưa có ảnh kiểm:", excluded)

if __name__ == "__main__":
    main()
