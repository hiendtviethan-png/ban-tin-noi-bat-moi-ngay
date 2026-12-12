# Bản tin nổi bật mỗi ngày

Công cụ tạo bản tin tối (tiếng Việt) cho giáo viên. Mỗi bản tin gồm:

- **Văn bản mới của Bộ GD-ĐT**: thông tư, nghị định, dự thảo lấy từ [moet.gov.vn](https://moet.gov.vn/van-ban),
  có tóm tắt gần gũi, dễ hiểu (áp dụng cho ai, điểm chính, thầy cô cần lưu ý).
- **10–15 tin nổi bật** thuộc 5 lĩnh vực: Giáo dục, Công nghệ & AI, Tài chính & Đầu tư, Sức khỏe, Khoa học.
  Tin lấy từ RSS của VnExpress, Tuổi Trẻ, Thanh Niên, Dân Trí, VietnamNet.
- **Link trích dẫn** cho từng tin (bài gốc + các báo cùng đưa tin), đánh số và liệt kê ở cuối trang.

**Xem bản tin trên web / điện thoại:** https://hiendtviethan-png.github.io/ban-tin-noi-bat-moi-ngay/

Claude chọn lọc và viết tóm tắt theo [HUONG_DAN_CLAUDE.md](HUONG_DAN_CLAUDE.md); một lịch hẹn trong app Claude
chạy việc này lúc 20:00 mỗi ngày.

## Cấu trúc

| File / thư mục | Vai trò |
|---|---|
| `lay_tin.py` | Lấy tin RSS 30 giờ gần nhất → `du_lieu/tin_tho_<ngày>.json` |
| `lay_van_ban.py` | Liệt kê văn bản mới của Bộ GD-ĐT; `--doc <link>` tải PDF và trích nội dung để đọc |
| `tao_ban_tin.py` | Biến `du_lieu/ban_tin_<ngày>.json` thành trang HTML |
| `HUONG_DAN_CLAUDE.md` | Các bước, tiêu chí chọn tin và mẫu JSON cho Claude |
| `BAN_TIN_MOI_NHAT.html` | Bản tin mới nhất (mở bằng trình duyệt) |
| `index.html` | Bản sao bản tin mới nhất, làm trang chủ GitHub Pages |
| `ban_tin/` | Lưu trữ bản tin các ngày |
| `du_lieu/ban_tin_<ngày>.json` | Nội dung bản tin đã chọn và tóm tắt |
| `du_lieu/van_ban_da_dua.json` | Các văn bản đã đưa vào bản tin (để không lặp lại) |

## Chạy thủ công

Cần Python 3.10+ và thư viện `pypdf` (`pip install pypdf`).

```powershell
python lay_tin.py
python lay_van_ban.py
python lay_van_ban.py --doc <link văn bản 1> <link văn bản 2>
# Claude viết du_lieu/ban_tin_<ngày>.json theo HUONG_DAN_CLAUDE.md
python tao_ban_tin.py
```

> Tóm tắt văn bản chỉ để dễ nắm ý; khi áp dụng hãy đọc văn bản gốc. Tin tài chính chỉ mang tính thông tin,
> không phải lời khuyên đầu tư.
