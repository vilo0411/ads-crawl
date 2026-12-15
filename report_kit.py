"""Bộ khung báo cáo dạng dashboard "câu hỏi → chart/bảng → kết luận" dùng chung cho mọi dự án.

Chuẩn (user chốt 15/12/2026):
  - Thanh tóm tắt cố định ở đầu trang (các bước phễu / các lớp thị trường), ô đang đọc được tô sáng.
  - Menu câu hỏi cố định bên trái.
  - Mỗi mục: nhãn bước → câu hỏi (heading) → chart/bảng → ô Kết luận (có số) + ô Áp dụng → dòng Liên quan.

Dùng:
    from report_kit import QReport, hbars, heatmap, table, ...
    R = QReport(notes, title=..., side_title=..., apply_label="Áp dụng cho sách của bạn")
    R.section("q1", body_html)
    html = R.render(lead_html, kpis=[(số, nhãn), ...], appendix_html=...)

notes = {"stages": {id: [tên, tóm tắt 1 dòng]}, "stage_order": [...], "strip_skip": ["tong"],
         "q": {"q1": {"stage", "q", "concl", "apply", "related": [...]}}}
Mẫu: build_leb_report.py (1 fanpage), build_market_report.py (thị trường).
"""
import math
import re
import statistics as st
from html import escape as esc

import dsc_theme as dsc

AGE_ORDER = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]

CSS = """
.wrap{max-width:1180px;margin:0 auto;padding:var(--space-4) var(--space-3)}
.lead{font-size:16px;color:var(--ink-muted);max-width:860px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));border-top:1px solid var(--hairline);border-bottom:1px solid var(--line);margin:var(--space-3) 0}
.kpi{padding:var(--space-2);border-right:1px solid var(--line)}.kpi:last-child{border-right:0}
.kpi b{display:block;font-size:26px;line-height:1.1}.kpi span{font-size:13px;color:var(--ink-muted)}
.sum{margin:0;padding-left:20px}.sum li{margin:6px 0}
table{border-collapse:collapse;width:100%;font-size:14px;margin:var(--space-2) 0}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--ink-muted);font-size:12px;letter-spacing:.02em}
th[title]{cursor:help;text-decoration:underline dotted}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:var(--space-2)}
.card{display:block;border:1px solid var(--line);text-decoration:none;color:inherit;background:var(--surface)}
.card img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:var(--surface-alt)}
.card .cb{padding:10px 12px;font-size:13px}.card .rk{font-weight:700;font-size:14px}
.card .tg{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0}.card .tg span{background:var(--chip);padding:1px 6px;font-size:11px}
.card p{margin:4px 0 0;color:var(--ink-muted)}.card q{display:block;margin-top:6px;font-style:italic}
.pill{display:inline-block;background:var(--chip);padding:2px 8px;font-size:12px;margin:2px 4px 2px 0}
.two{display:grid;grid-template-columns:1fr 1fr;gap:var(--space-4)}@media(max-width:860px){.two{grid-template-columns:1fr}}
.note{font-size:13px;color:var(--ink-muted)}
.box{border:1px solid var(--line);padding:var(--space-2) var(--space-3);margin:var(--space-2) 0;background:var(--surface-alt)}
.box h3{margin-top:0}
.flow{display:flex;flex-wrap:wrap;margin:var(--space-2) 0}
.flow div{flex:1 1 180px;border:1px solid var(--line);padding:12px;margin:-1px 0 0 -1px}.flow b{display:block;margin-bottom:4px}
.q{border-top:1px solid var(--line);padding:8px 0}.q b{display:block}
.toc a{margin-right:14px;font-size:14px}
.tree{display:grid;grid-template-columns:repeat(5,1fr);margin:var(--space-2) 0}@media(max-width:860px){.tree{grid-template-columns:1fr}}
.tree>div{border:1px solid var(--line);margin:-1px 0 0 -1px;padding:10px 12px}
.tree h4{margin:0 0 6px;display:flex;gap:6px;align-items:center;font-size:14px}.tree h4 i{flex:none;width:10px;height:10px;display:inline-block;border-radius:2px}
.tree ul{margin:6px 0 0;padding-left:16px;font-size:13px}.tree li{margin:4px 0}
.viz{--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--seq:#257de0;--track:#f1f1ef}
:root[data-theme=dark] .viz{--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--seq:#338ced;--track:#2a2a2a}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme=light])) .viz{--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--seq:#338ced;--track:#2a2a2a}}
.ch{width:100%;height:auto;display:block;margin:var(--space-1) 0 var(--space-2);overflow:visible}
.ch text{font-family:inherit}.ch .ax{font-size:11px;fill:var(--ink-muted)}.ch .vl{font-size:11px;fill:var(--ink);font-weight:600}
.ch .in{font-size:11px;fill:#fff;font-weight:700}.ch .nn{font-weight:400}
.ch .grid{stroke:var(--line);stroke-width:1}.ch .ref{stroke:var(--ink-muted);stroke-width:1.5;stroke-dasharray:6 4}
.ch .dot{stroke:var(--surface);stroke-width:2;fill-opacity:.85}
.ch [data-tip]:hover{opacity:.7}
.lg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;margin:4px 0}.lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
#tt{position:fixed;pointer-events:none;background:var(--ink);color:var(--surface);font-size:12px;padding:6px 8px;max-width:340px;z-index:9;display:none;border-radius:4px}
details{margin:var(--space-1) 0}summary{cursor:pointer;font-size:14px;font-weight:600}
"""

