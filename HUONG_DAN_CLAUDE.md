# Hướng dẫn cho Claude: làm bản tin tối mỗi ngày

Thư mục làm việc: thư mục chứa file này.

## Các bước

1. Chạy `python lay_tin.py` để lấy tin 30 giờ gần nhất. Kết quả: `du_lieu/tin_tho_<ngày>.json`
   (ngày theo giờ Việt Nam, dạng YYYY-MM-DD). Nếu có dòng `[!]` báo lỗi nguồn, vẫn tiếp tục với các nguồn còn lại.
2. Chạy `python lay_van_ban.py` để lấy danh sách thông tư, nghị định, quyết định và dự thảo **mới** của Bộ GD-ĐT
   (từ moet.gov.vn, chưa từng đưa vào bản tin). Kết quả: `du_lieu/van_ban_<ngày>.json`. Xem mục "Văn bản mới" bên dưới.
3. Đọc file `tin_tho_<ngày>.json`. Chọn **tổng cộng 10–15 tin nổi bật nhất**, chia cho 5 lĩnh vực
   "Giáo dục", "Công nghệ & AI", "Tài chính & Đầu tư", "Sức khỏe", "Khoa học"
   (mỗi lĩnh vực 2–3 tin; lĩnh vực nào hôm đó không có tin đáng chú ý thì có thể ít hơn).
4. Ghi file `du_lieu/ban_tin_<ngày>.json` theo đúng mẫu ở dưới (UTF-8).
5. Chạy `python tao_ban_tin.py` để tạo `BAN_TIN_MOI_NHAT.html` và bản lưu trong `ban_tin/`.
   Script này cũng tự ghi nhớ các văn bản đã đưa (để hôm sau không lặp lại).
6. Mở bản tin cho người dùng xem: PowerShell `Start-Process BAN_TIN_MOI_NHAT.html`.
7. Đẩy bản tin lên GitHub (repo riêng tư `hiendtviethan-png/ban-tin-noi-bat-moi-ngay`, nhánh `main`):
   ```powershell
   git pull --rebase --autostash
   git add -A
   git commit -m "Bản tin <ngày>"
   git push
   ```
   `.gitignore` đã loại PDF/ảnh văn bản và dữ liệu thô, nên chỉ bản tin HTML, file tóm tắt JSON và
   `van_ban_da_dua.json` được đẩy lên. Nếu không có gì thay đổi thì bỏ qua commit. Nếu `pull`/`push` lỗi
   (mất mạng, xung đột, hết đăng nhập), **không** dùng `--force` hay xóa lịch sử — chỉ báo lỗi trong câu trả lời.
8. Trả lời ngắn gọn trong chat: câu "điểm chính hôm nay", các văn bản mới (nếu có) và danh sách tiêu đề đã chọn.

## Văn bản mới của Bộ GD-ĐT

Nếu `van_ban_<ngày>.json` có văn bản:

1. Chọn **tối đa 4 văn bản quan trọng nhất** để tóm tắt kỹ. Ưu tiên văn bản ảnh hưởng trực tiếp đến giáo viên,
   học sinh phổ thông, mầm non: chương trình GDPT, thi cử – tuyển sinh, chế độ làm việc/lương/định mức giáo viên,
   đánh giá học sinh, sách giáo khoa, chuyển đổi số. Dự thảo quan trọng (ví dụ quy chế thi) cũng nên chọn — ghi rõ là
   dự thảo, chưa có hiệu lực, và hạn góp ý.
2. Chạy `python lay_van_ban.py --doc <link1> <link2> ...` (link trang văn bản) để tải PDF gốc. Sau đó đọc nội dung:
   - nếu có `file_noi_dung` → đọc file chữ đó;
   - nếu có `anh_trang` (PDF bản scan) → dùng công cụ Read để xem từng ảnh `trang_1.jpg`, `trang_2.jpg`...
     (thường trang 1–4 đã có phạm vi, đối tượng áp dụng và các điều chính).
   - Có thể tìm thêm trong `tin_tho_<ngày>.json` bài báo nói về văn bản đó (theo số hiệu hoặc chủ đề) để đưa vào `bai_bao`.
3. Tóm tắt cho **gần gũi, dễ hiểu**, như đang giải thích cho đồng nghiệp: câu ngắn, tránh văn phong pháp lý,
   giải thích thuật ngữ khó. Chỉ viết điều có trong văn bản/bài báo, **không suy diễn**; nếu chỉ đọc được vài trang đầu
   thì tóm tắt phần đã đọc và không khẳng định những điều chưa thấy.
4. Các văn bản còn lại (không tóm tắt kỹ) đưa vào `van_ban_khac` chỉ với tên và link, để thầy cô biết mà tự xem.
   Văn bản ít liên quan (ví dụ sáp nhập một trường cao đẳng cụ thể) có thể bỏ qua.

## Tiêu chí chọn tin "nổi bật"

Người đọc là giáo viên/cán bộ quản lý giáo dục, quan tâm đến AI và chuyển đổi số trong dạy học,
đồng thời theo dõi tài chính cá nhân, sức khỏe và khoa học. Ưu tiên theo từng lĩnh vực:

