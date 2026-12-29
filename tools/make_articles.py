#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh 50 bài viết SEO/AEO/GEO thiết bị điện công nghiệp Schneider.
Nội dung hướng dẫn chọn/lắp đặt an toàn, không bịa thông số/giá/chứng nhận:
mọi thông số cụ thể đều dẫn người đọc kiểm tra datasheet đúng mã hãng.
"""
import csv, json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (slug, tiêu đề, danh mục bài, slug danh mục sản phẩm liên quan, trọng tâm)
TOPICS = [
 ("cach-chon-mcb-schneider-cho-tu-dien-cong-nghiep","Cách chọn MCB Schneider cho tủ điện công nghiệp đúng dòng và số cực","MCB","mcb","chọn dòng định mức, số cực và đường cong cắt theo tải"),
 ("mcb-acti9-ic60-va-easy9-khac-nhau-the-nao","MCB Acti9 iC60 và Easy9 khác nhau thế nào, nên dùng dòng nào","MCB","mcb","phân biệt hai dòng MCB phổ biến của Schneider"),
 ("duong-cong-cat-b-c-d-cua-mcb-la-gi","Đường cong cắt B, C, D của MCB là gì và chọn cho tải nào","MCB","mcb","ý nghĩa đường cong cắt với tải chiếu sáng, động cơ và máy biến áp"),
 ("chon-mcb-1p-2p-3p-4p-theo-he-thong-dien","Chọn MCB 1P, 2P, 3P, 4P theo hệ thống điện một pha và ba pha","MCB","mcb","số cực theo sơ đồ nối đất và yêu cầu cách ly"),
 ("rccb-va-rcbo-khac-nhau-the-nao","RCCB và RCBO khác nhau thế nào trong bảo vệ chống rò điện","Chống rò","rccb-rcbo","phân biệt chức năng chống rò và bảo vệ quá dòng"),
 ("chon-dong-ro-30ma-100ma-300ma","Chọn dòng rò 30mA, 100mA, 300mA cho từng vị trí trong tủ điện","Chống rò","rccb-rcbo","ngưỡng dòng rò cho bảo vệ người và bảo vệ cháy"),
 ("vi-sao-rccb-nhay-khi-khong-co-su-co","Vì sao RCCB/RCBO nhảy khi chưa thấy sự cố và cách kiểm tra","Chống rò","rccb-rcbo","dòng rò tích lũy, ẩm và cách ly từng nhánh để tìm lỗi"),
 ("cach-chon-mccb-easypact-cho-nha-xuong","Cách chọn MCCB EasyPact cho nhà xưởng theo dòng tải tổng","MCCB","mccb","chọn frame, dòng chỉnh và khả năng cắt cho tủ tổng"),
 ("mccb-ezc-va-cvs-khac-nhau-the-nao","MCCB EasyPact EZC và CVS khác nhau thế nào","MCCB","mccb","cài đặt cố định so với chỉnh được"),
 ("kha-nang-cat-icu-ics-cua-mccb-la-gi","Khả năng cắt Icu, Ics của MCCB là gì, đọc thông số thế nào","MCCB","mccb","đọc Icu/Ics và đối chiếu dòng ngắn mạch tại điểm lắp"),
 ("chon-mccb-3p-hay-4p-cho-tu-tong","Chọn MCCB 3P hay 4P cho tủ tổng ba pha có trung tính","MCCB","mccb","cắt trung tính và các hệ nối đất"),
 ("acb-masterpact-dung-khi-nao","ACB MasterPact dùng khi nào thay cho MCCB dòng lớn","ACB","acb","ngưỡng dòng và yêu cầu bảo vệ chọn lọc của tủ MSB"),
 ("acb-easypact-mvs-cho-tu-msb","ACB EasyPact MVS cho tủ MSB: điểm cần kiểm tra trước khi đặt","ACB","acb","frame, trip unit, phụ kiện và không gian tủ"),
 ("bao-ve-chon-loc-giua-acb-mccb-mcb","Bảo vệ chọn lọc giữa ACB, MCCB và MCB trong nhà xưởng","An toàn điện","acb","phối hợp cấp bảo vệ để sự cố nhánh không cắt tủ tổng"),
 ("cach-chon-contactor-tesys-theo-cong-suat-dong-co","Cách chọn contactor TeSys theo công suất và dòng động cơ","Contactor","contactor","dòng AC-3, điện áp cuộn hút và tiếp điểm phụ"),
 ("contactor-lc1d-va-lc1e-khac-nhau","Contactor TeSys LC1D và LC1E khác nhau thế nào","Contactor","contactor","phân khúc và ứng dụng của hai dòng contactor"),
 ("dien-ap-cuon-hut-contactor-24v-220v-380v","Điện áp cuộn hút contactor 24V, 220V, 380V: chọn sao cho đúng mạch điều khiển","Contactor","contactor","mạch điều khiển và hậu quả cấp sai điện áp cuộn hút"),
 ("vi-sao-contactor-keu-re-rung-tiep-diem","Vì sao contactor kêu rè, rung tiếp điểm và cách xử lý","Contactor","contactor","điện áp hút thấp, bụi bẩn và lò xo yếu"),
 ("ro-le-nhiet-lrd-chinh-dong-the-nao","Rơ-le nhiệt LRD chỉnh dòng thế nào để bảo vệ động cơ","Bảo vệ động cơ","bao-ve-dong-co","chỉnh dòng theo dòng định mức ghi trên nhãn động cơ"),
 ("cb-bao-ve-dong-co-gv2-gv3-dung-khi-nao","CB bảo vệ động cơ GV2, GV3 dùng khi nào thay bộ MCB + rơ-le nhiệt","Bảo vệ động cơ","bao-ve-dong-co","bảo vệ ngắn mạch và quá tải trong một thiết bị"),
 ("khoi-dong-dong-co-sao-tam-giac-can-gi","Khởi động động cơ sao - tam giác cần những thiết bị gì","Bảo vệ động cơ","contactor","ba contactor, rơ-le thời gian và liên động"),
 ("nut-nhan-harmony-xb4-xb5-chon-the-nao","Nút nhấn Harmony XB4 và XB5 chọn thế nào cho tủ điều khiển","Điều khiển","nut-nhan-den-bao","vật liệu đầu nút, tiếp điểm và môi trường lắp"),
 ("den-bao-harmony-24v-220v-luu-y","Đèn báo Harmony 24V và 220V: lưu ý khi đấu vào tủ điện","Điều khiển","nut-nhan-den-bao","điện áp đèn báo và màu sắc theo trạng thái máy"),
 ("nut-dung-khan-cap-trong-tu-dien","Nút dừng khẩn cấp trong tủ điện: vị trí, tiếp điểm và kiểm tra định kỳ","An toàn điện","nut-nhan-den-bao","mạch dừng khẩn cấp và thói quen kiểm tra"),
 ("cam-bien-tiem-can-xs-chon-loai-nao","Cảm biến tiệm cận Schneider XS chọn loại nào cho máy công nghiệp","Cảm biến","cam-bien","cảm ứng kim loại, khoảng cách phát hiện và ngõ ra PNP/NPN"),
 ("cam-bien-quang-xu-ung-dung-trong-bang-tai","Cảm biến quang XU ứng dụng trong băng tải và đóng gói","Cảm biến","cam-bien","thu phát, phản xạ gương và khuếch tán"),
 ("pnp-va-npn-trong-cam-bien-khac-nhau","PNP và NPN trong cảm biến khác nhau thế nào khi đấu PLC","Cảm biến","cam-bien","cách đấu ngõ ra cảm biến vào ngõ vào PLC"),
 ("cach-chon-bien-tan-altivar-theo-dong-co","Cách chọn biến tần Altivar theo công suất và dòng động cơ","Biến tần","bien-tan","công suất, điện áp nguồn và chế độ tải nặng/nhẹ"),
 ("bien-tan-atv12-atv310-atv320-khac-nhau","Biến tần ATV12, ATV310, ATV320 khác nhau thế nào","Biến tần","bien-tan","phân khúc ứng dụng của ba dòng Altivar"),
 ("bien-tan-cho-bom-quat-tiet-kiem-dien","Biến tần cho bơm, quạt: vì sao tiết kiệm điện và cần lưu ý gì","Biến tần","bien-tan","tải mô-men biến thiên và điều khiển PID áp suất"),
 ("lap-dat-bien-tan-trong-tu-dien-luu-y-nhiet","Lắp đặt biến tần trong tủ điện: lưu ý tản nhiệt và khoảng cách","Biến tần","bien-tan","thông gió tủ, quạt lọc và bố trí thiết bị phát nhiệt"),
 ("loi-bien-tan-thuong-gap-va-cach-kiem-tra","Lỗi biến tần thường gặp và trình tự kiểm tra an toàn","Biến tần","bien-tan","quá dòng, quá áp, quá nhiệt và kiểm tra cách ly"),
 ("cap-nguon-va-day-dong-luc-cho-bien-tan","Cấp nguồn và chọn dây động lực cho biến tần đúng kỹ thuật","Biến tần","bien-tan","CB đầu vào, tiết diện dây và nối đất"),
 ("khoi-dong-mem-altistart-dung-khi-nao","Khởi động mềm Altistart dùng khi nào thay sao - tam giác","Khởi động mềm","khoi-dong-mem","giảm dòng khởi động và sốc cơ khí cho bơm, quạt, máy nén"),
 ("bien-tan-hay-khoi-dong-mem-cho-dong-co","Biến tần hay khởi động mềm cho động cơ: chọn theo nhu cầu thật","Khởi động mềm","khoi-dong-mem","điều tốc so với chỉ khởi động êm"),
 ("plc-modicon-m221-m241-cho-may-nho","PLC Modicon M221, M241 cho máy nhỏ và tủ điều khiển","PLC HMI","plc-hmi","số I/O, truyền thông và khả năng mở rộng"),
 ("chon-plc-theo-so-ngo-vao-ngo-ra","Chọn PLC theo số ngõ vào, ngõ ra và dự phòng mở rộng","PLC HMI","plc-hmi","đếm I/O, dự phòng và module mở rộng"),
 ("hmi-harmony-ket-noi-plc-modicon","HMI Harmony kết nối PLC Modicon: những điểm cần chuẩn bị","PLC HMI","plc-hmi","cổng truyền thông, cáp và địa chỉ thiết bị"),
 ("nguon-24vdc-cho-tu-dieu-khien","Nguồn 24VDC cho tủ điều khiển: tính tải và chọn dự phòng","Nguồn ATS","nguon-ats","tổng dòng PLC, cảm biến, rơ-le và dự phòng"),
 ("ats-chuyen-nguon-tu-dong-cho-nha-xuong","ATS chuyển nguồn tự động cho nhà xưởng: nguyên lý và lưu ý","Nguồn ATS","nguon-ats","liên động hai nguồn và thời gian chuyển"),
 ("tu-dien-cong-nghiep-gom-nhung-thiet-bi-gi","Tủ điện công nghiệp gồm những thiết bị gì: sơ đồ tổng quan","Tủ điện","mccb","CB tổng, nhánh, điều khiển, đo lường và phụ kiện"),
 ("tu-msb-tu-phan-phoi-tu-dong-luc-phan-biet","Tủ MSB, tủ phân phối, tủ động lực phân biệt thế nào","Tủ điện","acb","vai trò từng cấp tủ trong nhà xưởng"),
 ("thanh-cai-dong-va-day-cap-trong-tu-dien","Thanh cái đồng và dây cáp trong tủ điện: điểm kiểm tra khi nghiệm thu","Tủ điện","mccb","tiết diện, siết lực, co nhiệt và khoảng cách an toàn"),
 ("noi-dat-tu-dien-cong-nghiep-dung-cach","Nối đất tủ điện công nghiệp đúng cách và đo kiểm tra","An toàn điện","mcb","hệ thống nối đất, dây PE và liên kết đẳng thế"),
 ("chong-set-lan-truyen-spd-trong-tu-dien","Chống sét lan truyền SPD trong tủ điện: vị trí lắp và phối hợp","An toàn điện","mcb","SPD cấp 1, cấp 2 và dây nối đất ngắn nhất"),
 ("kiem-tra-tu-dien-dinh-ky-theo-checklist","Kiểm tra tủ điện định kỳ theo checklist cho nhà xưởng","An toàn điện","mccb","nhiệt độ, tiếng kêu, bụi, siết ốc và ghi nhật ký"),
 ("doc-nhan-dong-co-truoc-khi-chon-thiet-bi","Đọc nhãn động cơ trước khi chọn contactor, rơ-le nhiệt, biến tần","Bảo vệ động cơ","bao-ve-dong-co","công suất, dòng, điện áp, tốc độ và hệ số công suất trên nhãn"),
 ("siet-luc-dau-cot-thiet-bi-dien","Siết lực đầu cốt thiết bị điện: vì sao lỏng ốc gây cháy tủ","An toàn điện","contactor","mô-men siết, vòng đệm và kiểm tra sau thời gian vận hành"),
 ("mua-thiet-bi-dien-schneider-chinh-hang-can-gi","Mua thiết bị điện Schneider chính hãng cần kiểm tra những gì","Tư vấn","mcb","mã hãng, nhãn, datasheet và báo giá theo đúng mã"),
 ("bao-gia-thiet-bi-dien-theo-ma-hang","Báo giá thiết bị điện theo mã hãng: gửi thông tin gì để báo nhanh","Tư vấn","mccb","mã hãng, số lượng, điện áp cuộn hút và yêu cầu phụ kiện"),
]

CAT_LINK = {
 "mcb":"MCB Schneider","rccb-rcbo":"RCCB/RCBO Schneider","mccb":"MCCB Schneider",
 "acb":"ACB Schneider","contactor":"Contactor TeSys","bao-ve-dong-co":"Bảo vệ động cơ",
 "nut-nhan-den-bao":"Nút nhấn, đèn báo Harmony","cam-bien":"Cảm biến Schneider",
 "bien-tan":"Biến tần Altivar","khoi-dong-mem":"Khởi động mềm Altistart",
 "plc-hmi":"PLC Modicon, HMI Harmony","nguon-ats":"Nguồn 24V, ATS Schneider",
}

def body(title, focus, cat_slug):
    link = f'<a href="/danh-muc/{cat_slug}/">{CAT_LINK[cat_slug]}</a>'
    return f"""<p>{title} là câu hỏi Thành Đạt Electric nhận được thường xuyên khi khách chuẩn bị tủ điện nhà xưởng, tủ máy hoặc cải tạo hệ thống cũ. Trọng tâm của bài này là {focus}. Nguyên tắc xuyên suốt: chọn thiết bị theo tải thật, điện áp thật và điều kiện lắp đặt thật, đối chiếu mã hãng trên datasheet của Schneider Electric trước khi đặt hàng, không chọn theo cảm tính hay theo giá rẻ nhất.</p>
