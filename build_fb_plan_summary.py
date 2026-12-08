"""Build a short management plan and a standalone creative demo handoff."""
from pathlib import Path
from html import escape
import base64
import json
from dsc_theme import BASE_CSS, BRAND_STRIP
from fb_creative_direction import CREATIVES

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'projects/chung-khoan/ke-hoach-facebook-ads'
FULL = 'DSC_Facebook_Ads_Plan.html'


def grid(cards):
    return '<div class="grid">'+''.join('<article><b>'+escape(title)+'</b><p>'+escape(text)+'</p></article>' for title,text in cards)+'</div>'


def table(headers, rows):
    return '<div class="table"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'


CONCEPTS = [(c['group'], c['id'], c['name'], c['hook'], c['audience'], c['video'], c['image']) for c in CREATIVES]


def concept_cards():
    cards = []
    for group, aid, name, hook, audience, video, image in CONCEPTS:
        cards.append(f'''<article class="concept" id="concept-{aid}"><h3>{group} / {aid} · {escape(name)}</h3>
<p><b>Hook:</b> {escape(hook)}<br><b>Khách / funnel:</b> {escape(audience)}</p>
<p><b>Creative video · ~24s:</b> {escape(video)}<br><b>Creative ảnh · 4:5:</b> {escape(image)}</p>
<div class="demo-grid"><div class="demo-slot" id="demo-{aid}-image"><b>Ảnh demo {aid}</b><span>Chưa gắn · thay bằng ảnh khi có file</span></div><div class="demo-slot" id="demo-{aid}-video"><b>Video / storyboard {aid}</b><span>Chưa gắn · video có controls khi có file</span></div></div>
</article>''')
    return ''.join(cards)


