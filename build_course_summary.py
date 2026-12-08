"""Management version of the course-ads report: one HTML page (+ A4 PDF) and a short deck (PPTX + PDF).

Same numbers as the full report (course_report_data.build). Cuts:
  advertiser type (individual / academy / broker; certificate centres and Forex as reference),
  brand, business model, ad durability (win / rising / testing), funnel stage, winning ads, deep dives.
"Win" is a proxy from Ad Library (days running + copies), not real performance.
  python build_course_summary.py            # build
  python build_course_summary.py --videos   # also download videos of shown ads (needs a fresh crawl: URLs expire)
"""
from __future__ import annotations

import base64
import math
import sys
import urllib.request
from collections import Counter
from html import escape as E
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import blended_transform_factory

import build_course_report as bcr
import course_report_data as crd
from dsc_theme import BASE_CSS, BRAND_STRIP

ROOT = Path(__file__).resolve().parent
PROJ = crd.PROJ
OUT = PROJ / "bao-cao"
VID = PROJ / "videos"
DATE = crd.SNAPSHOT_DATE
STEM = "Khoa_hoc_chung_khoan_Ban_rut_gon_" + DATE.replace("/", "-")
MAIN = ("dt", "ctck")

# ── Advertiser types. Colours = validated categorical palette (dataviz check: all pass, contrast WARN →
#    every chip carries a text label). Brand marks use its type colour so one brand looks the same in every cut.
TYPES = [
    ("kol", "Cá nhân / KOL", "#257de0", True),
    ("hv", "Học viện, trung tâm đào tạo đầu tư", "#f47230", True),
    ("ctck", "CTCK / nền tảng đầu tư", "#00b894", True),
    ("cc", "Trung tâm chứng chỉ tài chính (tham chiếu)", "#f2a600", False),
    ("fx", "Sàn, môi giới Forex / hàng hoá (tham chiếu)", "#ee7fac", False),
    ("ql", "Đào tạo quản trị / doanh nhân (tham chiếu)", "#8e6fd8", False),
]
TYPE = {k: (n, c, m) for k, n, c, m in TYPES}
BRAND_TYPE = {
    "Đặng Trọng Khang": "kol", "AYP · Nguyễn Hữu Trí": "kol", "Nguyễn Ngọc Nghĩa": "kol",
    "Quang Dũng DBD": "kol", "Phạm Thành Biên": "kol",
    "Da Vinci Academy": "hv", "Cole.vn · Quant": "hv", "AFA Research & Education": "hv",
    "LITADO · Money Master": "hv", "ProX Community": "hv",
    "FireAnt": "ctck", "HDSecurities": "ctck",
}
SEG_TYPE = {"cc": "cc", "fx": "fx", "ql": "ql"}  # reference segments map 1:1 to a type

# Durability tiers (same rule as winner_pack.py) — ordinal, one hue
TIERS = [("win", "Win", "#1d4130"), ("len", "Đang lên", "#1bbe72"), ("test", "Đang test", "#bfe9d2")]
TIER_NAME = {k: n for k, n, _ in TIERS}
STAGE_COL = {"Nhận biết": "#d0d4d3", "Cân nhắc": "#8a918f", "Chuyển đổi": "#272d2b"}

# Business model (what the learner pays to get in), main brands only
MODELS = [
    ("M1 · Học miễn phí / vé rẻ trước, bán khoá sau",
     ["Đặng Trọng Khang", "Da Vinci Academy", "Nguyễn Ngọc Nghĩa"],
     "Lớp, sự kiện miễn phí hoặc vé tượng trưng (Nghĩa: vé 68–100 nghìn, neo “khoá trị giá 5 triệu”); video kiến thức dẫn về Messenger (Da Vinci). "
     "Kỳ 08/12 nhóm này co lại: Đặng Trọng Khang chỉ còn 1 mẫu cũ dẫn về trang 404.",
     "Rào cản thấp, dễ ra nhiều lead; có thời gian nuôi bằng nội dung.",
     "Nhiều người chỉ học miễn phí; phải có đội nuôi lead và khoá trả phí phía sau."),
    ("M2 · Bán thẳng khoá trả phí",
     ["AYP · Nguyễn Hữu Trí", "Cole.vn · Quant", "AFA Research & Education"],
     "Chốt bằng tư vấn: landing Intelligent Money / coaching 1-1 (AYP), Messenger “nhận tư vấn miễn phí” (Cole). QC không nêu giá.",
     "Lọc người sẵn sàng trả tiền; câu chuyện học viên cụ thể làm tăng niềm tin.",
     "Cần uy tín người dạy mạnh; ít lead hơn; giấu giá, bắt chờ tư vấn."),
    ("M3 · CTCK: học miễn phí để kéo mở tài khoản",
     ["HDSecurities", "FireAnt"],
     "HD Academy học miễn phí nhưng cần tài khoản HD Invest; FireAnt Education quảng cáo “học chứng khoán hoàn toàn miễn phí” và video kiến thức (bạc, cổ phiếu ngân hàng).",
     "Gắn thẳng mục tiêu mở tài khoản; khoá miễn phí là lợi thế sẵn có của CTCK.",
     "Điều kiện mở tài khoản làm rơi người chỉ muốn học; mới 2 CTCK làm nên chưa có mẫu đối chiếu."),
]
MODEL_OF = {b: m[0].split(" · ")[0] for m in MODELS for b in m[1]}

# Typical path from ad to sale, per type (read from CTA, landing pages and captions)
PATHS = {
    "kol": "Ảnh câu chuyện học viên / poster sự kiện → landing có form 2–4 trường (AYP, Nghĩa) → sự kiện, lớp vé rẻ hoặc tư vấn → bán khoá trả phí. Kỳ 08/12 không ai dùng form Facebook.",
    "hv": "Ảnh infographic lộ trình, nội dung kiến thức → Messenger “nhận tư vấn miễn phí” → tư vấn viên chốt khoá. AFA chỉ chạy nhận biết.",
    "ctck": "Video kiến thức ngắn (FireAnt), bài ra mắt học viện (HDS) → landing / Messenger → mở tài khoản rồi mới học.",
    "cc": "Bài đăng uy tín, kiến thức được đẩy liên tục nhiều tháng → Messenger (FTMS); học thử, ebook → landing có form (SAPP).",
    "ql": "PACE: QC khoá quản trị, OKR/KPI, văn hoá doanh nghiệp → form ngay trên Facebook (17/27 mẫu). HBR: QC marketing, nhân sự cho chủ DN → Messenger.",
    "fx": "Video live trade, bot, “vé miễn phí” → landing / Messenger → mở tài khoản sàn. Nhiều mẫu hứa lợi nhuận: chỉ để tránh.",
}

IDEAS = [
    ("Mồi: khoá tân thủ miễn phí, không bắt mở tài khoản trước",
     "Mô hình M1 có 3/8 brand nhóm chính dùng; FireAnt, HDS (CTCK) cũng mồi bằng học miễn phí. DSC đã có khoá tân thủ livestream: dùng làm mồi, form 3–4 trường, nhắc lịch qua Zalo, "
     "rồi mới mời mở tài khoản và tập trên Demo. Đặt chủ đề theo thời điểm (kỳ 22/11 Đặng Trọng Khang dùng “tích sản 2026–2027”)."),
    ("Thông điệp: “tự ra quyết định, không phụ thuộc phím hàng”",
     "Nỗi đau thật của nhà đầu tư cá nhân nhưng mới {n_pk}/{n_edu} mẫu dùng. Phải đi kèm bằng chứng cụ thể: "
     "lộ trình buổi học, bài tập trên Demo, kênh trao đổi nhận định. Không hứa lợi nhuận, không “AI làm thay”."),
    ("Đóng gói học viện như HDS, chạy bền như FTMS",
     "Đặt tên chương trình, chia lộ trình cấp độ (HD Academy: Tân binh → Chuyên gia). Ngoài QC ưu đãi, giữ vài bài uy tín "
     "(học viên, đối tác, kiến thức) chạy liên tục với nút nhắn tin như FTMS."),
    ("Cách chốt: tự test, không chép đối thủ",
     "Đối thủ chọn landing, Messenger hay form Facebook theo thói quen, không có số liệu kênh nào tốt hơn. "
     "Giữ cùng một mồi, chia ngân sách thử form Facebook và landing ngắn; đo chi phí mỗi đăng ký học và tỉ lệ mở tài khoản sau 14 ngày."),
]

