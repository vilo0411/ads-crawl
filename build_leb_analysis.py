"""Trang phân tích chiến lược Facebook Ads của Business Explained (projects/lets-explain-business/phan-tich.html).

Đầu vào (đã có sẵn trong project):
  all_ads.csv            ← competitor_intel.py analyze (mỗi QC 1 dòng, asset_id = mẫu thiết kế)
  pages/<page_id>.json   ← cache cào Ad Library (collation_id để tìm thumbnail)
  ad_details.json        ← fb_ad_details.py (reach + tuổi/giới/quốc gia EU & UK, card_rank)
  labels.json            ← nhãn tay: tuyến nội dung 2 cấp (MECE) + chất liệu hình cho từng mẫu
  funnel.json            ← ghi chép phễu quiz + bậc giá (đi tay trên trình duyệt)
  phan-tich-notes.json   ← nhận định viết tay (mỗi ý kèm số liệu)
  winners/*/             ← winner_pack.py (transcript)

    python3 build_leb_analysis.py            # in số liệu chính + ghi phan-tich.html
"""
import csv
import json
import math
import re
import statistics as st
from collections import Counter, defaultdict
from datetime import date, timedelta
from html import escape as esc
from pathlib import Path

import dsc_theme as dsc
from report_kit import AGE_ORDER, CSS, TT_JS, fmt, heatmap, hbars, legend, pct, pyramid, share_bars, tip  # noqa: F401 (dùng chung)

PROJ = Path("projects/lets-explain-business")
TODAY = date(2026, 12, 14)
TOP_N = 20

PHASES = [  # (tên, từ, đến) theo ngày QC bắt đầu chạy
    ("1 · Sách lẻ (đợt làm mới)", "2026-11-19", "2026-11-26"),
    ("2 · Black Friday / Cyber Monday", "2026-11-27", "2026-12-03"),
    ("3 · Holiday Sale", "2026-12-04", "2026-12-08"),
    ("4 · Thương hiệu, sách $39", "2026-12-09", "2026-12-31"),
]
COUNTRY_VN = {"GB": "Anh", "DE": "Đức", "FR": "Pháp", "NL": "Hà Lan", "BE": "Bỉ", "PL": "Ba Lan", "IT": "Ý",
              "ES": "Tây Ban Nha", "IE": "Ireland", "CZ": "Séc", "PT": "Bồ Đào Nha", "GR": "Hy Lạp", "HU": "Hungary",
              "SK": "Slovakia", "LT": "Litva", "LV": "Latvia", "EE": "Estonia", "LU": "Luxembourg",
              "AT": "Áo", "DK": "Đan Mạch", "SE": "Thuỵ Điển", "FI": "Phần Lan", "RO": "Romania", "BG": "Bulgaria",
              "HR": "Croatia", "SI": "Slovenia", "CY": "Síp", "MT": "Malta"}
# Màu phân loại theo thứ tự cố định (validate_palette.js: pass CVD + normal-vision cho cặp kề nhau)
L1_ORDER = ["1 · Sản phẩm", "2 · Vấn đề của người xem", "3 · Bằng chứng đáng tin", "4 · Giá & lý do mua ngay", "5 · Mời tương tác"]
L1_VAR = {k: f"var(--s{i + 1})" for i, k in enumerate(L1_ORDER)}


def phase_of(d):
    for name, a, b in PHASES:
        if a <= d <= b:
            return name
    return PHASES[0][0]


def product_of(r):
    u = r["link_url"]
    if "all-products" in u or "everything" in u:
        return "Gói nhiều sách ($99 / $149)"
    if "growth" in u:
        return "Growth Management Explained"
    t = (r["title"] + " " + r["body"][:400]).lower()
    if "70 products" in t or "all 70" in t or "$99" in t or "70 business" in t:
        return "Gói nhiều sách ($99 / $149)"
    return "Consulting Management Explained ($39)"


def load():
    rows = list(csv.DictReader(open(PROJ / "all_ads.csv", encoding="utf-8-sig")))
    raw = {}
    for f in (PROJ / "pages").glob("*.json"):
        for a in json.loads(f.read_text(encoding="utf-8")):
            raw[str(a["ad_archive_id"])] = a
    det = json.loads((PROJ / "ad_details.json").read_text(encoding="utf-8"))
    lab = json.loads((PROJ / "labels.json").read_text(encoding="utf-8"))
    funnel = json.loads((PROJ / "funnel.json").read_text(encoding="utf-8"))
    packs = {}
    for d in (PROJ / "winners").iterdir():
        if d.is_dir():
            aid = d.name.split("_")[-1]
            t = d / "transcript.txt"
            txt = t.read_text(errors="ignore").strip() if t.exists() else ""
            if txt.startswith("(") or re.search(r"[ạảãàáâậầấẩẫăặằắẳẵđ]", txt[:200]):
                txt = ""  # không lời thoại, hoặc whisper "ảo giác" ra tiếng Việt trên nhạc nền
            packs[aid] = {"dir": d.name, "transcript": txt}
    return rows, raw, det, lab, funnel, packs


def reach(rec):
    if not rec:
        return 0
    return ((rec.get("eu") or {}).get("reach") or 0) + ((rec.get("uk") or {}).get("reach") or 0)


def build_assets(rows, raw, det, lab, packs):
    by = defaultdict(list)
    for r in rows:
        by[r["asset_id"]].append(r)
    assets = []
    for aid, rs in by.items():
        L = lab["labels"][aid]
        ads = [r["ad_archive_id"] for r in rs]
        cids = [raw[a]["collation_id"] for a in ads]
        thumb = next((f"thumbs/{c}.jpg" for c in cids if (PROJ / "thumbs" / f"{c}.jpg").exists()), "")
        ranks = [det[a]["card_rank"] for a in ads if det.get(a, {}).get("card_rank")]
        r0 = max(rs, key=lambda r: reach(det.get(r["ad_archive_id"])))
        a = {
            "asset_id": aid, "idx": L["idx"], "l1": L["l1"], "pillar": L["pillar"], "style": L["style"],
            "rows": rs, "rep": r0, "n_ads": len(rs), "thumb": thumb, "ads": ads,
            "reach": sum(reach(det.get(x)) for x in ads),
            "eu": sum(((det.get(x) or {}).get("eu") or {}).get("reach") or 0 for x in ads),
            "uk": sum(((det.get(x) or {}).get("uk") or {}).get("reach") or 0 for x in ads),
            "reach_known": sum(1 for x in ads if (det.get(x) or {}).get("eu") or (det.get(x) or {}).get("uk")),
            "best_rank": min(ranks) if ranks else None,
            "start": min(r["start_date"] for r in rs), "days": max(int(r["days_running"]) for r in rs),
            "product": product_of(r0), "format": r0["format"], "dur": r0["video_duration"], "aspect": r0["aspect"],
            "quiz": any("quiz" in r["link_url"] for r in rs),
            "pack": next((packs[x] for x in ads if x in packs), None),
        }
        a["phase"] = phase_of(a["start"])
        a["per_day"] = a["reach"] / max(a["days"], 1)
        assets.append(a)
    assets.sort(key=lambda a: -a["reach"])
    for i, a in enumerate(assets, 1):
        a["reach_rank"] = i
    return assets


