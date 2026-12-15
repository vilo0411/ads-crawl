"""Báo cáo THỊ TRƯỜNG Facebook Ads dạng dashboard câu hỏi → chart/bảng → kết luận (khung report_kit).

Dự án mẫu: khoá học chứng khoán & tài chính (projects/khoa-hoc-chung-khoan).
  python3 build_market_report.py
Đầu vào:
  pages_all/<page_id>.json            lượt cào mới nhất (LATEST), giữ QC đang chạy
  crawl-2026-11-22/pages/<id>.json    lượt cào trước (PREV) để biết mẫu nào bị tắt
  labels_ctype.json                   creative type gán tay theo thumbnail (key = collation_id)
  landing/landings.json               trang đích đã đọc
  thi-truong-notes.json               câu hỏi, kết luận, áp dụng cho DSC
Đầu ra: thi-truong.html
"""
import json
from collections import Counter, defaultdict
from datetime import date
from html import escape as esc
from pathlib import Path

import course_report_data as C
import market_data as M
import report_kit as K
from report_kit import QReport, table

ROOT = Path(__file__).resolve().parent
PROJ = ROOT / "projects/khoa-hoc-chung-khoan"
LATEST, LATEST_DATE = PROJ / "pages_all", date(2026, 12, 15)
PREV, PREV_DATE = PROJ / "crawl-2026-11-22/pages", date(2026, 11, 22)
STAGES = ["tong", "doituong", "pheu", "quymo", "thongdiep", "creative", "chot", "cumchinh", "apdung"]
SEG_ORDER = ["dt", "ctck", "cc", "fx", "ql"]          # "warn" chỉ nêu ở phụ lục
SEG_NAME = {k: n for k, n, _ in C.SEGMENTS}
SEG_SHORT = {"dt": "Đào tạo CK", "ctck": "CTCK", "cc": "Chứng chỉ", "fx": "Forex / vàng", "ql": "Quản trị"}
CORE = {"dt", "ctck"}                                   # nhóm chính: bán khoá học chứng khoán
CT_ORDER = ["Talking Head", "Podcast / Interview", "Lecture / Screen Clip", "Event Footage", "Student Testimonial",
            "Event / Intake Poster", "Program Banner", "Curriculum Static", "Offer Static", "Lead Magnet Mockup",
            "Educational Static", "Quote Static", "Proof / Results", "Native / Lo-fi", "Motion / B-roll"]
CT_DESC = {
    "Talking Head": "Giảng viên / KOL nói thẳng vào camera",
    "Podcast / Interview": "2 người trò chuyện, phỏng vấn, gọi video",
    "Lecture / Screen Clip": "Cắt từ buổi giảng hoặc quay màn hình chart, bài giảng",
    "Event Footage": "Cảnh hội thảo, lớp học đông người, sân khấu",
    "Student Testimonial": "Học viên kể kết quả, cảm nhận",
    "Event / Intake Poster": "Poster sự kiện / khai giảng: diễn giả + ngày giờ + nút đăng ký",
    "Program Banner": "Ảnh giới thiệu chương trình: tên khoá + câu hỏi vấn đề + ảnh người",
    "Curriculum Static": "Ảnh lộ trình, module, nội dung từng buổi",
    "Offer Static": "Ảnh ưu đãi: % giảm, giá, học thử, quà",
    "Lead Magnet Mockup": "Ảnh bìa ebook / checklist / bộ tài liệu tặng miễn phí",
    "Educational Static": "Ảnh kiến thức, so sánh, infographic",
    "Quote Static": "Ảnh người + câu trích dẫn / câu chuyện bằng chữ",
    "Proof / Results": "Ảnh kết quả: điểm thi, chứng nhận, lãi, bảng thành tích",
    "Native / Lo-fi": "Chụp màn hình chat, bài đăng, ghi chú tay, chữ trên nền trơn",
    "Motion / B-roll": "Video chuyển động chữ, cảnh minh hoạ, không có người nói",
}
CLUSTER = {"dt": "Đào tạo đầu tư CK", "ctck": "CTCK dùng đào tạo", "cc": "Chứng chỉ & nghề tài chính",
           "fx": "Forex / vàng (tham chiếu)", "ql": "Quản trị (tham chiếu)"}
SEG_DESC = {k: d for k, _, d in C.SEGMENTS}
FREE_OFFERS = {"Học thử / tham dự miễn phí", "Tặng tài liệu / ebook / template", "Tư vấn lộ trình miễn phí",
               "Cộng đồng miễn phí (Zalo / Telegram)"}
