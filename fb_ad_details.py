"""Lấy reach + nhân khẩu học (EU/UK transparency) cho từng QC Facebook Ads của một project.

Ad Library chỉ công bố số người tiếp cận và phân bổ tuổi/giới/quốc gia cho phần QC hiển thị ở
Liên minh châu Âu và Vương quốc Anh. Script mở hộp "See ad details" của từng QC, bắt GraphQL
`ad_library_main.ad_details.transparency_by_location`, rồi lưu vào projects/<p>/ad_details.json.

Thứ tự thẻ trên Ad Library (mặc định sắp theo lượt hiển thị giảm dần) được lưu ở `card_rank`;
mỗi thẻ gộp các QC cùng nội dung, nên --top N = N thẻ có nhiều lượt hiển thị nhất.

    python3 fb_ad_details.py --project lets-explain-business --top 80
"""
import argparse
import json
import random
from pathlib import Path

from playwright.sync_api import sync_playwright

from fb_ads_scraper import USER_AGENT

LIB = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL"
       "&id={aid}&media_type=all&search_type=page&view_all_page_id={pid}")


def find_details(obj):
    if isinstance(obj, dict):
        if "transparency_by_location" in obj:
            return obj["transparency_by_location"]
        for v in obj.values():
            r = find_details(v)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_details(v)
            if r is not None:
                return r
    return None


def summarize(tr):
    """Gọn lại khối transparency của 1 vùng (eu/uk)."""
    if not tr:
        return None
    reach = tr.get("eu_total_reach") or tr.get("total_reach")
    by_age, by_gender, by_country, by_ag = {}, {"male": 0, "female": 0, "unknown": 0}, {}, {}
    for c in tr.get("age_country_gender_reach_breakdown") or []:
        tot = 0
        for b in c.get("age_gender_breakdowns") or []:
            for g in by_gender:
                v = b.get(g) or 0
                by_gender[g] += v
                by_age[b["age_range"]] = by_age.get(b["age_range"], 0) + v
                ag = by_ag.setdefault(b["age_range"], {"male": 0, "female": 0, "unknown": 0})
                ag[g] += v
                tot += v
        by_country[c["country"]] = by_country.get(c["country"], 0) + tot
    locs = tr.get("location_audience") or []
    return {
        "reach": reach,
        "age_target": tr.get("age_audience"),
        "gender_target": tr.get("gender_audience"),
        "loc_included": [l["name"] for l in locs if not l.get("excluded")],
        "loc_excluded": [l["name"] for l in locs if l.get("excluded")],
        "by_age": by_age, "by_gender": by_gender, "by_country": by_country, "by_age_gender": by_ag,
    }


MARK_JS = """([aid, inDialog])=>{
  const dlg=[...document.querySelectorAll('[role="dialog"]')].filter(d=>d.innerText.length>400).pop();
  const root=inDialog?dlg:document; if(!root) return null;
  const t=[...root.querySelectorAll('span')].find(e=>e.childElementCount===0&&e.textContent==='Library ID: '+aid);
  let n=t; for(let i=0;i<30&&n;i++){n=n.parentElement;
    const b=[...n.querySelectorAll('div')].filter(x=>x.textContent==='See ad details'||x.textContent==='See summary details').pop();
    if(b){document.querySelectorAll('[data-cc-btn]').forEach(x=>x.removeAttribute('data-cc-btn')); b.setAttribute('data-cc-btn','1'); return b.textContent}}
  return null}"""
IDS_JS = """(inDialog)=>{const dlg=[...document.querySelectorAll('[role="dialog"]')].filter(d=>d.innerText.length>400).pop();
  const root=inDialog?dlg:document; if(!root) return [];
  return [...root.querySelectorAll('span')].filter(e=>e.childElementCount===0&&/^Library ID: \\d+$/.test(e.textContent)).map(e=>e.textContent.slice(12))}"""


def close_top(page):
    close = page.locator('[role="dialog"] [aria-label="Close"]')
    if close.count():
        close.last.dispatch_event("click")
    else:
        page.keyboard.press("Escape")
    page.wait_for_timeout(700)


