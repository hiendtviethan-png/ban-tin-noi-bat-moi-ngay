"""Biến du_lieu/ban_tin_YYYY-MM-DD.json (Claude viết) thành trang HTML dễ đọc.

Tạo ban_tin/ban_tin_YYYY-MM-DD.html và cập nhật BAN_TIN_MOI_NHAT.html (mở file này là xem được
bản tin mới nhất + danh sách các ngày trước).

Chạy:  python tao_ban_tin.py            (ngày hôm nay)
       python tao_ban_tin.py 2026-12-12
"""
import html
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

THU_MUC = Path(__file__).resolve().parent
VN = timezone(timedelta(hours=7))
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
MAU = {
    "Giáo dục": "#1f6f5c",
    "Công nghệ & AI": "#3b4fa8",
    "Tài chính & Đầu tư": "#a0671a",
    "Sức khỏe": "#b23a48",
    "Khoa học": "#6a4c93",
}

CSS = """
:root{--nen:#f6f3ee;--giay:#fffdf9;--chu:#1d1b18;--phu:#6b655c;--vien:#e4ddd2;--vb:#8a2c1b}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--nen);color:var(--chu);font:17px/1.6 "Segoe UI",system-ui,sans-serif}
.khung{max-width:780px;margin:0 auto;padding:40px 20px 80px}
header{border-bottom:3px double var(--chu);padding-bottom:18px;margin-bottom:22px}
.nhan{letter-spacing:.14em;text-transform:uppercase;font-size:12px;color:var(--phu);font-weight:600}
h1{font-family:Georgia,"Times New Roman",serif;font-size:40px;line-height:1.15;margin:6px 0 8px}
.ngay{color:var(--phu);font-size:15px}
nav.muc-luc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 24px}
nav.muc-luc a{font-size:14px;text-decoration:none;color:var(--chu);border:1px solid var(--vien);background:var(--giay);border-radius:999px;padding:4px 12px}
nav.muc-luc a:hover{border-color:var(--chu)}
.diem-chinh{background:var(--giay);border:1px solid var(--vien);border-left:4px solid var(--chu);padding:16px 20px;margin:0 0 32px;border-radius:4px}
.diem-chinh b{display:block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--phu);margin-bottom:4px}
h2{font-family:Georgia,serif;font-size:24px;margin:36px 0 14px;display:flex;align-items:center;gap:10px;scroll-margin-top:16px}
h2 .cham{width:12px;height:12px;border-radius:50%;display:inline-block}
article{background:var(--giay);border:1px solid var(--vien);border-radius:6px;padding:18px 20px;margin-bottom:14px}
article h3{margin:0 0 6px;font-size:19px;line-height:1.35}
article h3 a{color:inherit;text-decoration:none}
article h3 a:hover{text-decoration:underline}
.meta{font-size:13px;color:var(--phu);margin-bottom:8px}
article p{margin:0}
.vi-sao{margin-top:10px;font-size:15px;color:var(--phu);border-top:1px dashed var(--vien);padding-top:8px}
.vi-sao b{color:var(--chu);font-weight:600}
.nguon{margin-top:10px;font-size:14px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline}
.nguon a{color:#1f4f8a;text-decoration:none;font-weight:600}
.nguon a:hover{text-decoration:underline}
.nguon .so{font-size:12px;color:var(--phu);font-weight:400}
.nguon .khac{color:var(--phu)}
.nguon .khac a{font-weight:400}
.vb{border-left:4px solid var(--vb)}
.the{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#fff;background:var(--vb);border-radius:4px;padding:2px 8px;margin-right:6px;vertical-align:2px}
.the.du-thao{background:#a0671a}
.vb dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 12px;margin:10px 0 0;font-size:15px}
.vb dt{color:var(--phu)}
.vb dd{margin:0}
.vb ul{margin:6px 0 0;padding-left:20px}
.vb li{margin:3px 0}
.vb .muc{margin-top:12px;font-weight:600}
.vb .luu-y{margin-top:12px;background:#fbf3e4;border-radius:4px;padding:10px 12px;font-size:15px}
.vb-khac{background:var(--giay);border:1px solid var(--vien);border-radius:6px;padding:12px 20px;font-size:15px}
.vb-khac li{margin:4px 0}
.vb-khac a{color:#1f4f8a}
.trich-dan{margin-top:48px;border-top:1px solid var(--vien);padding-top:18px;font-size:14px}
.trich-dan ol{padding-left:26px;margin:8px 0 0}
.trich-dan li{margin:3px 0;word-break:break-word}
.trich-dan a{color:#1f4f8a}
.luu-tru{margin-top:28px;border-top:1px solid var(--vien);padding-top:18px;font-size:15px}
.luu-tru a{color:var(--chu);margin-right:14px;white-space:nowrap}
footer{margin-top:28px;font-size:13px;color:var(--phu)}
@media(max-width:560px){h1{font-size:30px}.vb dl{grid-template-columns:1fr}}
"""
VB_ID = "van-ban-moi"


def e(s):
    return html.escape(str(s or ""))