PAY_OFFERS = {"Ưu đãi học phí / học bổng", "Công bố giá khoá học", "Giới hạn suất / hạn chót"}


def brand_list():
    return [(b, s) for b, s, _ in C.BRANDS if s in SEG_ORDER]


def load():
    p2b = {p: (b, s) for b, s, ps in C.BRANDS for p, _ in ps}
    cur = [r for r in M.load_snapshot(LATEST, p2b, LATEST_DATE) if M.keep(r) and r["seg"] in SEG_ORDER]
    prev = [r for r in M.load_snapshot(PREV, p2b, PREV_DATE) if M.keep(r) and r["seg"] in SEG_ORDER]
    lab = json.loads((PROJ / "labels_ctype.json").read_text(encoding="utf-8"))["labels"]
    D = M.designs(cur)
    for d in D:
        d["ctype"] = lab.get(d["design"], "Chưa gán")
        d["thumb"] = f"thumbs/{d['design']}.jpg" if (PROJ / f"thumbs/{d['design']}.jpg").exists() else ""
    P = M.designs(prev)
    crawled = {f.stem for f in LATEST.glob("*.json")}
    alive = {d["design"] for d in D}
    killed = [d for d in P if d["page_id"] in crawled and d["design"] not in alive]
    for d in killed:
        d["ctype"] = lab.get(d["design"], "Chưa gán")
    born = [d for d in D if date.fromisoformat(d["start_date"]) > PREV_DATE]
    return cur, D, P, killed, born


def by_brand(D):
    g = defaultdict(list)
    for d in D:
        g[d["brand"]].append(d)
    return g


def share(xs, pred):
    return 100 * sum(1 for x in xs if pred(x)) / len(xs) if xs else 0


def scatter(points, width=960, h=420, xl="", yl=""):
    """Chấm 2 trục 0–100%: points = [(nhãn, x%, y%, r, màu, tooltip)]."""
    L, B, T, R = 60, 44, 16, 24
    pw, ph = width - L - R, h - B - T
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for g in (0, 25, 50, 75, 100):
        x, y = L + g / 100 * pw, T + ph - g / 100 * ph
        out.append(f"<line x1='{L}' x2='{L + pw}' y1='{y:.1f}' y2='{y:.1f}' class='grid'/><text x='{L - 6}' y='{y + 4:.1f}' class='ax' text-anchor='end'>{g}%</text>"
                   f"<text x='{x:.1f}' y='{T + ph + 16}' class='ax' text-anchor='middle'>{g}%</text>")
    out.append(f"<text x='{L + pw / 2}' y='{h - 4}' class='ax' text-anchor='middle'>{esc(xl)}</text>"
               f"<text x='14' y='{T + ph / 2}' class='ax' text-anchor='middle' transform='rotate(-90 14 {T + ph / 2})'>{esc(yl)}</text>")
    for lab, x, y, r, col, t in points:
        cx, cy = L + x / 100 * pw, T + ph - y / 100 * ph
        out.append(f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{col}' fill-opacity='.75' data-tip='{K.tip(*t)}'/>"
                   f"<text x='{cx + r + 4:.1f}' y='{cy + 4:.1f}' class='vl'>{esc(lab)}</text>")
    out.append("</svg>")
    return "".join(out)


SEG_COL = {"dt": "var(--s1)", "ctck": "var(--s2)", "cc": "var(--s3)", "fx": "var(--s4)", "ql": "var(--s5)"}


def card(d):
    th = f"<img loading='lazy' src='{esc(d['thumb'])}' alt=''>" if d["thumb"] else "<div class='noimg'>không có ảnh</div>"
    cap = esc((d.get("title") or d.get("body") or "")[:110])
    return (f"<a class='hc' href='{esc(d.get('library_link') or '#')}' target='_blank' rel='noopener'>{th}<div class='cb'>"
            f"<div class='rk'>{d['days']} ngày · {d['n_ads']} bản</div><b>{esc(d['brand'])}</b>"
            f"<div class='mt'>{esc(d['ctype'])} · {esc(d['channel'])}</div><div class='cp'>{cap}</div></div></a>")


