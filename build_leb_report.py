"""Báo cáo gộp Business Explained (projects/lets-explain-business/bao-cao.html).

Bố cục dashboard: thanh phễu cố định + menu câu hỏi bên trái; mỗi mục = câu hỏi → chart/bảng → kết luận → áp dụng → liên quan.

Đầu vào:
  (của build_leb_analysis.py) all_ads.csv, pages/, ad_details.json, labels.json (ctype, angle_pro, audio), funnel.json, winners/
  (của build_leb_playbook.py) pages_all/<page>.json, thumbs_all/, playbook-notes.json
  labels_history.json  ← creative type gán tay cho 557 collation lịch sử
  report-notes.json    ← câu hỏi, kết luận, áp dụng, liên quan; taxonomy

    python3 build_leb_report.py
"""
import json
import statistics as st
from collections import Counter, defaultdict
from html import escape as esc

import build_leb_analysis as B
import build_leb_playbook as P
from report_kit import QReport, table

PROJ = B.PROJ
DEST_PRO = {"Trang 1 cuốn sách": "Product Page", "Trang gói": "Bundle Page", "Advertorial (bài viết)": "Advertorial", "Quiz": "Quiz Funnel"}
DESTS = list(DEST_PRO.values())
STAGE_ORDER = ["tong", "doituong", "thongdiep", "creative", "dich", "offer", "vanhanh", "apdung"]


def card(a):
    r = a["rep"]
    tags = [a["ctype"], a["angp"], a["audio"] if a["audio"] != "—" else a["format"], a["dest"], f"{a['days']} ngày"]
    return (f"<a class='card' href='https://www.facebook.com/ads/library/?id={r['ad_archive_id']}' target='_blank' rel='noopener'>"
            f"<img loading='lazy' src='{esc(a['thumb'])}' alt=''><div class='cb'>"
            f"<div class='rk'>#{a['reach_rank']} · {B.fmt(a['reach'])} reach · {B.fmt(a['per_day'])}/ngày</div>"
            f"<div class='tg'>{''.join(f'<span>{esc(t)}</span>' for t in tags)}</div>"
            f"<p><b>{esc(r['title'] or '')}</b></p></div></a>")