WATCH = [
    ("AYP · Nguyễn Hữu Trí", "21/21 mẫu mới trong 14 ngày, hơn nửa số mẫu của nhóm đào tạo. Dùng câu chuyện học viên (chủ tiệm bánh, chủ công ty, tiến sĩ) dẫn về Intelligent Money. Xem mẫu nào sống qua 30 ngày."),
    ("Nguyễn Ngọc Nghĩa", "6/8 mẫu chạy trên 30 ngày (lâu nhất 64 ngày), mỗi mẫu nhân 3–6 bản: bền nhất nhóm chính."),
    ("FireAnt", "13/14 mẫu mới; quảng cáo thẳng “học chứng khoán hoàn toàn miễn phí” cùng FireAnt Education."),
    ("HDSecurities", "CTCK làm giống DSC nhất: HD Academy cho người mới, mẫu ra mắt chạy 42 ngày."),
]

# Deep dives: brands that keep ads alive longest or scale hardest. assets = ad ids (any copy of a design) or None = auto.
DEEP = [
    {"brand": "Nguyễn Ngọc Nghĩa", "why": "Bền nhất nhóm chính: 6/8 mẫu chạy trên 30 ngày (lâu nhất 64 ngày), mỗi mẫu 3–6 bản.",
     "flow": [("QC", "Ảnh poster sự kiện, caption chia mục 1-2-3 (thời gian, địa điểm, nội dung). 1 video vuông 2 phút nhân 6 bản. Hook “AI làm việc thay bạn”, “giao dịch hạnh phúc”."),
              ("Chốt", "Nút “Xem chi tiết / Đăng ký” → landing svcorp.vn, form 2 trường (tên, SĐT/Zalo)."),
              ("Offer", "Vé 68–100 nghìn “phí hội trường”, neo “khoá giá trị 5 triệu”; lớp offline 1 ngày, đổi đợt HCM / HN."),
              ("Sau đó", "Liên hệ qua Zalo; landing có mục cảnh báo mạo danh mời uỷ thác.")],
     "learn": ["Giữ một mẫu ổn định, chỉ đổi ngày và địa điểm theo đợt thay vì làm mẫu mới.",
               "Vé tượng trưng lọc người nghiêm túc hơn “miễn phí”, form vẫn cực ngắn."],
     "caution": "Hứa “AI/EA đặt lệnh thay”: rủi ro tuân thủ, DSC không nên dùng góc này.",
     "assets": ["903662092678655", "1838358770521956", "1734939418060833", "1154158653967356"]},
    {"brand": "AYP · Nguyễn Hữu Trí", "why": "Ra mẫu mạnh nhất: 21/21 mẫu mới trong 14 ngày, chiếm hơn nửa số mẫu nhóm đào tạo kỳ 08/12.",
     "flow": [("QC", "Chủ yếu ảnh đơn kèm caption dài kể chuyện học viên ở ngôi thứ nhất (chủ tiệm bánh quận 5, chủ công ty game, tiến sĩ); vài video dọc 2,5–3,5 phút."),
              ("Chốt", "Nút “Xem chi tiết” → landing ayp.vn có form (Intelligent Money, coaching 1-1); mỗi mẫu một link rút gọn link.ayp.vn để đo riêng."),
              ("Offer", "Chương trình tài chính cá nhân Intelligent Money, coaching 1-1; QC không nêu giá, không có ưu đãi."),
              ("Sau đó", "Tư vấn viên gọi lại từ form để chốt khoá.")],
     "learn": ["Câu chuyện người thật, nỗi lo cụ thể (lương về lại hết, buôn bán khó, tiền tích luỹ để không) dễ đọc hơn quảng cáo khoá học.",
               "Ra nhiều mẫu cùng lúc, mỗi mẫu một link đo riêng, rồi giữ mẫu sống lâu."],
     "caution": "Toàn mẫu mới dưới 14 ngày: chưa biết mẫu nào hiệu quả; nói về tài chính cá nhân rộng hơn chứng khoán.",
     "assets": ["1928532361462194", "2050225338974682", "1166786965709752", "2100843203898897"]},
    {"brand": "Cole.vn · Quant", "why": "6/6 mẫu chạy 30–61 ngày, 100% chốt qua Messenger, ngách rõ.",
     "flow": [("QC", "100% ảnh đơn infographic: lộ trình 12 buổi, module, đầu ra. Caption dài, dẫn số liệu JPMorgan, BIS để tạo uy tín."),
              ("Chốt", "Tiêu đề “Nhận tư vấn miễn phí ngay!” + nút “Gửi tin nhắn” → Messenger."),
              ("Offer", "Chuyên đề Quant trading 12 buổi; page mới “Cole Quantitative Trading” thêm “cam kết xây được bot, hỗ trợ 1-1”."),
              ("Sau đó", "Tư vấn viên chốt trong chat, không có landing.")],
     "learn": ["Nói đúng một nhóm khách (nhà đầu tư + người làm IT/Data) và giữ một offer, chỉ đổi góc caption.",
               "Chốt bằng người thật trong chat hợp với khoá giá cao, cần giải thích."],
     "caution": "Phải có đội trực chat; không có landing nên khó đo chuyển đổi.",
     "assets": ["1837245734083213", "1442275041172566", "1121620007521998", "2300199484255356"]},
    {"brand": "HDSecurities", "why": "CTCK duy nhất làm học viện bài bản; mẫu ra mắt chạy 42 ngày. Đối thủ trực tiếp của DSC.",
     "flow": [("QC", "Ảnh nhận diện HD Academy, lộ trình 4 cấp độ “Tân binh → Chuyên gia”, ảnh hướng dẫn từng bước đăng ký."),
              ("Chốt", "Đủ 3 tầng: Like trang (nhận biết) → bài kiến thức, landing hdacademy (cân nhắc) → Messenger (chuyển đổi)."),
              ("Offer", "Học miễn phí trọn đời nhưng cần tài khoản HD Invest (eKYC 3 phút); AI Mentor 24/7; tích HD Points; “nói không với phím hàng”."),
              ("Sau đó", "Vào app HD Invest để học và giao dịch.")],
     "learn": ["Đóng gói học viện thành sản phẩm có tên, cấp độ và phần thưởng.",
               "Có QC riêng cho từng tầng phễu thay vì dồn hết vào chuyển đổi."],
     "caution": "Bắt mở tài khoản trước khi học: DSC có thể khác biệt bằng cách mở khoá tân thủ cho mọi người.",
     "assets": ["1130556732734133", "968004236381882", "2320853525357740", "1480823857322745"]},
    {"brand": "FTMS Global", "why": "Tham chiếu: chạy bền nhất toàn bộ danh sách, 6/13 mẫu win, mẫu lâu nhất 153–232 ngày.",
     "flow": [("QC", "Phần lớn là bài đăng của page: ký kết với CFA Institute, IMA; recap workshop; học viên đỗ; bài kiến thức (“kẻ thù lớn nhất của nhà đầu tư là cảm xúc”)."),
              ("Chốt", "12/13 mẫu gắn nút “Gửi tin nhắn” → Messenger; 2 page tách theo cơ sở Hà Nội / Hồ Chí Minh."),
              ("Offer", "Lộ trình CFA, ACCA, CMA; so sánh hình thức học; ít khi dùng giảm giá."),
              ("Sau đó", "Tư vấn viên theo cơ sở chốt khoá.")],
     "learn": ["Ngoài QC ưu đãi, giữ bài uy tín và kiến thức chạy liên tục để luôn có người nhắn tin.",
               "Bằng chứng (đối tác, học viên) làm nội dung QC chứ không chỉ để trên website."],
     "caution": "Chạy lâu có thể do để chế độ đẩy bài mặc định; không chứng minh chi phí mỗi lead tốt.",
     "assets": None},
]


# ───────────────────────── data ─────────────────────────

def tier(d) -> str:
    if d["days"] >= 60 or (d["days"] >= 30 and d["n_ads"] >= 2):
        return "win"
    return "len" if d["days"] >= 14 else "test"


def score(d) -> float:
    return d["days"] * (1 + math.log(max(d["n_ads"], 1)))


def type_of(brand: str, seg: str) -> str:
    return BRAND_TYPE.get(brand) or SEG_TYPE.get(seg, "")


def channel(d) -> str:
    return crd.CHANNEL.get(d["objective"], "Xem video, tương tác")


