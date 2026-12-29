#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator web tĩnh Schneider - Thành Đạt Electric (chuẩn ChipLED V3).
Đọc data/*.csv + images/, sinh HTML tĩnh vào thư mục gốc source (repo-ready).
Không thư viện ngoài. Chạy: python3 generate.py
"""
import csv, json, os, html, shutil, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://schneider.thanhdatelectric.com"
BRAND = "Thành Đạt Electric"
HOTLINE = "0919931213"

CATEGORIES = [
    ("mcb", "MCB Schneider Acti9, Easy9", "Aptomat tép MCB Schneider Acti9 iC60 và Easy9 bảo vệ quá tải, ngắn mạch cho tủ điện công nghiệp và dân dụng."),
    ("rccb-rcbo", "RCCB, RCBO chống rò Schneider", "Thiết bị chống rò điện RCCB, RCBO Schneider bảo vệ người và chống cháy do rò điện."),
    ("mccb", "MCCB Schneider EasyPact, ComPacT", "Aptomat khối MCCB Schneider EasyPact EZC, CVS, ComPacT cho tủ tổng, tủ phân phối nhà xưởng."),
    ("acb", "ACB Schneider MasterPact, EasyPact MVS", "Máy cắt không khí ACB Schneider cho tủ MSB dòng lớn, bảo vệ chọn lọc hệ thống điện nhà máy."),
    ("contactor", "Contactor TeSys Schneider", "Khởi động từ contactor TeSys LC1D, LC1E điều khiển động cơ và tải công nghiệp."),
    ("bao-ve-dong-co", "Rơ-le nhiệt, bảo vệ động cơ Schneider", "Rơ-le nhiệt LRD, CB bảo vệ động cơ GV2, GV3 bảo vệ quá tải, mất pha cho động cơ."),
    ("nut-nhan-den-bao", "Nút nhấn, đèn báo Harmony Schneider", "Nút nhấn, đèn báo, nút dừng khẩn cấp Harmony XB4, XB5 cho tủ điều khiển máy."),
    ("cam-bien", "Cảm biến Schneider XS, XU", "Cảm biến tiệm cận, cảm biến quang Schneider cho máy công nghiệp, băng tải, đóng gói."),
    ("bien-tan", "Biến tần Altivar Schneider", "Biến tần Altivar ATV12, ATV310, ATV320, ATV630 điều khiển tốc độ động cơ, tiết kiệm điện."),
    ("khoi-dong-mem", "Khởi động mềm Altistart Schneider", "Khởi động mềm Altistart ATS22, ATS48, ATS480 giảm dòng khởi động, bảo vệ cơ khí."),
    ("plc-hmi", "PLC Modicon, HMI Harmony Schneider", "PLC Modicon M221, M241, M340 và màn hình HMI Harmony cho tự động hóa máy, nhà xưởng."),
    ("nguon-ats", "Nguồn 24V, ATS Schneider", "Nguồn 24VDC Phaseo, bộ chuyển nguồn tự động ATS Schneider cho tủ điều khiển và nhà xưởng."),
]
CAT = {c[0]: c for c in CATEGORIES}

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Be Vietnam Pro',Arial,Helvetica,sans-serif;color:#17202a;line-height:1.6;background:#fff}
a{color:#0b6e2f;text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
header.site{background:#fff;border-bottom:3px solid #009639;position:sticky;top:0;z-index:50}
.header-in{display:flex;align-items:center;gap:18px;padding:12px 16px;max-width:1180px;margin:0 auto}
.logo{font-size:22px;font-weight:800;color:#0a2a4a;white-space:nowrap}.logo span{color:#009639}
nav.main{display:flex;gap:14px;flex-wrap:wrap;margin-left:auto}nav.main a{color:#17202a;font-weight:600;font-size:15px}
.menu-btn{display:none;margin-left:auto;background:#0a2a4a;color:#fff;border:0;border-radius:6px;padding:8px 14px;font-size:18px;cursor:pointer}
.hero{background:linear-gradient(120deg,#0a2a4a,#0b6e2f);color:#fff;padding:44px 0}
.hero h1{font-size:34px;margin:0 0 10px;line-height:1.25}.hero p{max-width:760px;margin:0}
h1{font-size:30px;line-height:1.3;color:#0a2a4a}h2{color:#0a2a4a;margin-top:28px}
.breadcrumb{font-size:14px;color:#5b6b7a;padding:14px 0 0}.breadcrumb a{color:#5b6b7a}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:20px 0}
.card{border:1px solid #dfe6ec;border-radius:10px;overflow:hidden;background:#fff;display:flex;flex-direction:column}
.card img{width:100%;height:190px;object-fit:contain;background:#f7f9fa;padding:10px}
.card .cbody{padding:12px;display:flex;flex-direction:column;gap:6px;flex:1}
.card h3{font-size:16px;margin:0;line-height:1.4;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.sku{font-size:13px;color:#5b6b7a}.price{font-weight:800;color:#c0392b;margin-top:auto}
.cat-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:20px 0}
.cat-card{border:1px solid #dfe6ec;border-left:5px solid #009639;border-radius:8px;padding:14px;background:#fbfdfc}
.cat-card h3{margin:0 0 6px;font-size:17px}.cat-card p{margin:0;font-size:14px;color:#445}
.product{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin:20px 0;align-items:start}
.product .pimg{border:1px solid #dfe6ec;border-radius:10px;background:#fff;text-align:center;padding:12px;height:fit-content}
.product .pimg img{display:block;width:100%;height:auto;max-height:560px;object-fit:contain;margin:0 auto}
table.spec{width:100%;border-collapse:collapse;margin:14px 0}table.spec th,table.spec td{border:1px solid #dfe6ec;padding:9px 12px;text-align:left;vertical-align:top}
table.spec th{background:#eef6f0;width:34%}
.faq details{border:1px solid #dfe6ec;border-radius:8px;padding:12px 16px;margin:10px 0;background:#fbfdfc}
.faq summary{font-weight:700;cursor:pointer;color:#0a2a4a}
.cta-set{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:34px 0}
.cta-set a{display:block;text-align:center;color:#fff;font-weight:800;font-size:18px;padding:16px 10px;border-radius:10px}
.cta-zalo{background:#0068ff}.cta-call{background:#c0392b}.cta-ai{background:#0a2a4a}
.cat-nav{background:#eef6f0;border-top:1px solid #dfe6ec;padding:22px 0}.cat-nav ul{display:flex;flex-wrap:wrap;gap:8px 18px;list-style:none;margin:0;padding:0}
footer.site{background:#0a2a4a;color:#dbe7f3;padding:36px 0 24px}footer.site a{color:#fff}
.footer-grid{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:26px}footer.site h3{color:#fff;margin-top:0}
.article-hero{width:100%;max-height:420px;object-fit:contain;background:#f7f9fa;border-radius:10px;padding:12px}
.video{max-width:800px;margin:22px auto;aspect-ratio:16/9}.video iframe{width:100%;height:100%;border:0;border-radius:10px}
.meta{color:#5b6b7a;font-size:14px}
@media(max-width:820px){
 .menu-btn{display:block}nav.main{display:none;position:absolute;top:100%;left:0;right:0;background:#fff;flex-direction:column;padding:14px 18px;border-bottom:3px solid #009639}
 nav.main.open{display:flex}.grid{grid-template-columns:repeat(2,1fr)}.cat-grid{grid-template-columns:1fr}
 .product{grid-template-columns:1fr}.footer-grid{grid-template-columns:1fr}.cta-set{grid-template-columns:1fr}
 .hero h1{font-size:26px}h1{font-size:24px}.card img{height:140px}body{overflow-x:hidden}
}
"""

def esc(s): return html.escape(str(s or ""), quote=True)

def read_csv(name):
    p = os.path.join(BASE, "data", name)
    if not os.path.exists(p): return []
    with open(p, encoding="utf-8") as f: return list(csv.DictReader(f))

def faq_html(faq_json):
    try: items = json.loads(faq_json or "[]")
    except Exception: items = []
    if not items: return "", None
    body = '<section class="faq"><h2>Câu hỏi thường gặp</h2>' + "".join(
        f"<details><summary>{esc(i['q'])}</summary><p>{esc(i['a'])}</p></details>" for i in items) + "</section>"
    schema = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":i["q"],"acceptedAnswer":{"@type":"Answer","text":i["a"]}} for i in items]}
    return body, schema

def layout(title, meta, canonical, h1, main, og_image="", schemas=None, breadcrumb=None):
    crumbs = breadcrumb or [("Trang chủ", "/")]
    bc_html = '<nav class="breadcrumb" aria-label="breadcrumb">' + " › ".join(
        f'<a href="{u}">{esc(n)}</a>' if u else f"<span>{esc(n)}</span>" for n, u in crumbs) + "</nav>"
    bc_schema = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":SITE+u if u else canonical}
        for i, (n, u) in enumerate(crumbs)]}
    all_schemas = [bc_schema] + (schemas or [])
    schema_tags = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in all_schemas)
    cat_links = "".join(f'<li><a href="/danh-muc/{c[0]}/">{esc(c[1])}</a></li>' for c in CATEGORIES)
    og = f'<meta property="og:image" content="{esc(og_image)}">' if og_image else ""
    return f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<title>{esc(title)}</title><meta name="description" content="{esc(meta)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(meta)}">
<meta property="og:type" content="website"><meta property="og:url" content="{esc(canonical)}">{og}
<style>{CSS}</style>{schema_tags}</head>
<body>
<header class="site"><div class="header-in">
<a class="logo" href="/">Thành Đạt <span>Electric</span></a>
<button class="menu-btn" aria-label="Mở menu" onclick="document.getElementById('mainnav').classList.toggle('open')">☰</button>
<nav class="main" id="mainnav">
<a href="/">Trang chủ</a><a href="/san-pham/">Sản phẩm</a><a href="/bai-viet/">Bài viết</a><a href="/lien-he/">Liên hệ</a>
</nav></div></header>
<main class="wrap">{bc_html}{main}
<section class="cta-set" aria-label="Liên hệ tư vấn">
<a class="cta-zalo" href="https://zalo.me/{HOTLINE}">Nhắn Zalo</a>
<a class="cta-call" href="tel:{HOTLINE}">Gọi ngay {HOTLINE}</a>
<a class="cta-ai" href="/lien-he/#chat-ai">Chat AI tư vấn</a>
</section></main>
<section class="cat-nav"><div class="wrap"><h2>Danh mục thiết bị điện Schneider</h2><ul>{cat_links}</ul></div></section>
<footer class="site"><div class="wrap footer-grid">
<div><h3>Thành Đạt Electric</h3><p>Thiết bị điện công nghiệp Schneider Electric: MCB, MCCB, ACB, contactor TeSys, biến tần Altivar, PLC Modicon. Tư vấn theo mã hãng, báo giá theo số lượng.</p></div>
<div><h3>Liên hệ</h3><p>Hotline/Zalo chính: <a href="tel:{HOTLINE}">{HOTLINE}</a> · Số phụ: <a href="tel:0986474671">0986474671</a></p><p>Website: schneider.thanhdatelectric.com</p><p>Khu vực phục vụ: Hà Đông, Hà Nội và giao hàng toàn quốc.</p></div>
<div><h3>Danh mục chính</h3><ul>{cat_links}</ul></div>
</div></footer>
</body></html>"""

def card(p):
    return f"""<article class="card"><a href="/san-pham/{p['Slug']}/"><img src="/images/{esc(p['Anh_chinh'])}" alt="{esc(p['Alt'])}" loading="lazy"></a>
<div class="cbody"><h3><a href="/san-pham/{p['Slug']}/">{esc(p['Ten_san_pham'])}</a></h3>
<div class="sku">Mã hãng Schneider: {esc(p['Ma_hang'])} · Mã TDL: {esc(p['Ma_TDL'])}</div>
<div class="price">{esc(p['Gia']) if p['Gia'] else 'Liên hệ báo giá'}</div></div></article>"""

def article_card(a):
    img = f'<img src="/images/{esc(a["Anh_hero"])}" alt="{esc(a["Alt"])}" loading="lazy">' if a.get("Anh_hero") else ""
    return f"""<article class="card"><a href="/bai-viet/{a['Slug']}/">{img}</a>
<div class="cbody"><h3><a href="/bai-viet/{a['Slug']}/">{esc(a['Tieu_de'])}</a></h3>
<div class="sku">{esc(a['Danh_muc'])} · {esc(a['Ngay_dang'])}</div></div></article>"""

def write_page(rel, content):
    path = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    return "/" + rel.replace("index.html", "").replace(os.sep, "/")

def main():
    products = [p for p in read_csv("san_pham.csv") if p.get("Trang_thai") == "Dang"]
    articles = [a for a in read_csv("bai_viet.csv") if a.get("Trang_thai") == "Dang"]
    products.sort(key=lambda x: x.get("Ngay_dang", ""), reverse=True)
    articles.sort(key=lambda x: x.get("Ngay_dang", ""), reverse=True)
    urls = []

    # Trang chủ
    cat_cards = "".join(f'<div class="cat-card"><h3><a href="/danh-muc/{c[0]}/">{esc(c[1])}</a></h3><p>{esc(c[2])}</p></div>' for c in CATEGORIES)
    main_home = f"""<section class="hero" style="margin:18px -16px 0;padding-left:16px;padding-right:16px;border-radius:12px">
<h1>Thiết bị điện công nghiệp Schneider Electric tại Thành Đạt Electric</h1>
<p>MCB Acti9, MCCB EasyPact, ACB MasterPact, contactor TeSys, biến tần Altivar, PLC Modicon chính hãng theo mã hãng. Gửi mã sản phẩm qua Zalo hoặc gọi {HOTLINE} để được tư vấn và báo giá.</p></section>
<h2>Danh mục sản phẩm Schneider</h2><div class="cat-grid">{cat_cards}</div>
<h2>Sản phẩm Schneider mới nhất</h2><div class="grid">{''.join(card(p) for p in products[:12])}</div>
<p><a href="/san-pham/">Xem tất cả sản phẩm Schneider</a></p>
<h2>Bài viết kỹ thuật điện công nghiệp</h2><div class="grid">{''.join(article_card(a) for a in articles[:8])}</div>"""
    urls.append(write_page("index.html", layout(
        "Thiết bị điện công nghiệp Schneider | Thành Đạt Electric",
        "Thiết bị điện Schneider Electric chính hãng theo mã: MCB, MCCB, ACB, contactor TeSys, biến tần Altivar, PLC Modicon. Hotline 0919931213.",
        SITE + "/", "", main_home)))

    # Listing sản phẩm
    urls.append(write_page("san-pham/index.html", layout(
        "Sản phẩm thiết bị điện Schneider | Thành Đạt Electric",
        "Danh sách thiết bị điện công nghiệp Schneider Electric theo mã hãng, giá liên hệ báo giá, hotline 0919931213.",
        SITE + "/san-pham/", "",
        f"<h1>Sản phẩm thiết bị điện Schneider</h1><p>Thiết bị điện công nghiệp Schneider Electric theo mã hãng, mới nhất lên đầu. Giá trống là liên hệ báo giá theo số lượng.</p><div class=\"grid\">{''.join(card(p) for p in products)}</div>",
        breadcrumb=[("Trang chủ","/"),("Sản phẩm","")])))

    # Danh mục
    for slug, name, desc in CATEGORIES:
        items = [p for p in products if p["Danh_muc"] == slug]
        grid = "".join(card(p) for p in items) or "<p>Danh mục đang cập nhật sản phẩm. Liên hệ 0919931213 để được tư vấn mã phù hợp.</p>"
        urls.append(write_page(f"danh-muc/{slug}/index.html", layout(
            f"{name} | Thành Đạt Electric", desc + " Hotline 0919931213.",
            f"{SITE}/danh-muc/{slug}/", "",
            f"<h1>{esc(name)}</h1><p>{esc(desc)}</p><div class=\"grid\">{grid}</div>",
            breadcrumb=[("Trang chủ","/"),("Sản phẩm","/san-pham/"),(name,"")])))

    # Sản phẩm
    for p in products:
        cat_name = CAT.get(p["Danh_muc"], ("", p["Danh_muc"], ""))[1]
        specs = [("Mã TDL", p["Ma_TDL"]), ("Mã hãng Schneider", p["Ma_hang"]),
                 ("Dòng sản phẩm", p["Dong_san_pham"]), ("Danh mục", cat_name)]
        for part in (p.get("Thong_so") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1); specs.append((k.strip(), v.strip()))
        specs.append(("Giá", p["Gia"] if p["Gia"] else "Liên hệ báo giá"))
        spec_rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in specs if v)
        faq_body, faq_schema = faq_html(p.get("FAQ"))
        related = [x for x in products if x["Slug"] != p["Slug"] and x["Danh_muc"] == p["Danh_muc"]]
        related += [x for x in products if x["Slug"] != p["Slug"] and x not in related]
        rel_articles = articles[:4]
        video = f'<div class="video"><iframe src="{esc(p["YouTube"])}" title="Video {esc(p["Ten_san_pham"])}" allowfullscreen></iframe></div>' if p.get("YouTube") else ""
        main_p = f"""<h1>{esc(p['Ten_san_pham'])}</h1>
<p>{esc(p['Mo_ta_ngan'])}</p>
<div class="product"><div class="pimg"><img src="/images/{esc(p['Anh_chinh'])}" alt="{esc(p['Alt'])}"></div>
<div><p class="price" style="font-size:24px">{esc(p['Gia']) if p['Gia'] else 'Liên hệ báo giá'}</p>
<p>Mã hãng Schneider <strong>{esc(p['Ma_hang'])}</strong> · Mã TDL {esc(p['Ma_TDL'])}. Gửi mã này qua Zalo hoặc gọi {HOTLINE} để nhận báo giá theo số lượng và kiểm tra tồn kho.</p>
<table class="spec">{spec_rows}</table>
<p class="meta">Thông số chi tiết kiểm tra datasheet chính hãng theo đúng mã {esc(p['Ma_hang'])} trước khi lắp đặt. Nguồn tham chiếu hãng: <a href="{esc(p['URL_nguon'])}" rel="nofollow noopener" target="_blank">Schneider Electric Việt Nam</a>.</p>
</div></div>{video}
<h2>Ứng dụng và lưu ý chọn {esc(p['Ma_hang'])}</h2>
<p>{esc(p['Ten_san_pham'])} thuộc nhóm <a href="/danh-muc/{p['Danh_muc']}/">{esc(cat_name)}</a> dùng trong tủ điện công nghiệp, tủ phân phối và tủ máy. Khi chọn cần đối chiếu dòng tải, điện áp, số cực hoặc điện áp điều khiển theo đúng mã hãng, đồng thời kiểm tra phụ kiện đi kèm và không gian lắp đặt trong tủ. Thành Đạt Electric tại Hà Đông, Hà Nội tư vấn theo mã hãng và giao hàng toàn quốc.</p>
{faq_body}
<h2>Sản phẩm Schneider liên quan</h2><div class="grid">{''.join(card(x) for x in related[:4])}</div>
<h2>Bài viết liên quan</h2><div class="grid">{''.join(article_card(a) for a in rel_articles)}</div>"""
        product_schema = {"@context":"https://schema.org","@type":"Product","name":p["Ten_san_pham"],
            "sku":p["Ma_TDL"],"mpn":p["Ma_hang"],"brand":{"@type":"Brand","name":"Schneider Electric"},
            "description":p["Mo_ta_ngan"],"image":f"{SITE}/images/{p['Anh_chinh']}"}
        schemas = [product_schema] + ([faq_schema] if faq_schema else [])
        urls.append(write_page(f"san-pham/{p['Slug']}/index.html", layout(
            p["SEO_title"], p["Meta_description"], f"{SITE}/san-pham/{p['Slug']}/", "",
            main_p, og_image=f"{SITE}/images/{p['Anh_chinh']}", schemas=schemas,
            breadcrumb=[("Trang chủ","/"),("Sản phẩm","/san-pham/"),(cat_name,f"/danh-muc/{p['Danh_muc']}/"),(p["Ma_hang"],"")])))

    # Bài viết listing
    urls.append(write_page("bai-viet/index.html", layout(
        "Bài viết kỹ thuật thiết bị điện Schneider | Thành Đạt Electric",
        "Hướng dẫn chọn MCB, MCCB, contactor, biến tần, PLC Schneider và an toàn tủ điện công nghiệp.",
        SITE + "/bai-viet/", "",
        f"<h1>Bài viết kỹ thuật điện công nghiệp</h1><p>Kiến thức chọn và lắp đặt thiết bị điện Schneider cho nhà xưởng, tủ điện và máy công nghiệp.</p><div class=\"grid\">{''.join(article_card(a) for a in articles)}</div>",
        breadcrumb=[("Trang chủ","/"),("Bài viết","")])))

    for i, a in enumerate(articles):
        faq_body, faq_schema = faq_html(a.get("FAQ"))
        hero = f'<img class="article-hero" src="/images/{esc(a["Anh_hero"])}" alt="{esc(a["Alt"])}">' if a.get("Anh_hero") else ""
        rel_p = products[i % max(len(products),1):][:4] if products else []
        if len(rel_p) < 4: rel_p = (rel_p + products)[:4]
        rel_a = [x for x in articles if x["Slug"] != a["Slug"]][:4]
        video = f'<div class="video"><iframe src="{esc(a["YouTube"])}" title="Video {esc(a["Tieu_de"])}" allowfullscreen></iframe></div>' if a.get("YouTube") else ""
        main_a = f"""<h1>{esc(a['Tieu_de'])}</h1><p class="meta">{esc(a['Danh_muc'])} · {esc(a['Ngay_dang'])} · Thành Đạt Electric</p>
<p>{esc(a['Mo_ta_ngan'])}</p>{hero}{a['Noi_dung']}{video}{faq_body}
<h2>Sản phẩm Schneider liên quan</h2><div class="grid">{''.join(card(x) for x in rel_p)}</div>
<h2>Bài viết liên quan</h2><div class="grid">{''.join(article_card(x) for x in rel_a)}</div>"""
        schemas = [{"@context":"https://schema.org","@type":"Article","headline":a["Tieu_de"],
                    "datePublished":a["Ngay_dang"],"author":{"@type":"Organization","name":BRAND}}]
        if faq_schema: schemas.append(faq_schema)
        urls.append(write_page(f"bai-viet/{a['Slug']}/index.html", layout(
            a["SEO_title"], a["Meta_description"], f"{SITE}/bai-viet/{a['Slug']}/", "",
            main_a, og_image=f"{SITE}/images/{a['Anh_hero']}" if a.get("Anh_hero") else "",
            schemas=schemas, breadcrumb=[("Trang chủ","/"),("Bài viết","/bai-viet/"),(a["Danh_muc"],"")])))

    # Liên hệ + 404
    urls.append(write_page("lien-he/index.html", layout(
        "Liên hệ Thành Đạt Electric | Thiết bị điện Schneider",
        "Liên hệ Thành Đạt Electric tư vấn thiết bị điện Schneider theo mã hãng, hotline/Zalo 0919931213, Hà Đông, Hà Nội, giao toàn quốc.",
        SITE + "/lien-he/", "",
        f"""<h1>Liên hệ Thành Đạt Electric</h1>
<p>Thành Đạt Electric tư vấn và báo giá thiết bị điện công nghiệp Schneider Electric theo mã hãng. Khách gửi mã sản phẩm, số lượng và yêu cầu phụ kiện qua Zalo hoặc gọi hotline <a href="tel:{HOTLINE}">{HOTLINE}</a>.</p>
<h2 id="chat-ai">Chat AI tư vấn</h2>
<p>Để được tư vấn nhanh, hãy nhắn Zalo kèm mã hãng Schneider, ảnh nhãn thiết bị cũ hoặc ảnh tủ điện hiện trạng. Kỹ thuật sẽ đối chiếu mã, điện áp, dòng điện và phụ kiện trước khi báo giá.</p>
<h2>Khu vực phục vụ</h2><p>Hà Đông, Hà Nội và giao hàng toàn quốc cho nhà xưởng, công trình, tủ điện và máy công nghiệp.</p>""",
        breadcrumb=[("Trang chủ","/"),("Liên hệ","")])))

    write_page("404.html", layout("Không tìm thấy trang | Thành Đạt Electric",
        "Trang không tồn tại. Xem sản phẩm thiết bị điện Schneider hoặc gọi 0919931213.",
        SITE + "/404.html", "",
        '<h1>Không tìm thấy trang</h1><p>Trang bạn tìm không tồn tại hoặc đã chuyển địa chỉ. <a href="/san-pham/">Xem sản phẩm Schneider</a> hoặc gọi 0919931213.</p>',
        breadcrumb=[("Trang chủ","/"),("404","")]))

    # Sitemap / robots / CNAME
    today = datetime.date.today().isoformat()
    seen, entries = set(), []
    for u in urls:
        if u in seen: continue
        seen.add(u)
        entries.append(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>")
    with open(os.path.join(BASE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + "\n".join(entries) + "\n</urlset>\n")
    with open(os.path.join(BASE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    with open(os.path.join(BASE, "CNAME"), "w", encoding="utf-8") as f:
        f.write("schneider.thanhdatelectric.com\n")
    print(f"Đã sinh {len(seen)} URL sitemap, {len(products)} sản phẩm, {len(articles)} bài.")

if __name__ == "__main__":
    main()
