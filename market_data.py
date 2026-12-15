"""Dữ liệu cho báo cáo THỊ TRƯỜNG (nhiều brand) dạng câu hỏi → chart → kết luận.

Nguồn: các lượt cào Meta Ad Library của 1 dự án (mỗi lượt = 1 thư mục pages/<page_id>.json).
Ở thị trường ngoài EU, Ad Library chỉ hiện QC ĐANG chạy (QC thương mại đã tắt bị ẩn), nên:
  - "độ bền" = số ngày đã chạy của QC còn sống ở lượt cào mới nhất (có thiên lệch người sống sót);
  - "mẫu bị tắt" = mẫu có ở lượt cào trước nhưng không còn ở lượt mới nhất.
Mọi tỉ lệ đếm theo MẪU (collation_id) để QC nhân bản không làm lệch số.
"""
from __future__ import annotations

import json
import re
import statistics as st
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import competitor_intel as ci
import course_report_data as C

ROOT = Path(__file__).resolve().parent
FREE_LEARN = r"(hoc|khoa hoc|lop hoc|buoi hoc|zoom)[^.!\n]{0,40}(hoan toan )?mien phi|mien phi[^.!\n]{0,20}(khoa hoc|lop hoc|buoi hoc)"


def load_snapshot(pages_dir: Path, pid2brand: dict, today: date):
    """Trả về list QC (dict) của các page thuộc brand, chỉ QC đang chạy, đã gắn brand/segment/nhãn chữ."""
    land = ci.load_landings(pages_dir.parent) if (pages_dir.parent / "landing/landings.json").exists() else {}
    out = []
    for f in sorted(pages_dir.glob("*.json")):
        pid = f.stem
        if pid not in pid2brand:
            continue
        brand, seg = pid2brand[pid]
        for r in json.loads(f.read_text(encoding="utf-8")):
            if str(r.get("is_active")) not in ("True", "true", "1"):
                continue
            r = dict(r)
            r["page_id"], r["brand"], r["seg"] = pid, brand, seg
            r["design"] = str(r.get("collation_id") or r["ad_archive_id"])
            sd = date.fromisoformat(r["start_date"])
            r["days"] = (today - sd).days
            cl = r.get("card_links") or []
            cl = json.loads(cl.replace("'", '"')) if isinstance(cl, str) and cl.startswith("[") else cl
            lp = land.get(r.get("link_url") or "") or next((land[u] for u in cl if u in land), None) or {}
            r["final_url"] = lp.get("final_url", "")
            obj, _, _ = ci.infer_objective(r, lp)
            r["objective"] = obj
            r["stage"] = ci.OBJECTIVE_STAGE.get(obj, "Cân nhắc")
            r["channel"] = C.CHANNEL.get(obj, "Landing page có form" if obj.startswith("Traffic") else obj)
            r["land_type"] = lp.get("type", "")
            t = C.ad_text(r)
            r["edu"] = bool(__import__("re").search(C.EDU, t))
            r["offer_tags"] = C.tag_offers(t)
            # bổ sung: "học ... (hoàn toàn) miễn phí" (vd FireAnt) mà bộ OFFERS gốc bỏ sót
            if "Học thử / tham dự miễn phí" not in r["offer_tags"] and re.search(FREE_LEARN, t):
                r["offer_tags"].append("Học thử / tham dự miễn phí")
            r["hook_tags"] = C.tag_hooks(t, (r.get("title") or "") + " " + (r.get("body") or ""))
            out.append(r)
    return out


def keep(r) -> bool:
    """Chỉ giữ QC nói về đào tạo / khoá học (bỏ QC sàn, mở tài khoản…) và bỏ mẫu lạc đề của brand đào tạo."""
    if r["seg"] == "dt":
        # LITADO còn chạy khoá "Facebook Marketing AI / vua bán hàng" cho chủ shop: lạc đề với đào tạo đầu tư
        return not C.off_topic(r) and not re.search(r"facebook marketing|vua ban hang", C.ad_text(r))
    return r["edu"]


def designs(rows):
    by = defaultdict(list)
    for r in rows:
        by[(r["brand"], r["design"])].append(r)
    out = []
    for (b, d), rr in by.items():
        rep = max(rr, key=lambda x: x["days"]).copy()
        rep["n_ads"] = len(rr)
        rep["channel"] = Counter(x["channel"] for x in rr).most_common(1)[0][0]
        rep["offer_tags"] = sorted({t for x in rr for t in x["offer_tags"]})
        rep["hook_tags"] = sorted({t for x in rr for t in x["hook_tags"]})
        rep["aud"] = sorted({a for x in rr for a in tag_list(x, AUDIENCES)})
        rep["fmt"] = sorted({a for x in rr for a in tag_list(x, LEARN_FORMAT)})
        rep["funnel"] = funnel(rep)
        out.append(rep)
    return out