CSS_M = """
.viz{--s1:#1d4130;--s2:#1bbe72;--s3:#8fd9b0;--s4:#5b6260;--s5:#b3b9b7;--s6:#c7a14a;--seq:#1d4130}
:root[data-theme=dark] .viz{--s1:#2e7a55;--s2:#1bbe72;--s3:#8fd9b0;--s4:#8a918f;--s5:#cfd4d2;--s6:#d6b25a;--seq:#1bbe72}
.hgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px;margin:12px 0}
.hc{display:block;border:1px solid var(--line);text-decoration:none;color:inherit;background:#fff}
.hc img,.hc .noimg{width:100%;aspect-ratio:1;object-fit:cover;display:block;background:var(--track)}
.hc .noimg{display:flex;align-items:center;justify-content:center;font-size:12px;color:var(--muted)}
.hc .cb{padding:8px 10px;font-size:12.5px;line-height:1.4}.hc .rk{font-weight:700;color:var(--accent-text)}
.hc .mt{color:var(--muted)}.hc .cp{margin-top:4px;color:var(--ink);opacity:.85}
.mtx td{vertical-align:top;font-size:12.5px;line-height:1.55}.mtx td:first-child{width:170px}
.more{margin:10px 0 4px}.more summary{cursor:pointer;color:var(--accent-text);font-size:13.5px}
.qs h3{font-size:15px;margin:18px 0 6px}
.segtag{display:inline-block;font-size:11px;padding:1px 6px;border:1px solid var(--line);color:var(--muted);margin-left:6px}
"""