TT_JS = """<div id='tt'></div><script>
const tt=document.getElementById('tt');
document.addEventListener('mousemove',e=>{const t=e.target.closest('[data-tip]');
 if(!t){tt.style.display='none';return}
 tt.textContent=t.getAttribute('data-tip');tt.style.display='block';
 const x=Math.min(e.clientX+14,innerWidth-tt.offsetWidth-8);tt.style.left=x+'px';tt.style.top=(e.clientY+14)+'px'});
</script>"""


def fmt(n):
    return f"{n:,.0f}".replace(",", ".")



def pct(x):
    return f"{x:.0f}%"



def tip(*parts):
    return esc(" · ".join(str(p) for p in parts if p != ""), quote=True)



def legend(items):
    return "<div class='lg'>" + "".join(f"<span><i style='background:{c}'></i>{esc(t)}</span>" for t, c in items) + "</div>"



def share_bars(rows, cats, colors, width=960, lw=170):
    """Thanh 100% xếp chồng, mỗi hàng 1 thước đo; cùng bộ màu theo nhóm. rows: [(nhãn, {cat: value})]."""
    bh, gap = 24, 14
    h = len(rows) * (bh + gap)
    avail = width - lw
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for i, (lab, vals) in enumerate(rows):
        y = i * (bh + gap) + 2
        tot = sum(vals.values()) or 1
        out.append(f"<text x='0' y='{y + 16}' class='ax'>{esc(lab)}</text>")
        x = lw
        for c in cats:
            v = vals.get(c, 0)
            w = v / tot * avail
            if w <= 0:
                continue
            out.append(f"<rect x='{x:.1f}' y='{y}' width='{max(w - 2, 0.5):.1f}' height='{bh}' fill='{colors[c]}' "
                       f"data-tip='{tip(lab, c, f'{v / tot * 100:.1f}%', fmt(v))}'/>")
            if w > 40:
                out.append(f"<text x='{x + 6:.1f}' y='{y + 16}' class='in'>{v / tot * 100:.0f}%</text>")
            x += w
    out.append("</svg>")
    return "".join(out)