<h2>Nguyên tắc chọn đúng ngay từ đầu</h2>
<p>Trước hết cần xác định rõ tải: dòng định mức, điện áp, số pha, tính chất tải là điện trở, động cơ hay tải điện tử. Tiếp theo là vị trí lắp trong hệ thống: tủ tổng, tủ phân phối hay tủ máy, vì cùng một dòng điện nhưng yêu cầu khả năng cắt, chọn lọc bảo vệ và phụ kiện ở mỗi cấp lại khác nhau. Cuối cùng là môi trường: nhiệt độ trong tủ, bụi, độ ẩm và không gian lắp đặt đều ảnh hưởng tuổi thọ thiết bị. Khi đã rõ ba yếu tố này, việc chọn mã trong nhóm {link} sẽ chính xác và tránh phải đổi trả.</p>
<h2>Những lỗi thường gặp</h2>
<p>Lỗi phổ biến nhất là chọn thiết bị lớn hơn nhiều so với tải vì nghĩ “dư cho chắc”, khiến bảo vệ quá tải mất tác dụng. Lỗi thứ hai là chỉ nhìn dòng điện mà bỏ qua điện áp điều khiển, số cực, tiếp điểm phụ hoặc khả năng cắt ngắn mạch tại điểm lắp. Lỗi thứ ba là đấu nối, siết ốc không đúng lực, dây nhỏ hơn yêu cầu, làm đầu cốt nóng dần và cháy tủ sau một thời gian vận hành. Những lỗi này không lộ ra ngay khi đóng điện mà tích lũy theo tháng, vì vậy khâu kiểm tra trước khi bàn giao quan trọng không kém khâu chọn thiết bị.</p>
<h2>Trình tự kiểm tra trước khi đặt hàng</h2>
<p>Hãy ghi lại mã hãng đầy đủ, không ghi tắt; kiểm tra điện áp và dòng điện ghi trên nhãn thiết bị hoặc datasheet đúng mã; xác nhận phụ kiện đi kèm như tiếp điểm phụ, cuộn cắt, tay quay, mặt nạ tủ có cần đặt riêng hay không. Nếu thay thế thiết bị cũ, chụp rõ nhãn máy và tủ điện hiện trạng gửi kèm để đối chiếu kích thước, cách gá lắp và sơ đồ đấu. Với các hạng mục liên quan an toàn như chống rò, nối đất, chống sét lan truyền, nên để kỹ thuật điện có kinh nghiệm kiểm tra tại hiện trường thay vì tự ý thay đổi ngưỡng bảo vệ.</p>
<h2>Kết luận</h2>
<p>Chọn đúng thiết bị Schneider cho {focus} giúp tủ điện vận hành ổn định, bảo vệ đúng khi có sự cố và dễ bảo trì về sau. Thành Đạt Electric tư vấn theo mã hãng, báo giá khi khách gửi đủ mã và số lượng; thông số chi tiết của từng mã vui lòng kiểm tra datasheet chính hãng hoặc liên hệ hotline 0919931213 để được đối chiếu trước khi đặt.</p>"""

def faq(title, focus):
    return [
      {"q": f"{title.split(':')[0]} cần thông tin gì trước khi chọn?",
       "a": "Cần dòng tải, điện áp, số pha, vị trí lắp trong tủ và môi trường vận hành. Có đủ các thông tin này mới đối chiếu đúng mã hãng trên datasheet Schneider."},
      {"q": "Có nên chọn thiết bị lớn hơn tải cho dư không?",
       "a": "Không nên dư quá nhiều. Thiết bị bảo vệ chọn lớn hơn tải sẽ giảm hiệu quả bảo vệ quá tải; hãy chọn theo dòng định mức và hướng dẫn của hãng."},
      {"q": "Giá thiết bị Schneider tại Thành Đạt Electric thế nào?",
       "a": "Giá báo theo đúng mã hãng và số lượng tại thời điểm đặt. Khách gửi mã đầy đủ qua Zalo hoặc gọi 0919931213 để nhận báo giá."},
      {"q": "Thông số chi tiết xem ở đâu để chắc chắn đúng mã?",
       "a": "Xem datasheet chính hãng của Schneider Electric theo đúng mã sản phẩm, hoặc gửi mã cho Thành Đạt Electric đối chiếu giúp trước khi đặt."},
    ]

def main():
    rows = []
    start = datetime.date(2026, 12, 29)
    for i, (slug, title, cat, cat_slug, focus) in enumerate(TOPICS):
        date = start - datetime.timedelta(days=i)
        rows.append({
            "Slug": slug, "Tieu_de": title, "Danh_muc": cat,
            "Mo_ta_ngan": f"{title}: nguyên tắc chọn, lỗi thường gặp và trình tự kiểm tra trước khi đặt hàng, tư vấn bởi Thành Đạt Electric, hotline 0919931213.",
            "Noi_dung": body(title, focus, cat_slug),
            "Anh_hero": "", "Alt": f"Hình minh họa {title.lower()}",
            "YouTube": "", "Trang_thai": "Dang", "Ngay_dang": date.isoformat(),
            "SEO_title": f"{title} | Thành Đạt Electric",
            "Meta_description": f"{title}. Hướng dẫn thực tế cho tủ điện công nghiệp, chọn đúng mã Schneider, tránh lỗi thường gặp. Liên hệ 0919931213.",
            "FAQ": json.dumps(faq(title, focus), ensure_ascii=False),
        })
    path = os.path.join(BASE, "data", "bai_viet.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} bài -> {path}")

if __name__ == "__main__":
    main()