def facts(D):
    B = {b["brand"]: b for b in D["brands"]}
    ds = [d for d in D["_designs"] if d["seg"] != "warn"]
    for d in ds:
        d["tier"], d["score"], d["type"] = tier(d), score(d), type_of(d["brand"], d["seg"])
        assert d["type"], d["brand"]  # every brand must have a type
    main = [d for d in ds if d["seg"] in MAIN]
    edu = [d for d in main if d["edu"]]
    brands_main = [b for b in D["brands"] if b["seg"] in MAIN]
    assert sorted(n for m in MODELS for n in m[1]) == sorted(b["brand"] for b in brands_main)
    by_id = {}
    for d in ds:
        for a in d.get("ad_ids", [d["ad_archive_id"]]):
            by_id[a] = d
    return {
        "B": B, "ds": ds, "main": main, "by_id": by_id,
        "brands": len(brands_main), "designs": len(main), "ads": sum(b["ads"] for b in brands_main), "edu": len(edu),
        "new14": round(100 * sum(1 for d in main if d["days"] <= 14) / len(main)),
        "d30": sum(1 for d in main if d["days"] >= 30),
        "ch": Counter(channel(d) for d in main),
        "hk": {h: sum(1 for d in edu if h in d["hook_tags"]) for h in D["hooks_order"]},
        "of": {o: sum(1 for d in edu if o in d["offer_tags"]) for o in D["offers_order"]},
        "ctck_designs": sum(1 for d in main if d["seg"] == "ctck"),
        "cc_designs": sum(1 for d in ds if d["seg"] == "cc"),
    }


def agg(dd):
    t = Counter(d["tier"] for d in dd)
    s = Counter(d["stage"] for d in dd)
    ch = Counter(channel(d) for d in dd)
    return {"n": len(dd), "tiers": [t.get(k, 0) for k, _, _ in TIERS], "stages": [s.get(k, 0) for k in STAGE_COL],
            "top_ch": ch.most_common(1)[0][0] if ch else "—",
            "top_ch_pct": round(100 * ch.most_common(1)[0][1] / len(dd)) if dd else 0,
            "video": round(100 * sum(1 for d in dd if d["format"] == "Video") / len(dd)) if dd else 0,
            "max_days": max((d["days"] for d in dd), default=0)}


def type_rows(F):
    rows = []
    for k, name, col, is_main in TYPES:
        dd = [d for d in F["ds"] if d["type"] == k]
        base = [d for d in F["ds"] if TYPE[d["type"]][2] == is_main]
        brands = sorted({d["brand"] for d in dd}, key=lambda b: -sum(1 for d in dd if d["brand"] == b))
        rows.append({"key": k, "name": name, "col": col, "main": is_main, "brands": brands,
                     "share": round(100 * len(dd) / len(base)), **agg(dd)})
    return rows


def brand_rows(F):
    rows = []
    for k, *_ in TYPES:
        names = sorted({d["brand"] for d in F["ds"] if d["type"] == k},
                       key=lambda b: (-sum(1 for d in F["ds"] if d["brand"] == b and d["tier"] == "win"),
                                      -sum(1 for d in F["ds"] if d["brand"] == b)))
        for b in names:
            dd = [d for d in F["ds"] if d["brand"] == b]
            rows.append({"brand": b, "type": k, "model": MODEL_OF.get(b, "—"), "pages": len(F["B"][b]["pages"]), **agg(dd)})
    return rows


def pick_winners(pool, n, per_brand):
    out, cnt = [], Counter()
    for d in sorted(pool, key=lambda d: ([t for t, _, _ in TIERS].index(d["tier"]), -d["score"])):
        # every "win" design is shown; the per-brand cap only thins out "rising" ones
        if d["tier"] == "test" or not d.get("thumb") or (d["tier"] != "win" and cnt[d["brand"]] >= per_brand):
            continue
        out.append(d)
        cnt[d["brand"]] += 1
        if len(out) == n:
            break
    return out


CONV = "Chuyển đổi"


def is_conv(d) -> bool:
    return d["stage"] == CONV


def winners(F):
    """Winning ads = conversion ads only (form, message, landing with form); branding ads are shown in deep dives."""
    core = pick_winners([d for d in F["main"] if is_conv(d)], 8, 2)
    ref = pick_winners([d for d in F["ds"] if d["seg"] not in MAIN and is_conv(d)], 4, 1)
    return core, ref


def deep_split(F, spec, n=4):
    """Split a brand's designs into conversion vs branding (awareness + consideration); hand-picked ids first."""
    pref = spec["assets"] or []
    rank = lambda d: (min((pref.index(a) for a in d.get("ad_ids", []) if a in pref), default=99), -d["score"])
    dd = sorted([d for d in F["ds"] if d["brand"] == spec["brand"] and d.get("thumb")], key=rank)
    out = []
    for part in ([d for d in dd if is_conv(d)], [d for d in dd if not is_conv(d)]):
        pick = part[:n]
        vid = next((d for d in part if d["format"] == "Video"), None)
        if vid and vid not in pick and len(pick) == n:  # always show at least one video when the brand runs one
            pick[-1] = vid
        out.append(pick)
    return out


def split_stats(dd):
    conv = [d for d in dd if is_conv(d)]
    br = [d for d in dd if not is_conv(d)]
    tc = Counter(d["tier"] for d in conv)
    sc = Counter(d["stage"] for d in br)
    return conv, br, tc, sc


def hook_line(d) -> str:
    t = (d.get("title") or "").strip()
    if len(t) < 12:
        t = (d.get("body") or "").strip().split("\n")[0]
    t = t.strip(" 🚀💥🎯🔥🎉✨📲🌱🎓🔎")
    return t[:90] + ("…" if len(t) > 90 else "")


def fmt_meta(d) -> str:
    f = d["format"]
    if f == "Video" and d.get("video_duration"):
        f = f"Video {round(float(d['video_duration']))} giây" + (f" · {d['aspect'].split(' ')[0]}" if d.get("aspect") else "")
    return f"{d['days']} ngày · {d['n_ads']} bản · {f}"


# ───────────────────────── videos (optional) ─────────────────────────

def video_file(d) -> Path | None:
    f = VID / f"{d['ad_archive_id']}.mp4"
    return f if f.exists() else None


def download_videos(designs):
    """Signed fbcdn URLs expire a few days after the crawl: run right after competitor_intel analyze."""
    VID.mkdir(exist_ok=True)
    ok = 0
    for d in designs:
        if d["format"] != "Video" or video_file(d):
            continue
        for url in (d.get("video_urls") or "").split():
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=60).read()
                (VID / f"{d['ad_archive_id']}.mp4").write_bytes(data)
                ok += 1
                break
            except Exception as e:  # expired or blocked: keep the thumbnail
                print("  video skipped", d["ad_archive_id"], type(e).__name__)
    print(f"videos downloaded: {ok}")


# ───────────────────────── HTML ─────────────────────────

