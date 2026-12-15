"""Playbook áp dụng cho sách của user, rút từ Facebook Ads của Business Explained
(projects/lets-explain-business/ap-dung.html).

Đầu vào (ngoài các file của build_leb_analysis.py):
  pages_all/<page_id>.json  ← toàn bộ lịch sử QC (active_status=all), cào bằng fb_ads_scraper.scrape
  thumbs_all/<collation>.jpg ← thumbnail các QC chạy ≥ 30 ngày
  playbook-notes.json        ← nhận định viết tay (mỗi ý kèm số liệu)

    python3 build_leb_playbook.py
"""
import json
import re
import statistics as st
from collections import Counter, defaultdict
from html import escape as esc

import build_leb_analysis as B
import dsc_theme as dsc

PROJ = B.PROJ
PAGE_ID = "105964635528739"
CUTOFF = "2026-10-15"  # QC tung trước ngày này đã đủ lâu để biết số phận

FAMS = ["Mô tả sách + mục lục", "Caption nỗi đau", "Sale / giá", "Gói nhiều sách (không sale)", "QC danh mục động (DPA)", "Tiếng Tây Ban Nha"]
DESTS = ["Trang 1 cuốn sách", "Trang gói", "Advertorial (bài viết)", "Quiz"]


def fam(x):
    b, t, l = x["body"], x["title"], x["link_url"]
    if "{{product" in t + b:
        return "QC danh mục động (DPA)"
    if "/es/" in l or re.search(r"[¡ñ]|Descarga", t + b[:100]):
        return "Tiếng Tây Ban Nha"
    if re.search(r"black friday|cyber|% off|sale|final hours|holiday|christmas|\$\d", (t + " " + b[:200]).lower()):
        return "Sale / giá"
    if b.startswith("Most people guess"):
        return "Caption nỗi đau"
    if re.search(r"table of con|⬇️", b[:300].lower()):
        return "Mô tả sách + mục lục"
    if "all-products" in l or "everything" in l:
        return "Gói nhiều sách (không sale)"
    return "Mô tả sách + mục lục"


def dest(x):
    l = x["link_url"]
    if "quiz" in l:
        return "Quiz"
    if re.search(r"/the-|/5-frameworks", l):
        return "Advertorial (bài viết)"
    if "all-products" in l or "everything" in l:
        return "Trang gói"
    return "Trang 1 cuốn sách"


def life(xs):
    d = [x["days_running"] for x in xs]
    n = len(d)
    return {"n": n, "med": st.median(d), "d7": sum(v <= 7 for v in d) / n * 100,
            "d30": sum(v >= 30 for v in d) / n * 100, "d90": sum(v >= 90 for v in d) / n * 100}


def month_cols(rows, cats, colors, width=960, h=220):
    """Cột chồng theo tháng (số QC tung ra). rows: [(tháng, Counter)]."""
    left, bottom = 36, 24
    mx = max(sum(c.values()) for _, c in rows)
    step = (width - left) / len(rows)
    bw = step * 0.72
    ph = h - bottom - 8
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for g in (0, 200, 400, 600):
        if g > mx:
            break
        y = 8 + ph - g / mx * ph
        out.append(f"<line x1='{left}' x2='{width}' y1='{y:.1f}' y2='{y:.1f}' class='grid'/><text x='{left - 6}' y='{y + 4:.1f}' class='ax' text-anchor='end'>{g}</text>")
    for i, (m, c) in enumerate(rows):
        x = left + i * step + (step - bw) / 2
        y = 8 + ph
        for k in cats:
            v = c.get(k, 0)
            if not v:
                continue
            hh = v / mx * ph
            y -= hh
            out.append(f"<rect x='{x:.1f}' y='{y:.1f}' width='{bw:.1f}' height='{max(hh - 1, 0.5):.1f}' fill='{colors[k]}' data-tip='{B.tip(m, k, f'{v} QC')}'/>")
        out.append(f"<text x='{x + bw / 2:.1f}' y='{h - 8}' class='ax' text-anchor='middle'>{m[5:]}/{m[2:4]}</text>")
    out.append("</svg>")
    return "".join(out)


def dedupe_img(xs):
    """Bỏ các QC có thumbnail gần trùng (average hash 8×8), giữ bản sống lâu nhất."""
    from PIL import Image
    seen, out = [], []
    for x in xs:
        im = Image.open(PROJ / "thumbs_all" / f"{x['collation_id']}.jpg").convert("L").resize((8, 8))
        px = list(im.getdata())
        avg = sum(px) / 64
        h = sum(1 << i for i, v in enumerate(px) if v > avg)
        if any(bin(h ^ o).count("1") <= 14 for o in seen):
            continue
        seen.append(h)
        out.append(x)
    return out