def hbars(items, width=520, color="var(--s1)", value_fmt=fmt, lw=190):
    """Thanh ngang 1 chuỗi: items = [(nhãn, value, tooltip)]."""
    bh, gap = 16, 10
    h = len(items) * (bh + gap)
    mx = max((v for _, v, _ in items), default=1) or 1
    avail = width - lw - 60
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for i, (lab, v, t) in enumerate(items):
        y = i * (bh + gap) + 2
        w = max(v / mx * avail, 4)
        out.append(f"<text x='{lw - 8}' y='{y + 12}' class='ax' text-anchor='end'>{esc(lab)}</text>"
                   f"<path d='M{lw},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v{bh - 8} a4,4 0 0 1 -4,4 h-{w - 4:.1f} z' fill='{color}' data-tip='{tip(t)}'/>"
                   f"<text x='{lw + w + 6:.1f}' y='{y + 12}' class='vl'>{value_fmt(v)}</text>")
    out.append("</svg>")
    return "".join(out)



def heatmap(rows, cols, cell, width=960, unit="reach/mẫu/ngày", vfmt=None, lw=250, log=True):
    """Hàng × cột, ô = giá trị (mặc định reach/mẫu/ngày), thang tuần tự 1 màu. cell(row, col) -> (value, n)."""
    vfmt = vfmt or fmt
    ch = 30
    cw = (width - lw) / len(cols)
    small = cw < 60
    lim = max(int(cw / (5.4 if small else 6.4)), 6)

    def wrap(c):
        lines, cur = [], ""
        for wd in re.sub(r"\s*\(.*\)", "", c).split(" "):
            if cur and len(cur) + 1 + len(wd) > lim:
                lines.append(cur)
                cur = wd
            else:
                cur = f"{cur} {wd}".strip()
        return lines + [cur]
    heads = [wrap(c) for c in cols]
    nl = max(len(x) for x in heads)
    top = 16 + nl * 13
    h = top + len(rows) * ch + 4
    vals = [cell(r, c)[0] for r in rows for c in cols if cell(r, c)[1]]
    sc = (lambda v: math.log10(v + 1)) if log else (lambda v: v)
    mx = (sc(max(vals)) if vals else 1) or 1
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'>"]
    for j, c in enumerate(cols):
        x = lw + j * cw + cw / 2
        for k, ln in enumerate(heads[j]):
            out.append(f"<text x='{x:.1f}' y='{12 + (nl - len(heads[j]) + k) * 13}' class='ax' text-anchor='middle'{" style='font-size:10px'" if small else ""} data-tip='{tip(c)}'>{esc(ln)}</text>")
    for i, r in enumerate(rows):
        y = top + i * ch
        out.append(f"<text x='{lw - 8}' y='{y + 19}' class='ax' text-anchor='end'>{esc(r)}</text>")
        for j, c in enumerate(cols):
            v, n = cell(r, c)
            x = lw + j * cw
            if not n:
                out.append(f"<rect x='{x + 1:.1f}' y='{y + 1}' width='{cw - 2:.1f}' height='{ch - 2}' fill='var(--track)'/>")
                continue
            t = sc(v) / mx
            out.append(f"<rect x='{x + 1:.1f}' y='{y + 1}' width='{cw - 2:.1f}' height='{ch - 2}' fill='var(--seq)' fill-opacity='{0.08 + 0.92 * t:.2f}' "
                       f"data-tip='{tip(r, c, f'{n} mẫu', f'{vfmt(v)} {unit}')}'/>"
                       f"<text x='{x + cw / 2:.1f}' y='{y + 19}' class='{'in' if t > 0.55 else 'vl'}' text-anchor='middle'>{vfmt(v)} <tspan class='nn'>({n})</tspan></text>")
    out.append("</svg>")
    return "".join(out)