def open_details(page, got, aid, in_dialog):
    """Bấm nút chi tiết của thẻ aid; trả (nhãn nút, khối transparency hoặc None)."""
    n = len(got)
    label = page.evaluate(MARK_JS, [aid, in_dialog])
    if not label:
        return None, None
    page.locator("[data-cc-btn]").first.dispatch_event("click")
    if label == "See summary details":
        page.wait_for_timeout(3500)
        return label, None
    for _ in range(20):
        if len(got) > n:
            break
        page.wait_for_timeout(500)
    return label, (got[-1] if len(got) > n else None)


def store(rec, tr):
    if tr:
        rec.update(eu=summarize(tr.get("eu_transparency")), uk=summarize(tr.get("uk_transparency")))
        rec.pop("error", None)
    else:
        rec["error"] = "no data"


def reach_of(rec):
    return ((rec.get("eu") or {}).get("reach") or 0) + ((rec.get("uk") or {}).get("reach") or 0)


def sweep(page, pid, limit, cache):
    """Mở danh sách QC của fanpage (thứ tự mặc định = lượt hiển thị giảm dần), lấy chi tiết từng thẻ.
    Thẻ gộp ("See summary details") được mở ra để lấy chi tiết từng QC con."""
    got = []

    def on(resp):
        if "/api/graphql" in resp.url:
            try:
                for line in resp.text().splitlines():
                    if "transparency_by_location" in line:
                        got.append(find_details(json.loads(line)))
            except Exception:
                pass

    page.on("response", on)
    url = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL"
           f"&media_type=all&search_type=page&view_all_page_id={pid}")
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(5000)
    order, stale = [], 0
    while len(order) < limit and stale < 4:
        ids = [i for i in page.evaluate(IDS_JS, False) if i not in order]
        if not ids:
            page.mouse.wheel(0, 4000)
            page.wait_for_timeout(2500)
            stale += 1
            continue
        stale = 0
        for aid in ids:
            if len(order) >= limit:
                break
            order.append(aid)
            rank = len(order)
            rec = cache.setdefault(aid, {})
            rec["card_rank"] = rank
            if rec.get("done"):
                continue
            label, tr = open_details(page, got, aid, False)
            rec["card_kind"] = label
            if label == "See summary details":
                members = page.evaluate(IDS_JS, True)
                rec["members"] = members
                for m in members:
                    mrec = cache.setdefault(m, {})
                    mrec["card_rank"] = rank
                    mrec["group_head"] = aid
                    if mrec.get("eu") or mrec.get("uk"):
                        continue
                    mlabel, mtr = open_details(page, got, m, True)
                    if mlabel is None:  # hộp chi tiết thay chỗ hộp tóm tắt → mở lại tóm tắt
                        open_details(page, got, aid, False)
                        mlabel, mtr = open_details(page, got, m, True)
                    store(mrec, mtr)
                    close_top(page)
                    page.wait_for_timeout(random.randint(1200, 2500))
                rec["group_reach"] = sum(reach_of(cache[m]) for m in members)
            else:
                store(rec, tr)
                rec["group_reach"] = reach_of(rec)
            close_top(page)
            rec["done"] = True
            print(f"  #{rank} {aid} [{label}] reach EU+UK {rec['group_reach']:,}"
                  + (f" ({len(rec.get('members', []))} QC con)" if rec.get("members") else "")
                  + (f" {rec['error']}" if rec.get("error") else ""))
            page.wait_for_timeout(random.randint(1500, 3000))
            yield
    page.remove_listener("response", on)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--top", type=int, default=60)
    ap.add_argument("--out", default="projects")
    args = ap.parse_args()
    proj = Path(args.out) / args.project
    out_path = proj / "ad_details.json"
    cache = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=USER_AGENT, locale="en-US", viewport={"width": 1366, "height": 900})
        page = ctx.new_page()
        for f in sorted((proj / "pages").glob("*.json")):
            for _ in sweep(page, f.stem, args.top, cache):
                out_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
        browser.close()
    out_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"✔ {out_path}")


if __name__ == "__main__":
    main()