def hist_card(x, n_same):
    th = f"thumbs_all/{x['collation_id']}.jpg"
    tags = [fam(x), "Video" if x["video_urls"] else "Ảnh", dest(x), f"bắt đầu {x['start_date'][8:]}/{x['start_date'][5:7]}/{x['start_date'][2:4]}",
            "đang chạy" if x["is_active"] else "đã tắt"]
    if n_same > 1:
        tags.append(f"{n_same} QC cùng nội dung")
    return (f"<a class='card' href='https://www.facebook.com/ads/library/?id={x['ad_archive_id']}' target='_blank' rel='noopener'>"
            f"<img loading='lazy' src='{esc(th)}' alt=''><div class='cb'><div class='rk'>Sống {x['days_running']} ngày</div>"
            f"<div class='tg'>{''.join(f'<span>{esc(t)}</span>' for t in tags)}</div>"
            f"<p><b>{esc(x['title'][:70])}</b></p><p>{esc(x['body'][:110])}…</p></div></a>")


CSS_PB = """
.tldr li{font-size:16px;margin:10px 0}
.conf{white-space:nowrap;font-weight:600}.conf.c3{color:var(--s3)}.conf.c2{color:var(--s4)}.conf.c1{color:var(--s2)}
.hook td:first-child{font-weight:600}.tpl{font-family:ui-monospace,Menlo,monospace;font-size:12.5px}
.scr{border:1px solid var(--line);padding:var(--space-2) var(--space-3);margin:var(--space-2) 0}
.scr h3{margin:0 0 4px}.scr td:first-child{white-space:nowrap;font-weight:600;width:80px}
.steps{counter-reset:s}.steps>div{border-left:3px solid var(--s1);padding:6px 12px;margin:8px 0}.steps b{display:block}
"""


