"""Kế hoạch chạy quảng cáo cho DSC Thực Tập Số / Tài Chính Số, rút từ dữ liệu khoa-hoc-chung-khoan kỳ 08/12/2026.

Đầu vào: projects/khoa-hoc-chung-khoan/crawl-2026-12-08/all_ads.csv
Đầu ra:  projects/khoa-hoc-chung-khoan/ke-hoach-thuc-tap-so/index.html (+ CSV các QC nhắm sinh viên)

  python3 build_thuctapso_plan.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import pandas as pd

from dsc_theme import BASE_CSS, BRAND_STRIP, FONT_LINK, footer

ROOT = Path(__file__).resolve().parent
PROJ = ROOT / "projects" / "khoa-hoc-chung-khoan"
OUT = PROJ / "ke-hoach-thuc-tap-so"
CRAWL = PROJ / "crawl-2026-12-08" / "all_ads.csv"

# QC "nhắm sinh viên": tiêu đề hoặc 300 ký tự đầu nói thẳng tới sinh viên / thực tập / CV / tuyển dụng
STUDENT = (r"sinh viên|\bsv\b|thực tập|intern|\bcv\b|2k[0-9]|năm (?:2|3|4|cuối|hai|ba)\b|ra trường|mới tốt nghiệp"
           r"|tân cử nhân|mùa tuyển|tuyển dụng|big ?4|management trainee")

ANGLES = [  # (nhãn, regex trên toàn bộ caption)
    ("CV / nhà tuyển dụng", r"\bcv\b|nhà tuyển dụng|tuyển dụng|\bjd\b|phỏng vấn|ứng tuyển"),
    ("Câu chuyện học viên (đỗ, có offer)", r"học viên|top score|offer|chinh phục|pass|đạt"),
    ("Ebook / tài liệu / bộ quà miễn phí", r"ebook|tài liệu|free download|tải miễn phí|giveaway|package|bản đồ"),
    ("Tư vấn lộ trình miễn phí", r"tư vấn|lộ trình"),
    ("Mốc thời gian: mùa intern, năm 2–3", r"mùa (?:tuyển|intern)|internship|intern|\d+ tháng (?:tạo|nữa)|năm 26 tuổi|12 tháng"),
    ("Big4 / MNC / Management Trainee", r"big ?4|mnc|tập đoàn|management trainee|doanh nghiệp lớn"),
    ("AI thay đổi nghề", r"\bai\b"),
    ("Chi phí / ngân sách sinh viên", r"ngân sách|chi phí|học phí"),
    ("Giới hạn suất", r"chỉ \d+ chỗ|slots?|giới hạn|chỉ còn|số lượng có hạn"),
    ("Giảm học phí / ưu đãi", r"giảm \d|ưu đãi|học bổng|hot deal|sale|tiết kiệm"),
    ("Workshop / mini course miễn phí", r"workshop|offline miễn phí|hội thảo|webinar|mini course|trò chuyện"),
    ("Học thử miễn phí", r"học thử"),
    ("Bài test đầu vào", r"bài test|test đầu vào|kiểm tra năng lực"),
]

SAMPLES = [  # ad id có ảnh trong thumbs/ và minh hoạ đúng một cách làm
    ("1521251456499491", "Ebook đổi lead bằng form Facebook, hẹn mốc \"6 tháng trước mùa internship\""),
    ("1102597949500973", "Tài liệu miễn phí cho \"sinh viên năm 3, 4\", form Facebook"),
    ("4043651919105137", "Học thử miễn phí, mở bằng câu hỏi \"ngoài GPA, CV của bạn có gì?\""),
    ("1622792675722674", "Giveaway \"bản đồ chinh phục Big4\", dẫn về landing"),
]


def brand(name: str) -> str:
    if "SAPP" in name:
        return "SAPP Academy"
    if "FTMS" in name:
        return "FTMS"
    return {"Nguyễn Hữu Trí": "AYP · Nguyễn Hữu Trí", "Audit Care Vietnam - ACV": "Audit Care (ACV)",
            "Taca In-Depth Tax Academy": "Taca"}.get(name, name)


def load():
    d = pd.read_csv(CRAWL)
    des = d.sort_values("days_running", ascending=False).drop_duplicates(["page_name", "asset_id"]).copy()
    head = (des.title.fillna("") + " " + des.body.fillna("").str[:300]).str.lower()
    des["stu"] = head.str.contains(STUDENT, regex=True)
    des["brand"] = des.page_name.map(brand)
    des["txt"] = (des.title.fillna("") + " " + des.body.fillna("")).str.lower()
    des["id"] = des.ad_archive_id.astype(str)
    return d, des


def e(x) -> str:
    return html.escape(str(x))


def bar_rows(rows, total, unit="mẫu"):
    out = []
    for label, n, extra in rows:
        w = 0 if not total else round(100 * n / total)
        out.append(f'<tr><td>{e(label)}</td><td class="num">{n}</td>'
                   f'<td class="barcell"><span class="bar" style="width:{w}%"></span></td><td class="muted">{extra}</td></tr>')
    return "".join(out)


def build():
    d, des = load()
    s = des[des.stu].copy()
    n_all, n_stu = len(des), len(s)
    n_brand = s.brand.nunique()
    by_brand = s.brand.value_counts()
    sapp = int(by_brand.get("SAPP Academy", 0))
    stock_grp = int((s.group == "Đào tạo chứng khoán (học viện / KOL)").sum())
    dest = s.dest.value_counts()
    form_brands = s[s.dest == "Facebook (form/trang)"].brand.nunique()
    stage = s.stage.value_counts()
    fmt = s.format.value_counts()
    long30 = int((s.days_running >= 30).sum())
    new14 = int((s.days_running <= 14).sum())

    angle_rows = []
    for label, pat in ANGLES:
        m = s[s.txt.str.contains(pat, regex=True)]
        top = ", ".join(f"{b} {c}" for b, c in m.brand.value_counts().head(3).items())
        angle_rows.append((label, len(m), m.brand.nunique(), top))
    angle_rows.sort(key=lambda r: (-r[2], -r[1]))

    s[["brand", "page_name", "group", "dest", "cta", "format", "stage", "days_running", "start_date",
       "title", "body", "final_url", "library_link"]].to_csv(OUT / "qc_nham_sinh_vien_08-12-2026.csv", index=False)

    thumbs = {p.name.split(".")[0] for p in (PROJ / "thumbs").iterdir()}
    sample_html = []
    for aid, why in SAMPLES:
        r = des[des.id == aid]
        if r.empty or aid not in thumbs:
            continue
        r = r.iloc[0]
        first = re.sub(r"\s+", " ", str(r.body))[:150]
        sample_html.append(
            f'<figure class="ad"><a href="{e(r.library_link)}" target="_blank" rel="noopener">'
            f'<img src="../thumbs/{aid}.jpg" alt="Quảng cáo {e(r.brand)}" loading="lazy"></a>'
            f'<figcaption><b>{e(r.brand)}</b> · Facebook Ads · {e(r.dest)} · {int(r.days_running)} ngày'
            f'<br><span class="muted">{e(first)}…</span><br>{e(why)}</figcaption></figure>')

    brand_rows = bar_rows([(b, int(c), "") for b, c in by_brand.items()], n_stu)
    dest_rows = bar_rows([(k, int(v), "") for k, v in dest.items()], n_stu)
    angle_tbl = "".join(
        f'<tr><td>{e(a)}</td><td class="num">{b}</td><td class="num">{n}</td><td class="muted">{e(t)}</td></tr>'
        for a, n, b, t in angle_rows)

    css = BASE_CSS + """
