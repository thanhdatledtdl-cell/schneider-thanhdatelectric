# Hướng dẫn vận hành web Schneider — Thành Đạt Electric

Web: https://schneider.thanhdatelectric.com (repo GitHub Pages riêng, Sheet database riêng, không trộn với web khác).

## Thanh chỉ làm 3 việc trên menu Sheet

Mở Google Sheet của web, menu **Đẩy web Schneider** ở thanh menu trên cùng:

1. **1. Kiểm tra dữ liệu** — báo lỗi thiếu mã hãng, thiếu ảnh, trùng slug. Sửa hết lỗi mới đẩy.
2. **2. Đẩy web lên GitHub** — tự kiểm tra lại, đẩy `data.json` + `sitemap.xml` lên repo, ghi tab LOG. GitHub Pages cập nhật sau ít phút.
3. **3. Xuất sitemap** — đếm URL sitemap trước khi đẩy.

Thanh không cần vào GitHub, không cần sửa code.

## Thêm sản phẩm / bài viết

- Thêm dòng vào tab `SAN_PHAM` / `BAI_VIET`, giữ đúng cột. `Trang_thai = Dang` mới hiện trên web.
- Giá để trống sẽ hiện **Liên hệ báo giá**. Không ghi giá đối thủ.
- Ảnh: file WebP đã nướng dải Thành Đạt Electric + hotline, ghi tên file vào `Anh_chinh`, ghi kho ảnh vào tab `Kho_Anh`.
- Sau khi thêm/sửa: bấm Kiểm tra dữ liệu → Đẩy web lên GitHub.

## Cài đặt một lần (người kỹ thuật làm, Thanh chỉ đăng nhập khi được hỏi)

1. Tạo repo GitHub Pages cho web, bật Pages từ nhánh `main`, đặt Custom domain `schneider.thanhdatelectric.com`.
2. Cloudflare: tạo bản ghi CNAME `schneider` → `<tai-khoan-github>.github.io`, để **DNS only (mây xám)**.
3. Sheet: tạo các tab `SAN_PHAM`, `BAI_VIET`, `DANH_MUC`, `Kho_Anh`, `CONFIG`, `LOG` và nhập dữ liệu từ thư mục `data/*.csv`.
4. Tab `CONFIG` (cột `khoa`, `gia_tri`): `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_BRANCH=main`.
5. Apps Script: dán `apps-script/Code.gs`, vào Project Settings → Script Properties thêm `GITHUB_TOKEN` (token chỉ cấp quyền Contents cho đúng repo này). **Không dán token vào Sheet hay code.**
6. Chạy menu Kiểm tra dữ liệu một lần, cấp quyền khi Google hỏi.
7. Đẩy toàn bộ source tĩnh (HTML, `images/`, `sitemap.xml`, `robots.txt`, `CNAME`) lên repo; kiểm tra trang live, rồi thêm Search Console + gửi sitemap.

## Sinh lại web tĩnh từ dữ liệu (kỹ thuật)

```bash
python3 tools/make_articles.py   # khi cần sinh lại 50 bài mẫu
python3 generate.py              # sinh HTML + sitemap.xml + robots.txt + CNAME
python3 tools/check_site.py      # quét sitemap local, H1, alt, CTA, link hỏng
```

## Quy tắc không đổi

- Hotline duy nhất 0986474671; đúng một bộ CTA Nhắn Zalo / Gọi ngay / Chat AI.
- Không bịa SKU, giá, thông số, bảo hành, chứng nhận. Thông số lấy từ trang hãng se.com/vn/vi hoặc datasheet đúng mã.
- Ảnh chỉ dùng ảnh hãng đã kiểm từng link, không logo/watermark shop khác; nướng dải thương hiệu Thành Đạt Electric trước khi đăng.
- Repo workflow quá 40 ngày chưa commit thì commit giữ nhịp trước mốc 60 ngày.