def build(assets, det, lab, funnel, r, H, notes, pb):
    N = notes["q"]
    L = lab["labels"]
    for a in assets:
        l = L[a["asset_id"]]
        a["ctype"], a["angp"], a["audio"], a["ta"] = l["ctype"], l["angle_pro"], l["audio"], l["ta"]
        ds = Counter(DEST_PRO[P.dest({"link_url": x["link_url"]})] for x in a["rows"])
        a["dest"] = ds.most_common(1)[0][0]
    tot = sum(a["reach"] for a in assets)
    n_ads = sum(a["n_ads"] for a in assets)
    old = [x for x in r if x["start_date"] < P.CUTOFF]

    notes = {**notes, "stage_order": STAGE_ORDER, "strip_skip": ["tong"]}
    R = QReport(notes, title="Business Explained · Facebook Ads: phễu, creative, áp dụng", side_title="Business Explained · Facebook Ads",
                apply_label="Áp dụng cho sách của bạn")
    qsec = R.section
    kpis = [(B.fmt(len(r)), "QC Facebook Ads từ 05/2025 (cả QC đã tắt)"), (n_ads, f"QC đang chạy ({len(assets)} mẫu)"),
            (B.fmt(tot), "reach EU + Anh của QC đang chạy"), ("$39–$99", "3 bậc giá trên trang sản phẩm")]

    # ── Q0 sơ đồ phễu
    dstat = defaultdict(lambda: [0, 0])
    for a in assets:
        for x in a["rows"]:
            d = DEST_PRO[P.dest({"link_url": x["link_url"]})]
            dstat[d][0] += 1
            dstat[d][1] += B.reach(det.get(x["ad_archive_id"]))
    sh = {d: f"{v[0]} QC · {v[1] / tot * 100:.0f}% reach" for d, v in dstat.items()}
    S_ct = B.group_stats(assets, "ctype")
    S_an = B.group_stats(assets, "angp")
    fm = ("<div class='flowmap'>"
          "<div class='col'><b>1 · Đối tượng</b><div class='node main'>Worldwide · 18–65+ · mọi giới<small>Meta tự tìm: 75% nam, 58% 35–54 tuổi</small></div></div>"
          f"<div class='col'><b>2 · Creative</b><div class='node main'>Product Demo<small>{S_ct['Product Demo']['share']:.0f}% reach · {S_ct['Product Demo']['designs']} mẫu</small></div>"
          f"<div class='node'>Offer Static<small>{S_ct['Offer Static']['share']:.0f}% reach · {S_ct['Offer Static']['designs']} mẫu</small></div>"
          "<div class='node'>8 loại khác<small>&lt; 4% reach mỗi loại</small></div></div>"
          f"<div class='col'><b>3 · Đích đến</b><div class='node main'>Product Page<small>{sh['Product Page']}</small></div>"
          f"<div class='node'>Quiz Funnel → điểm “Readiness”<small>{sh['Quiz Funnel']}</small></div>"
          f"<div class='node'>Bundle Page<small>{sh['Bundle Page']}</small></div>"
          "<div class='node dead'>Advertorial<small>104 QC 03–10/2026, đã bỏ</small></div></div>"
          "<div class='col'><b>4 · Offer</b><div class='node main'>Chọn 1 trong 3 bậc<small>$39 sách · $79 5 sách · $99 70 sản phẩm</small></div>"
          "<div class='node'>Đếm ngược ~1h19m lặp lại<small>trên QC, trang sản phẩm, advertorial</small></div></div>"
          "<div class='col'><b>5 · Checkout & sau mua</b><div class='node main'>Checkout 1 trang<small>Apple/Google Pay, chỉ hỏi email + tên</small></div>"
          "<div class='node'>Upsell “Last Call” 3 phút<small>nâng lên $99 ngay trong checkout</small></div>"
          "<div class='node'>Email (Klaviyo), ô đăng ký tick sẵn<small>đo đơn bằng Wicked Reports + pixel first-party</small></div></div></div>")
    qsec("q0", fm)

    # ── Q1 đối tượng
    D = B.demo(det, [x for a in assets for x in a["ads"]])
    targ = "".join(f"<tr><td>{esc(k)}</td><td class='n'>{v}</td></tr>" for k, v in D["targ"].most_common(3))
    qsec("q1", "<div class='two'><div>" + B.legend([("Nam", "var(--s1)"), ("Nữ", "var(--s2)")]) + B.pyramid(D["ag"])
         + f"<p class='note'>Reach EU + Anh theo tuổi × giới (các QC có bảng chéo, {B.fmt(D['ag_cov'])} reach).</p></div>"
         f"<div><h3 style='margin-top:0'>Thiết lập nhắm (EU)</h3><table><tr><th>Thiết lập</th><th class='n'>QC</th></tr>{targ}</table></div></div>")

    # ── Q2 TA × angle
    tas = ["TA1", "TA2", "TA3", "TA4", "TA0"]
    short = {"TA1": "Nhân viên văn phòng", "TA2": "Quản lý / senior", "TA3": "Chủ doanh nghiệp", "TA4": "Muốn làm consultant", "TA0": "Không gọi tên ai"}
    angs = list(S_an.keys())

    def cell(row, col):
        xs = [a for a in assets if a["ta"] == row.split(" · ")[0] and a["angp"] == col]
        return (st.mean([a["per_day"] for a in xs]) if xs else 0, len(xs))
    qsec("q2", "<p class='note'>Ô = reach/mẫu/ngày (đậm = cao); ngoặc = số mẫu; xám = chưa chạy.</p>"
         + B.heatmap([f"{k} · {short[k]}" for k in tas], angs, cell))

    # ── Q3 angle
    qsec("q3", B.hbars([(k, g["per_day"], f"{k} · {g['designs']} mẫu · {g['share']:.1f}% reach") for k, g in sorted(S_an.items(), key=lambda kv: -kv[1]["per_day"])],
                       width=900, lw=200) + "<p class='note'>Thanh = reach/mẫu/ngày.</p>"
         + table(["Messaging angle", "Mẫu", "% số mẫu", "Tỉ trọng reach", "Reach/mẫu/ngày", "Lọt top 20"],
                 [(esc(k), g["designs"], B.pct(g["design_share"]), f"{g['share']:.1f}%", B.fmt(g["per_day"]), g["top"]) for k, g in S_an.items()], num=(1, 2, 3, 4, 5)))

    # ── Q4 creative type
    demo_split = []
    for au in ("Music / text only", "Voiceover"):
        xs = [a for a in assets if a["ctype"] == "Product Demo" and a["audio"] == au]
        demo_split.append((f"Product Demo · {au}", len(xs), f"{sum(a['reach'] for a in xs) / tot * 100:.1f}%", B.fmt(st.mean([a['per_day'] for a in xs]))))
    qsec("q4", B.hbars([(k, g["per_day"], f"{k} · {g['designs']} mẫu · {g['share']:.1f}% reach") for k, g in sorted(S_ct.items(), key=lambda kv: -kv[1]["per_day"])],
                       width=900, lw=200)
         + table(["Creative type", "Mẫu", "% số mẫu", "Tỉ trọng reach", "Reach/mẫu/ngày", "Lọt top 20"],
                 [(esc(k), g["designs"], B.pct(g["design_share"]), f"{g['share']:.1f}%", B.fmt(g["per_day"]), g["top"]) for k, g in S_ct.items()], num=(1, 2, 3, 4, 5))
         + "<h3>Trong Product Demo: có cần giọng nói?</h3>" + table(["Nhóm", "Mẫu", "Tỉ trọng reach", "Reach/mẫu/ngày"], demo_split, num=(1, 2, 3))
         + "<h3>8 mẫu reach cao nhất</h3><div class='grid'>" + "".join(card(a) for a in assets[:8]) + "</div>")

    # ── Q5 độ bền theo creative type
    g = defaultdict(list)
    for x in old:
        g[H[x["collation_id"]]].append(x)
    rows5 = []
    for k, xs in sorted(g.items(), key=lambda kv: -P.life(kv[1])["med"] if len(kv[1]) >= 9 else 0):
        if len(xs) < 9 or k == "Không rõ":
            continue
        v = P.life(xs)
        rows5.append((k, v["n"], len({x['collation_id'] for x in xs}), v["med"], v["d7"], v["d90"], max(x["days_running"] for x in xs)))
    rows5.sort(key=lambda t: -t[3])
    by_col = defaultdict(list)
    for x in r:
        by_col[x["collation_id"]].append(x)
    best = sorted((max(xs, key=lambda x: x["days_running"]) for xs in by_col.values()), key=lambda x: -x["days_running"])
    best = P.dedupe_img([x for x in best if H.get(x["collation_id"]) == "Product Demo" and (PROJ / "thumbs_all" / f"{x['collation_id']}.jpg").exists()])[:8]
    qsec("q5", f"<p class='note'>{len(old)} QC tung trước 15/10/2026 (đủ ≥ 2 tháng để biết số phận). Creative type gán tay theo thumbnail cho {len(H)} collation. Chỉ hiện nhóm ≥ 9 QC.</p>"
         + B.hbars([(k, med, f"{k} · {n} QC · trung vị {med:.0f} ngày") for k, n, _, med, *_ in rows5], width=900, lw=200, value_fmt=lambda v: f"{v:.0f} ngày")
         + table(["Creative type", "QC", "Collation", "Trung vị sống", "Tắt ≤ 7 ngày", "Sống ≥ 90 ngày", "Dài nhất"],
                 [(k, n, c, f"{m:.0f} ngày", f"{d7:.0f}%", f"{d90:.0f}%", f"{mx} ngày") for k, n, c, m, d7, d90, mx in rows5], num=(1, 2, 3, 4, 5, 6))
         + "<h3>Product Demo sống lâu nhất</h3><div class='grid'>" + "".join(P.hist_card(x, len(by_col[x['collation_id']])) for x in best) + "</div>")

    # ── Q6 hooks
    qsec("q6", table(["Câu gốc", "Ở đâu", "Bằng chứng", "Khung điền"],
                     [(f"<b>{esc(a)}</b>", f"<span class='note'>{esc(b)}</span>", esc(c), f"<span class='tpl'>{esc(d)}</span>") for a, b, c, d in pb["hooks"]], num=(2,)))

    # ── Q7 đích theo tháng
    m = defaultdict(Counter)
    for x in r:
        m[x["start_date"][:7]][DEST_PRO[P.dest(x)]] += 1
    dcol = {k: f"var(--s{i + 1})" for i, k in enumerate(DESTS)}
    rows7 = []
    for dv, dp in DEST_PRO.items():
        xs = [x for x in old if P.dest(x) == dv]
        allx = [x for x in r if P.dest(x) == dv]
        v = P.life(xs)
        rows7.append((dp, len(allx), sum(x["is_active"] for x in allx), min(x["start_date"] for x in allx)[:7], f"{v['med']:.0f} ngày", f"{v['d7']:.0f}%"))
    qsec("q7", B.legend([(k, dcol[k]) for k in DESTS]) + P.month_cols(sorted(m.items()), DESTS, dcol)
         + table(["Đích", "Tổng QC", "Đang chạy", "Bắt đầu dùng", "Trung vị sống*", "Tắt ≤ 7 ngày*"], rows7, num=(1, 2, 4, 5))
         + "<p class='note'>* Chỉ tính QC tung trước 15/10/2026.</p>")

    # ── Q8 đích × creative
    ct_order = list(S_ct.keys())
    dc = defaultdict(Counter)
    for a in assets:
        for x in a["rows"]:
            dc[DEST_PRO[P.dest({"link_url": x["link_url"]})]][a["ctype"]] += 1
    rows8 = []
    top3 = {x for a in assets[:3] for x in a["ads"]}
    for d in DESTS:
        xs = [(x, a) for a in assets for x in a["rows"] if DEST_PRO[P.dest({"link_url": x["link_url"]})] == d]
        if not xs:
            continue
        pdays = [B.reach(det.get(x["ad_archive_id"])) / max(int(x["days_running"]), 1) for x, _ in xs]
        ex = [B.reach(det.get(x["ad_archive_id"])) / max(int(x["days_running"]), 1) for x, _ in xs if x["ad_archive_id"] not in top3]
        rows8.append((d, len(xs), f"{dstat[d][1] / tot * 100:.1f}%", B.fmt(st.mean(pdays)), B.fmt(st.mean(ex)) if ex else "–",
                      ", ".join(f"{k} ({v})" for k, v in dc[d].most_common(3))))
    qsec("q8", table(["Đích", "QC đang chạy", "Tỉ trọng reach", "Reach/QC/ngày", "… bỏ 3 mẫu đầu", "Creative type nhiều nhất (số QC)"], rows8, num=(1, 2, 3, 4)))

    # ── Q9 các bước sau khi bấm
    shots = [("landing/flow/1b_product_after10s.png", "Product Page: thanh sale + đếm ngược, ảnh 3D bìa, 4.93 sao, lời hứa 1 câu"),
             ("landing/e76964d7aa59.jpg", "Quiz Funnel: “Consulting Readiness Quiz”, -85% + đếm ngược ở đầu"),
             ("landing/flow/4_advertorial.png", "Advertorial: “The Problem-Solving System That Top Consultants Use…” (đã bỏ)")]
    fq = funnel
    adv = "".join(f"<li>{esc(s)}</li>" for s in fq["advertorial"]["structure"])
    qz = "".join(f"<li>{esc(q['q'])}</li>" for q in fq["questions"] if "q" in q)
    qsec("q9", "<div class='shots'>" + "".join(f"<figure><img loading='lazy' src='{s}' alt=''><figcaption>{esc(c)}</figcaption></figure>" for s, c in shots) + "</div>"
         + table(["Bước", "Họ làm gì"], [
             ("Product Page", esc(fq["product_page"]["offer_selector"]) + "<br><span class='note'>" + esc(fq["product_page"]["trust"]) + "</span>"),
             ("Quiz Funnel", f"7 câu, không hỏi email. Màn chen giữa: {esc(fq['questions'][2]['interstitial'])}. Kết quả: {esc(fq['result'])}"),
             ("Checkout", "<br>".join(esc(fq["checkout"][k]) for k in ("steps", "fields", "in_checkout_upsell", "anchor"))),
             ("Sau mua", "Không xem được (cần mua). Có tín hiệu: email Klaviyo, ô đăng ký tick sẵn."),
             ("Đo lường", esc(fq["tech_stack"]["tracking"]) + "<br><span class='note'>Nền tảng: " + esc(fq["tech_stack"]["platform"]) + " · " + esc(fq["tech_stack"]["payment"]) + "</span>")])
         + f"<details><summary>7 câu quiz</summary><ol>{qz}</ol></details>"
         + f"<details><summary>Cấu trúc advertorial (đã bỏ) · {esc(fq['advertorial']['ctas'])}</summary><ol>{adv}</ol></details>")

    # ── Q10 offer
    qsec("q10", table(["Bậc", "Giá", "Cách trình bày"], [
        ("1 · Single eBook", "$39", "Giá gốc ghi $45–$49 tuỳ trang; không ghi giá trên QC"),
        ("2 · Starter Pack 5 eBooks", "$79 <span class='note'>(gạch $99)</span>", "Bậc giữa, “-20%”"),
        ("3 · All 70 Products", "$99 <span class='note'>(gạch $659 / $196)</span>", "“LOWEST PRICE EVER”, “$4.974 nếu mua lẻ”, 80.000+ khách chọn"),
        ("Upsell trong checkout", "$99", "Banner “Last Call” đếm ngược 3:00, “now or never”"),
    ]) + "<p class='note'>Cam kết: thanh toán 1 lần, không subscription, truy cập ngay, hoàn tiền 30 ngày “no questions asked”; tỉ lệ hoàn tiền tự công bố &lt; 0,4%.</p>")

    # ── Q11 test & tắt
    nov = [x for x in r if "2026-11-01" <= x["start_date"] <= "2026-11-30"]
    nov_k = sorted(x["days_running"] for x in nov if not x["is_active"])
    buck = Counter(min(v, 10) for v in nov_k)
    cond = []
    for t in (3, 7, 14):
        s = [x for x in old if x["days_running"] >= t]
        cond.append((f"Đã sống qua {t} ngày", sum(x["days_running"] >= 30 for x in s) / len(s) * 100, f"{len(s)} QC"))
    qsec("q11", f"<div class='two'><div><h3 style='margin-top:0'>Đợt 11/2026: {len(nov_k)}/{len(nov)} QC đã tắt, sau bao nhiêu ngày</h3>"
         + B.hbars([(f"{k} ngày" if k < 10 else "≥ 10 ngày", buck[k], f"{buck[k]} QC") for k in range(11)], width=460, lw=90)
         + "</div><div><h3 style='margin-top:0'>% chạy tiếp tới ≥ 30 ngày</h3>"
         + B.hbars(cond, width=460, lw=150, value_fmt=lambda v: f"{v:.0f}%") + "</div></div>")

    # ── Q12 mùa
    ms = defaultdict(Counter)
    for x in r:
        ms[x["start_date"][:7]]["QC sale / giá" if P.fam(x) == "Sale / giá" else "QC chạy nền"] += 1
    qsec("q12", B.legend([("QC chạy nền", "var(--s1)"), ("QC sale / giá", "var(--s2)")])
         + P.month_cols(sorted(ms.items()), ["QC chạy nền", "QC sale / giá"], {"QC chạy nền": "var(--s1)", "QC sale / giá": "var(--s2)"})
         + "<p class='note'>Số QC tung ra mỗi tháng. Sale = tiêu đề/caption nhắc giảm giá, dịp lễ, hạn chót.</p>")

    # ── Q13 mang sang
    cc = {"Cao": "c3", "Trung bình": "c2", "Thấp": "c1"}
    qsec("q13", "<table><tr><th>Nguyên tắc</th><th>Bằng chứng</th><th>Tin cậy</th><th>Điều kiện cho sách của bạn</th></tr>"
         + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td class='conf {cc[c]}'>{c}</td><td>{d}</td></tr>" for a, b, c, d in pb["transfer"]) + "</table>"
         + "<h3>Không nên chép</h3>" + table(["Họ làm", "Vì sao chưa nên"], [(esc(a), esc(b)) for a, b in pb["not_transfer"]]))

    # ── Q14 kế hoạch
    qsec("q14", "<div class='steps'>" + "".join(f"<div><b>{esc(a)}</b>{esc(b)}</div>" for a, b in pb["test_plan"]) + "</div>"
         + "".join(f"<div class='scr'><h3>{esc(s['name'])}</h3><p class='note'>{esc(s['evidence'])}</p><table>"
                   + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in s["beats"]) + "</table></div>" for s in pb["scripts"]))

    # ── Phụ lục
    ap = []
    w = ap.append
    w("<p class='note'>Creative được mô tả bằng 4 lớp độc lập: định dạng Meta (cách đóng gói), creative type (trông thế nào), messaging angle (nói gì), destination (dẫn về đâu). Tên theo cách gọi phổ biến trong ngành quảng cáo.</p><div class='two'>")
    for k, items in notes["taxonomy"].items():
        w(f"<div><h3>{esc(k)}</h3>" + table(["Tên", "Nhận diện"], [(f"<b>{esc(a)}</b>", esc(b)) for a, b in items]) + "</div>")
    w("</div><details><summary>Cách tính các chỉ số</summary><table>" + "".join(f"<tr><td><b>{esc(t)}</b></td><td>{esc(d)}</td></tr>" for t, d in B.GLOSSARY) + "</table></details>")
    w("<details><summary>Giới hạn dữ liệu</summary><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in pb["limits"]) + "</ul></details>")
    w(f"<p class='note'>Nguồn: Meta Ad Library (Facebook Ads), fanpage Business Explained: QC đang chạy cào 14/12/2026 (reach EU + Anh), toàn bộ lịch sử cào 15/12/2026. "
      "Website đi tay 14–15/12/2026, không mua, không nhập dữ liệu. Nhãn creative gán tay theo thumbnail.</p>")
    return R.render(notes["lead"], kpis, "".join(ap))


def main():
    rows, raw, det, lab, funnel, packs = B.load()
    assets = B.build_assets(rows, raw, det, lab, packs)
    r = json.loads((PROJ / "pages_all" / f"{P.PAGE_ID}.json").read_text(encoding="utf-8"))
    H = json.loads((PROJ / "labels_history.json").read_text(encoding="utf-8"))["labels"]
    notes = json.loads((PROJ / "report-notes.json").read_text(encoding="utf-8"))
    pb = json.loads((PROJ / "playbook-notes.json").read_text(encoding="utf-8"))
    html = build(assets, det, lab, funnel, r, H, notes, pb)
    (PROJ / "bao-cao.html").write_text(html, encoding="utf-8")
    old = [x for x in r if x["start_date"] < P.CUTOFF]
    g = defaultdict(list)
    for x in old:
        g[H[x["collation_id"]]].append(x)
    for k, xs in sorted(g.items(), key=lambda kv: -len(kv[1])):
        print(f"  {k:26s} {P.life(xs)['n']:4d} QC, trung vị {P.life(xs)['med']:.0f} ngày, dài nhất {max(x['days_running'] for x in xs)}")
    print(f"✔ {PROJ / 'bao-cao.html'}")


if __name__ == "__main__":
    main()
