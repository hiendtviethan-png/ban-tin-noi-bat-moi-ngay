"""Lấy tin theo lĩnh vực (xem NGUON) từ RSS các báo tiếng Việt.

Chỉ dùng thư viện chuẩn của Python. Kết quả ghi vào du_lieu/tin_tho_YYYY-MM-DD.json
để Claude đọc, chọn tin nổi bật và viết bản tin.

Chạy:  python lay_tin.py            (lấy tin trong 30 giờ gần nhất)
       python lay_tin.py --gio 48   (đổi khoảng thời gian)
"""
import argparse
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
VN = timezone(timedelta(hours=7))

NGUON = {
    "Giáo dục": [
        ("VnExpress", "https://vnexpress.net/rss/giao-duc.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/giao-duc.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/giao-duc.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/giao-duc.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/giao-duc.rss"),
    ],
    "Công nghệ & AI": [
        ("VnExpress", "https://vnexpress.net/rss/so-hoa.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/cong-nghe.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/cong-nghe.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/cong-nghe.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/cong-nghe.rss"),
    ],
    "Tài chính & Đầu tư": [
        ("VnExpress", "https://vnexpress.net/rss/kinh-doanh.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/kinh-doanh.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/kinh-te.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/kinh-doanh.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/kinh-doanh.rss"),
    ],
    "Sức khỏe": [
        ("VnExpress", "https://vnexpress.net/rss/suc-khoe.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/suc-khoe.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/suc-khoe.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/suc-khoe.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/suc-khoe.rss"),
    ],
    "Khoa học": [
        ("VnExpress", "https://vnexpress.net/rss/khoa-hoc.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/khoa-hoc.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/khoa-hoc.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/khoa-hoc.rss"),
    ],
}


def lam_sach(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def doc_ngay(s: str):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s.strip())
    except (TypeError, ValueError):
        d = None
        # Tuổi Trẻ dùng dạng "12/11/2026 8:24:00 PM" (tháng/ngày/năm, giờ VN)
        for fmt in ("%m/%d/%Y %I:%M:%S %p", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                d = datetime.strptime(s.strip(), fmt)
                break
            except ValueError:
                continue
        if d is None:
            try:
                d = datetime.fromisoformat(s.strip())
            except ValueError:
                return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=VN)
    return d.astimezone(VN)


def lay_nguon(linh_vuc, bao, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news-digest)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            goc = r.read()
        root = ET.fromstring(goc)
    except Exception as e:  # noqa: BLE001
        return [], f"{bao} – {linh_vuc}: lỗi {type(e).__name__}: {e}"
    ket_qua = []
    for item in root.iter("item"):
        tieu_de = lam_sach(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        if not tieu_de or not link:
            continue
        ket_qua.append({
            "linh_vuc": linh_vuc,
            "bao": bao,
            "tieu_de": tieu_de,
            "link": link,
            "mo_ta": lam_sach(item.findtext("description"))[:500],
            "ngay": doc_ngay(item.findtext("pubDate")),
        })
    return ket_qua, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gio", type=int, default=30, help="Lấy tin trong bao nhiêu giờ gần nhất")
    args = ap.parse_args()

    viec = [(lv, bao, url) for lv, ds in NGUON.items() for bao, url in ds]
    with ThreadPoolExecutor(max_workers=10) as ex:
        ket_qua = list(ex.map(lambda v: lay_nguon(*v), viec))

    bay_gio = datetime.now(VN)
    moc = bay_gio - timedelta(hours=args.gio)
    tin, loi, da_thay = [], [], set()
    for ds, err in ket_qua:
        if err:
            loi.append(err)
        for t in ds:
            if t["ngay"] and t["ngay"] < moc:
                continue
            khoa = t["link"].split("?")[0]
            if khoa in da_thay:
                continue
            da_thay.add(khoa)
            t["ngay"] = t["ngay"].strftime("%Y-%m-%d %H:%M") if t["ngay"] else ""
            tin.append(t)
    tin.sort(key=lambda t: t["ngay"], reverse=True)

    out_dir = THU_MUC / "du_lieu"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"tin_tho_{bay_gio:%Y-%m-%d}.json"
    out.write_text(json.dumps({
        "thoi_diem": bay_gio.strftime("%Y-%m-%d %H:%M"),
        "so_tin": len(tin),
        "loi": loi,
        "tin": tin,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.reconfigure(encoding="utf-8")
    dem = {lv: sum(1 for t in tin if t["linh_vuc"] == lv) for lv in NGUON}
    print(f"Đã lấy {len(tin)} tin -> {out}")
    for lv, n in dem.items():
        print(f"  {lv}: {n}")
    for e in loi:
        print("  [!]", e)


if __name__ == "__main__":
    main()