def med(xs):
    return st.median(xs) if xs else 0


# ── Đối tượng mục tiêu suy từ câu chữ QC (Ad Library VN không có tuổi / giới / vị trí).
#    Một mẫu có thể nhắm nhiều nhóm. Không dùng "CEO / giám đốc" vì phần lớn là chức danh diễn giả.
AUDIENCES = [
    ("Người mới / F0", r"nguoi moi|\bf0\b|chua biet gi|tu con so 0|tu so 0|moi bat dau|tay ngang|trai nganh|chua co nen tang|nha dau tu moi|bat dau dau tu"),
    ("Nhà đầu tư đang giao dịch", r"nha dau tu|tai khoan chung khoan|danh muc|co phieu (ban|dang)|cam co phieu|dang giu|thua lo|\btrader|mua dinh|cat lo|vang so|dang dau tu|giao dich (vang|forex|chung khoan|co phieu|phai sinh|hang hoa)|vao lenh|dat lenh"),
    ("Người muốn quản lý tiền cá nhân", r"tai chinh ca nhan|tiet kiem|ve huu|quan ly tien|tu do tai chinh|thu nhap thu dong|tich san|mua nha|gia san|nhan ban tien"),
    ("Sinh viên", r"sinh vien|nam (3|4|cuoi)|\bintern|thuc tap|moi ra truong|fresher|tot nghiep|tan cu nhan"),
    ("Người đi làm kế toán – tài chính", r"ke toan|kiem toan|finance manager|fp&a|\bcfo\b|big ?4|\bktt\b|bctc|ifrs|nguoi lam tai chinh|nganh tai chinh|chuyen vien (tai chinh|phan tich)"),
    ("Quản lý / chủ doanh nghiệp", r"lanh dao|chu doanh nghiep|nha quan ly|quan ly cap|cap quan ly|doanh nhan|chu shop|truong phong|quan ly (doi nhom|nhan su|con nguoi|du an|van hanh)"),
]
LEARN_FORMAT = [("Online / Zoom", r"online|zoom|livestream|truc tuyen|google meet|\blive\b"),
                ("Học tại lớp / có địa điểm", r"offline|truc tiep tai|co so|ha noi|tp\.? ?hcm|ho chi minh|hoi truong|khach san")]


def tag_list(r, rules):
    t = C.ad_text(r)
    return [k for k, rx in rules if re.search(rx, t)]


# ── Tầng phễu theo việc QC yêu cầu người xem làm (Ad Library không cho biết mục tiêu chiến dịch thật).
FUNNEL = ["TOFU", "MOFU", "BOFU"]
FUNNEL_NAME = {"TOFU": "TOFU · Nhận biết", "MOFU": "MOFU · Cân nhắc / thu lead", "BOFU": "BOFU · Chuyển đổi"}
FUNNEL_DESC = {
    "TOFU": "Chỉ xem video, tương tác, thích trang; không dẫn đi đâu",
    "MOFU": "Dẫn tới bài viết, hoặc đổi thông tin lấy thứ miễn phí: tài liệu, học thử, webinar, cộng đồng",
    "BOFU": "Đăng ký khoá học, nhận tư vấn lộ trình, hoặc QC nói giá / ưu đãi / hạn chót",
}
FREE_VALUE = {"Học thử / tham dự miễn phí", "Tặng tài liệu / ebook / template", "Cộng đồng miễn phí (Zalo / Telegram)"}
SALES = {"Tư vấn lộ trình miễn phí", "Ưu đãi học phí / học bổng", "Công bố giá khoá học", "Giới hạn suất / hạn chót", "Cam kết đầu ra / học lại miễn phí"}


def funnel(d) -> str:
    if d["channel"] == "Xem video, tương tác":
        return "TOFU"
    if d["channel"] == "Bài viết / nội dung":
        return "MOFU"
    t = set(d["offer_tags"])
    if t & SALES:
        return "BOFU"
    if t & FREE_VALUE:
        return "MOFU"
    return "BOFU"   # dẫn thẳng về form / Messenger / landing khoá học, không mồi miễn phí