def build(notes):
    cur, D, P, killed, born = load()
    G = by_brand(D)
    BL = brand_list()
    active_brands = [(b, s) for b, s in BL if G.get(b)]
    core = [d for d in D if d["seg"] in CORE]
    segs = [sg for sg in SEG_ORDER if any(d["seg"] == sg for d in D)]
    CL = {sg: CLUSTER[sg] for sg in segs}                       # nhãn cụm
    X = {CL[sg]: [d for d in D if d["seg"] == sg] for sg in segs}
    XP = {CL[sg]: [d for d in P if d["seg"] == sg] for sg in segs}
    XK = {CL[sg]: [d for d in killed if d["seg"] == sg] for sg in segs}
    rl = list(X)
    R = QReport(notes, title="Khoá học chứng khoán & tài chính · Thị trường Facebook Ads", side_title="Thị trường khoá học · Facebook Ads",
                apply_label="Áp dụng cho DSC")

    def top1(xs, key, multi=False, k=1):
        c = Counter(t for x in xs for t in x[key]) if multi else Counter(x[key] for x in xs)
        return ", ".join(f"{a} ({100 * n / len(xs):.0f}%)" for a, n in c.most_common(k)) if c else "—"

    def heat(rows, cols, has, src, note, unit="% mẫu của cụm"):
        def f(r, c):
            xs = src[r]
            n = sum(1 for x in xs if has(x, c))
            return (100 * n / len(xs) if n else 0), n
        return K.heatmap(rows, cols, f, unit=unit, vfmt=lambda v: f"{v:.0f}%", log=False, lw=230) + f"<p class='note'>{note}</p>"


    FN = M.FUNNEL
    FNL = [M.FUNNEL_NAME[f] for f in FN]

    def funnel_heat(rows, members, note):
        """Hàng = nhóm (thông điệp / creative / cụm); ô = % mẫu của hàng nằm ở tầng đó (mỗi hàng cộng 100%)."""
        def f(r, c):
            xs = members(r)
            n = sum(1 for x in xs if M.FUNNEL_NAME[x["funnel"]] == c)
            return (100 * n / len(xs) if n else 0), n
        rows = [r for r in rows if members(r)]
        lab = {r: f"{r} ({len(members(r))})" for r in rows}
        inv = {v: k for k, v in lab.items()}
        def g(r, c):
            return f(inv[r], c)
        return (K.heatmap([lab[r] for r in rows], FNL, g, unit="% mẫu của hàng", vfmt=lambda v: f"{v:.0f}%", log=False, lw=300, width=760)
                + f"<p class='note'>{note}</p>")

    # ── Q0 các cụm
    rows = []
    for sg in segs:
        xs, lab = X[CL[sg]], CL[sg]
        bc = Counter(x["brand"] for x in xs)
        lead = bc.most_common(1)[0]
        rows.append((f"<b>{esc(lab)}</b><br><span class='nn'>{esc(SEG_DESC[sg])}</span>",
                     f"{len(bc)} brand<br><span class='nn'>dẫn đầu: {esc(lead[0])} {100 * lead[1] / len(xs):.0f}%</span>",
                     f"{len(xs)}<br><span class='nn'>{100 * len(xs) / len(D):.0f}% thị trường</span>",
                     esc(top1(xs, "aud", True)), esc(top1(xs, "hook_tags", True)), esc(top1(xs, "ctype")), esc(top1(xs, "channel"))))
    R.section("q0", table(["Cụm", "Brand", "Mẫu đang chạy", "Nhắm ai (chính)", "Nói gì (chính)", "Creative chính", "Chốt bằng"], rows, num=())
              + "<p class='note'>% = tỉ lệ mẫu của cụm. “Dẫn đầu” = brand có nhiều mẫu nhất trong cụm. Forex / vàng và quản trị là cụm tham chiếu, không phải đối thủ trực tiếp.</p>")

    # ── Q1 đối tượng
    auds = [k for k, _ in M.AUDIENCES]
    fm = [k for k, _ in M.LEARN_FORMAT]
    R.section("q1", heat(rl, auds + fm, lambda x, c: c in x["aud"] or c in x["fmt"], X,
                         "Suy từ câu chữ QC (QC gọi ai, nói nỗi đau của ai, học online hay tại lớp); một mẫu có thể nhắm nhiều nhóm. "
                         "Ad Library Việt Nam không công bố tuổi, giới, vị trí nhắm thật. 2 cột cuối là hình thức học."))

    # ── Q2 phễu theo cụm
    fcol = {"TOFU": "var(--s3)", "MOFU": "var(--s2)", "BOFU": "var(--s1)"}
    frows = []
    for f in FN:
        xs = [d for d in D if d["funnel"] == f]
        frows.append((f"<b>{M.FUNNEL_NAME[f]}</b>", esc(M.FUNNEL_DESC[f]), len(xs), f"{M.med([x['days'] for x in xs]):.0f}",
                      f"{share(xs, lambda x: x['days'] >= 30):.0f}%"))
    R.section("q2", K.legend([(M.FUNNEL_NAME[f], fcol[f]) for f in FN])
              + K.share_bars([(lab, Counter(M.FUNNEL_NAME[x["funnel"]] for x in X[lab])) for lab in rl], FNL, {M.FUNNEL_NAME[f]: fcol[f] for f in FN}, lw=230)
              + table(["Tầng", "Cách xếp", "Mẫu (toàn thị trường)", "Trung vị ngày chạy", "≥ 30 ngày"], frows, num=(2, 3, 4))
              + "<p class='note'>Tầng phễu suy từ việc QC yêu cầu người xem làm (nút, trang đích, ưu đãi trong chữ); Ad Library không cho biết mục tiêu chiến dịch thật.</p>")

    # ── Q3 quy mô, độ bền, nhịp
    rows = []
    for lab in rl:
        xs, ps, ks = X[lab], XP[lab], XK[lab]
        ds = [x["days"] for x in xs]
        nb = sum(1 for x in xs if date.fromisoformat(x["start_date"]) > PREV_DATE)
        rows.append((f"<b>{esc(lab)}</b>", len(ps), len(xs), nb, f"{len(ks)} ({100 * len(ks) / len(ps):.0f}%)" if ps else "—",
                     f"{M.med(ds):.0f}", f"{share(xs, lambda x: x['days'] >= 30):.0f}%", f"{share(xs, lambda x: x['days'] <= 7):.0f}%"))
    items = [(lab, len(X[lab]), f"{lab}: {len(X[lab])} mẫu") for lab in rl]
    R.section("q3", K.hbars(items, width=960, lw=230) + table(
        ["Cụm", f"Mẫu {PREV_DATE:%d/%m}", f"Mẫu {LATEST_DATE:%d/%m}", "Mẫu mới", f"Mẫu {PREV_DATE:%d/%m} đã tắt", "Trung vị ngày chạy", "≥ 30 ngày", "≤ 7 ngày"],
        rows, num=(1, 2, 3, 4, 5, 6, 7)))

    # ── Q3 thông điệp, Q4 ưu đãi
    hooks = [k for k, _ in C.HOOKS]
    R.section("q4", heat(rl, hooks, lambda x, c: c in x["hook_tags"], X, "Ô = % mẫu của cụm có thông điệp đó; số trong ngoặc = số mẫu. Gán tự động theo chữ trong QC.")
              + "<h3>Mỗi thông điệp dùng ở tầng phễu nào?</h3>"
              + funnel_heat(hooks, lambda h: [d for d in D if h in d["hook_tags"]], "Toàn thị trường. Mỗi hàng cộng 100%: trong các mẫu có thông điệp đó, bao nhiêu % ở TOFU / MOFU / BOFU. Số cạnh tên = số mẫu.")
              + "<h3>Riêng cụm chính (đào tạo CK + CTCK)</h3>"
              + funnel_heat(hooks, lambda h: [d for d in core if h in d["hook_tags"]], "Mỗi hàng cộng 100%. Số cạnh tên = số mẫu của cụm chính."))
    offers = [k for k, _ in C.OFFERS if k != "Quà tài chính khi mở tài khoản"]
    R.section("q5", heat(rl, offers, lambda x, c: c in x["offer_tags"], X, "Ô = % mẫu của cụm có ưu đãi đó. Gán tự động theo chữ trong QC."))

    # ── Q5 creative type theo cụm + độ bền từng loại
    cts = [c for c in CT_ORDER if any(d["ctype"] == c for d in D)]
    rows = []
    for c in cts:
        xs = [d for d in D if d["ctype"] == c]
        rows.append((f"<b>{esc(c)}</b>", len(xs), f"{M.med([x['days'] for x in xs]):.0f}", f"{share(xs, lambda x: x['days'] >= 30):.0f}%",
                     len([d for d in killed if d["ctype"] == c])))
    R.section("q6", heat(rl, cts, lambda x, c: x["ctype"] == c, X, "Ô = % mẫu của cụm thuộc creative type đó. Gán tay theo ảnh thumbnail.")
              + "<h3>Mỗi creative type dùng ở tầng phễu nào?</h3>"
              + funnel_heat(cts, lambda c: [d for d in D if d["ctype"] == c], "Toàn thị trường. Mỗi hàng cộng 100%. Số cạnh tên = số mẫu.")
              + "<h3>Độ bền của từng creative type (toàn thị trường)</h3>"
              + table(["Creative type", "Mẫu", "Trung vị ngày chạy", "≥ 30 ngày", f"Mẫu đã tắt từ {PREV_DATE:%d/%m}"], rows, num=(1, 2, 3, 4)))

    # ── Q6 mẫu chạy lâu nhất của từng cụm
    body = ""
    for lab in rl:
        top = sorted([d for d in X[lab] if d["thumb"]], key=lambda d: -d["days"])
        top = K.dedupe_img(top, lambda d: PROJ / d["thumb"])[:4]
        body += f"<h3>{esc(lab)}</h3><div class='hgrid'>" + "".join(card(d) for d in top) + "</div>"
    R.section("q7", body)

    # ── Q7 chốt bằng gì + mồi gì
    chans = C.CHANNEL_ORDER
    cols = dict(zip(chans, ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)", "var(--s5)", "var(--s6)"]))
    def lure(x):
        t = set(x["offer_tags"])
        for k, lb in [("Học thử / tham dự miễn phí", "Học thử / sự kiện miễn phí"), ("Tặng tài liệu / ebook / template", "Tài liệu miễn phí"),
                      ("Tư vấn lộ trình miễn phí", "Tư vấn miễn phí"), ("Cộng đồng miễn phí (Zalo / Telegram)", "Cộng đồng miễn phí")]:
            if k in t:
                return lb
        return "Giá / ưu đãi / hạn chót" if t & PAY_OFFERS else "Không nêu mồi"
    pr = [(f"<b>{esc(lab)}</b>", esc(top1([{"l": lure(x)} for x in X[lab]], "l", k=2)),
           "<br>".join(f"{esc(a)} → {esc(c)} <span class='nn'>({n})</span>" for (a, c), n in Counter((lure(x), x["channel"]) for x in X[lab] if lure(x) != "Không nêu mồi").most_common(2)) or "—")
          for lab in rl]
    R.section("q8", K.legend([(c, cols[c]) for c in chans]) + K.share_bars([(lab, Counter(x["channel"] for x in X[lab])) for lab in rl], chans, cols, lw=230)
              + table(["Cụm", "Mồi chính", "Cặp mồi → chốt phổ biến nhất"], pr))

    # ── Q8 trang đích theo cụm
    land = json.loads((PROJ / "landing/landings.json").read_text(encoding="utf-8"))
    rows = []
    for lab in rl:
        ls = {}
        for x in X[lab]:
            lp = land.get(x.get("link_url") or "")
            if lp and not lp.get("error"):
                ls[lp.get("final_host") or lp["url"]] = lp
        if not ls:
            rows.append((f"<b>{esc(lab)}</b>", 0, "—", "—", "—", "—"))
            continue
        v = list(ls.values())
        rows.append((f"<b>{esc(lab)}</b>", len(v), esc(", ".join(f"{k} ({n})" for k, n in Counter(x["type"] for x in v).most_common(2))),
                     f"{share(v, lambda x: x.get('has_form')):.0f}%", f"{share(v, lambda x: x.get('meta_pixel')):.0f}%", f"{share(v, lambda x: x.get('gtm')):.0f}%"))
    R.section("q9", table(["Cụm", "Trang đích đã đọc", "Loại trang chính", "Có form", "Meta Pixel", "GTM"], rows, num=(1, 3, 4, 5)))

    # ── Q9 bên trong cụm chính: từng brand làm gì
    rows = []
    for b, sg in active_brands:
        if sg not in CORE:
            continue
        xs = G[b]
        rows.append((f"<b>{esc(b)}</b><br><span class='nn'>{SEG_SHORT[sg]} · {len(xs)} mẫu</span>", esc(top1(xs, "aud", True, 2)),
                     esc(top1(xs, "hook_tags", True)), esc(top1(xs, "ctype")), esc(top1([{"l": lure(x)} for x in xs], "l")), esc(top1(xs, "channel")),
                     " · ".join(f"{f} {share(xs, lambda x, f=f: x['funnel'] == f):.0f}%" for f in FN if any(x["funnel"] == f for x in xs)),
                     f"{M.med([x['days'] for x in xs]):.0f} ngày<br><span class='nn'>≥ 30 ngày: {share(xs, lambda x: x['days'] >= 30):.0f}%</span>"))
    R.section("q10", "<div class='mtx'>" + table(["Brand", "Nhắm ai", "Nói gì", "Creative chính", "Mồi", "Chốt", "Tầng phễu", "Độ bền"], rows) + "</div>")

    # ── Q10 khoảng trống trong cụm chính: đối tượng × creative
    def cell_gap(r, c):
        n = sum(1 for d in core if d["ctype"] == c and r in d["aud"])
        return n, n
    R.section("q11", K.heatmap(auds[:3] + auds[3:], cts, cell_gap, unit="mẫu", vfmt=lambda v: f"{v:.0f}", log=False, lw=230)
              + f"<p class='note'>Cụm chính (đào tạo chứng khoán + CTCK), {len(core)} mẫu. Ô xám = chưa brand nào làm.</p>")

    R.section("q12", notes.get("q12_body", ""))
    R.section("q13", notes.get("q13_body", ""))

    app = ("<details open><summary>Cụm và brand</summary>" + table(["Cụm", "Brand đang chạy (số mẫu)"],
           [(f"<b>{esc(CL[sg])}</b>", esc(", ".join(f"{b} ({len(G[b])})" for b, s in active_brands if s == sg))) for sg in segs]) + "</details>"
           "<details><summary>Creative type (gán tay theo ảnh)</summary>" + table(["Tên", "Nhận diện"], [(f"<b>{esc(k)}</b>", esc(v)) for k, v in CT_DESC.items()]) + "</details>"
           "<details><summary>Giới hạn dữ liệu</summary><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["limits"]) + "</ul></details>"
           f"<p class='note'>Nguồn: Meta Ad Library (Facebook Ads), Việt Nam, QC đang chạy ngày {PREV_DATE:%d/%m/%Y} và {LATEST_DATE:%d/%m/%Y}. "
           f"{len(cur)} QC / {len(D)} mẫu của {len(active_brands)} brand sau khi bỏ QC không nói về đào tạo đầu tư – tài chính.</p>")
    kpis = [(len(segs), f"cụm · {len(active_brands)} brand"), (len(D), f"mẫu đang chạy ({len(cur)} QC)"),
            (len(core), "mẫu của cụm chính (đào tạo CK + CTCK)"), (f"{100 * len(killed) / len(P):.0f}%", f"mẫu ngày {PREV_DATE:%d/%m} đã tắt sau {(LATEST_DATE - PREV_DATE).days} ngày")]
    return R.render(notes["lead"], kpis, app, CSS_M), dict(D=D, killed=killed, born=born, G=G, X=X, XP=XP, XK=XK)


def main():
    notes = json.loads((PROJ / "thi-truong-notes.json").read_text(encoding="utf-8"))
    notes["stage_order"], notes["strip_skip"] = STAGES, ["tong"]
    html, _ = build(notes)
    (PROJ / "thi-truong.html").write_text(html, encoding="utf-8")
    print("✔", (PROJ / "thi-truong.html").relative_to(ROOT))


if __name__ == "__main__":
    main()
