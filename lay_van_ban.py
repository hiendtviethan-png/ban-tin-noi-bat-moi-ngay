"""Lấy thông tư, nghị định, quyết định... và dự thảo mới của Bộ GD-ĐT từ moet.gov.vn.

Bước 1 – liệt kê:  python lay_van_ban.py
    Lấy danh sách văn bản đăng trong 14 ngày gần nhất, chưa từng đưa vào bản tin (dự thảo đã hết hạn
    góp ý thì bỏ qua). Ghi vào du_lieu/van_ban_<ngày>.json.
Bước 2 – đọc văn bản đã chọn:  python lay_van_ban.py --doc <link1> <link2> ...
    Tải file PDF gốc (chỉ từ moet.gov.vn) vào du_lieu/van_ban/<mã>/, trích chữ ra noi_dung.txt;
    nếu PDF là bản scan thì lưu ảnh vài trang đầu (trang_1.jpg...) để Claude đọc trực tiếp.
"""
import argparse
import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

THU_MUC = Path(__file__).resolve().parent
DU_LIEU = THU_MUC / "du_lieu"
VN = timezone(timedelta(hours=7))
GOC = "https://moet.gov.vn"
DANH_MUC = {
    "Văn bản quy phạm pháp luật": "/van-ban/van-ban-quy-pham-phap-luat",
    "Dự thảo lấy ý kiến": "/van-ban/gop-y-du-thao-van-ban-qppl",
}
PDF_TOI_DA = 60 * 1024 * 1024   # bỏ qua file lớn hơn 60 MB
SO_TRANG_ANH = 4                # số trang scan lưu lại cho Claude đọc


def tai(url, timeout=60, so_lan=3):
    """Tải URL; moet.gov.vn đôi khi phản hồi chậm nên thử lại vài lần."""
    import time
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news-digest)"})
    for lan in range(so_lan):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except (TimeoutError, OSError):
            if lan == so_lan - 1:
                raise
            time.sleep(5 * (lan + 1))