def group_stats(assets, key, order=None):
    tot = sum(a["reach"] for a in assets) or 1
    top = {a["asset_id"] for a in assets[:TOP_N]}
    out = defaultdict(lambda: {"designs": 0, "ads": 0, "reach": 0, "top": 0, "list": []})
    for a in assets:
        g = out[a[key]]
        g["designs"] += 1
        g["ads"] += a["n_ads"]
        g["reach"] += a["reach"]
        g["top"] += a["asset_id"] in top
        g["list"].append(a)
    nd = len(assets)
    for g in out.values():
        g["share"] = g["reach"] / tot * 100
        g["design_share"] = g["designs"] / nd * 100
        g["per_design"] = g["reach"] / g["designs"]
        g["median"] = st.median([a["reach"] for a in g["list"]])
        g["per_day"] = st.mean([a["per_day"] for a in g["list"]])
        g["l1"] = g["list"][0]["l1"]
    if order:
        return {k: out[k] for k in order if k in out}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["reach"]))


def demo(det, ads):
    """Cộng dồn EU + UK: reach theo tuổi, giới, tuổi×giới, quốc gia; thiết lập nhắm mục tiêu."""
    age, gender, country, targ = Counter(), Counter(), Counter(), Counter()
    ag = defaultdict(Counter)
    ag_cov = 0
    for a in ads:
        rec = det.get(a) or {}
        for reg in ("eu", "uk"):
            s = rec.get(reg)
            if not s:
                continue
            age.update(s.get("by_age") or {})
            gender.update(s.get("by_gender") or {})
            country.update(s.get("by_country") or {})
            if s.get("by_age_gender"):
                ag_cov += s.get("reach") or 0
                for k, v in s["by_age_gender"].items():
                    ag[k].update(v)
            if reg == "eu":
                at = s.get("age_target") or {}
                targ[f"{at.get('min')}–{at.get('max')}{'+' if at.get('max') == 65 else ''} tuổi · giới: {s.get('gender_target')} · "
                     + ", ".join(s.get("loc_included") or [])] += 1
    return {"age": age, "gender": gender, "country": country, "targ": targ, "ag": ag, "ag_cov": ag_cov}


def first_sentence(t, n=170):
    return re.split(r"(?<=[.?!])\s", t.replace("\n", " "))[0][:n]


# ───────────────────────── Biểu đồ (SVG thuần, tooltip qua data-tip) ─────────────────────────

def timeline(assets, width=960):
    """Cột xếp chồng: số QC mới mỗi ngày theo nhóm thông điệp, kèm ranh giới 4 giai đoạn."""
    d0, d1 = date(2026, 11, 19), date(2026, 12, 13)
    days = [(d0 + timedelta(i)) for i in range((d1 - d0).days + 1)]
    cnt = defaultdict(Counter)
    for a in assets:
        for r in a["rows"]:
            cnt[r["start_date"]][a["l1"]] += 1
    mx = max(sum(c.values()) for c in cnt.values())
    step = 10 if mx <= 60 else 25
    left, top, ph, bot = 34, 30, 220, 26
    cw = (width - left) / len(days)
    bw = min(cw - 6, 24)
    h = top + ph + bot
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for g in range(0, mx + 1, step):
        y = top + ph - g / mx * ph
        out.append(f"<line x1='{left}' x2='{width}' y1='{y:.1f}' y2='{y:.1f}' class='grid'/><text x='{left - 6}' y='{y + 4:.1f}' class='ax' text-anchor='end'>{g}</text>")
    for name, a, b in PHASES:
        da = max(date.fromisoformat(a), d0)
        x0 = left + (da - d0).days * cw
        out.append(f"<line x1='{x0:.1f}' x2='{x0:.1f}' y1='4' y2='{top + ph}' class='ref'/>"
                   f"<text x='{x0 + 4:.1f}' y='14' class='ax'>{esc(name)}</text>")
    for i, d in enumerate(days):
        ds = d.isoformat()
        x = left + i * cw + (cw - bw) / 2
        y = top + ph
        for c in L1_ORDER:
            v = cnt[ds].get(c, 0)
            if not v:
                continue
            hh = v / mx * ph
            out.append(f"<rect x='{x:.1f}' y='{y - hh + 1:.1f}' width='{bw:.1f}' height='{max(hh - 2, 0.5):.1f}' fill='{L1_VAR[c]}' "
                       f"data-tip='{tip(d.strftime('%d/%m'), c, f'{v} QC mới')}'/>")
            y -= hh
        tot = sum(cnt[ds].values())
        if tot >= 10:
            out.append(f"<text x='{x + bw / 2:.1f}' y='{y - 4:.1f}' class='vl' text-anchor='middle'>{tot}</text>")
        if i % 3 == 0:
            out.append(f"<text x='{x + bw / 2:.1f}' y='{top + ph + 16}' class='ax' text-anchor='middle'>{d.strftime('%d/%m')}</text>")
    out.append("</svg>")
    return "".join(out)


def scatter(assets, width=960):
    """Mỗi chấm = 1 mẫu: x = số ngày chạy, y = reach (thang log). Màu = video / ảnh."""
    left, top, pw, ph = 60, 30, width - 80, 300
    h = top + ph + 42
    ymax = 5  # 10^5
    X = lambda d: left + d / 26 * pw
    Y = lambda r: top + ph - (math.log10(max(r, 1)) / ymax) * ph
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for e in range(0, ymax + 1):
        y = Y(10 ** e)
        out.append(f"<line x1='{left}' x2='{left + pw}' y1='{y:.1f}' y2='{y:.1f}' class='grid'/>"
                   f"<text x='{left - 6}' y='{y + 4:.1f}' class='ax' text-anchor='end'>{fmt(10 ** e)}</text>")
    for d in (0, 5, 10, 15, 20, 25):
        out.append(f"<text x='{X(d):.1f}' y='{top + ph + 18}' class='ax' text-anchor='middle'>{d}</text>")
    out.append(f"<text x='{left + pw / 2:.1f}' y='{top + ph + 36}' class='ax' text-anchor='middle'>Số ngày đã chạy →</text>"
               f"<text x='{left + 6}' y='{top - 2}' class='ax'>↑ Reach EU+Anh</text>")
    for a in sorted(assets, key=lambda a: a["reach"]):
        c = "var(--s1)" if a["format"] == "Video" else "var(--s2)"
        r = 4 + min(a["n_ads"], 6)
        jitter = ((a["idx"] * 37) % 11 - 5) * 0.07
        out.append(f"<circle cx='{X(a['days'] + jitter):.1f}' cy='{Y(a['reach']):.1f}' r='{r}' fill='{c}' class='dot' "
                   f"data-tip='{tip('#' + str(a['reach_rank']), a['pillar'], a['style'], a['format'], str(a['days']) + ' ngày', str(a['n_ads']) + ' QC', 'reach ' + fmt(a['reach']), (a['rep']['title'] or '')[:60])}'/>")
    for a in assets[:3]:
        out.append(f"<text x='{X(a['days']) - 12:.1f}' y='{Y(a['reach']) + 4:.1f}' class='vl' text-anchor='end'>#{a['reach_rank']} · {fmt(a['reach'])}</text>")
    out.append("</svg>")
    return "".join(out)


