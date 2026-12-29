# Schneider — Thành Đạt Electric (schneider.thanhdatelectric.com)

Source repo-ready cho website tĩnh thiết bị điện công nghiệp Schneider Electric,
chuẩn ChipLED V3. Chưa deploy: chờ tạo GitHub repo + Cloudflare R2/DNS + Sheet
trên tài khoản thanhdatledtdl@gmail.com.

## Cấu trúc

- `generate.py` — generator Python thuần, đọc `data/*.csv`, sinh HTML tĩnh,
  `sitemap.xml`, `robots.txt`, `CNAME`, `404.html`.
- `data/san_pham.csv`, `data/bai_viet.csv`, `data/danh_muc.csv`, `data/kho_anh.csv`
  — dữ liệu import vào Sheet (tab SAN_PHAM/BAI_VIET/DANH_MUC/Kho_Anh).
- `images/` — ảnh WebP 900x900 dưới 200KB, đã nướng dải Thành Đạt Electric + 0919931213.
- `research/*.json` — SKU đã mở kiểm chứng trên https://www.se.com/vn/vi/product/<SKU>/
  kèm URL nguồn; `research/image-manifest.csv` — nguồn và trạng thái kiểm từng ảnh.
- `apps-script/Code.gs` — menu đẩy tay trong Sheet (Kiểm tra dữ liệu / Đẩy web
  lên GitHub / Xuất sitemap), token trong Script Properties.
- `HUONG-DAN.md` — hướng dẫn vận hành cho Thanh và bước cài đặt một lần.
- `tools/` — make_articles.py (50 bài), fetch_images.py (ảnh), build_products.py
  (CSV sản phẩm), check_site.py (quét sitemap local lỗi 0).

## Chạy lại

```bash
python3 tools/make_articles.py
python3 tools/fetch_images.py
python3 tools/build_products.py
python3 generate.py
python3 tools/check_site.py
```

## Lưu ý ảnh

Trang hãng se.com chặn tải trực tiếp (403) và không lộ link ảnh sản phẩm trong
bản trích xuất; API catalog Schneider cần OAuth đối tác. Ảnh đợt đầu là ảnh
studio sạch đúng mã, không logo/watermark shop, đã kiểm từng ảnh và ghi nguồn
trong manifest. Khi có quyền API đối tác hoặc kho ảnh hãng, thay ảnh theo
manifest rồi chạy lại build + generate, URL sản phẩm giữ nguyên.
Đường dẫn R2 trong kho_anh.csv là dự kiến `kho-anh-tdl/schneider-thanhdatelectric/<file>`,
chưa có domain R2 thật.