def chu(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def gia_tri(khoi_chu, nhan):
    m = re.search(re.escape(nhan) + r"\s*:?\s*(.+?)(?=\s+(?:Ngày ban hành|Hiệu lực|Ngày bắt đầu|Ngày hết hạn|Thuộc tính|Số ký hiệu|Loại văn bản|Lĩnh vực|Tình trạng hiệu lực|Cơ quan ban hành|Người ký)\b|$)", khoi_chu)
    return m.group(1).strip(" -") if m else ""


def doc_ngay(s):
    try:
        return datetime.strptime(s.strip()[:10], "%d/%m/%Y").replace(tzinfo=VN)
    except ValueError:
        return None


def doc_danh_sach(ten_muc, duong_dan):
    trang = tai(GOC + duong_dan).decode("utf-8", "replace")
    ket_qua = []
    for khoi in trang.split('<div class="items padding-xs">')[1:]:
        m = re.search(r'<a href="([^"]+)"[^>]*>(.*?)</a>', khoi, re.S)
        if not m:
            continue
        link = urljoin(GOC, html.unescape(m.group(1)))
        tieu_de_a = chu(m.group(2))
        noi_dung = chu(khoi)
        if ten_muc == "Dự thảo lấy ý kiến":
            ket_qua.append({
                "muc": ten_muc, "loai": "Dự thảo", "so_hieu": "", "ten": tieu_de_a, "link": link,
                "ngay": gia_tri(noi_dung, "Ngày bắt đầu"), "het_han_gop_y": gia_tri(noi_dung, "Ngày hết hạn"),
            })
        else:
            m2 = re.search(r'width-col-md-6[^>]*>(.*?)</div>', khoi, re.S)
            ket_qua.append({
                "muc": ten_muc,
                "loai": gia_tri(noi_dung, "Loại văn bản") or tieu_de_a.split(" ")[0],
                "so_hieu": gia_tri(noi_dung, "Số ký hiệu") or re.sub(r"^\S+\s+", "", tieu_de_a),
                "ten": chu(m2.group(1)) if m2 else tieu_de_a,
                "link": link,
                "ngay": gia_tri(noi_dung, "Ngày ban hành"),
                "hieu_luc": gia_tri(noi_dung, "Hiệu lực"),
                "linh_vuc": gia_tri(noi_dung, "Lĩnh vực"),
                "tinh_trang": gia_tri(noi_dung, "Tình trạng hiệu lực"),
            })
    return ket_qua


def ma_van_ban(vb):
    return re.sub(r"[^A-Za-z0-9]+", "_", vb.get("so_hieu") or Path(urlparse(vb["link"]).path).stem)[:80].strip("_")


def xu_ly_pdf(vb, thu_muc):
    """Tải PDF đầu tiên trên trang văn bản, trích chữ hoặc lưu ảnh trang scan."""
    trang = tai(vb["link"]).decode("utf-8", "replace")
    pdfs = [urljoin(GOC, html.unescape(h)) for h in re.findall(r'href="([^"]+\.pdf)"', trang, re.I)]
    pdfs = [p for p in dict.fromkeys(pdfs) if urlparse(p).hostname in ("moet.gov.vn", "www.moet.gov.vn")]
    if not pdfs:
        return
    vb["link_pdf"] = pdfs[0]
    thu_muc.mkdir(parents=True, exist_ok=True)
    du_lieu = tai(pdfs[0], timeout=180)
    if len(du_lieu) > PDF_TOI_DA or not du_lieu.startswith(b"%PDF"):
        vb["ghi_chu_pdf"] = "PDF quá lớn hoặc không hợp lệ, chưa đọc"
        return
    (thu_muc / "van_ban.pdf").write_bytes(du_lieu)
    try:
        import logging
        import pypdf
        logging.getLogger("pypdf").setLevel(logging.ERROR)
        r = pypdf.PdfReader(str(thu_muc / "van_ban.pdf"))
        vb["so_trang"] = len(r.pages)
        van_ban = "\n".join((p.extract_text() or "") for p in r.pages[:30]).strip()
        if len(van_ban) > 500:
            (thu_muc / "noi_dung.txt").write_text(van_ban, encoding="utf-8")
            vb["file_noi_dung"] = str((thu_muc / "noi_dung.txt").relative_to(THU_MUC))
            return
        anh = []
        for i, p in enumerate(r.pages[:SO_TRANG_ANH]):
            for _, o in (p.get("/Resources", {}).get("/XObject", {}) or {}).items():
                o = o.get_object()
                loc = o.get("/Filter")
                loc = loc[0] if isinstance(loc, list) and loc else loc
                if o.get("/Subtype") == "/Image" and loc == "/DCTDecode":
                    f = thu_muc / f"trang_{i + 1}.jpg"
                    f.write_bytes(o._data)
                    anh.append(str(f.relative_to(THU_MUC)))
                    break
        vb["anh_trang"] = anh
    except ImportError:
        vb["ghi_chu_pdf"] = "Chưa cài pypdf (pip install pypdf) nên chưa trích được nội dung"
    except Exception as e:  # noqa: BLE001
        vb["ghi_chu_pdf"] = f"Không đọc được PDF: {type(e).__name__}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ngay", type=int, default=14, help="Lấy văn bản trong bao nhiêu ngày gần nhất")
    ap.add_argument("--doc", nargs="+", metavar="LINK",
                    help="Tải PDF và trích nội dung cho các văn bản đã chọn (link trang văn bản trên moet.gov.vn, hoặc số hiệu)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    bay_gio = datetime.now(VN)
    out = DU_LIEU / f"van_ban_{bay_gio:%Y-%m-%d}.json"

    if args.doc:
        du_lieu = json.loads(out.read_text(encoding="utf-8"))
        for link in args.doc:
            link = link.strip()
            if not link:
                continue
            vb = next((v for v in du_lieu["van_ban"] if link in (v["link"], v.get("so_hieu"))), None)
            if vb is None:
                print(f"  [!] Không có trong danh sách hôm nay: {link}")
                continue
            try:
                xu_ly_pdf(vb, DU_LIEU / "van_ban" / ma_van_ban(vb))
            except Exception as e:  # noqa: BLE001
                vb["ghi_chu_pdf"] = f"Không tải được PDF: {type(e).__name__}"
            nd = vb.get("file_noi_dung") or ", ".join(vb.get("anh_trang", [])) or vb.get("ghi_chu_pdf", "không có PDF")
            print(f"  - {vb.get('so_hieu') or vb['ten'][:60]}: {nd}")
        out.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=1), encoding="utf-8")
        return

    moc = bay_gio - timedelta(days=args.ngay)
    da_dua_file = DU_LIEU / "van_ban_da_dua.json"
    da_dua = set(json.loads(da_dua_file.read_text(encoding="utf-8"))) if da_dua_file.exists() else set()
    moi, loi = [], []
    for ten_muc, duong_dan in DANH_MUC.items():
        try:
            for vb in doc_danh_sach(ten_muc, duong_dan):
                d = doc_ngay(vb.get("ngay", ""))
                het_han = doc_ngay(vb.get("het_han_gop_y", ""))
                if het_han and het_han < bay_gio.replace(hour=0, minute=0, second=0, microsecond=0):
                    continue  # dự thảo đã hết hạn góp ý
                if d and d >= moc and vb["link"] not in da_dua:
                    moi.append(vb)
        except Exception as e:  # noqa: BLE001
            loi.append(f"{ten_muc}: lỗi {type(e).__name__}: {e}")
    moi.sort(key=lambda v: doc_ngay(v["ngay"]), reverse=True)

    DU_LIEU.mkdir(exist_ok=True)
    out.write_text(json.dumps({"thoi_diem": bay_gio.strftime("%Y-%m-%d %H:%M"), "loi": loi, "van_ban": moi},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Văn bản mới của Bộ GD-ĐT (chưa đưa vào bản tin): {len(moi)} -> {out}")
    for vb in moi:
        han = f", góp ý đến {vb['het_han_gop_y']}" if vb.get("het_han_gop_y") else ""
        print(f"  - [{vb['loai']}] {vb.get('so_hieu', '')} {vb['ten'][:100]} ({vb['ngay']}{han})")
    for e in loi:
        print("  [!]", e)


if __name__ == "__main__":
    main()