# ───────────────────────── HTML ─────────────────────────



GLOSSARY = [
    ("QC", "Một quảng cáo (1 Library ID) đang chạy trên Facebook Ads tại thời điểm cào."),
    ("Mẫu (thiết kế)", "Nhóm các QC dùng cùng một hình/video (so khớp thumbnail). Một mẫu có thể chạy nhiều QC với caption, nút, link khác nhau. Mọi so sánh trong trang tính theo mẫu, để một thiết kế được nhân 6 bản không bị đếm 6 lần."),
    ("Reach EU + Anh", "Số tài khoản ở Liên minh châu Âu và Vương quốc Anh đã thấy QC ít nhất 1 lần, cộng dồn từ ngày bắt đầu chạy đến ngày cào. Reach của mẫu = cộng reach các QC trong mẫu (một người thấy 2 QC cùng mẫu có thể bị đếm 2 lần)."),
    ("Tỉ trọng reach", "Reach của nhóm ÷ tổng reach của tất cả mẫu."),
    ("% số mẫu", "Số mẫu của nhóm ÷ tổng số mẫu. So cột này với “tỉ trọng reach”: nhóm có tỉ trọng reach lớn hơn % số mẫu là nhóm được Meta phân phối nhiều so với công làm."),
    ("Reach / mẫu", "Reach của nhóm ÷ số mẫu trong nhóm (trung bình 1 mẫu tiếp cận bao nhiêu người)."),
    ("Reach / mẫu / ngày", "Với từng mẫu: reach ÷ số ngày đã chạy; rồi lấy trung bình các mẫu trong nhóm. Dùng để so công bằng giữa mẫu chạy lâu (cộng dồn nhiều) và mẫu mới."),
    (f"Số mẫu lọt top {TOP_N}", f"Xếp tất cả mẫu theo reach giảm dần, lấy {TOP_N} mẫu đầu; đếm bao nhiêu mẫu trong đó thuộc nhóm này. Cộng cột này của mọi nhóm luôn = {TOP_N}."),
    ("#hạng (trên thẻ)", "Thứ hạng của mẫu khi xếp theo reach (#1 = nhiều nhất). Thẻ ghi thêm reach/ngày = reach ÷ số ngày chạy của mẫu đó."),
    ("Thứ tự thẻ trên Ad Library", "Thứ tự Meta hiện QC trên Ad Library (mặc định sắp theo lượt hiển thị giảm dần, tính cả ngoài EU). Dùng để kiểm chứng hạng reach."),
]


def stat_table(stats, label, show_l1=False):
    head = (f"<tr><th>{label}</th>" + ("<th>Nhóm cấp 1</th>" if show_l1 else "")
            + "<th class='n' title='Số mẫu thiết kế trong nhóm'>Mẫu</th><th class='n' title='Số mẫu ÷ tổng số mẫu'>% số mẫu</th>"
            + "<th class='n' title='Số QC (Library ID) trong nhóm'>QC</th><th class='n' title='Reach EU + Anh cộng dồn của các QC trong nhóm'>Reach EU+Anh</th>"
            + "<th class='n' title='Reach nhóm ÷ tổng reach'>Tỉ trọng reach</th><th class='n' title='Reach nhóm ÷ số mẫu'>Reach / mẫu</th>"
            + "<th class='n' title='Trung bình các mẫu của (reach ÷ số ngày chạy)'>Reach / mẫu / ngày</th>"
            + f"<th class='n' title='Bao nhiêu mẫu của nhóm nằm trong {TOP_N} mẫu reach cao nhất'>Lọt top {TOP_N}</th></tr>")
    body = "".join(
        f"<tr><td>{esc(k)}</td>" + (f"<td class='note'>{esc(g['l1'])}</td>" if show_l1 else "")
        + f"<td class='n'>{g['designs']}</td><td class='n'>{pct(g['design_share'])}</td><td class='n'>{g['ads']}</td>"
        f"<td class='n'>{fmt(g['reach'])}</td><td class='n'>{g['share']:.1f}%</td><td class='n'>{fmt(g['per_design'])}</td>"
        f"<td class='n'>{fmt(g['per_day'])}</td><td class='n'>{g['top']}</td></tr>" for k, g in stats.items())
    return f"<table>{head}{body}</table>"


def card(a):
    r = a["rep"]
    tags = [a["pillar"], a["style"], a["format"] + (f" {float(a['dur']):.0f}s" if a["dur"] else ""),
            f"{a['days']} ngày", f"{a['n_ads']} QC", "→ quiz" if a["quiz"] else "→ trang sản phẩm"]
    q = f"<q>{esc(first_sentence(a['pack']['transcript'], 160))}</q>" if a["pack"] and a["pack"]["transcript"] else ""
    return (f"<a class='card' href='https://www.facebook.com/ads/library/?id={r['ad_archive_id']}' target='_blank' rel='noopener'>"
            f"<img loading='lazy' src='{esc(a['thumb'])}' alt=''><div class='cb'>"
            f"<div class='rk'>#{a['reach_rank']} · reach {fmt(a['reach'])} · {fmt(a['per_day'])}/ngày</div>"
            f"<div class='tg'>{''.join(f'<span>{esc(t)}</span>' for t in tags)}</div>"
            f"<p><b>{esc(r['title'] or '')}</b></p>{q}</div></a>")