- **Giáo dục:** chính sách, quy định, chỉ đạo mới của Bộ GD-ĐT / Chính phủ (thi cử, tuyển sinh, chương trình,
  chế độ giáo viên); AI, năng lực số, chuyển đổi số trường học.
- **Công nghệ & AI:** tin AI / công nghệ lớn có tác động rộng (mô hình mới, quy định về AI, an ninh mạng, xu hướng).
- **Tài chính & Đầu tư:** diễn biến chứng khoán (VN-Index), giá vàng, lãi suất ngân hàng, tỷ giá, chính sách tiền tệ,
  thuế, bất động sản; thay đổi ảnh hưởng tới tài chính cá nhân/hộ gia đình. Chỉ thuật lại tin, **không khuyên
  mua/bán hay đầu tư vào đâu**.
- **Sức khỏe:** cảnh báo dịch bệnh, khuyến cáo của Bộ Y tế, chính sách BHYT, nghiên cứu y học có bằng chứng rõ.
  Tránh bài mẹo dân gian, "thực phẩm thần kỳ", quảng cáo thuốc/thực phẩm chức năng.
- **Khoa học:** phát hiện, nghiên cứu, giải thưởng khoa học, vũ trụ, môi trường — ưu tiên tin có thể dùng làm
  ví dụ khơi gợi hứng thú cho học sinh.
- Sự kiện được **nhiều báo cùng đưa** → càng quan trọng. Gộp các bài trùng chủ đề thành một tin, chọn bài đầy đủ nhất.
  Một tin chỉ thuộc **một** lĩnh vực (chọn lĩnh vực phù hợp nhất, kể cả khi báo xếp ở mục khác).

Bỏ qua: câu đố/trắc nghiệm vui, bài quảng cáo/PR doanh nghiệp, tin đánh giá sản phẩm/giá điện thoại,
tin quân sự thuần túy, tin vụ việc lẻ tẻ không có ý nghĩa chung.

## Viết tóm tắt

- `tom_tat`: 2–3 câu tiếng Việt, nêu rõ ai – làm gì – khi nào – con số chính. Chỉ dựa vào tiêu đề và mô tả trong
  dữ liệu (có thể mở bài gốc để đọc thêm nếu cần), **không bịa chi tiết**.
- `vi_sao`: 1 câu vì sao tin này đáng chú ý với người đọc (tác động tới dạy học, học sinh, tài chính cá nhân,
  sức khỏe gia đình...). Với tin tài chính, không viết lời khuyên đầu tư.
- `diem_chinh`: 1–2 câu tóm gọn bức tranh chung của ngày.
- `nguon_khac` (link trích dẫn thêm): nếu cùng sự kiện được báo khác đưa, liệt kê các bài đó (báo, tiêu đề, link) —
  lấy đúng link trong `tin_tho_<ngày>.json`, không tự tạo link.

## Mẫu `du_lieu/ban_tin_<ngày>.json`

```json
{
  "ngay": "2026-12-12",
  "diem_chinh": "…",
  "van_ban": [
    {
      "loai": "Thông tư",
      "so_hieu": "99/2026/TT-BGDĐT",
      "ten": "Quy định chế độ làm việc đối với giáo viên phổ thông, dự bị đại học",
      "ngay": "30/11/2026",
      "hieu_luc": "…",
      "het_han_gop_y": "",
      "link": "https://moet.gov.vn/van-ban/…",
      "link_pdf": "https://moet.gov.vn/upload/….pdf",
      "ap_dung_cho": "Giáo viên trường phổ thông, trường dự bị đại học…",
      "diem_moi": ["Ý chính 1, viết dễ hiểu", "Ý chính 2", "Ý chính 3"],
      "luu_y": "Một câu: thầy cô cần làm/để ý điều gì.",
      "bai_bao": [{"bao": "VnExpress", "tieu_de": "…", "link": "https://…"}]
    }
  ],
  "van_ban_khac": [
    {"so_hieu": "103/2026/TT-BGDĐT", "ten": "…", "link": "https://moet.gov.vn/…", "ghi_chu": "ban hành 30/11/2026"}
  ],
  "tin": [
    {
      "linh_vuc": "Giáo dục",
      "tieu_de": "…",
      "bao": "VnExpress",
      "ngay": "2026-12-11 18:47",
      "link": "https://…",
      "tom_tat": "…",
      "vi_sao": "…",
      "nguon_khac": [{"bao": "Thanh Niên", "tieu_de": "…", "link": "https://…"}]
    }
  ]
}
```

- `linh_vuc` phải đúng một trong các giá trị: `"Giáo dục"`, `"Công nghệ & AI"`, `"Tài chính & Đầu tư"`,
  `"Sức khỏe"`, `"Khoa học"`.
- Các trường `ngay`, `link`, `link_pdf`, `so_hieu`, `het_han_gop_y` của văn bản: chép đúng từ `van_ban_<ngày>.json`.
- `van_ban`, `van_ban_khac`, `nguon_khac`, `bai_bao`, `hieu_luc` có thể để trống / bỏ đi nếu không có.