.wrap{max-width:1040px;margin:0 auto;padding:var(--space-3) var(--space-2) var(--space-4)}
.lede{font-size:17px;color:var(--ink-muted);margin:0 0 var(--space-3)}
.muted{color:var(--ink-muted)} .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.barcell{width:36%}.bar{display:block;height:10px;background:var(--emerald)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));border-top:1px solid var(--hairline);border-left:1px solid var(--line)}
.kpi{padding:var(--space-2);border-right:1px solid var(--line);border-bottom:1px solid var(--line)}
.kpi b{display:block;font-size:28px;line-height:1.2}.kpi span{font-size:13px;color:var(--ink-muted)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:var(--space-3)} @media(max-width:760px){.grid2{grid-template-columns:1fr}}
.box{background:var(--surface-alt);padding:var(--space-2)}
.box h3{margin-top:0}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;background:var(--chip);border-radius:var(--radius-sm);margin-right:4px}
.tag.try{background:var(--frosted-mint);color:var(--gunmetal)}
.ads{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:var(--space-2)}
.ad{margin:0}.ad img{width:100%;aspect-ratio:1;object-fit:cover;display:block;border:1px solid var(--line)}
.ad figcaption{font-size:13px;margin-top:var(--space-1)}
.shot{width:100%;border:1px solid var(--line);display:block}
ol.tight li,ul.tight li{margin-bottom:6px}
.glossary{font-size:14px;border:1px solid var(--line);padding:var(--space-2)}
td.stage{font-weight:700;white-space:nowrap}
"""

    total_ads = len(d)
    page = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DSC Thực Tập Số · Phân tích đối thủ và kế hoạch Facebook Ads</title>{FONT_LINK}<style>{css}</style></head>
<body>{BRAND_STRIP}<main class="wrap">
<p class="muted">Dữ liệu Facebook Ads kỳ 08/12/2026 (dự án khoá học chứng khoán) · Trang DSC đọc ngày 09/12/2026</p>
<h1>DSC Thực Tập Số: nên chạy quảng cáo thế nào</h1>
<p class="lede">Phân tích này dùng lại dữ liệu đối thủ <i>khoá học chứng khoán</i> cho hai trang
<a href="https://thuctapso.dsc.com.vn/">thuctapso.dsc.com.vn</a> và <a href="https://taichinhso.dsc.com.vn/">taichinhso.dsc.com.vn</a>.
Vì sản phẩm bán cho <b>sinh viên muốn vào nghề</b>, không phải nhà đầu tư, nên dữ liệu được lọc lại theo tệp sinh viên.</p>

<div class="glossary"><b>Cách đọc.</b> <b>Facebook Ads</b> = quảng cáo trên Facebook/Instagram, lấy từ Meta Ad Library (chỉ QC đang chạy, không có chi phí).
<b>Mẫu</b> = một thiết kế quảng cáo; nhiều QC dùng chung một thiết kế chỉ đếm 1 mẫu.
<b>Phễu</b>: Nhận biết → Cân nhắc → Chuyển đổi. <span class="tag try">nên thử</span> = gợi ý chưa có số liệu hiệu quả, cần chạy thử để kiểm chứng.</div>

<h2>1. Tóm tắt cho quản lý</h2>
<ol class="tight">
<li><b>Đối thủ thật của Thực Tập Số là các học viện chứng chỉ (SAPP, UniTutor, FTMS), không phải các KOL dạy chứng khoán.</b>
Trong {n_all} mẫu Facebook Ads của 47 fanpage, có {n_stu} mẫu nói thẳng với sinh viên. Các mẫu này đến từ {n_brand} brand, và
{n_stu - stock_grp}/{n_stu} thuộc nhóm chứng chỉ tài chính. Nhóm đào tạo chứng khoán chỉ có {stock_grp} mẫu.</li>
<li><b>SAPP gần như một mình nói với sinh viên tài chính.</b> SAPP có {sapp}/{n_stu} mẫu, và đây đã là số bị cắt bớt vì mỗi page chỉ lấy được tối đa 30 QC.
Có mẫu SAPP nhắm đúng tệp của khoá <i>Nhà phân tích</i>: "3 tiêu chí đánh giá CV của ứng viên phòng phân tích", "CFA là tấm vé vào phòng phân tích".</li>
<li><b>Chưa thấy ai bán "thực tập ảo tại công ty chứng khoán".</b> Trong 47 page đang theo dõi, không mẫu nào chào thực tập online có mentor, tài khoản demo hay giải đấu cho sinh viên.
Đây là khoảng trống của DSC. Kết luận chỉ đúng trong danh sách đang theo dõi, vì chưa tìm theo từ khoá "thực tập" trên toàn Ad Library.</li>
<li><b>Mồi phổ biến nhất là tài liệu miễn phí đổi lấy thông tin liên hệ, chốt bằng tư vấn lộ trình.</b> Mồi "Ebook/tài liệu" xuất hiện ở {angle_rows and next((r[1] for r in angle_rows if r[0].startswith('Ebook')), 0)} mẫu.
Tất cả {int(dest.get('Facebook (form/trang)', 0))} mẫu dùng form Facebook đều là của SAPP. DSC đã có sẵn hai mồi mà đối thủ chưa dùng:
<b>quiz "Bạn phù hợp với khoá thực tập nào?"</b> và <b>Đấu trường DSC Demo với 2 tỷ tài khoản ảo</b>.</li>
<li><b>Giá là lợi thế rõ.</b> DSC bán 1.500.000đ cho lộ trình 2–3 tháng. Đối thủ CFA/ACCA tự nói học và thi "tốn vài chục triệu" (UniTutor), và vẫn có
{next((r[1] for r in angle_rows if r[0].startswith('Chi phí')), 0)} mẫu dùng góc chi phí cho sinh viên.</li>
<li><b>Cần sửa landing trước khi tiêu tiền:</b> mục đánh giá đang hiện "0 lượt đánh giá", trang ghi "hàng nghìn sinh viên" nhưng bộ đếm ghi 82 người đăng ký, và tên thương hiệu đang lẫn giữa DSC và "HVS" (chi tiết ở mục 6).</li>
</ol>

<div class="kpis">
<div class="kpi"><b>{n_stu}/{n_all}</b><span>mẫu Facebook Ads nói thẳng với sinh viên (08/12)</span></div>
<div class="kpi"><b>{sapp}/{n_stu}</b><span>trong số đó là của SAPP Academy (5 page)</span></div>
<div class="kpi"><b>0</b><span>mẫu chào "thực tập ảo" có demo hay giải đấu</span></div>
<div class="kpi"><b>1,5 triệu</b><span>giá một lộ trình Thực Tập Số, 2–3 tháng</span></div>
</div>

<h2>2. DSC đang bán gì</h2>
<div class="grid2">
<div>
<img class="shot" src="thuctapso_hero.jpg" alt="Màn hình đầu thuctapso.dsc.com.vn">
<p class="muted">thuctapso.dsc.com.vn, màn hình đầu, chụp 09/12/2026</p>
</div>
<div>
<table>
<tr><th>Hạng mục</th><th>Trên trang</th></tr>
<tr><td>Sản phẩm chính</td><td>Khoá Thực Tập Số: <b>Nhà phân tích</b> (82 người đăng ký) và <b>Nhà tư vấn</b> (12 người)</td></tr>
<tr><td>Giá</td><td>1.500.000đ, gạch giá 3.000.000đ. Lộ trình 2–3 tháng.</td></tr>
<tr><td>Điểm bán</td><td>Mentor 1:1, tài khoản demo, Đấu trường DSC (2 tỷ ảo), chứng nhận của CTCK DSC, học online từ tỉnh xa, có bộ câu hỏi ôn chứng chỉ hành nghề</td></tr>
<tr><td>Giảng viên</td><td>Trương Thái Đạt (nguyên Giám đốc Phân tích DSC, CFA L3 candidate), Tiền Quốc Việt (nguyên Trưởng phòng Phân tích DSC)</td></tr>
<tr><td>Chốt</td><td>Form tư vấn (họ tên, SĐT, email) + nút đăng ký khoá; có QR tải app Ebroking</td></tr>
<tr><td>Phụ</td><td>2 khoá Excel 500.000đ (gạch 3.000.000đ), mỗi khoá 10 người đăng ký. Khách là người đi làm, không phải sinh viên.</td></tr>
</table>
</div>
</div>
<p><b>taichinhso.dsc.com.vn</b> chuyển thẳng về trang danh sách khoá học. Các mục Đầu tư, Tài chính cá nhân đang trống ("Chưa có bài viết nào").
Vì vậy <b>chưa nên dẫn quảng cáo về taichinhso</b>. Nên dẫn về thuctapso (khoá Thực Tập Số) hoặc thẳng trang khoá học.</p>

<h2>3. Ai đang nói với sinh viên trên Facebook Ads</h2>
<p>Lọc theo tiêu đề và 300 ký tự đầu của caption có nhắc sinh viên, thực tập, CV, năm 2–3, mùa tuyển dụng, Big4 hoặc Management Trainee.
Số dưới đây là số <b>mẫu</b>, kỳ 08/12/2026.</p>
<div class="grid2">
<div><h3>Theo brand</h3><table><tr><th>Brand</th><th class="num">Mẫu</th><th></th><th></th></tr>{brand_rows}</table>
<p class="muted">SAPP gồm 5 page (CFA, CFA Online, ACCA, CMA, IFRS). Mỗi page bị giới hạn khoảng 30 QC/lần cào, nên số thật của SAPP còn cao hơn.</p></div>
<div><h3>Kênh chốt</h3><table><tr><th>Đích đến</th><th class="num">Mẫu</th><th></th><th></th></tr>{dest_rows}</table>
<p class="muted">Form Facebook: {int(dest.get('Facebook (form/trang)', 0))} mẫu, tất cả của SAPP ({form_brands} brand). Messenger: UniTutor 5/5, FTMS 2/2.
Phễu: Nhận biết {int(stage.get('Nhận biết', 0))}, Cân nhắc {int(stage.get('Cân nhắc', 0))}, Chuyển đổi {int(stage.get('Chuyển đổi', 0))}.
Định dạng: ảnh đơn {int(fmt.get('Ảnh đơn', 0))}, video {int(fmt.get('Video', 0))}.
{long30} mẫu đã chạy ≥30 ngày; {new14} mẫu mới trong 14 ngày.</p></div>
</div>

<h3>Họ nói gì: góc thông điệp và mồi</h3>
<p>Đếm trên toàn bộ caption của {n_stu} mẫu. Cột <b>Brand</b> đứng trước vì SAPP chiếm phần lớn số mẫu: một góc chỉ có 1 brand dùng thì chưa phải xu hướng chung.</p>
<table><tr><th>Góc / mồi</th><th class="num">Brand</th><th class="num">Mẫu</th><th>Ai dùng nhiều</th></tr>{angle_tbl}</table>

<h3>Mẫu tiêu biểu</h3>
<div class="ads">{''.join(sample_html)}</div>

<h3>Những gì chưa ai làm, trong 47 page đang theo dõi</h3>
<ul class="tight">
<li><b>Thực tập online tại một công ty chứng khoán.</b> Đối thủ bán chứng chỉ (CFA, ACCA, CMA) như "điểm cộng cho CV". Không ai bán chính trải nghiệm thực tập.</li>
<li><b>Tài khoản demo hoặc giải đấu cho sinh viên.</b> Chỉ có LPS (CTCK, dự án chung-khoan, kỳ 22/11) tặng "suất giả lập 1,2 triệu" khi tải app. Mồi này nhắm nhà đầu tư mới, không nhắm sinh viên.</li>
<li><b>Sản phẩm đầu ra là báo cáo phân tích.</b> Thực Tập Số cho học viên "viết báo cáo phân tích doanh nghiệp như thực tập sinh CTCK". Đối thủ không có thứ tương tự để đưa vào CV.</li>
<li><b>Học từ tỉnh xa.</b> Workshop của SAPP là offline, 20 chỗ mỗi buổi, tại Hà Nội.</li>
</ul>

<h2>4. Kế hoạch Facebook Ads đề xuất</h2>
<p>Mọi con số về tỉ lệ ngân sách dưới đây là điểm xuất phát để chạy thử, chưa có dữ liệu chi phí. <span class="tag try">nên thử</span></p>

<h3>Tệp khách</h3>
<table>
<tr><th>Tệp</th><th>Mô tả</th><th>Khoá phù hợp</th></tr>
<tr><td><b>A · Sinh viên năm 2–4 khối kinh tế</b></td><td>18–23 tuổi, toàn quốc. Sở thích: chứng khoán, CFA, ngân hàng, tài chính doanh nghiệp. Trường: NEU, FTU, Học viện Ngân hàng, Học viện Tài chính, UEH, ĐH Kinh tế – Luật…</td><td>Nhà phân tích (chính), Nhà tư vấn</td></tr>
<tr><td><b>B · Mới tốt nghiệp, trái ngành</b></td><td>22–26 tuổi, muốn chuyển sang tài chính. UniTutor và AYP đang dùng góc "trái ngành" và "ra trường rồi vẫn chưa biết làm gì".</td><td>Nhà tư vấn</td></tr>
<tr><td><b>C · Đã tương tác</b></td><td>Người xem video ≥50%, mở form, làm quiz, đăng ký Đấu trường, vào thuctapso trong 30 ngày</td><td>Remarketing để chốt</td></tr>
</table>

<h3>Phễu ba tầng</h3>
<table>
<tr><th>Tầng</th><th>Mục tiêu chiến dịch</th><th>Mồi / nội dung</th><th>Đích đến</th><th>Tỉ lệ ngân sách thử</th></tr>
<tr><td class="stage">Nhận biết</td><td>Video view / Reach (tệp A, B)</td>
<td>Video 30–45 giây do giảng viên nói: "Phòng phân tích tuyển thực tập sinh nhìn gì trong CV?" (cùng chủ đề mẫu SAPP đang chạy, nhưng người nói là cựu Giám đốc Phân tích của một CTCK). Reels ngày làm việc của chuyên viên phân tích.</td>
<td>Trang Facebook / video</td><td>20%</td></tr>
<tr><td class="stage">Cân nhắc</td><td>Lead (form Facebook)</td>
<td>(1) <b>Quiz "Bạn hợp Nhà phân tích hay Nhà tư vấn?"</b> làm ngay trong form Facebook.
(2) <b>Đăng ký Đấu trường DSC Demo miễn phí</b>, nhận tài khoản ảo 2 tỷ.
(3) Tài liệu: "Mẫu báo cáo phân tích doanh nghiệp của thực tập sinh CTCK".</td>
<td>Form Facebook → tư vấn viên gọi lại</td><td>50%</td></tr>
<tr><td class="stage">Chuyển đổi</td><td>Leads / Conversions (tệp C)</td>
<td>Giá 1,5 triệu cho 2–3 tháng, so với chứng chỉ vài chục triệu; mentor 1:1; chứng nhận DSC; mốc khai giảng gần nhất.</td>
<td>Landing thuctapso (đăng ký) và Messenger</td><td>30%</td></tr>
</table>

<h3>Thử kênh chốt</h3>
<p>Dữ liệu Ad Library không cho biết kênh nào rẻ hơn. Nên chạy <b>cùng một mồi (quiz)</b> qua ba đích trong 2–3 tuần: form Facebook, landing thuctapso và Messenger.
Đo tới bước <b>đóng học phí</b>, không dừng ở số lead. <span class="tag try">nên thử</span></p>

<h3>Năm ý tưởng creative đầu tiên</h3>
<table>
<tr><th>#</th><th>Góc</th><th>Tiêu đề mẫu</th><th>Định dạng</th><th>Căn cứ</th></tr>
<tr><td>1</td><td>CV phòng phân tích</td><td>"Năm 3 rồi, CV ứng tuyển phòng phân tích của bạn có gì ngoài GPA?"</td><td>Video giảng viên</td><td>Góc CV / nhà tuyển dụng: 4 brand dùng ({next((r[1] for r in angle_rows if r[0].startswith('CV')), 0)} mẫu)</td></tr>
<tr><td>2</td><td>Thực tập từ tỉnh xa</td><td>"Không cần lên Hà Nội vẫn thực tập ở công ty chứng khoán"</td><td>Ảnh đơn</td><td>Chưa ai dùng; workshop SAPP chỉ có offline</td></tr>
<tr><td>3</td><td>Đấu trường 2 tỷ</td><td>"2 tỷ tài khoản ảo. Bạn đầu tư được bao nhiêu % trước khi ra trường?"</td><td>Video / ảnh bảng xếp hạng</td><td>Chưa ai nhắm sinh viên bằng demo</td></tr>
<tr><td>4</td><td>Giá</td><td>"1,5 triệu cho 3 tháng thực tập có mentor, rẻ hơn một môn thi chứng chỉ"</td><td>Ảnh đơn</td><td>Góc chi phí: 3 brand dùng; giá DSC thấp hơn nhiều</td></tr>
<tr><td>5</td><td>Mốc thời gian</td><td>"Còn 3 tháng nữa là mùa tuyển thực tập hè. Lộ trình Thực Tập Số vừa đủ 2–3 tháng."</td><td>Ảnh đơn</td><td>SAPP đang dùng "6 tháng / chưa đầy 2 tháng trước mùa internship"</td></tr>
</table>

<h3>Lịch</h3>
<ul class="tight">
<li><b>Tháng 12–1:</b> sửa landing, dựng quiz trên form Facebook, quay 2–3 video giảng viên, chạy thử tầng Cân nhắc.</li>
<li><b>Tháng 1–2:</b> dồn ngân sách cho "chuẩn bị trước mùa tuyển thực tập hè". Học xong 2–3 tháng là kịp nộp hồ sơ. Tránh tuần Tết.</li>
<li><b>Tháng 2–3 trở đi:</b> giữ nhóm quảng cáo có chi phí mỗi học viên tốt nhất; mở mùa Đấu trường để có nội dung bảng xếp hạng.</li>
</ul>

<h3>Đo lường</h3>
<table>
<tr><th>Chỉ số</th><th>Cách tính</th></tr>
<tr><td>Chi phí mỗi lead</td><td>Chi phí / số form, số tin nhắn, số đăng ký Đấu trường (tách theo mồi)</td></tr>
<tr><td>Tỉ lệ lead → đóng phí</td><td>Học viên đóng 1,5 triệu / lead. Cần CRM hoặc mã giới thiệu gắn theo từng nhóm quảng cáo.</td></tr>
<tr><td>Chi phí mỗi học viên</td><td>Chi phí / học viên đóng phí, so với 1.500.000đ doanh thu mỗi học viên</td></tr>
<tr><td>Giá trị sau khoá (DSC)</td><td>Số học viên tải Ebroking hoặc mở tài khoản thật trong 6 tháng. Đây là giá trị chính của kênh với một công ty chứng khoán.</td></tr>
</table>

<h2>5. Thông điệp an toàn</h2>
<ul class="tight">
<li>Không hứa việc làm hay "đảm bảo đầu quân". Viết "kết nối", "có chứng nhận để bổ sung CV".</li>
<li>Gọi đúng tên: <b>chứng nhận hoàn thành</b> của DSC, không gọi là chứng chỉ hành nghề. Trang hiện đang dùng lẫn "chứng chỉ" và "chứng nhận".</li>
<li>Không nói lợi nhuận đầu tư. Kết quả Đấu trường chỉ nêu là tài khoản mô phỏng.</li>
<li>Giá gạch 3.000.000đ hiện áp cho mọi khoá, kể cả Excel (giảm 83%). Nên nhờ pháp chế xác nhận giá gốc trước khi đưa giá gạch lên quảng cáo.</li>
</ul>

<h2>6. Cần sửa trên landing trước khi chạy</h2>
<table>
<tr><th>Vấn đề trên thuctapso / taichinhso</th><th>Vì sao quan trọng</th><th>Đề xuất</th></tr>
<tr><td>Mục "Review về khóa học" hiện 0 lượt đánh giá, "Không có dữ liệu"</td><td>Người đến từ quảng cáo thấy dấu hiệu chưa ai học. 28 mẫu đối thủ dựa vào câu chuyện học viên.</td><td>Ẩn mục này cho tới khi có đánh giá thật; thêm 2–3 lời kể của học viên khoá trước</td></tr>
<tr><td>"Hàng nghìn sinh viên đã tham gia" nhưng bộ đếm ghi 82 + 12</td><td>Hai con số mâu thuẫn ngay trên một trang</td><td>Dùng một con số kiểm chứng được</td></tr>
<tr><td>"Được tin tưởng bởi các trường đại học" nhưng không có tên trường nào</td><td>Câu chưa có bằng chứng</td><td>Ghi tên trường hoặc CLB đã hợp tác, hoặc bỏ câu này</td></tr>
<tr><td>Trang giới thiệu viết "HVS Tài chính số", logo file "taichinhso_hvs", thẻ khoá học ghi "Tổng Giám đốc CTCK HVS"</td><td>Người dùng không rõ đây là DSC hay HVS; ảnh hưởng điểm bán "uy tín CTCK DSC"</td><td>Thống nhất thương hiệu DSC trên cả hai trang</td></tr>
<tr><td>thuctapso tải chậm: trình duyệt tự động chờ hơn 45 giây vẫn chưa hết tải ngầm</td><td>Mất người từ quảng cáo trên điện thoại</td><td>Kiểm tra PageSpeed trên mobile <span class="tag try">nên kiểm tra</span></td></tr>
<tr><td>Không thấy Meta Pixel trên cả hai trang (đã thấy Google Tag Manager và GA4; taichinhso có thêm Microsoft Clarity)</td><td>Không tối ưu được chiến dịch chuyển đổi, không remarketing được</td><td>Gắn Meta Pixel và Conversions API, bắn Lead khi gửi form và Purchase khi đóng phí (có thể gắn qua GTM sẵn có)</td></tr>
<tr><td>taichinhso: các mục Đầu tư, Tài chính cá nhân trống</td><td>Dẫn quảng cáo về đây sẽ lãng phí</td><td>Chỉ dẫn quảng cáo về thuctapso hoặc trang từng khoá</td></tr>
</table>

<h2>7. Giới hạn của phân tích</h2>
<ul class="tight">
<li>Danh sách 47 fanpage được chọn để theo dõi <i>khoá học chứng khoán</i>, không chọn theo tệp sinh viên. Có thể còn đối thủ nhắm sinh viên ngoài danh sách (CLB đầu tư trong trường, các CTCK có chương trình thực tập).
Bước tiếp theo: tìm trên Ad Library theo từ khoá "thực tập", "intern", "sinh viên tài chính".</li>
<li>Meta Ad Library không có chi phí, đối tượng nhắm hay kết quả. "Chạy lâu" không đồng nghĩa với hiệu quả.</li>
<li>Mỗi page chỉ lấy được khoảng 30 QC/lần cào, nên SAPP bị đếm thiếu.</li>
<li>Chưa xét Google Ads, TikTok. Sinh viên dùng TikTok nhiều, nên có thể thử kênh này sau khi Facebook Ads có số liệu. <span class="tag try">nên thử</span></li>
<li>Chưa kiểm tra được DSC có đang tự chạy quảng cáo cho Thực Tập Số hay không. Tìm "Thực tập số DSC" trên Ad Library không ra kết quả liên quan.</li>
</ul>
<p class="muted">Danh sách {n_stu} mẫu kèm link Ad Library: <a href="qc_nham_sinh_vien_08-12-2026.csv">qc_nham_sinh_vien_08-12-2026.csv</a>.
Tổng số QC kỳ 08/12: {total_ads}.</p>
{footer("DSC · Thực Tập Số · Facebook Ads", "Cập nhật 09/12/2026")}
</main></body></html>"""
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print("wrote", OUT / "index.html", n_stu, "student designs")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build()