def page(assets, det, lab, funnel, notes):
    n_ads = sum(a["n_ads"] for a in assets)
    tot = sum(a["reach"] for a in assets)
    known = sum(a["reach_known"] for a in assets)
    tree = lab["_pillars"]["tree"]
    l2_order = [p for l1 in L1_ORDER for p in tree[l1]]
    S_l1 = group_stats(assets, "l1", L1_ORDER)
    S_l2 = group_stats(assets, "pillar", l2_order)
    S_style = group_stats(assets, "style")
    S_phase = group_stats(assets, "phase", [p[0] for p in PHASES])
    S_prod = group_stats(assets, "product")
    S_fmt = group_stats(assets, "format")
    D = demo(det, [x for a in assets for x in a["ads"]])
    gt = sum(D["gender"].values()) or 1
    at = sum(D["age"].values()) or 1
    l1c = {k: L1_VAR[k] for k in L1_ORDER}
    out = []
    w = out.append
    w(f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>Business Explained · Phân tích Facebook Ads</title>{dsc.FONT_LINK}<style>{dsc.BASE_CSS}{CSS}</style></head>"
      f"<body><div class='wrap viz'>")
    w("<h1>Business Explained · Facebook Ads đang chạy thế nào?</h1>")
    w(f"<p class='lead'>Fanpage facebook.com/letsexplainbusiness: tiếng Anh, bán ebook PDF kiến thức kinh doanh qua business-explained.com, "
      f"chạy Facebook Ads toàn cầu. Dữ liệu Meta Ad Library cào ngày {TODAY:%d/%m/%Y}: <b>{n_ads} QC đang chạy</b>, gộp thành "
      f"<b>{len(assets)} mẫu thiết kế</b>. Rê chuột lên biểu đồ để xem số chi tiết; rê lên tiêu đề cột bảng để xem cách tính.</p>")
    w("<p class='toc'>" + " ".join(f"<a href='#{i}'>{t}</a>" for i, t in [
        ("cachdoc", "Cách đọc số liệu"), ("tomtat", "Tóm tắt"), ("nhip", "Nhịp chạy"), ("thang", "QC thắng"),
        ("tuyen", "Tuyến nội dung"), ("thehien", "Format"), ("video", "Video & hook"), ("doituong", "Đối tượng"),
        ("pheu", "Phễu & offer"), ("hoc", "Điều đáng học"), ("gioihan", "Giới hạn")]) + "</p>")
    w("<div class='kpis'>" + "".join(f"<div class='kpi'><b>{b}</b><span>{s}</span></div>" for b, s in [
        (n_ads, "QC Facebook Ads đang chạy"), (len(assets), "mẫu thiết kế"), (fmt(tot), "reach EU + Anh cộng dồn"),
        (pct(sum(a['reach'] for a in assets[:2]) / tot * 100), "reach nằm ở 2 mẫu đầu"),
        (pct(D['gender']['male'] / gt * 100), "người xem là nam"),
        (pct((D['age']['35-44'] + D['age']['45-54']) / at * 100), "người xem 35–54 tuổi")]) + "</div>")

    # Cách đọc
    w("<div class='box' id='cachdoc'><h3>Reach lấy từ đâu, và vì sao chỉ có EU + Anh</h3>")
    w("".join(f"<p>{x}</p>" for x in notes["reach_source"]))
    w(f"<p class='note'>Có reach cho {known}/{n_ads} QC: EU {fmt(sum(a['eu'] for a in assets))} + Anh {fmt(sum(a['uk'] for a in assets))} "
      f"= {fmt(tot)}. Các QC còn lại quá mới hoặc chưa phân phối ở EU/Anh.</p>")
    w("<details open><summary>Định nghĩa các cột và chỉ số dùng trong trang</summary><table><tr><th>Thuật ngữ</th><th>Nghĩa / cách tính</th></tr>"
      + "".join(f"<tr><td><b>{esc(t)}</b></td><td>{esc(d)}</td></tr>" for t, d in GLOSSARY) + "</table></details></div>")

    w("<h2 id='tomtat'>Tóm tắt</h2><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["summary"]) + "</ul>")

    # Nhịp chạy
    w("<h2 id='nhip'>Nhịp chạy: tung QC theo đợt, 4 giai đoạn</h2>")
    w("<p class='note'>Mỗi cột = số QC còn đang chạy, xếp theo ngày bắt đầu; tô màu theo nhóm thông điệp (định nghĩa ở mục Tuyến nội dung). "
      "Đường gạch = ranh giới giai đoạn. QC đã tắt không còn trên Ad Library nên không có trong biểu đồ.</p>")
    w(legend([(k, l1c[k]) for k in L1_ORDER]) + timeline(assets))
    w(stat_table(S_phase, "Giai đoạn (theo ngày QC bắt đầu)"))
    w("<ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["phase"]) + "</ul>")

    # QC thắng
    w(f"<h2 id='thang'>QC đang thắng</h2><p class='note'>{notes['win_method']}</p>")
    segs = [("#1", assets[0]["reach"]), ("#2", assets[1]["reach"]), ("#3", assets[2]["reach"]),
            ("#4–#20", sum(a["reach"] for a in assets[3:20])), (f"#21–#{len(assets)}", sum(a["reach"] for a in assets[20:]))]
    seqc = {k: f"color-mix(in srgb, var(--seq) {p}%, var(--surface))" for k, p in zip([s[0] for s in segs], (100, 80, 62, 44, 26))}
    w("<h3>Reach dồn vào vài mẫu</h3><p class='note'>Cả thanh = tổng reach EU + Anh của tất cả mẫu, chia theo hạng mẫu.</p>"
      + legend([(k, seqc[k]) for k, _ in segs]) + share_bars([("Tỉ trọng reach", dict(segs))], [s[0] for s in segs], seqc, lw=110))
    w("<h3>Bản đồ tất cả mẫu: chạy bao lâu, tiếp cận bao nhiêu</h3>"
      "<p class='note'>Mỗi chấm là 1 mẫu. Trục dọc là reach theo thang log (mỗi vạch gấp 10 lần). Chấm to = nhiều QC dùng chung mẫu. "
      "Chấm cao bên trái = mẫu mới nhưng lên nhanh. Rê chuột để xem mẫu.</p>"
      + legend([("Video", "var(--s1)"), ("Ảnh / carousel", "var(--s2)")]) + scatter(assets))
    w(f"<h3>Top {TOP_N} mẫu theo reach</h3><p class='note'>Bấm thẻ để mở QC trên Ad Library.</p><div class='grid'>" + "".join(card(a) for a in assets[:TOP_N]) + "</div>")
    fresh = sorted([a for a in assets if a["days"] <= 10 and a["reach"] > 0], key=lambda a: -a["per_day"])[:8]
    w(f"<h3>Mẫu mới (≤ 10 ngày) lên nhanh nhất theo reach/ngày</h3><p class='note'>{notes['fresh_intro']}</p>")
    w("<div class='grid'>" + "".join(card(a) for a in fresh) + "</div>")
    w("<h3>Vì sao các mẫu này thắng</h3><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["why_win"]) + "</ul>")

    # Tuyến nội dung
    w("<h2 id='tuyen'>Tuyến nội dung (phân loại MECE 2 cấp)</h2>")
    w(f"<p>{notes['pillar_intro']}</p><p class='note'><b>Quy tắc gán khi một mẫu có nhiều ý:</b> {esc(lab['_pillars']['rule'])}</p>")
    w("<div class='tree'>" + "".join(
        f"<div><h4><i style='background:{l1c[l1]}'></i>{esc(l1)}</h4><div class='note'>{esc(notes['l1_def'][l1])}</div><ul>"
        + "".join(f"<li><b>{esc(p)}</b> ({S_l2[p]['designs']} mẫu): {esc(notes['l2_def'][p])}</li>" for p in tree[l1]) + "</ul></div>"
        for l1 in L1_ORDER) + "</div>")
    w("<h3>Công sức (số mẫu) so với kết quả (reach)</h3><p class='note'>Mỗi thanh = 100%. Nhóm có phần reach lớn hơn phần số mẫu "
      "là nhóm được Meta phân phối nhiều so với công làm.</p>")
    w(legend([(k, l1c[k]) for k in L1_ORDER]) + share_bars(
        [("% số mẫu", {k: g["designs"] for k, g in S_l1.items()}), ("% reach EU+Anh", {k: g["reach"] for k, g in S_l1.items()}),
         (f"% mẫu trong top {TOP_N}", {k: g["top"] for k, g in S_l1.items()})], L1_ORDER, l1c))
    w(stat_table(S_l1, "Nhóm thông điệp (cấp 1)"))
    w("<h3>Hiệu quả theo tuyến cấp 2: reach / mẫu / ngày</h3><p class='note'>Màu = nhóm cấp 1.</p>")
    items = sorted(S_l2.items(), key=lambda kv: -kv[1]["per_day"])
    svg = hbars([(k, g["per_day"], f"{k} · {g['designs']} mẫu · {fmt(g['per_day'])} reach/mẫu/ngày") for k, g in items], width=860, lw=300)
    for k, g in items:  # tô màu từng thanh theo nhóm cấp 1
        svg = svg.replace(f"data-tip='{tip(k + ' · ' + str(g['designs']) + ' mẫu · ' + fmt(g['per_day']) + ' reach/mẫu/ngày')}'",
                          f"data-tip='{tip(k + ' · ' + str(g['designs']) + ' mẫu · ' + fmt(g['per_day']) + ' reach/mẫu/ngày')}' style='fill:{l1c[g['l1']]}'", 1)
    w(legend([(k, l1c[k]) for k in L1_ORDER]) + svg)
    w(stat_table(S_l2, "Tuyến (cấp 2)", show_l1=True))
    for name, g in S_l2.items():
        best = sorted(g["list"], key=lambda a: -a["reach"])[:4]
        w(f"<h3>{esc(name)} <span class='note'>· {esc(g['l1'])} · {g['designs']} mẫu · {g['share']:.1f}% reach</span></h3><p>{notes['pillars'].get(name, '')}</p>")
        w("<div class='grid'>" + "".join(card(a) for a in best) + "</div>")

    # Format
    w("<h2 id='thehien'>Format: định dạng và chất liệu hình</h2>")
    w(f"<p class='note'><b>Quy tắc gán chất liệu:</b> {esc(lab['_styles']['rule'])}</p><table><tr><th>Chất liệu</th><th>Mô tả</th><th class='n'>Mẫu</th></tr>"
      + "".join(f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td><td class='n'>{S_style[k]['designs']}</td></tr>" for k, v in lab["_styles"]["defs"].items()) + "</table>")
    w("<div class='two'><div><h3>Reach / mẫu / ngày theo chất liệu</h3>" + hbars(
        [(re.sub(r'\s*\(.*\)', '', k), g["per_day"], f"{k} · {g['designs']} mẫu · {fmt(g['per_day'])}/mẫu/ngày") for k, g in sorted(S_style.items(), key=lambda kv: -kv[1]["per_day"])],
        width=560, lw=220) + "</div><div><h3>Reach / mẫu / ngày theo định dạng</h3>" + hbars(
        [(k, g["per_day"], f"{k} · {g['designs']} mẫu · {fmt(g['per_day'])}/mẫu/ngày") for k, g in sorted(S_fmt.items(), key=lambda kv: -kv[1]["per_day"])], width=560, lw=120) + "</div></div>")
    styles = list(S_style.keys())

    def cell(r, c):
        xs = [a for a in assets if a["pillar"] == r and a["style"] == c]
        return (st.mean([a["per_day"] for a in xs]) if xs else 0, len(xs))
    w("<h3>Tuyến × chất liệu: kết hợp nào đang chạy tốt</h3><p class='note'>Ô = reach/mẫu/ngày trung bình, trong ngoặc là số mẫu. "
      "Màu đậm hơn = cao hơn (thang log). Ô trống = chưa có mẫu nào. Ô chỉ 1–2 mẫu thì chưa đủ để kết luận.</p>")
    w(heatmap(l2_order, styles, cell))
    w(stat_table(S_style, "Chất liệu hình"))
    w(stat_table(S_fmt, "Định dạng"))
    vids = [a for a in assets if a["format"] == "Video" and a["dur"]]
    buckets = [("< 20 giây", 0, 20), ("20–29 giây", 20, 30), ("30–39 giây", 30, 40), ("40–59 giây", 40, 60), ("≥ 60 giây", 60, 9999)]
    bstat = [(n, [a for a in vids if lo <= float(a["dur"]) < hi]) for n, lo, hi in buckets]
    vt = sum(a["reach"] for a in vids) or 1
    w("<div class='two'><div><h3>Độ dài video: số mẫu</h3>" + hbars(
        [(n, len(xs), f"{n} · {len(xs)} mẫu") for n, xs in bstat], width=520, lw=100) +
      "</div><div><h3>Độ dài video: tỉ trọng reach</h3>" + hbars(
        [(n, sum(a['reach'] for a in xs) / vt * 100, f"{n} · reach {fmt(sum(a['reach'] for a in xs))}") for n, xs in bstat],
        width=520, lw=100, value_fmt=lambda v: f"{v:.0f}%") + "</div></div>")
    w(f"<p class='note'>{sum(1 for a in vids if a['aspect'].startswith('9:16'))}/{len(vids)} mẫu video là khung dọc 9:16.</p>")
    w("<ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["style"]) + "</ul>")

    # Video
    w("<h2 id='video'>Video: hook và cấu trúc kịch bản</h2>")
    talk = [a for a in assets if a["format"] == "Video" and a["pack"] and a["pack"]["transcript"]]
    music = [a for a in assets if a["format"] == "Video" and a["pack"] and not a["pack"]["transcript"]]
    vc = {"Có lời thoại": "var(--s1)", "Chỉ nhạc + chữ": "var(--s2)"}
    w(f"<p class='note'>Trong {len(talk) + len(music)} mẫu video đã tách lời bằng whisper.</p>" + legend(list(vc.items())) + share_bars(
        [("Số mẫu video", {"Có lời thoại": len(talk), "Chỉ nhạc + chữ": len(music)}),
         ("Reach video", {"Có lời thoại": sum(a['reach'] for a in talk), "Chỉ nhạc + chữ": sum(a['reach'] for a in music)})],
        list(vc), vc))
    w("<h3>Câu mở đầu của 15 video có lời reach cao nhất</h3><table><tr><th>#Hạng</th><th>Tuyến</th><th>Câu mở đầu (3–5 giây đầu)</th><th class='n'>Reach</th></tr>" + "".join(
        f"<tr><td>#{a['reach_rank']}</td><td>{esc(a['pillar'])}</td><td>{esc(first_sentence(a['pack']['transcript']))}</td>"
        f"<td class='n'>{fmt(a['reach'])}</td></tr>" for a in sorted(talk, key=lambda a: -a["reach"])[:15]) + "</table>")
    w("<ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["video"]) + "</ul>")

    # Đối tượng
    w("<h2 id='doituong'>Đối tượng: họ nhắm ai, và ai thực sự xem</h2>")
    w("<h3>Thiết lập nhắm mục tiêu mà Meta công bố (QC phân phối ở EU)</h3><table><tr><th>Tuổi · giới · vị trí</th><th class='n'>Số QC</th></tr>"
      + "".join(f"<tr><td>{esc(k)}</td><td class='n'>{v}</td></tr>" for k, v in D["targ"].most_common(5)) + "</table>")
    w(f"<p class='note'>{notes['targeting']}</p>")
    ct = sum(D["country"].values()) or 1
    w("<div class='two'><div><h3>Tháp tuổi × giới (EU + Anh)</h3>" + legend([("Nam", "var(--s1)"), ("Nữ", "var(--s2)")]) + pyramid(D["ag"])
      + f"<p class='note'>Tính trên {fmt(D['ag_cov'])} reach ({D['ag_cov'] / tot * 100:.0f}% tổng) của các QC top có bảng chéo tuổi × giới. % = trên phần đó.</p></div>"
      "<div><h3>Quốc gia (EU + Anh)</h3>" + hbars(
        [(COUNTRY_VN.get(c, c), v / ct * 100, f"{COUNTRY_VN.get(c, c)} · reach {fmt(v)}") for c, v in D["country"].most_common(10)],
        width=520, lw=110, value_fmt=lambda v: f"{v:.0f}%") + "</div></div>")
    rows_aud = []
    for k in L1_ORDER:
        dd = demo(det, [x for a in assets if a["l1"] == k for x in a["ads"]])
        t = sum(dd["age"].values())
        if t >= 2000:
            g = sum(dd["gender"].values()) or 1
            rows_aud.append((k, t, dd["gender"]["male"] / g * 100,
                             (dd["age"]["18-24"] + dd["age"]["25-34"]) / t * 100, (dd["age"]["35-44"] + dd["age"]["45-54"]) / t * 100,
                             (dd["age"]["55-64"] + dd["age"]["65+"]) / t * 100, dd["country"]["GB"] / (sum(dd["country"].values()) or 1) * 100))
    w("<h3>Nhóm thông điệp nào chạm ai</h3><table><tr><th>Nhóm</th><th class='n'>Reach</th><th class='n'>% nam</th><th class='n'>% 18–34</th>"
      "<th class='n'>% 35–54</th><th class='n'>% 55+</th><th class='n'>% ở Anh</th></tr>" + "".join(
        f"<tr><td>{esc(r[0])}</td><td class='n'>{fmt(r[1])}</td>" + "".join(f"<td class='n'>{pct(x)}</td>" for x in r[2:]) + "</tr>"
        for r in rows_aud) + "</table><p class='note'>Chỉ nhóm có ≥ 2.000 reach.</p>")
    w("<h3>Chân dung khách hàng</h3><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["persona"]) + "</ul>")

    # Phễu
    qz = sum(a["n_ads"] for a in assets if a["quiz"])
    pc = {"Quiz": "var(--s1)", "Trang sản phẩm": "var(--s2)"}
    w("<h2 id='pheu'>Phễu & offer</h2>")
    w(legend(list(pc.items())) + share_bars(
        [("Số QC theo trang đích", {"Quiz": qz, "Trang sản phẩm": n_ads - qz}),
         ("Reach theo trang đích", {"Quiz": sum(a['reach'] for a in assets if a['quiz']), "Trang sản phẩm": sum(a['reach'] for a in assets if not a['quiz'])})],
        list(pc), pc))
    w("<div class='flow'>" + "".join(f"<div><b>{t}</b>{d}</div>" for t, d in notes["flow"]) + "</div>")
    w(stat_table(S_prod, "Sản phẩm trên QC"))
    w("<details><summary>Xem 7 câu hỏi của quiz</summary>")
    qn = 0
    for q in funnel["questions"]:
        if "q" in q:
            qn += 1
            w(f"<div class='q'><b>Câu {qn}. {esc(q['q'])}</b>" + "".join(f"<span class='pill'>{esc(o)}</span>" for o in q["options"]) + "</div>")
        else:
            w(f"<div class='q note'>Màn chen giữa: {esc(q['interstitial'])}</div>")
    w(f"<p class='note'>Kết quả: {esc(funnel['result'])}</p></details>")
    w("<h3>Bậc giá</h3><table><tr><th>Gói</th><th>Giá</th></tr>" + "".join(
        f"<tr><td>{esc(o['name'])}</td><td>{esc(o['price'])}</td></tr>" for o in funnel["offer_ladder"]) + "</table>")
    w("<ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["funnel"]) + "</ul>")

    w("<h2 id='hoc'>Điều đáng học từ cách họ chạy</h2><p class='note'>Quan sát từ dữ liệu trên; chưa có số chuyển đổi nên mỗi ý là giả thuyết nên thử, chưa kiểm chứng.</p>"
      "<ol class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["learn"]) + "</ol>")
    w("<h2 id='gioihan'>Giới hạn dữ liệu</h2><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["limits"]) + "</ul>")
    w(f"<p class='note'>Nguồn: Meta Ad Library (Facebook Ads), cào {TODAY:%d/%m/%Y}. Nhãn tuyến và chất liệu gán tay sau khi xem từng mẫu. "
      f"File: all_ads.csv, ad_details.json, labels.json, funnel.json, winners/.</p></div>{TT_JS}</body></html>")
    return "".join(out)


# ───────────────────────── Trang gọn theo TA × Angle ─────────────────────────

TA_ORDER = ["TA1", "TA2", "TA3", "TA4", "TA0"]
STATUS = {"win": "✅ Đang thắng", "test": "🧪 Đang test", "weak": "❌ Yếu"}
CSS_TA = """
.ta{border-top:2px solid var(--ink);margin-top:var(--space-4);padding-top:var(--space-2)}
.ta h2{margin:0;border:0;padding:0}.ta .who{font-size:14px;color:var(--ink-muted);margin:4px 0 8px}
.take{font-size:16px;margin:8px 0}.take b{background:var(--chip);padding:0 4px}
.mini{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin-top:8px}
.mini .card img{aspect-ratio:1/1}.mini .cb{padding:6px 8px;font-size:12px}.mini .rk{font-size:12px}
.st{white-space:nowrap}.dim{color:var(--ink-muted)}
.tldr li{font-size:16px;margin:8px 0}
"""


AGEC = {"18–34": "var(--s3)", "35–54": "var(--s1)", "55+": "var(--s4)"}


def main_fmt(xs):
    c = Counter()
    for a in xs:
        c[a["fmt"]] += a["reach"] + 0.01
    return c.most_common(1)[0][0]


def age35(det, xs):
    D = demo(det, [x for a in xs for x in a["ads"]])
    t = sum(D["age"].values())
    return pct((D["age"]["35-44"] + D["age"]["45-54"]) / t * 100) if t >= 1000 else "–"


def age_by(assets, det, key, min_reach):
    rows = []
    groups = defaultdict(list)
    for a in assets:
        groups[a[key]].append(a)
    for k, xs in groups.items():
        D = demo(det, [x for a in xs for x in a["ads"]])
        if sum(D["age"].values()) >= min_reach:
            rows.append((k, {"18–34": D["age"]["18-24"] + D["age"]["25-34"], "35–54": D["age"]["35-44"] + D["age"]["45-54"], "55+": D["age"]["55-64"] + D["age"]["65+"]}))
    rows.sort(key=lambda r: -r[1]["18–34"] / sum(r[1].values()))
    return legend(list(AGEC.items())) + share_bars(rows, list(AGEC), AGEC, width=560, lw=230)


def status_of(xs, top):
    if any(a["asset_id"] in top for a in xs):
        return "win"
    if max(a["days"] for a in xs) <= 10:
        return "test"
    return "weak"


def mini_card(a):
    r = a["rep"]
    hook = first_sentence(a["pack"]["transcript"], 90) if a["pack"] and a["pack"]["transcript"] else (r["title"] or "")[:70]
    return (f"<a class='card' href='https://www.facebook.com/ads/library/?id={r['ad_archive_id']}' target='_blank' rel='noopener'>"
            f"<img loading='lazy' src='{esc(a['thumb'])}' alt=''><div class='cb'><div class='rk'>#{a['reach_rank']} · {fmt(a['reach'])} reach</div>"
            f"<div class='dim'>{a['format']} · {esc(a['fmt'])}{(' %.0fs' % float(a['dur'])) if a['dur'] else ''}</div>"
            f"<div>“{esc(hook)}”</div></div></a>")


def page_ta(assets, det, lab, funnel, notes):
    L = lab["labels"]
    for a in assets:
        a["ta"], a["ang"], a["sub"], a["fmt"] = (L[a["asset_id"]][k] for k in ("ta", "angle", "angle_sub", "fmt"))
    angs = list(lab["_angle"].values())
    top = {a["asset_id"] for a in assets[:TOP_N]}
    tot = sum(a["reach"] for a in assets)
    n_ads = sum(a["n_ads"] for a in assets)
    TA = {k: [a for a in assets if a["ta"] == k] for k in TA_ORDER}
    tac = {k: f"var(--s{i + 1})" for i, k in enumerate(TA_ORDER)}
    out = []
    w = out.append
    w(f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>Business Explained · Phân tích Facebook Ads</title>{dsc.FONT_LINK}<style>{dsc.BASE_CSS}{CSS}{CSS_TA}</style></head>"
      f"<body><div class='wrap viz'>")
    w("<h1>Business Explained · Facebook Ads: đánh TA nào, bằng angle nào, cái gì thắng</h1>")
    w(f"<p class='lead'>Fanpage letsexplainbusiness (ebook kinh doanh tiếng Anh, chạy toàn cầu). {n_ads} QC đang chạy = {len(assets)} mẫu, cào {TODAY:%d/%m/%Y}. "
      f"Hiệu quả đo bằng <b>reach EU + Anh</b> do Meta công bố (thị trường khác Meta không công bố; xem phụ lục).</p>")
    w("<p class='box'><b>Áp dụng cho sách của bạn →</b> <a href='ap-dung.html'>ap-dung.html</a>: độ bền mẫu qua 1.489 QC từ 05/2025 (cả QC đã tắt), "
      "điều mang sang được / không, thư viện hook, khung kịch bản, kế hoạch test.</p>")
    w("<h2>3 điều cần biết</h2><ol class='sum tldr'>" + "".join(f"<li>{x}</li>" for x in notes["tldr"]) + "</ol>")

    # Ma trận
    w("<h2>Ma trận TA × Angle</h2><p class='note'>Số lớn trong ô = reach/mẫu/ngày (màu càng đậm càng cao); số trong ngoặc = số mẫu. Ô xám = chưa chạy angle đó. Rê chuột xem chi tiết. "
      "Định nghĩa TA và angle ở phụ lục.</p>")
    short = {"TA1": "NV văn phòng", "TA2": "Quản lý / senior", "TA3": "Chủ doanh nghiệp", "TA4": "Muốn làm consultant", "TA0": "Không gọi tên ai"}
    rows = [f"{k} · {short[k]}" for k in TA_ORDER]

    def cell(r, c):
        xs = [a for a in TA[r.split(' · ')[0]] if a["ang"] == c]
        return (st.mean([a["per_day"] for a in xs]) if xs else 0, len(xs))
    svg = heatmap(rows, angs, cell)
    w(svg)
    w(legend([(k, tac[k]) for k in TA_ORDER]) + share_bars(
        [("% số mẫu", {k: len(v) for k, v in TA.items()}), ("% reach EU+Anh", {k: sum(a['reach'] for a in v) for k, v in TA.items()}),
         (f"% mẫu top {TOP_N}", {k: sum(a['asset_id'] in top for a in v) for k, v in TA.items()})], TA_ORDER, tac, lw=130))

    # Người xem thực tế + format
    D0 = demo(det, [x for a in assets for x in a["ads"]])
    w("<h2>Người xem thực tế (tuổi × giới)</h2>")
    w(f"<p class='take'>{notes['age_take']}</p>")
    w("<div class='two'><div>" + legend([("Nam", "var(--s1)"), ("Nữ", "var(--s2)")]) + pyramid(D0["ag"])
      + f"<p class='note'>EU + Anh, trên {fmt(D0['ag_cov'])} reach của các QC top có bảng chéo tuổi × giới. Thiết lập nhắm của mọi QC: 18–65+, mọi giới.</p></div><div>"
      + "<h3 style='margin-top:0'>Angle nào kéo nhóm tuổi nào</h3>" + age_by(assets, det, "sub", 2000) + "</div></div>")
    S_f = group_stats(assets, "fmt")
    w("<h2>Format</h2>")
    w(f"<p class='take'>{notes['fmt_take']}</p>")
    w("<p class='note'>Thanh = reach/mẫu/ngày; trong ngoặc: số mẫu · tỉ trọng reach. Định nghĩa format ở phụ lục.</p>")
    w(hbars([(k, g["per_day"], f"{k} · {g['designs']} mẫu · {g['share']:.1f}% reach · {fmt(g['per_day'])}/mẫu/ngày")
             for k, g in sorted(S_f.items(), key=lambda kv: -kv[1]["per_day"])], width=960, lw=330,
            value_fmt=lambda v: fmt(v)).replace("</svg>", "</svg>"))
    w("<table><tr><th>Format</th><th class='n'>Mẫu</th><th class='n'>Tỉ trọng reach</th><th class='n'>Reach/mẫu/ngày</th><th class='n'>Lọt top 20</th></tr>" + "".join(
        f"<tr><td>{esc(k)}</td><td class='n'>{g['designs']}</td><td class='n'>{g['share']:.1f}%</td><td class='n'>{fmt(g['per_day'])}</td><td class='n'>{g['top']}</td></tr>"
        for k, g in sorted(S_f.items(), key=lambda kv: -kv[1]["per_day"])) + "</table>")

    # Từng TA
    for k in TA_ORDER:
        xs = TA[k]
        r = sum(a["reach"] for a in xs)
        D = demo(det, [x for a in xs for x in a["ads"]])
        t = sum(D["age"].values())
        g = sum(D["gender"].values()) or 1
        if t >= 1000:
            who = (f"Người xem thực tế: {pct(D['gender']['male'] / g * 100)} nam · {pct((D['age']['35-44'] + D['age']['45-54']) / t * 100)} ở 35–54 tuổi · "
                   f"{pct(D['country']['GB'] / (sum(D['country'].values()) or 1) * 100)} ở Anh")
        else:
            who = "Người xem thực tế: chưa đủ reach để đọc tuổi/giới"
        w(f"<div class='ta'><h2>{k} · {esc(lab['_ta'][k])}</h2>"
          f"<div class='who'>{len(xs)} mẫu ({pct(len(xs) / len(assets) * 100)}) · {(r / tot * 100):.1f}% reach · {sum(a['asset_id'] in top for a in xs)} mẫu top {TOP_N} · {who}</div>"
          f"<p class='take'>{notes['ta_take'][k]}</p>")
        if t >= 1000:
            ab = {"18–34": D["age"]["18-24"] + D["age"]["25-34"], "35–54": D["age"]["35-44"] + D["age"]["45-54"], "55+": D["age"]["55-64"] + D["age"]["65+"]}
            w(share_bars([("Tuổi người xem", ab)], list(ab), AGEC, width=960, lw=130))
        groups = defaultdict(list)
        for a in xs:
            groups[(a["ang"], a["sub"])].append(a)
        w("<table><tr><th>Angle</th><th>Angle cụ thể</th><th class='n'>Mẫu</th><th class='n'>Reach</th><th class='n' title='Trung bình (reach ÷ số ngày chạy) của các mẫu'>Reach/mẫu/ngày</th><th>Format chính</th><th class='n' title='Tỉ lệ người xem 35–54 tuổi (EU+Anh); chỉ hiện khi angle có ≥ 1.000 reach'>% 35–54</th><th>Trạng thái</th></tr>")
        for (ang, sub), ys in sorted(groups.items(), key=lambda kv: -sum(a["reach"] for a in kv[1])):
            w(f"<tr><td class='dim'>{esc(ang.split(' · ')[0])}</td><td>{esc(sub)}</td><td class='n'>{len(ys)}</td><td class='n'>{fmt(sum(a['reach'] for a in ys))}</td>"
              f"<td class='n'>{fmt(st.mean([a['per_day'] for a in ys]))}</td><td class='dim'>{esc(main_fmt(ys))}</td><td class='n'>{age35(det, ys)}</td>"
              f"<td class='st'>{STATUS[status_of(ys, top)]}</td></tr>")
        w("</table><div class='mini'>" + "".join(mini_card(a) for a in xs[:4]) + "</div></div>")

    # Phụ lục
    w("<h2 style='margin-top:var(--space-5)'>Phụ lục</h2>")
    w("<details><summary>Reach lấy từ đâu</summary>" + "".join(f"<p>{x}</p>" for x in notes["reach_source"]) + "</details>")
    w("<details><summary>Định nghĩa TA, angle, trạng thái</summary><table><tr><th>TA</th><th>Ai</th></tr>"
      + "".join(f"<tr><td>{k}</td><td>{esc(v)}</td></tr>" for k, v in lab["_ta"].items()) + f"</table><p class='note'>{esc(lab['_ta_rule'])}</p>"
      "<table><tr><th>Angle</th><th>Trả lời câu hỏi của người xem</th></tr>"
      + "".join(f"<tr><td>{esc(a)}</td><td>{esc(notes['angle_def'][a])}</td></tr>" for a in angs) + f"</table><p class='note'>{esc(lab['_angle_rule'])}</p>"
      f"<p class='note'>✅ Đang thắng = có ít nhất 1 mẫu trong top {TOP_N} reach. 🧪 Đang test = mọi mẫu chạy ≤ 10 ngày, chưa vào top. ❌ Yếu = đã chạy > 10 ngày mà không mẫu nào vào top.</p></details>")
    w("<details><summary>Định nghĩa format</summary><table><tr><th>Format</th><th>Nhận diện</th></tr>" + "".join(
        f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td></tr>" for k, v in lab["_fmt"].items()) + f"</table><p class='note'>{esc(lab['_fmt_note'])}</p></details>")
    w("<details><summary>Định nghĩa các cột</summary><table>" + "".join(f"<tr><td><b>{esc(t)}</b></td><td>{esc(d)}</td></tr>" for t, d in GLOSSARY) + "</table></details>")
    w("<details><summary>Phễu sau khi bấm QC</summary><div class='flow'>" + "".join(f"<div><b>{t}</b>{d}</div>" for t, d in notes["flow"]) + "</div></details>")
    w("<details><summary>Giới hạn dữ liệu</summary><ul class='sum'>" + "".join(f"<li>{x}</li>" for x in notes["limits"]) + "</ul></details>")
    w(f"<p class='note'>Nguồn: Meta Ad Library (Facebook Ads), {TODAY:%d/%m/%Y}. Nhãn TA/angle gán tay (labels.json).</p></div>{TT_JS}</body></html>")
    return "".join(out)


REDIRECT = ("<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><meta http-equiv='refresh' content='0; url=bao-cao.html'>"
            "<title>Business Explained · chuyển sang bao-cao.html</title></head><body><p>Trang này đã gộp vào <a href='bao-cao.html'>bao-cao.html</a>.</p></body></html>")


def main():
    rows, raw, det, lab, funnel, packs = load()
    assets = build_assets(rows, raw, det, lab, packs)
    tot = sum(a["reach"] for a in assets)
    print(f"{len(assets)} mẫu, reach {tot:,}, QC có reach {sum(a['reach_known'] for a in assets)}")
    l2_order = [p for l1 in L1_ORDER for p in lab["_pillars"]["tree"][l1]]
    for k, order in (("l1", L1_ORDER), ("pillar", l2_order), ("style", None), ("phase", None), ("product", None), ("format", None)):
        print(f"\n== {k}")
        for n, g in group_stats(assets, k, order).items():
            print(f"  {n:42s} mẫu {g['designs']:3d} ({g['design_share']:4.1f}%) QC {g['ads']:3d} reach {g['reach']:>9,} ({g['share']:4.1f}%) /mẫu {g['per_design']:>7,.0f} /ngày {g['per_day']:>5,.0f} top{TOP_N} {g['top']}")
    D = demo(det, [x for a in assets for x in a["ads"]])
    print("\nag coverage", D["ag_cov"], {k: dict(v) for k, v in D["ag"].items()})
    notes_path = PROJ / "phan-tich-notes.json"
    if notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
        missing = [k for k in ("reach_source", "tldr", "ta_take", "angle_def", "flow", "limits") if k not in notes]
        if missing:
            print(f"\n(notes thiếu {missing}: chưa xuất HTML)")
            return
        # Đã gộp vào bao-cao.html (build_leb_report.py); giữ trang chuyển hướng để link cũ vẫn mở được
        (PROJ / "phan-tich.html").write_text(REDIRECT, encoding="utf-8")
        print(f"\n✔ {PROJ / 'phan-tich.html'}")


if __name__ == "__main__":
    main()