def page(r, assets, notes):
    old = [x for x in r if x["start_date"] < CUTOFF]
    nov = [x for x in r if "2026-11-01" <= x["start_date"] <= "2026-11-30"]
    nov_k = sorted(x["days_running"] for x in nov if not x["is_active"])
    hero = sum("consulting-management" in x["link_url"] for x in r)
    first = min(x["start_date"] for x in r)
    s14 = [x for x in old if x["days_running"] >= 14]
    p14 = sum(x["days_running"] >= 30 for x in s14) / len(s14) * 100
    dcol = {k: f"var(--s{i + 1})" for i, k in enumerate(DESTS)}

    out = []
    w = out.append
    w(f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>Business Explained → playbook Facebook Ads cho sách của bạn</title>{dsc.FONT_LINK}<style>{dsc.BASE_CSS}{B.CSS}{CSS_PB}</style></head>"
      f"<body><div class='wrap viz'>")
    w("<h1>Từ Business Explained → làm gì với Facebook Ads cho cuốn sách của bạn</h1>")
    w(f"<p class='lead'>{notes['why']}</p>")
    w("<p class='toc'>" + " ".join(f"<a href='#{i}'>{t}</a>" for i, t in [
        ("tldr", "4 điều rút ra"), ("doben", "Độ bền mẫu"), ("evergreen", "Mẫu sống lâu nhất"), ("pheu", "Phễu qua thời gian"),
        ("mangsang", "Mang sang được / không"), ("hook", "Thư viện hook"), ("kichban", "Khung kịch bản"),
        ("test", "Kế hoạch test"), ("offer", "Landing & giá"), ("gioihan", "Giới hạn")]) + " · <a href='phan-tich.html'>← Trang phân tích</a></p>")
    w("<div class='kpis'>" + "".join(f"<div class='kpi'><b>{b}</b><span>{s}</span></div>" for b, s in [
        (B.fmt(len(r)), f"QC Facebook Ads từ {first[8:]}/{first[5:7]}/{first[:4]}"),
        (B.fmt(sum(not x['is_active'] for x in r)), "QC đã tắt (trang trước không thấy)"),
        (B.pct(hero / len(r) * 100), "QC dồn cho 1 cuốn chủ lực"),
        (f"{nov_k[len(nov_k) // 2]} ngày", "trung vị sống của QC bị tắt, đợt 11/2026"),
        (B.pct(p14), "QC sống qua 14 ngày → chạy ≥ 30 ngày")]) + "</div>")

    w("<h2 id='tldr'>4 điều rút ra</h2><ol class='sum tldr'>" + "".join(f"<li>{x}</li>" for x in notes["tldr"]) + "</ol>")

    # Độ bền
    w("<h2 id='doben'>Độ bền mẫu: họ giữ cái gì, tắt cái gì</h2>")
    w(f"<p class='note'>Chỉ tính {len(old)} QC tung trước {CUTOFF[8:]}/{CUTOFF[5:7]}/{CUTOFF[:4]} (đủ ≥ 2 tháng để biết số phận). Số ngày sống = ngày bắt đầu → ngày ngừng (hoặc ngày cào nếu còn chạy).</p>")
    groups = defaultdict(list)
    for x in old:
        groups[fam(x)].append(x)
    rows = [("Tất cả", life(old)), ("Video", life([x for x in old if x["video_urls"]])), ("Ảnh", life([x for x in old if not x["video_urls"]]))]
    rows += [(k, life(groups[k])) for k in FAMS if groups.get(k)]
    w("<table><tr><th>Nhóm QC</th><th class='n'>Số QC</th><th class='n' title='Trung vị số ngày sống'>Trung vị sống</th>"
      "<th class='n' title='% QC bị tắt trong 7 ngày đầu'>Tắt ≤ 7 ngày</th><th class='n'>Sống ≥ 30 ngày</th><th class='n'>Sống ≥ 90 ngày</th></tr>"
      + "".join(f"<tr><td>{'<b>' if i < 1 else ''}{esc(k)}</td><td class='n'>{v['n']}</td><td class='n'>{v['med']:.0f} ngày</td>"
                f"<td class='n'>{v['d7']:.0f}%</td><td class='n'>{v['d30']:.0f}%</td><td class='n'>{v['d90']:.0f}%</td></tr>" for i, (k, v) in enumerate(rows)) + "</table>")
    cond = []
    for t in (3, 7, 14):
        s = [x for x in old if x["days_running"] >= t]
        cond.append((f"Đã sống qua {t} ngày", sum(x["days_running"] >= 30 for x in s) / len(s) * 100, f"{len(s)} QC sống qua {t} ngày"))
    w("<div class='two'><div><h3>Qua được tuần đầu là gần như qua vòng loại</h3><p class='note'>% QC chạy tiếp tới ≥ 30 ngày</p>"
      + B.hbars(cond, width=460, value_fmt=lambda v: f"{v:.0f}%", lw=150) + "</div>")
    buck = Counter(min(v, 10) for v in nov_k)
    w(f"<div><h3>Đợt 11/2026: tung {len(nov)} QC, đã tắt {len(nov_k)}</h3><p class='note'>Số QC bị tắt theo số ngày đã sống (10 = từ 10 ngày trở lên)</p>"
      + B.hbars([(f"{k} ngày" if k < 10 else "≥ 10 ngày", buck[k], f"{buck[k]} QC") for k in range(11)], width=460, lw=90) + "</div></div>")
    w("<ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["life_take"]) + "</ul>")

    # Evergreen gallery: mỗi nội dung (tiêu đề + đầu caption + đích) lấy 1 QC sống lâu nhất
    w("<h2 id='evergreen'>Những mẫu sống lâu nhất (bằng chứng có lãi rõ nhất)</h2>"
      "<p class='note'>Nhóm theo cùng ảnh/video (collation). Bấm thẻ để mở trên Ad Library. Chữ to trên ảnh chính là hook, xem tổng hợp ở Thư viện hook.</p>")
    by_col = defaultdict(list)
    for x in r:
        by_col[x["collation_id"]].append(x)
    best = sorted((max(xs, key=lambda x: x["days_running"]) for xs in by_col.values()), key=lambda x: -x["days_running"])
    pick = [x for x in best if (PROJ / "thumbs_all" / f"{x['collation_id']}.jpg").exists()]
    pick = dedupe_img(pick)
    vids = [x for x in pick if x["video_urls"] and "consulting-management" in x["link_url"]][:8]
    others = [x for x in pick if x not in vids][:8]
    w(f"<h3>Video lật sách Consulting Management Explained: {sum(1 for x in r if 'consulting-management' in x['link_url'] and x['days_running'] >= 60)} QC sống ≥ 60 ngày</h3>")
    w("<div class='grid'>" + "".join(hist_card(x, len(by_col[x['collation_id']])) for x in vids) + "</div>")
    w("<h3>Các mẫu sống lâu khác (gói, sách khác)</h3><p class='note'>Sống lâu nhưng reach hiện tại thấp: nhiều khả năng chạy ngân sách nhỏ kiểu luôn bật.</p>")
    w("<div class='grid'>" + "".join(hist_card(x, len(by_col[x['collation_id']])) for x in others) + "</div>")

    # Phễu theo thời gian
    w("<h2 id='pheu'>QC dẫn về đâu, qua từng tháng</h2>")
    m = defaultdict(Counter)
    for x in r:
        m[x["start_date"][:7]][dest(x)] += 1
    w(B.legend([(k, dcol[k]) for k in DESTS]) + month_cols(sorted(m.items()), DESTS, dcol))
    w(f"<p>{notes['funnel_take']}</p>")

    # Playbook
    w("<h2 id='mangsang'>Mang sang được / không mang sang được</h2>"
      "<p class='note'>Độ tin cậy: Cao = có cả độ bền (sống lâu) và reach hiện tại; Trung bình = 1 trong 2; Thấp = 1–2 mẫu, nên thử.</p>")
    cc = {"Cao": "c3", "Trung bình": "c2", "Thấp": "c1"}
    w("<table><tr><th>Nguyên tắc</th><th>Bằng chứng từ Business Explained</th><th>Tin cậy</th><th>Điều kiện để áp dụng cho sách của bạn</th></tr>"
      + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td class='conf {cc[c]}'>{c}</td><td>{d}</td></tr>" for a, b, c, d in notes["transfer"]) + "</table>")
    w("<h3>Không nên chép (chưa hợp với 1 cuốn sách mới)</h3><table><tr><th>Họ làm</th><th>Vì sao chưa nên</th></tr>"
      + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in notes["not_transfer"]) + "</table>")

    w("<h2 id='hook'>Thư viện hook (câu 2 giây đầu)</h2><p class='note'>Sắp theo bằng chứng: số ngày QC chứa câu đó còn được giữ chạy, hoặc reach/ngày (mẫu đang chạy). "
      "Cột cuối là khung để thay nội dung sách của bạn vào.</p>")
    w("<table class='hook'><tr><th>Câu gốc</th><th>Ở đâu</th><th class='n'>Bằng chứng</th><th>Khung điền</th></tr>"
      + "".join(f"<tr><td>{esc(a)}</td><td class='note'>{esc(b)}</td><td class='n'>{esc(c)}</td><td class='tpl'>{esc(d)}</td></tr>" for a, b, c, d in notes["hooks"]) + "</table>")

    w("<h2 id='kichban'>Khung kịch bản</h2><p class='note'>Kịch bản cụ thể cho sách của bạn: <a href='brief-sach.md'>brief-sach.md</a>.</p>")
    for s in notes["scripts"]:
        w(f"<div class='scr'><h3>{esc(s['name'])}</h3><p class='note'>{esc(s['evidence'])}</p><table>"
          + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in s["beats"]) + "</table></div>")

    w("<h2 id='test'>Kế hoạch test đợt đầu</h2><p class='note'>Thu nhỏ theo nhịp của Business Explained. Ngưỡng tắt/giữ là giả thuyết: nên thử, chỉnh theo biên lợi nhuận của bạn.</p><div class='steps'>"
      + "".join(f"<div><b>{esc(a)}</b>{esc(b)}</div>" for a, b in notes["test_plan"]) + "</div>")
    w("<h2 id='offer'>Landing page & giá</h2><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["offer"]) + "</ul>")
    w("<h2 id='gioihan'>Giới hạn dữ liệu</h2><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["limits"]) + "</ul>")
    w(f"<p class='note'>Nguồn: Meta Ad Library (Facebook Ads), fanpage Business Explained, cào toàn bộ lịch sử 15/12/2026. "
      f"File: pages_all/{PAGE_ID}.json, thumbs_all/, playbook-notes.json.</p></div>{B.TT_JS}</body></html>")
    return "".join(out)


def main():
    r = json.loads((PROJ / "pages_all" / f"{PAGE_ID}.json").read_text(encoding="utf-8"))
    rows, raw, det, lab, funnel, packs = B.load()
    assets = B.build_assets(rows, raw, det, lab, packs)
    notes = json.loads((PROJ / "playbook-notes.json").read_text(encoding="utf-8"))
    old = [x for x in r if x["start_date"] < CUTOFF]
    print(f"{len(r)} QC lịch sử, {sum(not x['is_active'] for x in r)} đã tắt; {len(old)} QC trước {CUTOFF}")
    g = defaultdict(list)
    for x in old:
        g[fam(x)].append(x)
    for k, xs in g.items():
        print(f"  {k:30s} {life(xs)}")
    # Đã gộp vào bao-cao.html (build_leb_report.py); giữ trang chuyển hướng để link cũ vẫn mở được
    (PROJ / "ap-dung.html").write_text(B.REDIRECT, encoding="utf-8")
    print(f"✔ {PROJ / 'ap-dung.html'}")


if __name__ == "__main__":
    main()