def pyramid(ag, width=560):
    mid = width / 2
    bh, gap, top = 22, 8, 22
    h = top + len(AGE_ORDER) * (bh + gap)
    tot = sum(sum(v.values()) for v in ag.values()) or 1
    mx = max((max(ag[a]["male"], ag[a]["female"]) for a in AGE_ORDER if a in ag), default=1) or 1
    half = mid - 70
    out = [f"<svg viewBox='0 0 {width} {h}' class='ch' role='img'><text x='{mid - 30}' y='12' class='ax' text-anchor='end'>← Nam</text>"
           f"<text x='{mid + 30}' y='12' class='ax'>Nữ →</text>"]
    for i, a in enumerate(reversed(AGE_ORDER)):
        y = top + i * (bh + gap)
        m, f = ag[a]["male"], ag[a]["female"]
        wm, wf = m / mx * half, f / mx * half
        out.append(f"<rect x='{mid - 24 - wm:.1f}' y='{y}' width='{wm:.1f}' height='{bh}' fill='var(--s1)' data-tip='{tip(a, 'Nam', 'reach ' + fmt(m), pct(m / tot * 100))}'/>"
                   f"<rect x='{mid + 24:.1f}' y='{y}' width='{wf:.1f}' height='{bh}' fill='var(--s2)' data-tip='{tip(a, 'Nữ', 'reach ' + fmt(f), pct(f / tot * 100))}'/>"
                   f"<text x='{mid}' y='{y + 15}' class='ax' text-anchor='middle'>{a}</text>"
                   f"<text x='{mid - 30 - wm:.1f}' y='{y + 15}' class='vl' text-anchor='end'>{m / tot * 100:.1f}%</text>"
                   f"<text x='{mid + 30 + wf:.1f}' y='{y + 15}' class='vl'>{f / tot * 100:.1f}%</text>")
    out.append("</svg>")
    return "".join(out)




CSS_R = """
body{margin:0}
.layout{display:grid;grid-template-columns:250px minmax(0,1fr);max-width:1440px;margin:0 auto}
.side{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;border-right:1px solid var(--line);padding:var(--space-3) var(--space-2);font-size:13px;box-sizing:border-box}
.side h1{font-size:15px;line-height:1.3;margin:0 0 var(--space-2)}
.side .grp{margin:14px 0 4px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-muted)}
.side a{display:block;padding:5px 8px;color:var(--ink);text-decoration:none;border-left:2px solid transparent;line-height:1.35}
.side a.on{border-left-color:var(--s1);background:var(--surface-alt);font-weight:600}
.main{padding:0 var(--space-4) var(--space-5);min-width:0}
.strip{position:sticky;top:0;z-index:5;background:var(--surface);border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(7,1fr);margin:0 calc(-1 * var(--space-4));padding:8px var(--space-4)}
.strip a{display:block;text-decoration:none;color:var(--ink);padding:6px 8px;border-left:1px solid var(--line);font-size:12px;line-height:1.3;position:relative}
.strip a:first-child{border-left:0}
.strip a b{display:block;font-size:12px;letter-spacing:.02em}
.strip a span{color:var(--ink-muted)}
.strip a.on{background:var(--surface-alt);box-shadow:inset 0 -3px 0 var(--s1)}
.strip a:not(:last-child)::after{content:'→';position:absolute;right:-6px;top:10px;color:var(--ink-muted);font-size:11px}
.lead{font-size:15px;color:var(--ink-muted);max-width:900px;margin-top:var(--space-3)}
.qs{border-top:2px solid var(--ink);margin-top:var(--space-5);padding-top:var(--space-2);scroll-margin-top:84px}
.qs .stg{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-muted)}
.qs h2{margin:4px 0 var(--space-2);border:0;padding:0;font-size:22px}
.qs h2 .qn{color:var(--ink-muted);font-weight:400;margin-right:6px}
.ans{display:grid;grid-template-columns:1fr 1fr;gap:0;margin-top:var(--space-2);border:1px solid var(--line)}
.ans>div{padding:12px 14px}.ans>div+div{border-left:1px solid var(--line)}
.ans h4{margin:0 0 4px;font-size:12px;letter-spacing:.05em;text-transform:uppercase}
.ans .k h4{color:var(--s1)}.ans .a h4{color:var(--s3)}
.ans p{margin:0;font-size:14.5px}
.rel{font-size:13px;margin-top:6px;color:var(--ink-muted)}.rel a{margin-right:10px}
.flowmap{display:grid;grid-template-columns:repeat(5,1fr);gap:0;margin:var(--space-2) 0;font-size:13px}
.flowmap .col{border:1px solid var(--line);margin-left:-1px;padding:10px}
.flowmap .col>b{display:block;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--ink-muted);margin-bottom:6px}
.flowmap .node{border:1px solid var(--line);background:var(--surface-alt);padding:8px;margin:6px 0}
.flowmap .node.main{border-color:var(--s1);box-shadow:inset 3px 0 0 var(--s1)}
.flowmap .node.dead{opacity:.55;text-decoration:line-through}
.flowmap .node small{display:block;color:var(--ink-muted);margin-top:2px}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:var(--space-2)}
.shots figure{margin:0;border:1px solid var(--line)}.shots img{width:100%;height:300px;object-fit:cover;object-position:top;display:block}
.shots figcaption{font-size:12px;padding:6px 8px}
.steps>div{border-left:3px solid var(--s1);padding:6px 12px;margin:8px 0}.steps b{display:block}
.conf{white-space:nowrap;font-weight:600}.conf.c3{color:var(--s3)}.conf.c2{color:var(--s4)}.conf.c1{color:var(--s2)}
.tpl{font-family:ui-monospace,Menlo,monospace;font-size:12.5px}
.scr{border:1px solid var(--line);padding:var(--space-2) var(--space-3);margin:var(--space-2) 0}.scr h3{margin:0 0 4px}
.scr td:first-child{white-space:nowrap;font-weight:600;width:80px}
@media(max-width:900px){.layout{grid-template-columns:1fr}.side{display:none}.main{padding:0 14px 40px}.strip{margin:0 -14px;padding:6px 14px;display:flex;overflow-x:auto}.strip a{flex:0 0 150px}.main table{display:block;overflow-x:auto}.ans,.flowmap{grid-template-columns:1fr}.ans>div+div{border-left:0;border-top:1px solid var(--line)}}
"""