def ten_mien(url):
    try:
        return urlparse(url).hostname.replace("www.", "")
    except Exception:  # noqa: BLE001
        return ""


class TrichDan:
    """Đánh số các link nguồn [1], [2]... để liệt kê ở cuối trang."""

    def __init__(self):
        self.ds = []

    def so(self, link, mo_ta):
        for i, (l, _) in enumerate(self.ds):
            if l == link:
                return i + 1
        self.ds.append((link, mo_ta))
        return len(self.ds)

    def a(self, link, chu, mo_ta, lop=""):
        n = self.so(link, mo_ta)
        return f'<a href="{e(link)}" target="_blank" rel="noopener"{lop}>{chu}</a> <span class="so">[{n}]</span>'


def the_tin(t, td):
    vi_sao = f'<div class="vi-sao"><b>Vì sao đáng chú ý:</b> {e(t["vi_sao"])}</div>' if t.get("vi_sao") else ""
    goc = td.a(t["link"], f"Đọc bài gốc trên {e(t.get('bao') or ten_mien(t['link']))} ↗", f"{t.get('bao', '')} – {t['tieu_de']}")
    khac = [td.a(k["link"], e(k.get("bao") or ten_mien(k["link"])), f"{k.get('bao', '')} – {k.get('tieu_de') or t['tieu_de']}")
            for k in t.get("nguon_khac", []) if k.get("link")]
    khac_html = f'<span class="khac">Cùng đưa tin: {" · ".join(khac)}</span>' if khac else ""
    return (f'<article><h3><a href="{e(t["link"])}" target="_blank" rel="noopener">{e(t["tieu_de"])}</a></h3>'
            f'<div class="meta">{e(t.get("bao"))} · {e(t.get("ngay"))}</div>'
            f'<p>{e(t.get("tom_tat"))}</p>{vi_sao}<div class="nguon">{goc}{khac_html}</div></article>')


def the_van_ban(v, td):
    du_thao = "dự thảo" in (v.get("loai", "") + v.get("ten", "")).lower()
    the = f'<span class="the{" du-thao" if du_thao else ""}">{e(v.get("loai") or ("Dự thảo" if du_thao else "Văn bản"))}</span>'
    ten = f'{e(v.get("so_hieu"))} — {e(v["ten"])}' if v.get("so_hieu") else e(v["ten"])
    hang = [("Ngày ban hành" if not du_thao else "Đăng lấy ý kiến", v.get("ngay")),
            ("Có hiệu lực", v.get("hieu_luc")), ("Góp ý đến hết", v.get("het_han_gop_y")),
            ("Áp dụng cho", v.get("ap_dung_cho"))]
    dl = "".join(f"<dt>{k}</dt><dd>{e(gt)}</dd>" for k, gt in hang if gt and gt.strip("- "))
    diem = "".join(f"<li>{e(x)}</li>" for x in v.get("diem_moi", []))
    diem_html = f'<div class="muc">Nói gọn cho dễ hiểu:</div><ul>{diem}</ul>' if diem else ""
    luu_y = f'<div class="luu-y"><b>Thầy cô cần lưu ý:</b> {e(v["luu_y"])}</div>' if v.get("luu_y") else ""
    links = [td.a(v["link"], "Xem văn bản trên moet.gov.vn ↗", f"Bộ GD-ĐT – {v.get('so_hieu', '')} {v['ten']}".strip())]
    if v.get("link_pdf"):
        links.append(td.a(v["link_pdf"], "Tải bản PDF gốc ↗", f"Bộ GD-ĐT – PDF {v.get('so_hieu') or v['ten']}"))
    bai = [td.a(b["link"], e(b.get("bao") or ten_mien(b["link"])), f"{b.get('bao', '')} – {b.get('tieu_de', '')}")
           for b in v.get("bai_bao", []) if b.get("link")]
    if bai:
        links.append(f'<span class="khac">Báo viết về văn bản này: {" · ".join(bai)}</span>')
    return (f'<article class="vb"><h3>{the}{ten}</h3><dl>{dl}</dl>{diem_html}{luu_y}'
            f'<div class="nguon">{"".join(links)}</div></article>')