def b64(path: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()


def chip(brand, k=None):
    k = k or BRAND_TYPE.get(brand) or ""
    col = TYPE[k][1] if k in TYPE else "#8a918f"
    return f'<span class="chip"><i style="background:{col}"></i>{E(brand)}</span>'


def sbar(parts, total=None):
    """Stacked bar, parts = [(label, n, colour)]; width relative to the row's own total (100%)."""
    total = total or sum(n for _, n, _ in parts) or 1
    segs = "".join(f'<span style="flex:{n};background:{c}" title="{E(l)}: {n} ({round(100 * n / total)}%)"></span>'
                   for l, n, c in parts if n)
    nums = " · ".join(str(n) for _, n, _ in parts)
    return f'<div class="sb">{segs}</div><small>{nums}</small>'


def tier_bar(t):
    return sbar([(n, v, c) for (_, n, c), v in zip(TIERS, t)])


def stage_bar(s):
    return sbar([(k, v, c) for (k, c), v in zip(STAGE_COL.items(), s)])


def legend():
    t = "".join(f'<span class="lg"><i style="background:{c}"></i>{E(n)}</span>' for _, n, c in TIERS)
    s = "".join(f'<span class="lg"><i style="background:{c}"></i>{E(k)}</span>' for k, c in STAGE_COL.items())
    return f'<p class="legend"><b>Độ bền mẫu:</b> {t} &nbsp; <b>Tầng phễu:</b> {s}</p>'


def type_legend():
    return '<p class="legend"><b>Màu theo loại bên chạy:</b> ' + "".join(
        f'<span class="lg"><i style="background:{c}"></i>{E(n)}</span>' for _, n, c, _ in TYPES) + "</p>"


def table(headers, rows, raw=False, cls=""):
    cell = (lambda c: c) if raw else (lambda c: E(str(c)))
    return (f'<div class="table {cls}"><table><thead><tr>' + "".join(f"<th>{E(h)}</th>" for h in headers) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{cell(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def grid(cards, cols=2):
    return f'<div class="grid g{cols}">' + "".join(f"<article><b>{E(t)}</b><p>{E(p)}</p></article>" for t, p in cards) + "</div>"


def model_rows(F):
    rows = []
    for name, names, how, pro, con in MODELS:
        n = sum(F["B"][b]["designs"] for b in names)
        who = ", ".join(f"{b} ({F['B'][b]['designs']})" for b in names)
        rows.append((name, f"{len(names)} brand, {n} mẫu", who, how, pro, con))
    return rows


def how_rows(F):
    hk, of, ch, n, nd = F["hk"], F["of"], F["ch"], F["edu"], F["designs"]
    return [
        ("Thông điệp",
         f"Phương pháp đầu tư cụ thể ({hk['Phương pháp đầu tư cụ thể']}/{n} mẫu), người mới bắt đầu từ 0 ({hk['Người mới, bắt đầu từ 0']}), "
         f"uy tín người dạy ({hk['Uy tín giảng viên, thành tích học viên']}), AI & công nghệ ({hk['AI & công nghệ']}).",
         f"Thoát phụ thuộc phím hàng ({hk['Thoát phụ thuộc ‘phím hàng’']}/{n}); mục tiêu tài chính cá nhân ({hk['Mục tiêu tài chính cá nhân']})."),
        ("Mồi / ưu đãi",
         f"Học thử, tham dự miễn phí ({of['Học thử / tham dự miễn phí']}), giới hạn suất, hạn chót ({of['Giới hạn suất / hạn chót']}), "
         f"tư vấn lộ trình miễn phí ({of['Tư vấn lộ trình miễn phí']}). Landing neo “trị giá 5 triệu”, đồng hồ đếm ngược.",
         f"Tặng tài liệu, ebook ({of['Tặng tài liệu / ebook / template']}); không QC nào ghi học phí; chỉ landing AFA công bố giá (landing đọc 22/11)."),
        ("Cách chốt",
         f"Landing có form ({ch['Landing page có form']}/{nd} mẫu, phần lớn của AYP và Nguyễn Ngọc Nghĩa), Messenger ({ch['Nhắn tin Messenger']}, chủ yếu Cole.vn, Da Vinci), "
         + (f"form ngay trên Facebook ({ch['Form ngay trên Facebook']})." if ch['Form ngay trên Facebook'] else "không mẫu nào dùng form ngay trên Facebook (22/11 còn Đặng Trọng Khang)."),
         "Không có số liệu chi phí / chuyển đổi của đối thủ để biết kênh nào tốt hơn."),
        ("Sau đăng ký",
         "Form 2–4 trường cho mồi miễn phí; gửi link qua SMS, email rồi kéo vào nhóm Zalo kín để nuôi và bán khoá (theo landing đọc 22/11: Đặng Trọng Khang, Phạm Thành Biên, Da Vinci).",
         "Khoá đắt (AYP) hỏi 9 trường để lọc trước khi tư vấn viên gọi."),
    ]


def ad_card(d, img):
    vf = video_file(d)
    thumb = img(d["thumb"])
    if vf:
        media = f'<video controls preload="none" poster="{thumb}" src="../videos/{vf.name}"></video>'
    else:
        play = '<b class="play">▶</b>' if d["format"] == "Video" else ""
        media = f'<a href="{E(d.get("library_link") or "")}" class="th"><img src="{thumb}" alt="">{play}</a>'
    return (f'<figure class="card">{media}<figcaption>{chip(d["brand"], d["type"])}'
            f'<span class="tier t-{d["tier"]}">{TIER_NAME[d["tier"]]}</span>'
            f'<span class="m">{E(fmt_meta(d))}</span><span class="m">{E(d["stage"])} → {E(channel(d))}</span>'
            f'<span class="hk">“{E(hook_line(d))}”</span></figcaption></figure>')


def deep_html(F, spec, img):
    b = spec["brand"]
    k = type_of(b, F["B"][b]["seg"])
    dd = [d for d in F["ds"] if d["brand"] == b]
    a = agg(dd)
    pages = len(F["B"][b]["pages"])
    kpi = (f"{a['n']} mẫu · {F['B'][b]['ads']} QC · {pages} page · lâu nhất {a['max_days']} ngày · "
           f"{a['video']}% video · chốt chính: {a['top_ch']} ({a['top_ch_pct']}%)")
    flow = "".join(f"<li><b>{E(s)}</b>{E(t)}</li>" for s, t in spec["flow"])
    learn = "".join(f"<li>{E(x)}</li>" for x in spec["learn"])
    conv, br, tc, sc = split_stats(dd)
    pc, pb = deep_split(F, spec)
    ch = Counter(channel(d) for d in conv).most_common(1)
    conv_head = (f"<h4>QC chuyển đổi · {len(conv)} mẫu</h4><p class='sub'>win {tc.get('win', 0)} · đang lên {tc.get('len', 0)} · "
                 f"đang test {tc.get('test', 0)}" + (f" · chốt qua {E(ch[0][0])}" if ch else "") + "</p>")
    br_head = (f"<h4>QC branding / nuôi · {len(br)} mẫu</h4><p class='sub'>nhận biết {sc.get('Nhận biết', 0)} · cân nhắc {sc.get('Cân nhắc', 0)} · "
               f"lâu nhất {max((d['days'] for d in br), default=0)} ngày</p>")
    br_body = (f'<div class="cards">{"".join(ad_card(d, img) for d in pb)}</div>' if pb
               else '<p class="none">Không chạy QC branding: toàn bộ mẫu đang chạy đều đẩy thẳng về chuyển đổi.</p>')
    return (f'<article class="deep" style="border-top-color:{TYPE[k][1]}"><h3>{chip(b, k)} <small>{E(TYPE[k][0])}</small></h3>'
            f'<p class="why">{E(spec["why"])}</p><p class="kpi">{E(kpi)}</p>'
            f'<div class="dcols"><div><h4>Cách họ triển khai</h4><ol class="flow">{flow}</ol></div>'
            f'<div><h4>Học được gì</h4><ul>{learn}</ul><p class="caution"><b>Lưu ý:</b> {E(spec["caution"])}</p></div></div>'
            f'<div class="split"><div class="sp conv">{conv_head}<div class="cards">{"".join(ad_card(d, img) for d in pc)}</div></div>'
            f'<div class="sp brd">{br_head}{br_body}</div></div></article>')


def share_cell(n, share, col, base_label):
    return (f'<div class="share"><b>{share}%</b><span class="sbar"><i style="width:{share}%;background:{col}"></i></span></div>'
            f'<small>{n} mẫu {base_label}</small>')


def type_table(TR, base_label, with_path=False):
    head = ["Loại bên chạy", "Brand", "Số mẫu", "Tỉ trọng", "Độ bền mẫu (win · lên · test)", "Tầng phễu (NB · CN · CĐ)", "Chốt chính"]
    rows = []
    for r in TR:
        row = [chip(r["name"].replace(" (tham chiếu)", ""), r["key"]),
               ", ".join(E(b) for b in r["brands"][:6]) + ("…" if len(r["brands"]) > 6 else ""),
               f'<span class="big">{r["n"]}</span><small>{len(r["brands"])} brand</small>',
               share_cell(r["n"], r["share"], r["col"], base_label),
               tier_bar(r["tiers"]), stage_bar(r["stages"]), f'{E(r["top_ch"])}<small>{r["top_ch_pct"]}% mẫu</small>']
        rows.append(row)
    return table(head, rows, raw=True)


def brand_table(BR, with_model=True):
    head = ["Brand"] + (["Mô hình"] if with_model else []) + ["Mẫu", "Win", "Lâu nhất (ngày)", "Độ bền mẫu", "Tầng phễu", "Chốt chính", "Video"]
    out, cur = [], None
    for r in BR:
        if r["type"] != cur:
            cur = r["type"]
            out.append(f'<tr class="grp"><td colspan="{len(head)}">{E(TYPE[cur][0].replace(" (tham chiếu)", ""))}</td></tr>')
        cells = [chip(r["brand"], r["type"])] + ([E(r["model"])] if with_model else []) + [
            f'<span class="n">{r["n"]}</span>', str(r["tiers"][0] or "–"), str(r["max_days"]),
            tier_bar(r["tiers"]), stage_bar(r["stages"]), E(r["top_ch"]), f'{r["video"]}%']
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    return ('<div class="table"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join(out) + "</tbody></table></div>")


CSS = ('main{max-width:1160px;margin:auto;padding:40px 28px}header{background:#272d2b;color:white;padding:32px}h1{font-size:34px;max-width:880px;margin:18px 0}'
       '.eyebrow{font-size:12px;letter-spacing:1px;color:#8cffcc}.lead{font-size:18px}.stats,.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.g2{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}'
       '.stats{margin-top:26px}.stats div{border-top:1px solid #69726d;padding-top:12px}.stats b,.stats span{display:block}.stats b{font-size:22px}.stats span{font-size:12px;color:#d1d8d4}'
       'nav{display:flex;flex-wrap:wrap;gap:20px;padding:20px 0;border-bottom:1px solid var(--line)}h2{font-size:25px}p{line-height:1.65}.muted{font-size:12px;color:var(--ink-muted)}'
       '.table{overflow:auto}table{min-width:680px}th{white-space:normal}td,th{padding:10px 12px}.t1 td:first-child{font-weight:700}'
       'article{background:#f3f4f4;padding:20px;border-top:3px solid #1bbe72}article p{font-size:14px;margin-bottom:0}'
       '.takeaway{padding:20px;background:#eafff4;border-left:4px solid #1bbe72;margin:24px 0;font-weight:600}'
       'details{padding:16px;background:#f3f4f4;margin:16px 0}summary{cursor:pointer;font-weight:600}footer{margin-top:36px;border-top:1px solid var(--line);padding:20px 0;font-size:12px}li{margin:8px 0}'
       '.chip{display:inline-flex;align-items:center;gap:6px;font-weight:700;white-space:nowrap}.chip i{width:11px;height:11px;border-radius:3px;display:inline-block;flex:none}'
       '.legend{font-size:13px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}.lg{display:inline-flex;align-items:center;gap:5px}.lg i{width:12px;height:12px;border-radius:3px;display:inline-block}'
       '.sb{display:flex;gap:2px;height:12px;min-width:120px}.sb span{display:block;min-width:3px}.sb span:first-child{border-radius:4px 0 0 4px}.sb span:last-child{border-radius:0 4px 4px 0}'
       '.sb span:only-child{border-radius:4px}td small,.dbars small{font-size:11px;color:var(--ink-muted);display:block}'
       'tr.grp td{background:var(--surface-alt);font-weight:700;font-size:13px}td.n{text-align:right;white-space:nowrap}'
       '.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:16px 0}.card{margin:0;background:#fff}'
       '.card img,.card video{width:100%;aspect-ratio:1/1;object-fit:cover;display:block;border:1px solid var(--line);background:#000}'
       '.th{position:relative;display:block}.play{position:absolute;left:8px;bottom:8px;background:rgba(39,45,43,.85);color:#fff;font-size:12px;padding:3px 8px;border-radius:4px}'
       '.card figcaption{font-size:13px;line-height:1.45;padding:8px 2px;display:flex;flex-direction:column;gap:2px}.card .m{color:var(--ink-muted);font-size:12px}.card .hk{font-size:12.5px}'
       '.tier{align-self:flex-start;font-size:11px;font-weight:700;padding:1px 7px;border-radius:4px;margin:2px 0}.t-win{background:#1d4130;color:#fff}.t-len{background:#1bbe72;color:#272d2b}.t-test{background:#bfe9d2;color:#272d2b}'
       '.deep{background:#fff;border:1px solid var(--line);border-top:4px solid;margin:22px 0;padding:20px}.deep h3{margin:0 0 6px;font-size:19px}.deep h3 small{font-weight:400;color:var(--ink-muted);font-size:13px;margin-left:6px}'
       '.deep .why{font-weight:600;margin:0}.deep .kpi{font-size:13px;color:var(--ink-muted);margin:2px 0 10px}.dbars{display:grid;grid-template-columns:1fr 1fr;gap:20px;max-width:560px}'
       '.dcols{display:grid;grid-template-columns:3fr 2fr;gap:24px}.deep h4{margin:14px 0 4px;color:var(--ink)}.flow{padding-left:18px}.flow li{font-size:14px}.flow b{display:inline-block;min-width:60px}'
       '.deep ul li{font-size:14px}.caution{font-size:13px;background:#f3f4f4;padding:8px 10px}'
       '.split{display:grid;grid-template-columns:1fr;gap:10px;margin-top:14px}.sp{padding:12px 14px;border-left:4px solid}.sp h4{margin:0}.sp .sub{font-size:12px;color:var(--ink-muted);margin:0}'
       '.sp.conv{border-color:#272d2b;background:#f7f8f8}.sp.brd{border-color:#c9cecc;background:#fff;border-top:1px dashed var(--line)}.sp .cards{margin:10px 0 0}.none{font-size:13px;color:var(--ink-muted);margin:8px 0 0}'
       '.big{font-size:22px;font-weight:700;line-height:1}.share{display:flex;align-items:center;gap:8px}.share b{font-size:18px;min-width:44px}'
       '.sbar{flex:1;min-width:80px;height:10px;background:var(--track);border-radius:4px;overflow:hidden}.sbar i{display:block;height:100%;border-radius:4px}'
       '.block{margin:22px 0;padding:22px 24px;border:1px solid var(--line)}.block>h3:first-child{margin-top:0;font-size:19px}.block .scope{font-size:13px;color:var(--ink-muted);margin:0 0 10px}'
       '.block.main{border-top:4px solid #272d2b}.block.ref{background:#f6f6f4;border-top:4px dashed #c9cecc}.block.ref .tag{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.5px;background:#e6e8e7;padding:2px 8px;border-radius:4px;margin-bottom:6px}'
       '.block.ref table{background:transparent}'
       '@media(max-width:760px){main{padding:16px}.g2,.g3,.stats,.dcols{grid-template-columns:1fr}.cards{grid-template-columns:1fr 1fr}header{padding:24px}h1{font-size:28px}}'
       '@media print{@page{size:A4;margin:12mm}main{padding:0}body{font-size:10pt}header{background:white;color:#272d2b;padding:0}.eyebrow,.stats span{color:#272d2b}'
       'nav{display:none}h2{break-after:avoid}tr,article,figure{break-inside:avoid}.deep{break-inside:auto}table{min-width:0;font-size:8.5pt}td,th{padding:5px}a{color:inherit}.muted{font-size:9pt}'
       'details{padding:8px}details>*:not(summary){display:block}.sb{min-width:70px}.block{padding:10px;break-inside:auto}}')


def build_html(D, F, path: Path):
    T = D["totals"]
    img = lambda rel: b64(PROJ / rel)
    TR = type_rows(F)
    BR = brand_rows(F)
    core, ref = winners(F)
    TRm, TRr = [r for r in TR if r["main"]], [r for r in TR if not r["main"]]
    BRm = [r for r in BR if TYPE[r["type"]][2]]
    BRr = [r for r in BR if not TYPE[r["type"]][2]]
    kol = next(r for r in TR if r["key"] == "kol")
    cc = next(r for r in TR if r["key"] == "cc")
    win_main = sum(1 for d in F["main"] if d["tier"] == "win")
    test_main = round(100 * sum(1 for d in F["main"] if d["tier"] == "test") / F["designs"])
    conv = {r["key"]: round(100 * r["stages"][2] / r["n"]) for r in TR}
    conv_main = [d for d in F["main"] if is_conv(d)]
    win_conv = sum(1 for d in conv_main if d["tier"] == "win")
    n_ref = sum(r["n"] for r in TRr)
    legend_m = '<p class="legend">' + "".join(f'<span class="lg"><i style="background:{r["col"]}"></i>{E(r["name"])}</span>' for r in TRm) + "</p>"
    legend_r = '<p class="legend">' + "".join(f'<span class="lg"><i style="background:{r["col"]}"></i>{E(r["name"].replace(" (tham chiếu)", ""))}</span>' for r in TRr) + "</p>"
    path_m = table(["Loại bên chạy", "Tầng phễu (NB · CN · CĐ)", "Đường đi điển hình từ QC tới bán khoá"],
                   [(chip(r["name"], r["key"]), stage_bar(r["stages"]), E(PATHS[r["key"]])) for r in TRm], raw=True)
    path_r = table(["Loại bên chạy", "Đường đi điển hình"],
                   [(chip(r["name"].replace(" (tham chiếu)", ""), r["key"]), E(PATHS[r["key"]])) for r in TRr], raw=True)
    ideas = [(t, p.format(n_pk=F["hk"]["Thoát phụ thuộc ‘phím hàng’"], n_edu=F["edu"])) for t, p in IDEAS]
    excl = "".join(f"<li><b>{E(a)}</b>: {E(b)}</li>" for a, b in D["excluded"])
    deep = "".join(deep_html(F, s, img) for s in DEEP)

    body = f'''
<header><div class="eyebrow">KHOÁ HỌC CHỨNG KHOÁN / FACEBOOK ADS · BẢN RÚT GỌN · DỮ LIỆU {DATE}</div>
<h1>Khoá học chứng khoán 08/12: nhóm đào tạo co lại, AYP ra hơn nửa số mẫu</h1>
<p class="lead">Thị trường nhỏ và còn đang thử: {test_main}% mẫu của nhóm chính mới chạy dưới 14 ngày, chỉ {win_conv} mẫu chuyển đổi đạt mức “win”. Đề xuất DSC dùng <b>khoá tân thủ miễn phí làm mồi</b>, nối sang mở tài khoản sau, với thông điệp <b>tự ra quyết định, không phụ thuộc phím hàng</b>.</p>
<div class="stats"><div><b>{F['brands']} brand · {F['designs']} mẫu QC</b><span>nhóm chính: cá nhân, học viện, CTCK ({F['ads']} QC tính cả bản nhân)</span></div>
<div><b>{len(conv_main)} mẫu chuyển đổi · {win_conv} win</b><span>win = chạy ≥ 60 ngày, hoặc ≥ 30 ngày và ≥ 2 bản</span></div>
<div><b>2 CTCK</b><span>HDSecurities, FireAnt dùng khoá học kéo khách</span></div></div></header>
<nav><a href="#market">1. Ai đang chạy?</a><a href="#funnel">2. Phễu & cách chốt</a><a href="#win">3. Ads chuyển đổi đang win</a><a href="#deep">4. Đi sâu bên hiệu quả</a><a href="#dsc">5. DSC nên thử gì?</a><a href="#watch">6. Theo dõi</a></nav>

<section id="market"><h2>1. Ai đang quảng cáo khoá học chứng khoán?</h2>
{legend()}
<div class="block main"><h3>Nhóm chính · bên bán khoá học chứng khoán</h3>
<p class="scope">{F['brands']} brand, {F['designs']} mẫu. Tỉ trọng tính trên {F['designs']} mẫu của nhóm này.</p>
{legend_m}
{type_table(TRm, "/ " + str(F['designs']))}
<div class="takeaway">Cá nhân / KOL chiếm {kol['share']}% mẫu và chốt mạnh nhất ({conv['kol']}% mẫu ở tầng chuyển đổi). CTCK mới có 2 bên, phần lớn mẫu còn ở tầng nhận biết.</div>
<h4>Theo brand</h4>
<p class="muted">“Win” và “lâu nhất” đo bằng số ngày QC đang chạy tại ngày cào, không phải số liệu hiệu quả. Mô hình M1/M2/M3 xem bảng dưới.</p>
{brand_table(BRm)}
<h4>Theo mô hình kinh doanh</h4>
{table(["Mô hình", "Quy mô", "Brand (mẫu)", "Cách làm", "Ưu điểm", "Nhược điểm"], model_rows(F), cls="t1")}
</div>

<div class="block ref"><span class="tag">THAM CHIẾU · KHÔNG TÍNH VÀO NHÓM CHÍNH</span><h3>Ngoài ngành chứng khoán: chứng chỉ tài chính, Forex / hàng hoá</h3>
<p class="scope">{len(BRr)} brand, {n_ref} mẫu. Dùng để học cách chạy bền; tỉ trọng tính trên {n_ref} mẫu tham chiếu.</p>
{legend_r}
{type_table(TRr, "/ " + str(n_ref))}
<p><b>Trung tâm chứng chỉ chạy bền nhất:</b> {cc['tiers'][0]} mẫu win, chủ yếu FTMS. Nhóm Forex / vàng có nhiều mẫu hứa lợi nhuận: chỉ để tránh.</p>
<details><summary>Xem {len(BRr)} brand tham chiếu</summary>{brand_table(BRr, with_model=False)}</details>
</div>
</section>

<section id="funnel"><h2>2. Phễu và cách chốt khách</h2>
{path_m}
<p class="muted">NB = nhận biết (xem video, tương tác, like trang) · CN = cân nhắc (đọc bài, landing không form) · CĐ = chuyển đổi (form, nhắn tin, landing có form). Trong báo cáo, NB + CN gọi chung là QC branding / nuôi. Suy ra từ nút CTA và trang đích, vì Meta không công bố mục tiêu chiến dịch.</p>
<h3>Nhóm chính nói gì, chốt thế nào</h3>
{table(["", "Đang phổ biến", "Ít dùng / còn trống"], how_rows(F), cls="t1")}
<details><summary>Đường đi của nhóm tham chiếu</summary>{path_r}</details>
</section>

<section id="win"><h2>3. Ads chuyển đổi nào đang win?</h2>
<p>Chỉ xét <b>QC chuyển đổi</b> (form, nhắn tin, landing có form): {len(conv_main)}/{F['designs']} mẫu nhóm chính. QC branding xem ở phần 4. <b>Win</b> = chạy ≥ 60 ngày, hoặc ≥ 30 ngày và có ≥ 2 bản; <b>đang lên</b> = 14–59 ngày. Đây là tín hiệu đối thủ giữ mẫu lại, không phải bằng chứng chi phí tốt. Bấm ảnh để mở QC trên Meta Ad Library; nhãn ▶ là video.</p>
<div class="block main"><h3>Nhóm chính · {win_conv} mẫu win, còn lại là mẫu đang lên</h3>
<div class="cards">{"".join(ad_card(d, img) for d in core)}</div></div>
<div class="block ref"><span class="tag">THAM CHIẾU</span><h3>Ngoài ngành chứng khoán</h3>
<div class="cards">{"".join(ad_card(d, img) for d in ref)}</div></div>
<div class="takeaway">QC chuyển đổi sống lâu ở nhóm chính đều là offer rõ ràng, lặp lại theo đợt (lớp offline 1 ngày, chuyên đề 12 buổi, học viện ra mắt). Ở ngoài ngành, mẫu bền nhất là bài uy tín và kiến thức gắn nút nhắn tin (FTMS), không phải QC giảm giá.</div>
</section>

<section id="deep"><h2>4. Đi sâu vào các bên chạy hiệu quả</h2>
<p>Chọn theo số mẫu win, tốc độ scale và mức liên quan tới DSC: 2 cá nhân, 1 học viện, 1 CTCK và 1 trung tâm chứng chỉ để tham chiếu. Mỗi bên tách <b>QC chuyển đổi</b> (form, nhắn tin, landing có form) và <b>QC branding / nuôi</b> (nhận biết, cân nhắc).</p>
{deep}
</section>

<section id="dsc"><h2>5. DSC nên thử gì?</h2>
{grid(ideas)}
<p><b>Tránh:</b> hứa lợi nhuận, “AI / bot đặt lệnh thay bạn”, neo giá ảo kiểu “khoá trị giá 5 triệu” khi DSC vốn dạy miễn phí. Đây là hướng thử rút ra từ QC đang chạy, chưa có số liệu hiệu quả của đối thủ.</p>
</section>

<section id="watch"><h2>6. Theo dõi tiếp</h2>
{table(["Đối thủ", "Vì sao cần theo dõi"], WATCH, cls="t1")}
<p>Cào lại sau 2–4 tuần để xem mẫu nào còn chạy: mẫu sống trên 30 ngày là mẫu đối thủ giữ lại, đáng học trước.</p>
<details><summary>Phạm vi dữ liệu và loại trừ</summary>
<ul><li>Meta Ad Library, Việt Nam, chỉ QC đang chạy ngày {DATE}. Toàn bộ danh sách: {T['brands']} brand, {T['pages']} fanpage (tính cả nhóm tham chiếu).</li>
<li>Tỉ lệ tính theo mẫu thiết kế (một hình / video, có thể nhân thành nhiều QC). Cách chốt và tầng phễu suy ra từ nút CTA và trang đích; thông điệp, ưu đãi gắn nhãn bằng từ khoá, đã đối chiếu mẫu.</li>
<li>Page “Bí Mật Đầu Tư CK” dẫn về dangtrongkhang.vn nên được gộp vào brand Đặng Trọng Khang.</li>
{excl}</ul></details>
<p><a href="../bao_cao.html">Báo cáo đầy đủ</a> · <a href="../report.html">Chi tiết từng quảng cáo</a> · <a href="{STEM}_slides.pdf">Slide rút gọn</a></p>
</section>
<footer>DSC · Khoá học chứng khoán trên Facebook Ads · Bản rút gọn · dữ liệu {DATE}</footer>
'''
    fonts = "".join('@font-face{font-family:"Plus Jakarta Sans";font-weight:' + str(w) + ";src:url(data:font/ttf;base64,"
                    + base64.b64encode((ROOT / "fonts" / f"PlusJakartaSans-{n}.ttf").read_bytes()).decode() + ")}"
                    for n, w in [("Regular", 400), ("SemiBold", 600), ("Bold", 700)])
    doc = ('<!doctype html><html lang="vi" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f"<title>Khoá học chứng khoán · Facebook Ads · Bản rút gọn {DATE}</title><style>{fonts}{BASE_CSS}{CSS}</style></head>"
           f"<body>{BRAND_STRIP}<main>{body}</main></body></html>")
    path.write_text(doc, encoding="utf-8")


# ───────────────────────── charts for slides ─────────────────────────

def chart_brands(F, path, main=True, h=5.6):
    BR = [r for r in brand_rows(F) if TYPE[r["type"]][2] == main][::-1]
    fig, ax = plt.subplots(figsize=(11.6, h), dpi=150)
    y = range(len(BR))
    left = [0] * len(BR)
    for i, (_, name, col) in enumerate(TIERS):
        v = [r["tiers"][i] for r in BR]
        ax.barh(y, v, left=left, color=col, height=.68, edgecolor="white", linewidth=1.2, label=name)
        left = [a + b for a, b in zip(left, v)]
    for yy, r in zip(y, BR):
        ax.text(r["n"] + .8, yy, f'{r["n"]} mẫu' + (f' · {r["tiers"][0]} win' if r["tiers"][0] else ""), va="center", fontsize=8, color="#5b6260")
    ax.set_yticks(list(y), [r["brand"] for r in BR], fontsize=8.5)
    tr = blended_transform_factory(ax.transAxes, ax.transData)
    for yy, r in zip(y, BR):
        ax.add_patch(plt.Rectangle((-0.235, yy - .28), .012, .56, transform=tr, clip_on=False, color=TYPE[r["type"]][1]))
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xticks([0, 5, 10, 20, 50, 100], ["0", "5", "10", "20", "50", "100"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#e6e8e7", linewidth=.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.set_xlabel("Số mẫu đang chạy (thang log)", fontsize=9, color="#5b6260")
    fig.tight_layout()
    fig.subplots_adjust(left=.25)
    fig.savefig(path)
    plt.close(fig)


def chart_types(F, path, main=True, h=3.6):
    TR = [r for r in type_rows(F) if r["main"] == main][::-1]
    fig, axes = plt.subplots(1, 2, figsize=(11.6, h), dpi=150, sharey=True)
    for ax, (title, key, cats) in zip(axes, [("Độ bền mẫu", "tiers", [(n, c) for _, n, c in TIERS]),
                                             ("Tầng phễu", "stages", list(STAGE_COL.items()))]):
        left = [0] * len(TR)
        for i, (name, col) in enumerate(cats):
            v = [100 * r[key][i] / r["n"] for r in TR]
            ax.barh(range(len(TR)), v, left=left, color=col, height=.62, edgecolor="white", linewidth=1.5, label=name)
            for yy, (l, w) in enumerate(zip(left, v)):
                if w >= 9:
                    ax.text(l + w / 2, yy, f"{round(w)}%", ha="center", va="center", fontsize=8.5,
                            color="white" if col in ("#1d4130", "#272d2b", "#8a918f") else "#272d2b")
            left = [a + b for a, b in zip(left, v)]
        ax.set_title(title, fontsize=11, loc="left", color="#272d2b")
        ax.set_xlim(0, 100)
        ax.set_xticks([])
        for s in ("top", "right", "bottom", "left"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.02), ncol=3, frameon=False, fontsize=9)
    axes[0].set_yticks(range(len(TR)), [f'{r["name"].replace(" (tham chiếu)", "*")}\n{r["n"]} mẫu' for r in TR], fontsize=9)
    tr = blended_transform_factory(axes[0].transAxes, axes[0].transData)
    for yy, r in enumerate(TR):
        axes[0].add_patch(plt.Rectangle((-0.6, yy - .3), .025, .6, transform=tr, clip_on=False, color=r["col"]))
    fig.tight_layout()
    fig.subplots_adjust(left=.24)
    fig.savefig(path)
    plt.close(fig)


# ───────────────────────── slides ─────────────────────────

def card_blocks(ds, y=125, size=270, gap=25):
    blocks = []
    for k, d in enumerate(ds):
        x = 60 + k * (size + gap)
        tag = "▶ " if d["format"] == "Video" else ""
        blocks += [{"type": "image", "x": x, "y": y, "w": size, "h": size, "src": d["thumb"]},
                   {"type": "text", "x": x, "y": y + size + 10, "w": size, "h": 24, "size": 14, "bold": True,
                    "text": f'■ {d["brand"]} · {TIER_NAME[d["tier"]]}', "color": TYPE[d["type"]][1]},
                   {"type": "text", "x": x, "y": y + size + 36, "w": size, "h": 44, "size": 12, "text": tag + fmt_meta(d) + f'\n{d["stage"]} → {channel(d)}'},
                   {"type": "text", "x": x, "y": y + size + 84, "w": size, "h": 110, "size": 12.5, "text": f"“{hook_line(d)}”"}]
    return blocks


def slide_specs(D, F):
    TR = type_rows(F)
    core, ref = winners(F)
    win_main = sum(1 for d in F["main"] if d["tier"] == "win")
    ideas = [(t, p.format(n_pk=F["hk"]["Thoát phụ thuộc ‘phím hàng’"], n_edu=F["edu"])) for t, p in IDEAS]
    S = []
    S.append({"kind": "cover", "title": "Khoá học chứng khoán 08/12: nhóm đào tạo co lại, AYP ra hơn nửa số mẫu",
              "sub": f"Facebook Ads · Meta Ad Library · QC đang chạy ngày {DATE} · bản rút gọn",
              "stats": [(F["brands"], "brand nhóm chính"), (F["designs"], "mẫu QC"),
                        (sum(1 for d in F["main"] if is_conv(d) and d["tier"] == "win"), "mẫu chuyển đổi win"), (2, "CTCK tham gia")]})
    TRm, TRr = [r for r in TR if r["main"]], [r for r in TR if not r["main"]]
    n_ref = sum(r["n"] for r in TRr)
    S.append({"title": "Nhóm chính: theo loại bên chạy",
              "kicker": f"{F['brands']} brand, {F['designs']} mẫu. Win = chạy ≥ 60 ngày, hoặc ≥ 30 ngày và ≥ 2 bản; đang lên = 14–59 ngày.",
              "blocks": [{"type": "table", "x": 60, "y": 125, "w": 1160, "h": 150, "cols": [330, 130, 130, 570],
                          "header": ["Loại bên chạy", "Số mẫu", "Tỉ trọng", "Brand"], "size": 14, "bold_first": True, "num_from": 1, "num_to": 2,
                          "rows": [(r["name"], f'{r["n"]} mẫu', f'{r["share"]}%', ", ".join(r["brands"])) for r in TRm]},
                         {"type": "image", "x": 60, "y": 300, "w": 1160, "h": 370, "src": "bao-cao/charts/rg_types.png"}]})
    S.append({"title": "Nhóm chính: theo brand",
              "kicker": "Vạch màu bên trái = loại bên chạy: xanh dương cá nhân / KOL, cam học viện, xanh ngọc CTCK.",
              "blocks": [{"type": "image", "x": 60, "y": 125, "w": 1160, "h": 550, "src": "bao-cao/charts/rg_brands.png"}]})
    S.append({"title": "Tham chiếu: chứng chỉ tài chính, Forex / hàng hoá, quản trị",
              "kicker": f"Không tính vào nhóm chính; {n_ref} mẫu, dùng để học cách chạy bền. Vàng = chứng chỉ, hồng = Forex / hàng hoá, tím = đào tạo quản trị.",
              "blocks": [{"type": "table", "x": 60, "y": 120, "w": 1160, "h": 150, "cols": [300, 110, 110, 110, 530],
                          "header": ["Loại bên chạy", "Số mẫu", "Tỉ trọng", "Win", "Brand"], "size": 13, "bold_first": True, "num_from": 1, "num_to": 3,
                          "rows": [(r["name"].replace(" (tham chiếu)", ""), f'{r["n"]} mẫu', f'{r["share"]}%', r["tiers"][0], ", ".join(r["brands"])) for r in TRr]},
                         {"type": "image", "x": 60, "y": 300, "w": 1160, "h": 385, "src": "bao-cao/charts/rg_brands_ref.png"}]})
    S.append({"title": "3 mô hình kinh doanh của nhóm chính",
              "kicker": f"Học viện / KOL (M1, M2) chiếm {F['designs'] - F['ctck_designs']}/{F['designs']} mẫu; phía CTCK mới có HDSecurities và FireAnt.",
              "blocks": [{"type": "table", "x": 60, "y": 140, "w": 1160, "h": 520, "cols": [250, 330, 290, 290],
                          "header": ["Mô hình", "Quy mô · brand", "Ưu điểm", "Nhược điểm"], "size": 15, "bold_first": True,
                          "rows": [(r[0], r[1] + "\n" + ", ".join(m[1]), r[4], r[5]) for r, m in zip(model_rows(F), MODELS)]}]})
    S.append({"title": "Phễu: đường đi từ QC tới bán khoá",
              "kicker": "Suy ra từ nút CTA, trang đích và caption; Meta không công bố mục tiêu chiến dịch.",
              "blocks": [{"type": "table", "x": 60, "y": 130, "w": 1160, "h": 300, "cols": [300, 160, 700],
                          "header": ["Loại bên chạy", "NB · CN · CĐ", "Đường đi điển hình"], "size": 16, "bold_first": True,
                          "rows": [(r["name"], " · ".join(str(v) for v in r["stages"]), PATHS[r["key"]]) for r in TRm]},
                         {"type": "text", "x": 60, "y": 470, "w": 1160, "h": 120, "size": 13,
                          "text": "Tham chiếu · " + " · ".join(f'{r["name"].replace(" (tham chiếu)", "")}: {PATHS[r["key"]]}' for r in TRr)}]})
    S.append({"title": "Nhóm chính nói gì, chốt khách thế nào",
              "kicker": f"Tính trên {F['designs']} mẫu của cá nhân, học viện và CTCK.",
              "blocks": [{"type": "table", "x": 60, "y": 130, "w": 1160, "h": 540, "cols": [160, 580, 420],
                          "header": ["", "Đang phổ biến", "Ít dùng / còn trống"], "rows": how_rows(F), "size": 16.5, "bold_first": True}]})
    for i in range(0, len(core), 4):
        S.append({"title": f"Ads chuyển đổi đang win · nhóm chính ({i // 4 + 1}/{(len(core) + 3) // 4})",
                  "kicker": "Chỉ xét QC chuyển đổi (form, nhắn tin, landing có form). Số ngày chạy, số bản là tín hiệu quan sát, không phải bằng chứng chi phí tốt. ▶ = video.",
                  "blocks": card_blocks(core[i:i + 4])})
    S.append({"title": "Ads chuyển đổi đang win · tham chiếu ngoài ngành",
              "kicker": "Mẫu bền nhất ngoài ngành là bài uy tín, kiến thức gắn nút nhắn tin (FTMS), không phải QC giảm giá.",
              "blocks": card_blocks(ref)})
    for spec in DEEP:
        b = spec["brand"]
        k = type_of(b, F["B"][b]["seg"])
        dd = [d for d in F["ds"] if d["brand"] == b]
        a = agg(dd)
        conv, br, tc, sc = split_stats(dd)
        pc, pb = deep_split(F, spec, 2)
        blocks = [{"type": "text", "x": 60, "y": 122, "w": 680, "h": 50, "size": 14, "bold": True, "text": spec["why"]},
                  {"type": "text", "x": 60, "y": 172, "w": 680, "h": 26, "size": 12,
                   "text": f"{a['n']} mẫu · lâu nhất {a['max_days']} ngày · chốt chính {a['top_ch']}"},
                  {"type": "table", "x": 60, "y": 205, "w": 680, "h": 250, "cols": [90, 590], "header": None, "size": 12.5, "bold_first": True,
                   "rows": spec["flow"]},
                  {"type": "bullets", "x": 60, "y": 470, "w": 680, "h": 110, "size": 14, "items": ["Học: " + x for x in spec["learn"]]},
                  {"type": "text", "x": 60, "y": 600, "w": 680, "h": 60, "size": 13, "bold": True, "text": "Lưu ý: " + spec["caution"]}]
        rows = [(f"Chuyển đổi · {len(conv)} mẫu (win {tc.get('win', 0)} · lên {tc.get('len', 0)} · test {tc.get('test', 0)})", pc, 118),
                (f"Branding / nuôi · {len(br)} mẫu (nhận biết {sc.get('Nhận biết', 0)} · cân nhắc {sc.get('Cân nhắc', 0)})", pb, 405)]
        for label, items, y in rows:
            blocks.append({"type": "text", "x": 780, "y": y, "w": 440, "h": 24, "size": 13, "bold": True, "text": label})
            if not items:
                blocks.append({"type": "text", "x": 780, "y": y + 34, "w": 440, "h": 60, "size": 12,
                               "text": "Không chạy QC branding: toàn bộ mẫu đẩy thẳng về chuyển đổi."})
            for m, d in enumerate(items):
                blocks.append({"type": "image", "x": 780 + m * 225, "y": y + 30, "w": 210, "h": 210, "src": d["thumb"]})
                blocks.append({"type": "text", "x": 780 + m * 225, "y": y + 244, "w": 210, "h": 36, "size": 10.5,
                               "text": ("▶ " if d["format"] == "Video" else "") + fmt_meta(d)})
        S.append({"title": f"Đi sâu: {b} · {TYPE[k][0].replace(' (tham chiếu)', '')}", "blocks": blocks})
    S.append({"title": "DSC nên thử gì", "kicker": "Hướng thử rút ra từ QC đang chạy; chưa có số liệu hiệu quả của đối thủ.",
              "blocks": [{"type": "table", "x": 60, "y": 130, "w": 1160, "h": 420, "cols": [330, 830], "header": None,
                          "rows": ideas, "size": 15, "bold_first": True},
                         {"type": "text", "x": 60, "y": 600, "w": 1160, "h": 60, "size": 16, "bold": True,
                          "text": "Tránh: hứa lợi nhuận, “AI / bot đặt lệnh thay bạn”, neo giá ảo kiểu “khoá trị giá 5 triệu”."}]})
    S.append({"title": "Theo dõi tiếp",
              "kicker": "Cào lại sau 2–4 tuần: mẫu sống trên 30 ngày là mẫu đối thủ giữ lại, đáng học trước.",
              "blocks": [{"type": "table", "x": 60, "y": 140, "w": 1160, "h": 300, "cols": [300, 860],
                          "header": ["Đối thủ", "Vì sao cần theo dõi"], "rows": WATCH, "size": 15, "bold_first": True},
                         {"type": "bullets", "x": 60, "y": 480, "w": 1160, "h": 180, "size": 14, "items": [
                             f"Nguồn: Meta Ad Library, Việt Nam, QC đang chạy ngày {DATE}. Tỉ lệ tính theo mẫu thiết kế.",
                             "Nhóm chứng chỉ (SAPP, FTMS…) và Forex / vàng chỉ để tham chiếu, không tính vào nhóm chính.",
                             "Đã loại LPS, DNSE (không phải khoá học). Page “Bí Mật Đầu Tư CK” gộp vào Đặng Trọng Khang."]}]})
    return S


def main():
    D = crd.build()
    F = facts(D)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "charts").mkdir(exist_ok=True)
    if "--videos" in sys.argv:
        core, ref = winners(F)
        download_videos(core + ref + [d for s in DEEP for part in deep_split(F, s) for d in part])
    bcr.setup_mpl()
    chart_types(F, OUT / "charts/rg_types.png")
    chart_brands(F, OUT / "charts/rg_brands.png", h=4.4)
    chart_brands(F, OUT / "charts/rg_brands_ref.png", main=False, h=4.4)
    html_path = OUT / f"{STEM}.html"
    build_html(D, F, html_path)
    bcr.html_to_pdf(html_path, OUT / f"{STEM}.pdf")
    specs = slide_specs(D, F)
    n = len(specs)
    src = OUT / "_slides_rut_gon.html"
    src.write_text(f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><style>{bcr.SLIDE_CSS}.blk td{{white-space:pre-line}}@page{{size:1280px 720px;margin:0}}</style></head><body>"
                   + "".join(bcr.slide_html(s, i, n) for i, s in enumerate(specs, 1)) + "</body></html>", encoding="utf-8")
    bcr.html_to_pdf(src, OUT / f"{STEM}_slides.pdf", bcr.SW, bcr.SH)
    bcr.build_pptx(specs, OUT / f"{STEM}_slides.pptx")
    for f in sorted(OUT.glob(f"{STEM}*")):
        print("OK", f.name, f"{f.stat().st_size // 1024} KB")
    print(f"{n} slides")


if __name__ == "__main__":
    main()