JS_R = """<script>
const secs=[...document.querySelectorAll('.qs')];
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(!e.isIntersecting)return;const id=e.target.id,st=e.target.dataset.stage;
 document.querySelectorAll('.side a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')=='#'+id));
 document.querySelectorAll('.strip a').forEach(a=>a.classList.toggle('on',a.dataset.stage==st));})},{rootMargin:'-90px 0px -65% 0px'});
secs.forEach(s=>io.observe(s));
</script>"""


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
    stp = next(x for x in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if mx / x <= 4)
    for g in range(0, int(mx) + 1, stp):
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
            out.append(f"<rect x='{x:.1f}' y='{y:.1f}' width='{bw:.1f}' height='{max(hh - 1, 0.5):.1f}' fill='{colors[k]}' data-tip='{tip(m, k, f'{v} QC')}'/>")
        out.append(f"<text x='{x + bw / 2:.1f}' y='{h - 8}' class='ax' text-anchor='middle'>{m[5:]}/{m[2:4]}</text>")
    out.append("</svg>")
    return "".join(out)




def table(head, rows, num=()):
    """Bảng HTML: head = tên cột; rows = list tuple (đã escape nếu cần); num = chỉ số cột số (căn phải)."""
    h = "".join(f"<th class='n'>{esc(c)}</th>" if i in num else f"<th>{esc(c)}</th>" for i, c in enumerate(head))
    b = "".join("<tr>" + "".join(f"<td class='n'>{v}</td>" if i in num else f"<td>{v}</td>" for i, v in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def dedupe_img(xs, path_of, tol=14):
    """Bỏ phần tử có ảnh gần trùng (average hash 8×8), giữ phần tử đứng trước. path_of(x) -> Path ảnh."""
    from PIL import Image
    seen, out = [], []
    for x in xs:
        try:
            im = Image.open(path_of(x)).convert("L").resize((8, 8))
        except Exception:
            continue
        px = list(im.getdata())
        avg = sum(px) / 64
        hsh = sum(1 << i for i, v in enumerate(px) if v > avg)
        if any(bin(hsh ^ o).count("1") <= tol for o in seen):
            continue
        seen.append(hsh)
        out.append(x)
    return out


class QReport:
    def __init__(self, notes, title, side_title, apply_label="Áp dụng", appendix_label="Phụ lục"):
        self.notes, self.N = notes, notes["q"]
        self.title, self.side_title, self.apply_label, self.appendix_label = title, side_title, apply_label, appendix_label
        self.parts = []

    def section(self, k, body):
        q, N = self.N[k], self.N
        rel = " ".join(f"<a href='#{x}'>Q{x[1:]}. {esc(N[x]['q'])}</a>" for x in q.get("related", []))
        self.parts.append(
            f"<section class='qs' id='{k}' data-stage='{q['stage']}'><div class='stg'>{esc(self.notes['stages'][q['stage']][0])}</div>"
            f"<h2><span class='qn'>Q{k[1:]}.</span>{esc(q['q'])}</h2>{body}"
            f"<div class='ans'><div class='k'><h4>Kết luận</h4><p>{q['concl']}</p></div>"
            f"<div class='a'><h4>{esc(self.apply_label)}</h4><p>{q['apply']}</p></div></div>"
            + (f"<div class='rel'>Liên quan: {rel}</div>" if rel else "") + "</section>")

    def add(self, html):
        self.parts.append(html)

    def render(self, lead, kpis=(), appendix_html="", extra_css=""):
        nt, N = self.notes, self.N
        order = nt["stage_order"]
        side = [f"<aside class='side'><h1>{esc(self.side_title)}</h1>"]
        for sg in order:
            side.append(f"<div class='grp'>{esc(nt['stages'][sg][0])}</div>")
            side += [f"<a href='#{k}'>Q{k[1:]}. {esc(v['q'])}</a>" for k, v in N.items() if v["stage"] == sg]
        if appendix_html:
            side.append(f"<div class='grp'>{esc(self.appendix_label)}</div><a href='#phuluc'>Định nghĩa, nguồn, giới hạn</a>")
        side.append("</aside>")
        first = {sg: next(k for k, v in N.items() if v["stage"] == sg) for sg in order}
        strip_st = [sg for sg in order if sg not in nt.get("strip_skip", [])]
        strip = (f"<nav class='strip' style='grid-template-columns:repeat({len(strip_st)},1fr)'>" + "".join(
            f"<a href='#{first[sg]}' data-stage='{sg}'><b>{esc(nt['stages'][sg][0])}</b><span>{esc(nt['stages'][sg][1])}</span></a>"
            for sg in strip_st) + "</nav>")
        k = ("<div class='kpis'>" + "".join(f"<div class='kpi'><b>{b}</b><span>{s}</span></div>" for b, s in kpis) + "</div>") if kpis else ""
        app = (f"<section class='qs' id='phuluc' data-stage='{order[-1]}'><div class='stg'>{esc(self.appendix_label)}</div>"
               f"<h2>Định nghĩa, nguồn dữ liệu, giới hạn</h2>{appendix_html}</section>") if appendix_html else ""
        return (f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
                f"<title>{esc(self.title)}</title>{dsc.FONT_LINK}<style>{dsc.BASE_CSS}{CSS}{CSS_R}{extra_css}</style></head>"
                f"<body><div class='layout viz'>{''.join(side)}<main class='main'>{strip}<p class='lead'>{lead}</p>{k}"
                f"{''.join(self.parts)}{app}</main></div>{TT_JS}{JS_R}</body></html>")