def dung_trang(du_lieu, ngay, cac_ngay):
    d = datetime.strptime(ngay, "%Y-%m-%d")
    tieu_de_ngay = f"{THU[d.weekday()]}, {d:%d/%m/%Y}"
    td = TrichDan()
    phan, muc_luc = [], []

    van_ban = du_lieu.get("van_ban", [])
    van_ban_khac = du_lieu.get("van_ban_khac", [])
    if van_ban or van_ban_khac:
        muc_luc.append(f'<a href="#{VB_ID}">Văn bản mới Bộ GD-ĐT</a>')
        phan.append(f'<h2 id="{VB_ID}"><span class="cham" style="background:var(--vb)"></span>Văn bản mới của Bộ GD-ĐT</h2>')
        phan += [the_van_ban(v, td) for v in van_ban]
        if van_ban_khac:
            li = "".join(f'<li>{td.a(v["link"], (e(v.get("so_hieu")) + " — " if v.get("so_hieu") else "") + e(v["ten"]), "Bộ GD-ĐT – " + v["ten"])}'
                         f'{" · " + e(v["ghi_chu"]) if v.get("ghi_chu") else ""}</li>' for v in van_ban_khac)
            phan.append(f'<div class="vb-khac"><b>Văn bản khác cũng mới đăng:</b><ul>{li}</ul></div>')

    for lv in MAU:
        tin = [t for t in du_lieu.get("tin", []) if t.get("linh_vuc") == lv]
        if not tin:
            continue
        idx = "lv-" + str(list(MAU).index(lv))
        muc_luc.append(f'<a href="#{idx}">{e(lv)}</a>')
        phan.append(f'<h2 id="{idx}"><span class="cham" style="background:{MAU[lv]}"></span>{e(lv)}</h2>')
        phan += [the_tin(t, td) for t in tin]

    diem = du_lieu.get("diem_chinh")
    diem_html = f'<div class="diem-chinh"><b>Điểm chính hôm nay</b>{e(diem)}</div>' if diem else ""
    trich = "".join(f'<li>{e(mo_ta)} — <a href="{e(l)}" target="_blank" rel="noopener">{e(l)}</a></li>' for l, mo_ta in td.ds)
    luu = " ".join(f'<a href="ban_tin/ban_tin_{n}.html">{n[8:10]}/{n[5:7]}</a>' for n in cac_ngay[:30])
    dem = f'{len(du_lieu.get("tin", []))} tin chọn lọc' + (f' · {len(van_ban) + len(van_ban_khac)} văn bản mới' if (van_ban or van_ban_khac) else "")
    return f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bản tin {e(tieu_de_ngay)}</title><style>{CSS}</style></head>
<body><div class="khung">
<header><div class="nhan">Bản tin tối · Giáo dục · Công nghệ &amp; AI · Tài chính · Sức khỏe · Khoa học</div>
<h1>Tin nổi bật trong ngày</h1><div class="ngay">{e(tieu_de_ngay)} · {dem}</div></header>
<nav class="muc-luc">{''.join(muc_luc)}<a href="#trich-dan">Nguồn trích dẫn</a></nav>
{diem_html}
{''.join(phan)}
<section class="trich-dan" id="trich-dan"><b>Nguồn trích dẫn</b> — số trong ngoặc [ ] ở mỗi tin ứng với link dưới đây.<ol>{trich}</ol></section>
<div class="luu-tru"><b>Các ngày trước:</b> {luu}</div>
<footer>Tin lấy từ RSS của VnExpress, Tuổi Trẻ, Thanh Niên, Dân Trí, VietnamNet; văn bản lấy từ moet.gov.vn. Claude chọn lọc và tóm tắt — phần tóm tắt văn bản chỉ để dễ nắm ý, khi áp dụng hãy đọc văn bản gốc. Tin tài chính chỉ mang tính thông tin, không phải lời khuyên đầu tư.</footer>
</div></body></html>"""


def ghi_da_dua(du_lieu):
    """Ghi nhớ văn bản đã đưa vào bản tin để các ngày sau không lặp lại."""
    f = THU_MUC / "du_lieu" / "van_ban_da_dua.json"
    da_dua = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    for v in du_lieu.get("van_ban", []) + du_lieu.get("van_ban_khac", []):
        if v.get("link") and v["link"] not in da_dua:
            da_dua.append(v["link"])
    f.write_text(json.dumps(da_dua, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    ngay = sys.argv[1] if len(sys.argv) > 1 else datetime.now(VN).strftime("%Y-%m-%d")
    nguon = THU_MUC / "du_lieu" / f"ban_tin_{ngay}.json"
    du_lieu = json.loads(nguon.read_text(encoding="utf-8"))

    thu_muc_out = THU_MUC / "ban_tin"
    thu_muc_out.mkdir(exist_ok=True)
    cac_ngay = sorted({p.stem.replace("ban_tin_", "") for p in (THU_MUC / "du_lieu").glob("ban_tin_*.json")}, reverse=True)

    trang = dung_trang(du_lieu, ngay, cac_ngay)
    # Trang lưu trữ nằm trong ban_tin/, nên link sang ngày khác là cùng thư mục
    (thu_muc_out / f"ban_tin_{ngay}.html").write_text(trang.replace('href="ban_tin/', 'href="'), encoding="utf-8")
    if ngay == cac_ngay[0]:
        # Bản mới nhất: mở trên máy (BAN_TIN_MOI_NHAT.html) và trang chủ web GitHub Pages (index.html)
        (THU_MUC / "BAN_TIN_MOI_NHAT.html").write_text(trang, encoding="utf-8")
        (THU_MUC / "index.html").write_text(trang, encoding="utf-8")
    ghi_da_dua(du_lieu)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Đã tạo bản tin {ngay}: {THU_MUC / 'BAN_TIN_MOI_NHAT.html'}")


if __name__ == "__main__":
    main()