def main():
    content = json.loads((OUT/'plan_content.json').read_text(encoding='utf-8'))
    competitors = [b['data'] for s in content['sections'] for b in s['blocks'] if b['kind']=='competitor']
    refs = {c['id']: c for c in competitors}
    market = table(['Nhóm theo lý do thuyết phục chính', 'Mẫu / thông điệp', 'Ưu điểm', 'Nhược điểm'], [
        ['M1 · Giá và lợi ích kinh tế — “Được lợi bao nhiêu?”', 'C01 SSI: quà cổ phiếu; C03 Shinhan: phí + ưu đãi lãi vay; C04 KBSV: gói quyền lợi chi phí cho người mới.', 'Giá trị cụ thể, dễ so sánh và chốt hành động.', 'Dễ cạnh tranh bằng ưu đãi; điều kiện phức tạp; margin ít sát F0 chưa giao dịch.'],
        ['M2 · Giá trị sử dụng sản phẩm — “Dùng được gì?”', 'C02 LPS: một app, bộ quyền lợi; C05 VNDIRECT: trải nghiệm DTRADE trong một màn hình.', 'Cho lý do chọn nền tảng; demo thật giúp khách hiểu giá trị.', 'Gói nhiều lợi ích dễ loãng; UI/thuật ngữ khó nếu chưa có nền tảng.'],
        ['M3 · Kiến thức và tự khám phá — “Hiểu gì trước khi đầu tư?”', 'C06 MBS: giải thích breakout; C07 HDS: cần bao nhiêu tiền; C08 SSI: quiz phong cách.', 'Tiếp cận đúng câu hỏi của khách, tạo tương tác và tin cậy.', 'Dễ có người chỉ xem/học; thêm bước trước đăng ký, cần cầu nối chuyển đổi.'],
    ])
    audience_market = table(['Mẫu / nhóm', 'Khách được nội dung hướng tới (suy luận)', 'Funnel nội dung / hành động'], [
        ['C01 / M1', 'Người cân nhắc mở tài khoản, quan tâm quà; chưa đủ bằng chứng kết luận riêng F0.', 'BOF · mở tài khoản nhận quyền lợi.'],
        ['C03 / M1', 'Người so chi phí; phần lãi vay nghiêng người đã biết giao dịch/margin.', 'BOF · tìm hiểu ưu đãi → mở tài khoản.'],
        ['C04 / M1', 'Người trẻ/nhà đầu tư mới, được gọi trực tiếp qua định vị và hình ảnh.', 'MOF → BOF · khám phá gói dành cho người mới.'],
        ['C02 / M2', 'Người tìm app và bộ quyền lợi; có cả nhu cầu học/tập, không đủ cơ sở nói chỉ F0.', 'BOF · gói lợi ích nối với mở tài khoản/app.'],
        ['C05 / M2', 'Người cần nền tảng giao dịch, gồm khách đã có kinh nghiệm theo caption.', 'MOF → BOF · xem tính năng → đăng ký dùng app.'],
        ['C06 / M3', 'Người tìm kiến thức phân tích kỹ thuật; có thể đã biết giao dịch cơ bản.', 'MOF → BOF · bài học rồi lời mời mở tài khoản.'],
        ['C07 / M3', 'Người mới, chưa rõ vốn tối thiểu để bắt đầu.', 'TOF → MOF · giải đáp rào cản, CTA theo dõi thương hiệu; chưa có CTA mở tài khoản trực tiếp trong mẫu lưu.'],
        ['C08 / M3', 'Người tò mò phong cách đầu tư; không chỉ người chưa có tài khoản.', 'TOF → MOF · quiz; caption có cầu nối BOF qua quyền lợi mở tài khoản.'],
    ])
    # Correct evidence labels from the source cards rather than infer ad performance.
    evidence = ''.join('<li><a href="'+FULL+'#'+cid+'">'+escape(cid+' · '+refs[cid]['name'])+'</a> — '+escape(refs[cid]['hook'])+'</li>' for cid in ['C02','C04'])
    body = f'''
<header><div class="eyebrow">DSC / FACEBOOK ADS · BẢN RÚT GỌN · 02/12/2026</div>
<h1>Người trẻ F0: có lý do để bắt đầu với DSC</h1>
<p class="lead">Đề xuất hai hướng chính: <b>bộ khởi đầu học–tập mô phỏng–trao đổi nhận định qua DSC Forum/Zalo</b> và <b>tài khoản đầu tiên, biết bắt đầu từ đâu</b>. Dùng quy trình/chi phí làm đối chứng.</p>
<div class="stats"><div><b>2 hướng chính</b><span>C02 / C04 làm tham chiếu</span></div><div><b>6 concept</b><span>6 video + 6 ảnh đối ứng</span></div><div><b>14 ngày</b><span>20 triệu media đề xuất</span></div></div></header>
<nav><a href="#market">1. Thị trường</a><a href="#direction">2. DSC nên chọn gì?</a><a href="#execution">3. Triển khai</a><a href="#decision">4. Chốt quyết định</a></nav>
<section id="market"><h2>1. Thị trường đang nói gì với khách hàng?</h2>
<p><b>Ba cách thuyết phục trong mẫu khảo sát:</b> lợi ích kinh tế, giá trị sử dụng sản phẩm và kiến thức/tự khám phá. Phân nhóm theo <b>lời hứa chính</b> ở hook/headline; nếu nhiều lợi ích, dùng luận điểm dẫn dắt phần bằng chứng và CTA để chọn đúng một nhóm. Nhóm MECE trong phạm vi 8 mẫu này, không coi đây là toàn bộ cách quảng cáo trên thị trường.</p>
<p class="muted">Phạm vi: snapshot Facebook 22/11/2026 và tư liệu video 29/10 đã lưu, với 8 mẫu được chọn phân tích trong bản đầy đủ. Đây là các hướng lặp lại/đáng chú ý trong mẫu khảo sát, không phải xếp hạng độ phổ biến toàn thị trường, dữ liệu live ngày 02/12 hay bằng chứng angle nào có CPA tốt.</p>
{market}<p><b>Tách hai trục:</b> “người trẻ/F0” là đối tượng, “motion/quiz” là cách thể hiện; không đặt chúng ngang hàng với angle giá hay sản phẩm. Vì vậy C04 thuộc M1 theo đề nghị chính, còn định vị người trẻ được ghi ở trục khách hàng. C02 thuộc M2 vì gói giá trị app dẫn dắt, dù có quyền lợi kinh tế đi kèm.</p>
<details><summary>Đối thủ đang nói với ai, ở bước nào của funnel?</summary>{audience_market}<p class="muted">Đây là suy luận từ nội dung, caption và CTA đã lưu; không quan sát được target tuổi/sở thích, tệp phân phối hay objective thực trong tài khoản đối thủ. TOF = gợi nhu cầu; MOF = tìm hiểu/so sánh; BOF = chọn và đăng ký. Một quảng cáo có thể nối nhiều bước, không đồng nghĩa đang remarketing.</p></details><ul>{evidence}</ul>
<div class="takeaway">Khoảng để DSC thử: biến “dành cho người mới” thành trải nghiệm cụ thể — có nơi học, nơi tập mô phỏng và kênh trao đổi nhận định.</div></section>
<section id="direction"><h2>2. DSC nên đi theo hướng nào, dựa vào nội lực gì?</h2>
<h3>Chọn khách hàng trước, chọn nội dung sau</h3><p><b>Ưu tiên người trẻ 22–35 tuổi tại Việt Nam, mới tìm hiểu chứng khoán, chưa có tài khoản DSC.</b> Tuổi là đề xuất thử theo brief. Tập trung hai trạng thái: <b>MOF</b> — muốn học/tập nhưng chưa chọn nơi bắt đầu; <b>BOF</b> — đã muốn mở tài khoản nhưng ngại thủ tục, chi phí hoặc không biết làm gì tiếp. Chưa dùng ngân sách riêng cho TOF thuần hay khách giao dịch margin nhiều kinh nghiệm.</p>
<p><b>Cơ sở lựa chọn:</b> M1 có đề nghị kinh tế dễ hiểu nhưng chưa đủ tạo khác biệt phù hợp F0; M2 cho thấy giá trị sử dụng, M3 giải đáp nhu cầu học nhưng có thể dừng ở người xem. DSC nên nối <b>học → tập mô phỏng → trao đổi nhận định qua DSC Forum/Zalo</b> với CTA mở tài khoản. Ba nhu cầu này bổ trợ nhau, không phải các bước bắt buộc theo thứ tự. C02 gợi cách đóng gói quyền lợi; C04 gợi cách nói đúng người trẻ. Đây là giả thuyết phù hợp brief và nội lực, chưa phải khoảng trống thị trường được chứng minh.</p>
<h3>Nội lực → đề xuất nội dung</h3><p><b>Học:</b> khóa tân thủ livestream. <b>Tập:</b> Demo dùng tiền mô phỏng. <b>Trao đổi:</b> DSC Forum và kênh Zalo để trao đổi nhận định, theo xác nhận của DSC trong trao đổi này. Không hứa tư vấn 1:1, phản hồi tức thì hay tín hiệu mua bán. <b>DSC One vẫn là trading app mới của DSC</b>, nhưng không phải lợi ích thứ ba của bộ nội dung F0 này.</p>
{grid([('G1 · Giá trị sử dụng cho F0 / học từ C02', 'A06: bớt tự mò với Học / Tập / Trao đổi qua DSC Forum và Zalo. A11: học một kiến thức rồi tập thao tác trên Demo. So bộ ba nhu cầu với một lợi ích tập trung.'), ('G2 · Giảm ngại bắt đầu / học cách gọi khách của C04', 'A04: gỡ tâm lý để mai vì chưa biết bắt đầu. A05: mở xong không để đó — có việc để học, tập và tham gia trao đổi. Bằng chứng là quy trình và điểm truy cập thật.'), ('G3 · Đối chứng về thủ tục và chi phí', 'A01: xem rõ cách đăng ký. A02: hiểu rõ chi phí. So với G1/G2 để biết giá trị sản phẩm/hướng dẫn có tạo thêm động lực mở tài khoản không. Các G là cụm thử nghiệm, không thay phân loại thị trường M1–M3.')])}
<p><b>Chưa ưu tiên:</b> angle chọn số đã bỏ; margin/lãi vay, quà và lời hứa lợi nhuận không phải hướng chính. One chuyên sâu/Playback và các angle học/Demo tách riêng để vòng sau.</p>
<details><summary>Điều kiện để nội dung khớp khả năng phục vụ</summary><ul><li>Khóa học công khai: không nói phải mở tài khoản mới được học; chưa hứa thư viện course hoàn chỉnh.</li><li>Chốt link DSC Forum và Zalo chính thức, cách tham gia và phạm vi trao đổi. Không ngụ ý phải mở tài khoản mới được đọc kênh công khai. Chốt nhận diện DSC/HVS và lối vào Demo.</li><li>Hướng dẫn sau đăng ký của A05 phải có nơi truy cập thật trước chạy; không tự hứa có người kèm riêng.</li><li>A02 chỉ đưa mức phí đã được xác nhận đúng nhóm khách và đúng link.</li></ul></details></section>
<section id="execution"><h2>3. Triển khai cụ thể ra sao?</h2>
<h3>Thiết lập tiếp cận theo đối tượng ở mục 2</h3>
<p>Ưu tiên một tệp tiếp cận rộng trong phạm vi tuổi/địa lý đề xuất; không tách thêm sở thích, tuổi nhỏ hoặc remarketing trong vòng test angle. Nếu có dữ liệu hợp lệ, loại người đã có tài khoản. Media buyer xác nhận các tùy chọn target thực khả dụng trước thiết lập; F0 được thể hiện qua nội dung, không giả định nền tảng có nút chọn “F0”.</p>
<h3>6 concept cụ thể · mỗi concept 1 video + 1 ảnh</h3>
<p><b>Concept</b> là ý tưởng/thông điệp cần thử. <b>Creative</b> là ảnh hoặc video thể hiện ý tưởng đó. G1 so A06/A11, G2 so A04/A05, G3 so A01/A02. Bấm để xem nội dung và vị trí minh họa; sau khi tạo demo sẽ gắn file ngay dưới đúng mã.</p>
<details><summary>Xem 6 concept, creative sử dụng và chỗ gắn demo</summary>{concept_cards()}</details>
<p>Video khoảng 24 giây, cùng hệ đồ họa/phụ đề/CTA; bản dọc 9:16 và chuyển khung 4:5. Ảnh 4:5 giữ cùng lợi ích với video. Bản chuyển khung không tính là creative gốc mới. Mọi mẫu đưa về cùng trang mở tài khoản DSC.</p>
<div class="timeline"><article><b>Chuẩn bị · 5–7 ngày làm việc</b><p>Chốt sản phẩm, duyệt demo, hoàn tất 12 creative và kiểm tra đo đăng ký.</p></article><article><b>Ngày 1–7 · 12 triệu</b><p>Chỉ chạy 6 video, trần 2 triệu/concept (~286k/ngày). Mỗi nhóm 4 triệu; cùng tệp và đích.</p></article><article><b>Ngày 8–14 · tối đa 8 triệu</b><p>Chọn tối đa 3 concept đủ dữ liệu, thử ảnh vs video cùng concept. Chia đều trần cho các concept được chọn.</p></article><article><b>Ngày 15–16 · tổng kết</b><p>Đối soát trễ 48 giờ, báo nhóm/angle/format nên giữ. Xem chất lượng eKYC tiếp ở cohort +7/+14 khi đo được.</p></article></div>
<div class="budget"><span style="flex:4">G1 · 4tr</span><span style="flex:4">G2 · 4tr</span><span style="flex:4">G3 · 4tr</span><span class="reserve" style="flex:8">Pha 2 · tối đa 8tr</span></div>
<p class="muted">20 triệu là hạn mức media đề xuất; chưa gồm sản xuất, thuế/phụ phí và kỹ thuật. Pha 2 chỉ dùng khi có concept đủ điều kiện. Các nhóm broad có thể chồng lấn: đây là sàng lọc vận hành, chưa chứng minh quan hệ nhân quả.</p>
<h3>Test đến khi nào? Chọn theo tiêu chí gì?</h3>
{table(['Tình huống', 'Quyết định đề xuất'], [
    ['KPI chính', 'CPA = chi tiêu / đăng ký mới hợp lệ được backend gán nguồn. Mốc 100k từ Google chỉ là tham chiếu, chưa phải benchmark Facebook. eKYC đo riêng.'],
    ['Đủ điều kiện vào pha 2', 'Ít nhất 10 đăng ký/concept, CPA ≤150k, dữ liệu đã đối soát và không có lỗi/chất lượng bất thường. Chọn tối đa 3 concept; không ép mỗi nhóm một suất.'],
    ['Tiêu 500k chưa có đăng ký', 'Sau 48 giờ đối soát, tạm dừng kiểm tra funnel/tracking; kỹ thuật ổn thì sửa hoặc thay concept.'],
    ['CPA >200k, đã có ≥10 đăng ký', 'Không mở rộng; tìm điểm nghẽn. Ít dữ liệu hoặc CPA 150–200k: chưa đủ điều kiện chọn vào pha 2.'],
    ['Hết ngày 14 hoặc chạm hạn mức', 'Dừng vòng test; chốt báo cáo sau trễ 48 giờ. Nếu thiếu dữ liệu, ghi chưa kết luận. Không tự gia hạn hay tăng ngân sách; chưa có concept đạt thì giữ lại tiền pha 2.'],
])}
<p class="muted">Các ngưỡng trên phục vụ điều hành, không bảo đảm ý nghĩa thống kê. CTR/lượt xem dùng tìm lỗi truyền đạt, không thay số đăng ký để chọn thắng.</p></section>
<section id="decision"><h2>4. Quản lý cần chốt gì?</h2>
{grid([('Hướng sáng tạo', 'Ưu tiên G1 và G2; dùng G3 để có mốc đối chứng. Duyệt demo A06 và A04 trước.'), ('Phạm vi thử', '6 concept, 12 creative gốc; 14 ngày phân phối; trần 20 triệu media.'), ('Điều kiện khởi động', 'Đo được đăng ký backend, thông tin sản phẩm đúng, creative hoàn tất và có người theo dõi hàng ngày.')])}
<p><a href="DSC_Creative_Demo_Brief.md">Brief demo cho agent ảnh/video</a> · <a href="{FULL}">Kế hoạch và bằng chứng đầy đủ</a></p></section>
<footer>DSC · Bản rút gọn v1.2 · 02/12/2026 · Ngân sách và kết quả là đề xuất, chưa phải chiến dịch đã chạy.</footer>
'''
    css = '''main{max-width:1100px;margin:auto;padding:40px 28px}header{background:#272d2b;color:white;padding:32px}h1{font-size:34px;max-width:800px;margin:18px 0}.eyebrow{font-size:12px;letter-spacing:1px;color:#8cffcc}.lead{font-size:18px}.stats,.grid,.timeline{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.stats{margin-top:26px}.stats div{border-top:1px solid #69726d;padding-top:12px}.stats b,.stats span{display:block}.stats span{font-size:12px;color:#d1d8d4}nav{display:flex;flex-wrap:wrap;gap:20px;padding:20px 0;border-bottom:1px solid var(--line)}h2{font-size:25px}p{line-height:1.65}.muted{font-size:12px;color:var(--ink-muted)}.table{overflow:auto}table{min-width:680px}th{white-space:normal}td,th{padding:12px}article{background:#f3f4f4;padding:20px;border-top:3px solid #1bbe72}article p{font-size:14px;margin-bottom:0}.takeaway{padding:20px;background:#eafff4;border-left:4px solid #1bbe72;margin:24px 0;font-weight:600}.timeline{grid-template-columns:repeat(4,1fr)}.timeline article{padding:16px}.budget{display:flex;gap:3px;margin-top:20px}.budget span{background:#1bbe72;padding:15px 8px;font-size:12px;color:#272d2b}.budget .reserve{background:#d7dcda}details{padding:16px;background:#f3f4f4}summary{cursor:pointer;font-weight:600}footer{margin-top:36px;border-top:1px solid var(--line);padding:20px 0;font-size:12px}li{margin:10px 0}@media(max-width:720px){main{padding:16px}.grid,.timeline{grid-template-columns:1fr}header{padding:24px}h1{font-size:28px}.budget{flex-wrap:wrap}.budget span{min-width:110px}}@media print{@page{size:A4;margin:14mm}main{padding:0}body{font-size:10pt}header{background:white;color:#272d2b;padding:0}.eyebrow,.stats span{color:#272d2b}nav{display:none}h2{break-after:avoid}tr,article{break-inside:avoid}table{min-width:0;font-size:9pt}.timeline{grid-template-columns:repeat(2,1fr)}a{color:inherit}.muted{font-size:9pt}}'''
    css += '.concept{margin:18px 0}.concept h3{margin-top:0}.demo-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}.demo-slot{min-height:130px;border:1px dashed #89958e;background:white;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:20px}.demo-slot span{font-size:12px;color:var(--ink-muted);margin-top:8px}.demo-slot img,.demo-slot video{max-width:100%;height:auto}@media(max-width:720px){.demo-grid{grid-template-columns:1fr}}'
    fonts = ''.join('@font-face{font-family:"Plus Jakarta Sans";font-weight:'+str(weight)+';src:url(data:font/ttf;base64,'+base64.b64encode((ROOT/'fonts'/f'PlusJakartaSans-{name}.ttf').read_bytes()).decode()+')}' for name,weight in [('Regular',400),('SemiBold',600),('Bold',700)])
    doc='<!doctype html><html lang="vi" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DSC · Kế hoạch Facebook Ads rút gọn</title><style>'+fonts+BASE_CSS+css+'</style></head><body>'+BRAND_STRIP+'<main>'+body+'</main></body></html>'
    (OUT/'DSC_Facebook_Ads_Plan_Summary.html').write_text(doc,encoding='utf-8')
    print('Created DSC_Facebook_Ads_Plan_Summary.html')


if __name__ == '__main__': main()
