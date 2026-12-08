"""Build the DSC Facebook Ads working plan as self-contained HTML and editable DOCX.

One structured content tree feeds both formats. Frozen competitor evidence is
read-only; no campaign, tracking configuration, or external account is changed.
Run: python3 build_fb_plan.py
"""
from __future__ import annotations

import base64
import csv
import html
import io
import json
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Mm, Pt, RGBColor

from dsc_theme import BASE_CSS, BRAND_STRIP
from fb_plan_revision import revise

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / 'projects/chung-khoan'
OUT = PROJECT / 'ke-hoach-facebook-ads'
STEM = 'DSC_Facebook_Ads_Plan'
STAMP = '02/12/2026'
SIGNUP = 'https://www.dsc.com.vn/mo-tai-khoan'
ONE = 'https://one.dsc.com.vn/vi/board?sub-board=VN30'
SOURCES = [
    ('S01', 'DSC — Biểu phí niêm yết và UPCoM', 'https://www.dsc.com.vn/bieu-phi/bieu-phi-giao-dich-chung-khoan-niem-yet', 'Kiểm tra 02/12/2026; trang ghi áp dụng từ 20/08/2025. Ưu tiên biểu phí hơn bài kiến thức.'),
    ('S02', 'DSC — Đăng ký mở tài khoản', SIGNUP, 'Kiểm tra 02/12/2026; đọc giao diện công khai, chưa gửi thông tin hay thực hiện OTP.'),
    ('S03', 'DSC — Khóa học tân thủ', 'https://www.dsc.com.vn/kien-thuc/khoa-hoc-chung-khoan-tan-thu', 'Kiểm tra 02/12/2026; khóa livestream miễn phí, không mặc định lịch học còn nhận đăng ký.'),
    ('S04', 'DSC — Giới thiệu DSC One', 'https://www.dsc.com.vn/dich-vu/dsc-one', 'Kiểm tra 02/12/2026 bằng HTML công khai; tính năng được mô tả, chưa kiểm thử bằng tài khoản đăng nhập.'),
    ('S05', 'DSC — DSC One Web', ONE, 'Đọc giao diện công khai; chưa kiểm tra hoàn chỉnh luồng từ nút mở tài khoản.'),
    ('S06', 'DSC — Câu hỏi thường gặp', 'https://www.dsc.com.vn/cau-hoi-thuong-gap', 'Nguồn tham khảo vận hành; điều kiện áp dụng cần đối chiếu đúng luồng khách quảng cáo.'),
    ('S07', 'DSC — Biểu lãi suất ký quỹ và ứng trước', 'https://www.dsc.com.vn/bieu-phi/bieu-lai-suat-giao-dich-ky-quy-va-ung-truoc-tien-ban', 'Lần khảo sát trả nội dung biểu phí giao dịch; chưa xác minh được lãi suất gói hiện hành.'),
    ('S08', 'DSC — Giới thiệu doanh nghiệp', 'https://www.dsc.com.vn/gioi-thieu', 'Dùng để kiểm tra thông tin doanh nghiệp trước khi thiết kế nội dung uy tín; chưa dùng số vốn cũ làm headline.'),
    ('S09', 'DSC Demo', 'https://demo.dsc.com.vn/', 'Lần khảo sát có tiêu đề HVS; cần chốt tên thương mại và đường dẫn chính thức trước sản xuất.'),
    ('S10', 'DSC Forum', 'https://forum.dsc.com.vn/', 'Lần khảo sát chuyển sang tên miền HVS; cần chốt nhận diện và quyền lợi khách DSC.'),
    ('S11', 'Người lập kế hoạch DSC — thông tin cung cấp trong trao đổi', '', 'Xác nhận khách mục tiêu F0; đăng ký E-broking đồng thời mở tài khoản DSC; dùng hệ sinh thái chưa cần eKYC; DSC One là trading app mới của DSC và cần mở tài khoản. Cập nhật: DSC có Forum và Zalo trao đổi nhận định; trục F0 là học / tập mô phỏng / trao đổi, không thay lợi ích cuối bằng trading app. Chưa cung cấp link Zalo chính thức và điều kiện tham gia cụ thể. Mốc Google khoảng 100.000đ là đăng ký chưa eKYC. Chưa có attribution eKYC tin cậy.'),
    ('S12', 'Snapshot Facebook đối thủ 22/11/2026', '', 'Nguồn nội bộ: projects/chung-khoan/crawl-2026-11-22/all_ads.csv, pages và report_snapshot.json. Không crawl lại toàn bộ đối thủ khi lập tài liệu.'),
    ('S13', 'Gói video và ghi chép 29/10/2026', '', 'Nguồn nội bộ: projects/chung-khoan/winners. Chỉ dùng các clip có nguồn media đã đối chiếu; bỏ các gói DCO thiếu video URL khỏi dẫn chứng video chính.'),
    ('S14', 'Meta — Xử lý event trùng giữa Pixel và Conversions API', 'https://developers.facebook.com/documentation/ads-commerce/conversions-api/deduplicate-pixel-and-server-events', 'Kiểm tra 02/12/2026; phương án event ID và event name phải khớp giữa browser/server. Cần QA với cấu hình tài khoản thực tế.'),
    ('S15', 'Meta — Danh mục standard events', 'https://developers.facebook.com/documentation/meta-pixel/reference', 'Kiểm tra 02/12/2026; CompleteRegistration là standard event. Trong plan, DSC chủ động yêu cầu backend xác nhận tài khoản trước khi ghi nhận.'),
]


def p(text): return {'kind': 'p', 'text': text}
def note(text): return {'kind': 'note', 'text': text}
def sub(text): return {'kind': 'sub', 'text': text}
def bullets(*items): return {'kind': 'list', 'items': list(items)}
def table(headers, rows): return {'kind': 'table', 'headers': headers, 'rows': rows}
def link(label, url): return {'kind': 'link', 'label': label, 'url': url}
def figure(path, caption): return {'kind': 'image', 'path': str(path), 'caption': caption}


def source_ad(ad_id):
    rows = csv.DictReader((PROJECT / 'crawl-2026-11-22/all_ads.csv').open(encoding='utf-8-sig'))
    return next(r for r in rows if r['ad_archive_id'] == ad_id)


ANGLE_DATA = [
    dict(id='A01', name='Tài khoản chứng khoán đầu tiên', funnel='BOF', phase='Đợt 1',
         insight='Muốn bắt đầu nhưng chưa hiểu thủ tục và những gì phải chuẩn bị.',
         hook='Lần đầu mở tài khoản chứng khoán? Xem rõ từng bước trước khi đăng ký.',
         proof='Giao diện đăng ký thật, OTP và thông báo đăng ký thành công. Phân biệt eKYC ở bước sau. [S02]',
         image='Ảnh checklist: thông tin đăng ký → OTP → chọn số → hướng dẫn bước tiếp theo; CTA mở tài khoản.',
         video='20–30 giây: nêu băn khoăn → quay màn hình thao tác với dữ liệu mẫu → chỉ rõ trạng thái đăng ký → CTA.',
         carousel='4 thẻ: chuẩn bị / điền thông tin / xác thực / sau đăng ký.',
         bridge='Mở tài khoản DSC theo hướng dẫn; đăng ký thành công chưa đồng nghĩa đủ điều kiện giao dịch.',
         caveat='Không hứa hoàn tất trong 3 phút nếu chưa đo đúng luồng. Che CCCD, số điện thoại, OTP và mật khẩu.',
         reference='C01, C07', hypothesis='Quy trình rõ làm giảm bỏ dở form; kiểm tra tỷ lệ bắt đầu → hoàn tất và CPA.'),
    dict(id='A02', name='Chi phí rõ ràng', funnel='BOF', phase='Đợt 1',
         insight='Sợ mở tài khoản rồi phát sinh chi phí không hiểu rõ.',
         hook='Mở tài khoản DSC miễn phí. Biết rõ chi phí trước khi giao dịch.',
         proof='Biểu phí áp dụng theo nhóm quản lý tài khoản; trình bày điều kiện mức 0,1% ngay cạnh con số. [S01, S04]',
         image='Một headline, hai dòng: mở miễn phí / giao dịch có phí theo điều kiện; không dùng chữ “0 phí” bao trùm.',
         video='20–30 giây: phân biệt phí mở và phí giao dịch → ví dụ 10 triệu × 0,1% = 10.000đ cho phí giao dịch của một chiều lệnh khớp, chưa gồm thuế/phí khác → CTA.',
         carousel='3 thẻ: mở tài khoản / khi giao dịch / xem biểu phí đầy đủ.',
         bridge='Hiểu điều kiện chi phí rồi chọn mở tài khoản DSC.',
         caveat='Cần xác nhận khách từ link quảng cáo được gán đúng nhóm Tư vấn số. Không gắn mặc định phí 0,1% với chuyên viên riêng 1:1.',
         reference='C03, C04', hypothesis='Minh bạch phí tăng tỷ lệ hoàn tất và giảm câu hỏi/hiểu nhầm; không định vị rẻ nhất thị trường.'),
    dict(id='A04', name='Mở trước, từng bước làm quen sau', funnel='BOF', phase='Chờ xác nhận',
         insight='Đồng nhất mở tài khoản với việc phải nạp tiền hoặc mua cổ phiếu ngay.',
         hook='Mở tài khoản, xác thực, nạp tiền, giao dịch: hiểu từng bước trước khi bắt đầu.',
         proof='Luồng đăng ký tách eKYC; hệ sinh thái có thể dùng sau đăng ký theo xác nhận của DSC. [S02, S11]',
         image='Sơ đồ bốn bước; đánh dấu mục tiêu hiện tại là đăng ký thành công.',
         video='20–30 giây giải thích trạng thái tài khoản bằng giao diện thật và các bước tiếp theo.',
         carousel='Mỗi thẻ một bước; nêu rõ điều kiện chuyển bước.',
         bridge='Mở tài khoản để bắt đầu làm quen, sau đó làm theo hướng dẫn xác thực và sử dụng.',
         caveat='Chưa dùng lời hứa “không cần nạp tiền”, “không phí duy trì” hay “không cần eKYC để dùng One” khi chưa xác nhận.',
         reference='C07', hypothesis='Làm rõ các bước giảm ngại đăng ký; phải kiểm tra tỷ lệ tiến tiếp chứ không chỉ số tài khoản ban đầu.'),
    dict(id='A05', name='Mở xong, biết làm gì tiếp', funnel='BOF', phase='Dự phòng',
         insight='Lo mở tài khoản xong vẫn không biết dùng.',
         hook='Sau khi mở tài khoản DSC, người mới bắt đầu ở đâu?',
         proof='Hướng dẫn đến sản phẩm học, Demo và bước xác thực theo đúng quyền truy cập. [S03, S11]',
         image='Ba việc đầu tiên sau đăng ký, có ảnh màn hình hoặc tên chức năng được xác nhận.',
         video='25–35 giây: đăng ký thành công → cách vào học và Demo → giới thiệu bước eKYC khi cần → CTA.',
         carousel='Bắt đầu / học / thực hành / hướng dẫn tiếp theo.',
         bridge='Mời mở tài khoản với hướng dẫn sử dụng tiếp nối ngay sau đăng ký.',
         caveat='Không hứa tài liệu hoặc chăm sóc tự động chưa tồn tại. Cần chuẩn bị nội dung hướng dẫn sau đăng ký trước chạy.',
         reference='C02, C05', hypothesis='Hành trình rõ vừa hỗ trợ đăng ký vừa tăng lần đăng nhập sản phẩm đầu tiên.'),
    dict(id='A06', name='Bộ quyền lợi để bắt đầu', funnel='BOF', phase='Dự phòng',
         insight='Cần thấy đủ giá trị để chọn DSC thay vì chỉ một nơi đặt lệnh.',
         hook='Một tài khoản DSC, có công cụ để học, thực hành và tìm hiểu đầu tư.',
         proof='Sản phẩm học, Demo, Forum và One với quyền truy cập cụ thể. [S03, S04, S11]',
         image='Tối đa ba quyền lợi có minh họa; dùng thẻ rõ thứ tự đọc, không chỉ ghép logo.',
         video='20–30 giây: một nhu cầu → ba trải nghiệm thực → mở tài khoản DSC.',
         carousel='Mỗi thẻ một quyền lợi; thẻ cuối giải thích mở tài khoản và điều kiện.',
         bridge='Đăng ký E-broking đồng thời mở tài khoản chứng khoán DSC; nói rõ trước CTA.',
         caveat='Phân biệt học miễn phí và khóa trả phí. Chưa gọi tất cả tính năng One là miễn phí. Chốt tên DSC/HVS.',
         reference='C02, C04', hypothesis='Gói quyền lợi tăng giá trị cảm nhận nhưng có thể loãng; so với angle một lợi ích.'),
    dict(id='A07', name='Tìm hiểu cổ phiếu trên DSC One', funnel='MOF → BOF', phase='Đợt 1',
         insight='Không biết tìm thông tin gì, ở đâu khi muốn tìm hiểu một doanh nghiệp.',
         hook='Muốn tìm hiểu một cổ phiếu? Xem thông tin doanh nghiệp, biểu đồ và tin tức trên DSC One.',
         proof='Trang giới thiệu mô tả thông tin từng mã trong cùng màn hình; dùng giao diện thực. [S04]',
         image='Một giao diện có ba chú thích dễ hiểu; không nhồi toàn màn hình số liệu nhỏ.',
         video='20–30 giây: chọn mã ví dụ → mở thông tin doanh nghiệp → xem biểu đồ/tin → mời mở tài khoản.',
         carousel='Thông tin doanh nghiệp / diễn biến giá / tin tức / mở tài khoản để sử dụng.',
         bridge='Xem minh họa trong quảng cáo rồi mở tài khoản DSC để sử dụng One; khách chưa mở chưa dùng đầy đủ.',
         caveat='Mã cổ phiếu chỉ minh họa thao tác, không phải khuyến nghị mua. Chốt quyền truy cập theo trạng thái đăng ký/eKYC.',
         reference='C05', hypothesis='Lợi ích tính năng cụ thể tạo lý do chọn DSC ngoài ưu đãi; đánh giá CPA, không chỉ lượt xem demo.'),
    dict(id='A08', name='Xem lại bảng giá với Playback', funnel='MOF → BOF', phase='Dự phòng',
         insight='Muốn hiểu lại diễn biến một đoạn phiên giao dịch đã qua.',
         hook='Muốn xem lại bảng giá đã diễn biến thế nào? Khám phá Playback trên DSC One.',
         proof='Tính năng tua lại bảng giá được giới thiệu trên trang sản phẩm. [S04]',
         image='Ảnh giao diện với thanh Playback và một lợi ích chính.',
         video='20–30 giây: câu hỏi → chọn mốc thời gian → tua lại một đoạn → giải thích tác dụng → CTA.',
         carousel='Tình huống / thao tác / thông tin xem lại / đăng ký.',
         bridge='Mở tài khoản DSC để sử dụng tính năng theo quyền truy cập được xác nhận.',
         caveat='Playback không phải đặt lệnh mô phỏng và không hứa dự đoán giá. Chưa hứa xem được mọi ngày/mọi thời điểm.',
         reference='C05', hypothesis='Tính năng khác biệt về trải nghiệm có thể gây tò mò; cần đo đăng ký và mức phù hợp với F0.'),
    dict(id='A09', name='Chưa biết bắt đầu học từ đâu', funnel='MOF → BOF', phase='Đợt 1',
         insight='Quá nhiều thông tin, không biết thứ tự học cho người chưa có nền tảng.',
         hook='Mới tìm hiểu chứng khoán? Bắt đầu bằng một lộ trình học rõ ràng.',
         proof='Khóa tân thủ livestream công khai; mở DSC giúp tiếp nối học với công cụ thực hành. [S03, S11]',
         image='Lộ trình ngắn từ kiến thức cơ bản đến thực hành; CTA mở tài khoản được ghi riêng.',
         video='20–30 giây: một băn khoăn → giới thiệu nội dung học → cho thấy Demo → giải thích lý do mở DSC.',
         carousel='Học gì / áp dụng ở đâu / tài khoản hỗ trợ gì / mở tài khoản.',
         bridge='Khóa học có thể xem công khai; mời mở tài khoản để kết hợp học với trải nghiệm hệ sinh thái.',
         caveat='Không đặt điều kiện mở tài khoản mới được học; không hứa online course đóng gói đã có. Kiểm tra lịch livestream.',
         reference='C06, C07', hypothesis='Lộ trình học tăng tin cậy; cầu nối thực hành cần đủ mạnh để tạo đăng ký thay vì chỉ khách học miễn phí.'),
    dict(id='A10', name='Tập lệnh trước khi dùng tiền thật', funnel='MOF → BOF', phase='Đợt 1',
         insight='Ngại thao tác sai và chưa sẵn sàng thử bằng vốn thật.',
         hook='Chưa dám đặt lệnh? Tập bằng tiền mô phỏng trên DSC Demo.',
         proof='Theo DSC: Demo miễn phí, có tiền mô phỏng và công cụ phân tích, cho phép thực hành nhiều lần. [S11]',
         image='Nhãn “tiền mô phỏng” nổi bật cùng một thao tác đặt lệnh minh họa.',
         video='20–30 giây: chọn mã → nhập lệnh mô phỏng → xem kết quả → mở tài khoản DSC để tự thực hành.',
         carousel='Chọn mã / tập đặt lệnh / xem kết quả / đăng ký DSC.',
         bridge='Đăng ký E-broking đồng thời mở tài khoản DSC, rồi vào Demo; không quảng cáo như một game không liên quan tài khoản chứng khoán.',
         caveat='Không gọi đầu tư thật là không rủi ro; không nêu số vốn mô phỏng cụ thể chưa kiểm chứng. Chốt nhận diện DSC/HVS.',
         reference='C02, C07', hypothesis='Trải nghiệm cụ thể giảm ngại bắt đầu; theo dõi lần vào Demo và eKYC ở bước sau.'),
    dict(id='A11', name='Học đến đâu, thực hành đến đó', funnel='MOF → BOF', phase='Đợt 1',
         insight='Nghe kiến thức nhưng chưa chuyển được thành thao tác.',
         hook='Học cách đặt lệnh, rồi tự thử bằng tiền mô phỏng.',
         proof='Nối một nội dung khóa tân thủ với đúng thao tác trên Demo. [S03, S11]',
         image='Hai nửa rõ ràng: một kiến thức / một thao tác áp dụng.',
         video='20–30 giây: giải thích một khái niệm cơ bản → áp dụng trên Demo → mời mở tài khoản DSC.',
         carousel='Hiểu khái niệm / xem thao tác / tự thực hành / mở tài khoản.',
         bridge='Mở DSC để có nơi thực hành tiếp sau bài học công khai.',
         caveat='Không dùng thuật ngữ phức tạp làm hook; không hứa học xong có lãi hoặc thành thạo sau vài buổi.',
         reference='C02, C06', hypothesis='Nối học và hành tạo động lực sử dụng; so ngang A09 và A10 với format/ngân sách tương đương.'),
    dict(id='A12', name='Chọn nơi rõ thông tin, có nơi để hỏi', funnel='MOF → BOF', phase='Chờ xác nhận',
         insight='Chưa tin nơi mở tài khoản và không biết hỏi ai khi gặp vướng mắc.',
         hook='Tài khoản chứng khoán đầu tiên: xem rõ phí, công cụ và cách được hỗ trợ.',
         proof='Thông tin doanh nghiệp, biểu phí, kênh hỗ trợ chính thức và Forum. [S01, S08, S10, S11]',
         image='Ba tiêu chí chọn nơi mở tài khoản, mỗi tiêu chí có bằng chứng DSC.',
         video='25–35 giây: một câu hỏi thực tế → chỉ kênh tìm câu trả lời → giới thiệu công cụ → CTA.',
         carousel='Doanh nghiệp / phí / nền tảng / hình thức hỗ trợ / mở tài khoản.',
         bridge='Làm rõ giá trị DSC rồi mời đăng ký; không chỉ kể thành tích doanh nghiệp.',
         caveat='Chưa hứa chuyên viên riêng 1:1, hỗ trợ 24/7 hay thời gian phản hồi nếu chưa có chính sách. Không dùng giải thưởng/số liệu cũ chưa đối chiếu.',
         reference='C03, C04', hypothesis='Bằng chứng rõ giảm lo ngại; có thể tách uy tín và đồng hành khi đủ tư liệu riêng.'),
    dict(id='A13', name='Bắt đầu cho mục tiêu tương lai', funnel='TOF / MOF', phase='Nuôi dưỡng',
         insight='Có mục tiêu tài chính nhưng chưa biết bắt đầu tìm hiểu đầu tư.',
         hook='Có mục tiêu tài chính dài hạn? Bắt đầu bằng việc hiểu cách đầu tư vận hành.',
         proof='Lộ trình học và thực hành, thông tin công cụ DSC; không có bằng chứng cam kết kết quả. [S03, S11]',
         image='Một tình huống đời sống gắn bước học đầu tiên, tránh hình ảnh làm giàu nhanh.',
         video='25–40 giây tình huống → nhu cầu học → cách tìm hiểu → giới thiệu DSC.',
         carousel='Mục tiêu / điều cần hiểu / công cụ học và thực hành / bước tiếp theo.',
         bridge='Chỉ mời mở tài khoản khi đã giải thích lợi ích; chưa ưu tiên ngân sách trong đợt BOF đầu.',
         caveat='Không dùng lời hứa thu nhập, tăng tài sản chắc chắn hoặc ví dụ lợi nhuận không có căn cứ.',
         reference='C07', hypothesis='Tạo nhu cầu tìm hiểu hơn là chuyển đổi tức thì; không đánh giá bằng CPA ngắn hạn ngang BOF.'),
]


COMPETITORS = [
    dict(id='C01', name='SSI · Hai cổ phiếu PAN', ad='1547068157025704', date='29/10/2026', funnel='BOF',
         format='Video motion 15 giây, dọc', image='winners/06_Chứng_Khoán_SSI_1547068157025704/storyboard.jpg',
         hook='Mở tài khoản đi kèm một phần quà cổ phiếu cụ thể; số 2 chiếm ưu thế trong thiết kế.',
         structure='Headline quyền lợi xuất hiện sớm → giữ hình điện thoại/thương hiệu đối tác → lặp CTA mở tài khoản.',
         proof='Tên mã PAN và nhận diện đối tác làm quyền lợi cụ thể; đây là nội dung quảng cáo, không chứng minh đã trả quà.',
         cta='Đăng ký ngay; metadata lưu đích trang mở tài khoản SSI.',
         strong='Một lợi ích chính, dễ đọc; chuyển động chủ yếu nhấn thông điệp, không phụ thuộc câu chuyện dài.',
         weak='Điều kiện chưa được giải thích đầy đủ trong hình; caption có hạn 31/05 trong dữ liệu lưu tháng 10 nên không coi ưu đãi còn hiệu lực.',
         apply='DSC học cấu trúc một hành động → một quyền lợi; dùng quyền lợi thật như chọn số hoặc tính năng, không sao chép quà chưa có.'),
    dict(id='C02', name='LPS · Một app, ba nhóm quyền lợi', ad='1831952091296639', date='29/10/2026 + caption 22/11/2026', funnel='BOF',
         format='Video motion 15 giây, vuông', image='winners/09_Chứng_khoán_LPS_1831952091296639/storyboard.jpg',
         hook='Một thao tác tải app gắn với ba nhóm quyền lợi.',
         structure='Headline lớn → ba thẻ phí/lãi, cổ phiếu, học–hành → từng thẻ được nhấn → CTA mở tài khoản.',
         proof='Quyền lợi được biểu diễn thành thẻ; caption snapshot bổ sung bài giảng và giả lập. Không xác nhận mọi caption cùng video.',
         cta='Lời mời mở tài khoản trong clip; đường dẫn quảng cáo hướng qua app/giới thiệu LOOP.',
         strong='Gói lợi ích tăng giá trị cảm nhận, có thứ tự đọc bằng thẻ.',
         weak='Nhiều thông tin trong ít giây; margin khó hiểu với F0; cần điều kiện chi tiết phía sau. Học–giả lập đã xuất hiện ở đối thủ.',
         apply='DSC có thể gom quyền lợi nhưng phải minh họa học gì, thực hành gì, công cụ nào; không coi hệ sinh thái là khác biệt duy nhất.'),
    dict(id='C03', name='Shinhan · Phí và người đồng hành', ad='1588769779958382', date='22/11/2026', funnel='BOF',
         format='Ảnh đơn', image='thumbs/1874200230404634.jpg',
         hook='Headline phí giao dịch dài hạn, thêm hỗ trợ 1:1 và ưu đãi lãi vay.',
         structure='Thương hiệu → lợi ích phí chiếm ưu thế → quyền lợi phụ → biểu tượng vô cực → CTA → điều kiện chữ nhỏ.',
         proof='Các con số ưu đãi và phạm vi điều kiện trong caption/ảnh; không có dữ liệu về chuyển đổi.',
         cta='Tìm hiểu thêm; link ghi nhận dẫn tới trang ưu đãi có UTM, caption mời mở tài khoản trên app.',
         strong='Ảnh tĩnh vẫn nói rõ đề nghị; kết hợp giá trị kinh tế và nhu cầu hỗ trợ.',
         weak='Điều kiện nhỏ; phần margin ít sát F0; tiêu đề lớn có thể lấn át hạn mức và thời gian ưu đãi.',
         apply='DSC học thứ tự headline → bằng chứng → điều kiện → CTA; không ghép tự động phí thấp với môi giới riêng.'),
    dict(id='C04', name='KBSV · KB Bestie cho người mới', ad='1673936533583269', date='22/11/2026', funnel='MOF → BOF',
         format='Ảnh đơn', image='thumbs/1689284655984570.jpg',
         hook='Thông điệp nhận diện thế hệ nhà đầu tư mới, đi kèm quyền lợi chi phí.',
         structure='Tên gói → nhóm người trẻ → hai thẻ ưu đãi → nút khám phá.',
         proof='Hình người dùng và app; hai mức ưu đãi trong ảnh/caption cần đối chiếu thể lệ khi sử dụng hiện tại.',
         cta='Ảnh có nút khám phá; caption có link gói KB Bestie. Cache không ghi nhận CTA button riêng.',
         strong='Làm rõ đối tượng người mới và đóng gói sản phẩm dễ nhớ.',
         weak='Nêu dành cho người mới nhưng giá trị cụ thể vẫn nghiêng phí và margin; hình người trẻ không chứng minh phù hợp mọi F0.',
         apply='DSC học cách gọi đúng đối tượng; bằng chứng nên là trải nghiệm bắt đầu thay vì chỉ ảnh người trẻ.'),
    dict(id='C05', name='VNDIRECT · DTRADE trong một màn hình', ad='1145108868018028', date='22/11/2026', funnel='MOF → BOF',
         format='DCO; chỉ đánh giá ảnh đại diện đã lưu', image='thumbs/1557754746177570.jpg',
         hook='Lợi ích thao tác và theo dõi thị trường trong cùng không gian.',
         structure='Headline lợi ích → giao diện sản phẩm → vùng đặt lệnh → nút đăng ký.',
         proof='Ảnh giao diện thực, caption giải thích liên kết thông tin. Chưa kiểm tra toàn bộ biến thể DCO.',
         cta='Ảnh có đăng ký; caption mời mở tài khoản để dùng DTRADE; URL button trỏ nền tảng DTRADE.',
         strong='Tính năng trở thành lý do chọn công ty chứng khoán, không phụ thuộc quà.',
         weak='Caption nói tới người đã giao dịch nhiều năm; giao diện nhỏ khó hiểu nếu thiếu chú thích cho F0.',
         apply='Tham chiếu trực tiếp cho A07/A08: một tình huống → một demo dễ hiểu → mở DSC để sử dụng One.'),
    dict(id='C06', name='MBS · Kiến thức rồi mới chào mời', ad='918472134617026', date='29/10/2026', funnel='MOF, có phần BOF',
         format='Video người nói trực diện, khoảng 67 giây', image='winners/10_Chứng_khoán_MB_918472134617026/storyboard.jpg',
         hook='Một cổ phiếu đi ngang rồi tăng mạnh, dẫn vào giải thích breakout.',
         structure='Tình huống → giải thích ba dấu hiệu → quyền lợi mở tài khoản; banner xuất hiện khoảng giây 49 → quay lại bài học.',
         proof='Lời giải thích kiến thức và phụ đề; chưa có bằng chứng hiệu quả đầu tư hay quảng cáo.',
         cta='Banner mở tài khoản và lời mời đáp ứng điều kiện chương trình; metadata hướng tới app.',
         strong='Cho giá trị trước, hình thức có thể sản xuất bằng điện thoại; có người dẫn tăng tính gần gũi.',
         weak='Chào mời khá muộn; breakout có thể quá sớm với người chưa biết chứng khoán; xem kiến thức chưa đồng nghĩa muốn đăng ký.',
         apply='DSC có thể đưa lợi ích mở tài khoản sớm hơn rồi dùng một thao tác cơ bản làm bằng chứng.'),
    dict(id='C07', name='HDS · Cần bao nhiêu tiền để mua cổ phiếu?', ad='2483355245465502', date='29/10/2026', funnel='TOF',
         format='Video hoạt hình, khoảng 53 giây', image='winners/03_HD_Securities_2483355245465502/storyboard.jpg',
         hook='Câu hỏi về số vốn cần có để bắt đầu.',
         structure='Nêu hiểu lầm → minh họa số học → giải thích → lời mời theo dõi thương hiệu.',
         proof='Ví dụ số học trong clip; không phải mức vốn tối thiểu áp dụng cho mọi giao dịch.',
         cta='Lời thoại kêu gọi theo dõi HDS; metadata không ghi CTA button mở tài khoản.',
         strong='Chạm câu hỏi gần người mới; dễ hiểu hơn thông điệp margin hoặc kỹ thuật chuyên sâu.',
         weak='Giải đáp xong chưa tạo lý do mở tại một công ty cụ thể; thiếu cầu nối chuyển đổi trực tiếp.',
         apply='Học cách đặt câu hỏi; muốn BOF cần thêm quyền lợi DSC và hành động đăng ký rõ.'),
    dict(id='C08', name='SSI · Quiz phong cách đầu tư', ad='998646476391940', date='29/10/2026', funnel='TOF / MOF',
         format='Video motion 15 giây, vuông', image='winners/02_Chứng_Khoán_SSI_998646476391940/storyboard.jpg',
         hook='Tò mò về bản thân và phong cách khi đặt lệnh.',
         structure='Headline khám phá bản thân → huy hiệu các phong cách → nút làm test; quà mở tài khoản nằm trong caption.',
         proof='Lời mời làm quiz; chưa đánh giá chất lượng phân loại hoặc hành trình sau quiz.',
         cta='Làm test trong hình; button tìm hiểu thêm dẫn trang quiz, caption bổ sung mở tài khoản nhận quà.',
         strong='Một hoạt động nhẹ để khách tương tác, có thể tạo nhu cầu tìm hiểu thêm.',
         weak='Quiz thêm bước trước đăng ký; các từ FOMO/YOLO có thể xa lạ với F0; chưa có dữ liệu chứng minh chuyển đổi.',
         apply='Không ưu tiên sản xuất quiz ở đợt BOF đầu; giữ như tham khảo cho nội dung tương tác tương lai.'),
]


def build_content():
    sections = []

    def section(sid, title, blocks):
        sections.append({'id': sid, 'title': title, 'blocks': blocks})

    section('tom-tat', '01 · Tóm tắt để duyệt', [
        note('BẢN ĐỀ XUẤT LÀM VIỆC · Ngân sách, lịch và ngưỡng dưới đây là phương án để DSC chỉnh/duyệt. Tài liệu không xác nhận chiến dịch đã được thiết lập hoặc có thể đạt CPA mục tiêu.'),
        p('Mục tiêu kinh doanh cuối là khách hoàn tất eKYC và tiến tới sử dụng sản phẩm. Trong đợt đầu, KPI vận hành chính là tài khoản mở thành công chưa eKYC, vì attribution các bước sau chưa đủ tin cậy. Khách ưu tiên: người trưởng thành tại Việt Nam chưa từng đầu tư, cần một lý do rõ để chọn và mở tài khoản DSC.'),
        table(['Quyết định', 'Phương án cơ sở'], [
            ['KPI chính', 'CPA đăng ký thành công chưa eKYC; mục tiêu tham chiếu 100.000đ từ Google theo thông tin DSC cung cấp, không phải benchmark Facebook.'],
            ['Quy mô thử đề xuất', '14 ngày có phân phối sau khi hoàn tất điều kiện đo lường; 20 triệu đồng media. Kịch bản nhỏ/lớn: 10/30 triệu.'],
            ['Trọng tâm', 'BOF; nội dung MOF được nối trực tiếp với lợi ích mở tài khoản. Chưa dành ngân sách riêng cho TOF trong đợt đầu.'],
            ['Concept đợt 1', 'A01 quy trình, A02 chi phí, A07 DSC One; A09 học từ đầu, A10 Demo, A11 học–thực hành được đặt ngang nhau.'],
            ['Đích đến', 'Trang mở tài khoản DSC là đối chứng chính; One là nhánh thử riêng sau khi kiểm tra luồng. Landing là giai đoạn sau.'],
            ['Đầu ra sáng tạo', '12 angle có brief; phương án cơ sở sản xuất 6 ảnh và 6 video trước chạy, nhưng không kích hoạt tất cả cùng lúc.'],
        ]),
        p('Ba cơ sở lựa chọn: quyền lợi cụ thể giúp lời mời đăng ký dễ hiểu; công cụ thật tạo lý do chọn DSC ngoài phí/quà; hướng dẫn quy trình giúp người mới biết mình đang đăng ký gì và bước nào tiếp theo. Đây là các giả thuyết chuyển đổi, không phải kết quả đã được kiểm chứng.'),
        bullets('Phải chốt trước phân phối: định nghĩa thành công trong backend, nguồn/UTM, event kiểm thử, điều kiện mức phí và quyền truy cập sản phẩm.', 'Không tối ưu theo tin nhắn, form tư vấn hoặc click rồi báo như tài khoản đã mở.', 'Lãnh đạo duyệt phương án ngân sách và phạm vi; marketing, sản phẩm, kỹ thuật xác nhận các mục phụ thuộc trong phần 11.'),
    ])

    section('boi-canh', '02 · Bối cảnh và nguyên tắc chiến lược', [
        table(['Đã xác nhận trong trao đổi [S11]', 'Hệ quả cho kế hoạch'], [
            ['Chưa có nhiều dữ liệu Facebook; chấp nhận thử nghiệm có kiểm soát.', 'Không ép CPA 100.000đ từ ngày đầu; giới hạn chi tiêu và đánh giá trước khi mở rộng.'],
            ['CPA Google khoảng 100.000đ cho đăng ký chưa eKYC.', 'Tách CPA đăng ký và CPA eKYC; chưa dự báo eKYC từ tỷ lệ giả định không được đo.'],
            ['Attribution eKYC chưa tốt.', 'Không dùng số đăng ký để kết luận chất lượng; báo eKYC theo cohort khi đã đối soát được.'],
            ['E-broking đăng ký đồng thời mở tài khoản DSC; dùng hệ sinh thái trước eKYC.', 'CTA phải nói rõ mở tài khoản chứng khoán; tránh khách tưởng chỉ đăng ký khóa học/game Demo.'],
            ['Khóa học hiện livestream công khai; online course sẽ đóng gói sau.', 'Không nói phải mở tài khoản mới được học hoặc đã có thư viện course hoàn chỉnh.'],
            ['DSC One cần mở tài khoản để sử dụng các tính năng đã bàn.', 'Quảng cáo minh họa trước; xác minh thêm trạng thái eKYC và tính năng nào được cấp ở mỗi bước.'],
        ]),
        sub('Khách hàng và rào cản — giả thuyết cần kiểm tra'),
        p('F0 là nhóm hành vi/kinh nghiệm, không phải một độ tuổi hay sở thích quảng cáo duy nhất. Giả thuyết gồm: ngại thủ tục, không rõ chi phí, chưa biết dùng tài khoản, ngại đặt lệnh bằng tiền thật và thiếu nơi hỏi. Không mặc định tất cả F0 đều ít vốn hoặc là người trẻ.'),
        p('BOF được xác định bởi câu hỏi nội dung giải quyết: tại sao chọn DSC, được gì, làm thế nào để mở. Có thể đưa nội dung BOF tới khách chưa từng biết DSC; không đồng nhất BOF với remarketing. Mục tiêu thật trong tài khoản quảng cáo đối thủ không quan sát được, nên nhãn funnel trong tài liệu là diễn giải biên tập.'),
        sub('Không vượt quá bằng chứng'),
        bullets('Không hứa lợi nhuận, vốn an toàn tuyệt đối, kiếm tiền chắc chắn hoặc thực hành mô phỏng bảo đảm thành công khi giao dịch thật.', 'Không gọi mẫu đối thủ là “thắng” từ ngày chạy, số ad ID hoặc số bản thiết kế; không suy ra ngân sách từ Ad Library.', 'Không tái sử dụng hình, nhạc, người mẫu hoặc video của đối thủ trong quảng cáo DSC. Ảnh ở đây chỉ phục vụ nghiên cứu nội bộ.'),
    ])

    section('san-pham', '03 · Hồ sơ sản phẩm, phí và chính sách', [
        p('Nguồn công khai được rà cho phạm vi mở tài khoản và thông điệp F0 tại ngày 02/12/2026. Không coi tài liệu này là danh mục đầy đủ mọi sản phẩm DSC. Khi nguồn công khai khác nhau, ưu tiên biểu phí/điều khoản hiện hành và xác nhận nội bộ đúng luồng khách.'),
        table(['Thông tin chính', 'Kết luận sử dụng'], [
            ['Phí mở', 'Miễn phí theo giới thiệu DSC One; không đồng nghĩa mọi dịch vụ đều miễn phí. [S04]'],
            ['Phí giao dịch cổ phiếu', '0,1% giá trị giao dịch với tài khoản do Tư vấn số quản lý; môi giới có biểu phí khác. Gắn điều kiện cạnh thông điệp. [S01]'],
            ['Phí khác', 'Lưu ký cổ phiếu: 0,3đ/cổ phiếu/tháng; SMS gia tăng: 11.000đ/tháng; đóng tài khoản: 50.000đ. Không mặc định tất cả dịch vụ đều được kích hoạt. [S01]'],
            ['Chọn số tài khoản', 'Luồng đăng ký nêu chọn số miễn phí; chốt kho số và điều kiện trước khi quảng cáo. [S02]'],
            ['Khóa tân thủ', 'Bốn buổi livestream miễn phí cho người mới, có thực hành tài khoản ảo. Lịch cụ thể cần kiểm tra lại. [S03]'],
            ['Demo và Forum', 'Theo xác nhận DSC: Demo miễn phí, tiền mô phỏng; Forum phục vụ trao đổi. Chốt tên thương mại và URL do một số trang xuất hiện HVS. [S09–S11]'],
            ['DSC One', 'Playback, đăng nhập/nộp tiền QR và thông tin từng mã trên một màn hình. Không suy từ menu rằng mọi sản phẩm được giao dịch hay mọi tính năng miễn phí. [S04]'],
        ]),
        sub('Luồng đăng ký đang dùng'),
        p('Trang công khai yêu cầu họ tên, CCCD, email, số điện thoại và mật khẩu; tiếp theo có OTP và chọn số. Trang hiển thị đăng ký thành công, rồi eKYC/ký hợp đồng. [S02] Theo DSC, eKYC hiện thực hiện trên app; kế hoạch giữ sự tách biệt đó, chưa coi đăng ký trên web là eKYC hoàn tất. [S11]'),
        link('Trang đăng ký chính', SIGNUP),
        sub('Thông tin chưa đủ căn cứ để dùng làm lời hứa'),
        bullets('Mức lãi suất margin hiện hành theo gói; quà tiền/cổ phiếu cho khách mới; phí duy trì và yêu cầu nạp tiền tối thiểu.', 'Mọi số tài khoản đẹp đều miễn phí/còn khả dụng; mọi khách phí 0,1% đều có môi giới riêng; mọi dịch vụ hỗ trợ 24/7.', 'Quyền truy cập từng chức năng DSC One khi mới đăng ký, sau eKYC hoặc sau nạp tiền; đúng tên app và liên kết chuyển từ web sang app.', 'Tên DSC/HVS và sự thống nhất của tài khoản E-broking với các tên miền đang dùng.'),
    ])

    section('doi-thu', '04 · Đối thủ: angle, funnel và asset cụ thể', [
        note('Hai mốc bằng chứng: video đã lưu/đối chiếu ngày 29/10/2026 và caption/ảnh snapshot 22/11/2026. Các link Ad Library có thể thay đổi hoặc không truy cập được; ảnh nhúng là tư liệu lưu. Không tái crawl toàn thị trường ở lần lập plan này. [S12, S13]'),
        table(['Funnel chính', 'Câu hỏi được giải quyết', 'Cách đọc'], [
            ['TOF', 'Vì sao quan tâm, có thể bắt đầu không?', 'Kiến thức, gỡ hiểu lầm, nội dung tạo chú ý.'],
            ['MOF', 'Sản phẩm/nhà cung cấp giúp gì, có phù hợp không?', 'Tính năng, trải nghiệm, niềm tin và so sánh.'],
            ['BOF', 'Tại sao mở ở đây, quyền lợi gì, làm thế nào?', 'Quyền lợi cụ thể + bằng chứng + hướng dẫn/CTA.'],
        ]),
        table(['Mẫu', 'Angle chính', 'Funnel', 'Bài học cho DSC'], [[c['id']+' · '+c['name'], c['hook'], c['funnel'], c['apply']] for c in COMPETITORS]),
        p('Thứ tự dưới đây là thứ tự khảo sát, không phải xếp hạng hiệu quả. Điểm yếu là nhận định về khả năng truyền đạt và độ phù hợp với F0; chưa có số liệu CPA để xác nhận.'),
    ] + [dict(kind='competitor', data=c) for c in COMPETITORS])

    section('angles', '05 · Thư viện 12 angle và brief creative', [
        p('12 angle là danh mục để chọn và thay thế, không phải 13 nhóm quảng cáo phải bật cùng lúc. A09/A10/A11 ngang nhau về mức ưu tiên và cơ hội thử. BOF là trọng tâm; A13 được giữ ở danh mục nuôi dưỡng, chưa có ngân sách riêng đợt đầu.'),
        note('Mọi hook trong brief là bản nháp để sản xuất sau xác nhận sản phẩm. Mỗi quảng cáo phải nói rõ hành động mở tài khoản chứng khoán DSC. Không thay CTA đó bằng “học miễn phí” rồi đưa khách tới form mở tài khoản mà thiếu giải thích.'),
        table(['Mã', 'Angle', 'Funnel', 'Vai trò'], [[a['id'],a['name'],a['funnel'],a['phase']] for a in ANGLE_DATA]),
    ] + [dict(kind='angle', data=a) for a in ANGLE_DATA])

    section('creative', '06 · Gói sản xuất và ma trận thử nghiệm', [
        p('Phương án cơ sở: chuẩn bị 6 concept A06/A11/A04/A05/A01/A02, mỗi concept có một ảnh và một video. 12 asset được hoàn thành trước phân phối để tránh vừa chạy vừa thay cấu trúc; kích hoạt theo từng pha dưới đây. Không tạo nhiều caption/hook trùng nhau chỉ để tăng số quảng cáo.'),
        table(['Pha', 'Asset và biến thay đổi', 'Yếu tố giữ tương đương'], [
            ['Khảo sát angle · ngày 1–7', '6 video, mỗi concept 1 bản; chia ngân sách đều ở cấp nhóm. Chỉ thay angle và bằng chứng tương ứng.', 'Cùng tệp, đích đăng ký, lịch và mức ngân sách; thời lượng gần nhau 20–30 giây, cùng style phụ đề/CTA.'],
            ['Kiểm tra format · ngày 8–14', 'Tối đa 3 concept đủ dữ liệu, mỗi concept ảnh vs video. Trong mỗi cặp, giữ lợi ích, CTA và đích giống nhau.', 'Dùng split test chính thức nếu tài khoản hỗ trợ; nếu không, ghi là phân phối thuật toán, chưa kết luận nhân quả ảnh tốt hơn video.'],
            ['Mở rộng sau đợt đầu', 'Thay một concept yếu bằng A07/A08/A09/A10 sau khi xác nhận; thử carousel khi cần giải thích theo bước.', 'Không đổi tệp, format và đích cùng một lúc nếu muốn tìm nguyên nhân.'],
        ]),
        p('Nếu A02 chưa xác nhận điều kiện phí, thay bằng A03 sau khi chốt kho số. Nếu A07 chưa chốt quyền truy cập, thay bằng A05 sau khi có hướng dẫn sau đăng ký. Nếu một trong A09/A10/A11 chưa đủ tư liệu hoặc quyền lợi rõ, hoãn cả bộ so sánh ba hướng và dời ngày khởi động thay vì tự ưu tiên một hướng.'),
        sub('Quy chuẩn sản xuất đề xuất'),
        bullets('Video: bản dọc 9:16, có phụ đề và CTA rõ; xuất thêm bản 4:5 từ cùng nội dung nếu placement yêu cầu. Ảnh: ưu tiên 4:5 và bản vuông khi cần; xem trước thực tế để không cắt chữ.', 'Một asset có một lợi ích chính; khung đầu thấy vấn đề hoặc giá trị, không dành riêng để chào hỏi/logo.', 'Giao diện dùng tài khoản mẫu, dữ liệu không nhận diện cá nhân; ghi tiền mô phỏng khi quay Demo, không dùng màn hình One như Demo.', 'Tên asset: DSC_FB_Axx_IMG_V01 hoặc DSC_FB_Axx_VID_V01; ghi nguồn, phiên bản, người phụ trách, ngày duyệt và điều kiện áp dụng.', 'Quay bằng chứng từ sản phẩm DSC đang sử dụng được. GIF giới thiệu chỉ làm tham khảo dựng storyboard, không tự coi là bản quay thao tác đã kiểm thử.'),
        sub('Mẫu brief giao cho đội nội dung'),
        table(['Trường', 'Yêu cầu'], [
            ['Thông điệp', 'Mã angle; một lợi ích chính; hook; bằng chứng; lý do mở DSC.'],
            ['Kịch bản', '0–3s: hook; 3–18s: bằng chứng; 18–25s: điều kiện và CTA. Điều chỉnh theo nội dung, không cam kết thời lượng là ngưỡng hiệu quả.'],
            ['Kiểm tra', 'Thông tin sản phẩm đúng, đủ điều kiện cần thiết, link đúng, màn hình không có dữ liệu cá nhân.'],
            ['Đích và đo', 'Trang đăng ký + UTM; sự kiện hoàn tất; ghi Axx và phiên bản để đối soát.'],
        ]),
    ])

    section('hanh-trinh', '07 · Trang đích và khung landing tương lai', [
        sub('Luồng 1 · Đi thẳng tới mở tài khoản — phương án đối chứng'),
        p('Quảng cáo giải thích nhu cầu, lợi ích và hành động → trang mở tài khoản → OTP/chọn số theo luồng thực tế → backend xác nhận đăng ký thành công → hướng dẫn bước tiếp theo. Mọi concept đợt đầu dùng cùng đích để so angle; quảng cáo không được hứa khách bấm là vào Demo/One ngay.'),
        link('Đích chính', SIGNUP),
        sub('Luồng 2 · DSC One — nhánh thử sau'),
        p('Quảng cáo minh họa một tính năng → DSC One → chọn mở tài khoản → cùng luồng đăng ký. Kiểm thử trên điện thoại và trình duyệt trong Facebook: khách chưa đăng nhập thấy gì, nút ở đâu, có giữ UTM, có yêu cầu mở app, có quay lại đúng sản phẩm sau đăng ký không. Chưa phân bổ ngân sách đợt đầu cho nhánh này; đưa thành phép thử riêng khi đã có đường đi và đo lường.'),
        link('Đích One cần kiểm thử', ONE),
        sub('Luồng 3 · Landing — giai đoạn sau'),
        p('Quảng cáo → landing theo lời hứa → nút mở tài khoản → trang đăng ký DSC hiện có. Không thêm form tư vấn ở giữa. Landing chưa được xây trong phạm vi tạo tài liệu này.'),
        table(['Khung landing', 'Thứ tự nội dung', 'CTA / phép thử'], [
            ['L1 · Tài khoản đầu tiên', 'Headline theo A01/A02/A04 → lợi ích DSC → quy trình và điều kiện → phí rõ → FAQ → CTA.', 'Mở tài khoản DSC; so trực tiếp với đi thẳng form trên cùng angle.'],
            ['L2 · Công cụ và quyền lợi', 'Headline theo A07–A11 → một demo → quyền truy cập → cần làm gì để sử dụng → phí/điều kiện → CTA.', 'Mở tài khoản để sử dụng; với khóa học công khai, nêu rõ giá trị tiếp nối là thực hành.'],
            ['L3 · Niềm tin và hỗ trợ', 'Băn khoăn người mới → bằng chứng doanh nghiệp/kênh chính thức → phạm vi hỗ trợ → sản phẩm và phí → FAQ → CTA.', 'Mở tài khoản; chỉ phát hành khi đủ tư liệu và chính sách hỗ trợ.'],
        ]),
        p('Dùng một template và các phiên bản nội dung; không cần 13 website. Khi thử đích đến, giữ nguyên angle và asset, dùng cùng cửa sổ đối soát; quyết định theo CPA tài khoản mở thành công và chất lượng về sau, không theo CTR nút trên landing.'),
    ])

    section('media', '08 · Cấu trúc chạy và phân phối dự kiến', [
        note('Đây là cấu trúc đề xuất, chưa xác nhận các tùy chọn trong tài khoản Meta của DSC. Media buyer phải kiểm tra khả năng tối ưu conversion/event và quy định quảng cáo tài chính đang áp dụng trong tài khoản trước khi tạo chiến dịch. Không mặc định các cấu hình cũ còn khả dụng.'),
        table(['Hạng mục', 'Phương án cơ sở'], [
            ['Mục tiêu', 'Chọn cấu hình chuyển đổi website hỗ trợ event hoàn tất đăng ký được kiểm thử. Không chọn instant form/tin nhắn rồi tính là mở tài khoản.'],
            ['Pha 1', 'Một chiến dịch thử, 6 nhóm theo 6 concept, mỗi nhóm 1 video; ngân sách nhóm bằng nhau. Chấp nhận đây là screening, nhóm broad có thể chồng lấn, không gọi là thử nghiệm nhân quả.'],
            ['Tệp', 'Giả định người trưởng thành 18+, tiếng Việt, địa bàn DSC phục vụ tại Việt Nam; broad trong giới hạn chính sách tài khoản. Đây không phải xác nhận mọi cá nhân đều đủ điều kiện pháp lý.'],
            ['Loại trừ', 'Khách đã mở tài khoản nếu có tệp hợp lệ và quyền sử dụng; không hứa loại trừ hết người có kinh nghiệm chỉ bằng sở thích.'],
            ['Placement', 'Giữ cùng bộ placement có hỗ trợ format và conversion, xem trước Feed/Stories/Reels; không tạo asset khác angle chỉ cho một placement.'],
            ['Pha 2', 'Tối đa 3 concept đủ dữ liệu. Thử ảnh/video bằng công cụ split test nếu có, giữ đích và tệp tương đương. Nếu không có, báo kết quả quan sát có phân phối không đều.'],
            ['Remarketing', 'Chưa tách ngân sách khi tệp nhỏ; thiết kế cho giai đoạn sau, loại trừ khách đã hoàn tất và tránh bám đuổi lặp thông điệp quá nhiều.'],
        ]),
        p('Chạy chiến dịch chuyển đổi không có nghĩa mọi concept là BOF thuần. A09–A11 cần liên kết lợi ích sử dụng với hành động mở tài khoản. Không mở thêm chiến dịch view/traffic để đạt số rẻ rồi gộp vào KPI conversion.'),
    ])

    money = lambda n: f'{n:,.0f}'.replace(',', '.') + 'đ'
    section('ngan-sach', '09 · Ngân sách và giới hạn thử nghiệm', [
        note('Tất cả số tiền trong phần này là đề xuất chưa duyệt. Đơn vị ngân sách media là chi tiêu quảng cáo; chưa bao gồm thuế/phụ phí thanh toán, sản xuất và kỹ thuật. Không tự tăng hạn mức khi thiếu dữ liệu.'),
        table(['Media / 14 ngày', 'Phạm vi đề xuất', 'Quy mô asset'], [
            ['10 triệu', 'Hai đợt: A06/A11/A01 và A04/A05/A02, mỗi bộ 7 ngày và 5 triệu. G1/G2 có một concept đối chứng trong cùng đợt; không kết luận khác biệt giữa hai bộ do khác thời điểm.', '6 video; ảnh chuẩn bị sau khi có dữ liệu. Chia đều ngân sách trong từng đợt. Phạm vi này khác phương án cơ sở 20 triệu.'],
            ['20 triệu · cơ sở', 'Pha 1: 12 triệu cho 6 concept; pha 2: tối đa 8 triệu cho tối đa 3 concept đủ dữ liệu.', '6 video + 6 ảnh. Pha 1 chỉ bật video; pha 2 bật cặp ảnh/video đã chọn.'],
            ['30 triệu', 'Pha 1: 18 triệu cho cùng 6 concept; pha 2: tối đa 12 triệu cho tối đa 3 concept.', 'Giữ cùng phạm vi; thêm quan sát cho mỗi concept, chưa tự tăng số angle hoặc thử đích song song.'],
        ]),
        sub('Phân bổ phương án 20 triệu'),
        table(['Pha', 'Phân bổ trần', 'Lưu ý'], [
            ['Ngày 1–7', '12 triệu / 6 concept = 2 triệu/concept; trung bình khoảng 286.000đ/ngày/concept.', 'Đây là trần và pacing dự kiến. Có thể dừng sớm theo quy tắc; Meta không đảm bảo chi đều từng ngày.'],
            ['Ngày 8–14', '8 triệu / tối đa 3 concept; nếu đủ 3: khoảng 2,67 triệu/concept cho cả hai format.', 'Nếu đủ split test: chia đôi trong từng cặp. Thiếu concept đạt điều kiện thì giữ lại tiền, không ép giải ngân.'],
        ]),
        sub('Phép tính kịch bản — không phải dự báo kết quả'),
        table(['Chi tiêu media thực dùng', 'CPA 100.000đ', 'CPA 150.000đ', 'CPA 200.000đ'], [
            [money(b), str(b//100000)+' tài khoản', str(b//150000)+' tài khoản', str(b//200000)+' tài khoản'] for b in [10000000,20000000,30000000]
        ]),
        p('Công thức: số tài khoản xấp xỉ = chi tiêu thực / CPA thực, làm tròn xuống trong bảng. Không suy ra số eKYC hoặc doanh thu. Nếu chi tiêu chưa hết, dùng chi tiêu thực thay vì ngân sách duyệt.'),
        sub('Chi phí ngoài media — dự trù lập kế hoạch'),
        table(['Hạng mục', 'Giả định để dự trù, chưa phải báo giá'], [
            ['6 ảnh + 6 video', '6–12 triệu nếu cần nguồn lực sản xuất riêng; tương đương dự trù 0,5–1 triệu/asset bình quân, không phải đơn giá đã khảo sát.'],
            ['Tracking / kỹ thuật', 'Tạm giữ 3–5 ngày công nội bộ cho mapping event, UTM, backend và QA; người phụ trách ước tính chi phí sau khảo sát.'],
            ['Landing giai đoạn sau', 'Chưa tính vào đợt 14 ngày. Ước tính riêng sau khi chốt template, quyền truy cập CMS và tracking.'],
            ['Tổng tiền cơ sở trước thuế/phụ phí', '26–32 triệu = 20 triệu media + 6–12 triệu sản xuất; chưa cộng chi phí kỹ thuật/landing.'],
        ]),
    ])

    section('do-luong', '10 · Tracking, báo cáo và quy tắc quyết định', [
        sub('Định nghĩa KPI'),
        table(['Chỉ số', 'Định nghĩa và vai trò'], [
            ['Đăng ký thành công', 'Backend tạo thành công một tài khoản mới theo luồng DSC, có ID nội bộ và thời điểm; không phải bấm nút, gửi form lỗi hay OTP đơn lẻ. Product phải chốt chính xác trạng thái và khớp cách Google đang tính.'],
            ['CPA đăng ký', 'Chi tiêu media thực / số tài khoản mới hợp lệ gán được cho chiến dịch trong cùng quy tắc đối soát. Báo riêng số Meta và số backend khi chênh lệch.'],
            ['eKYC hoàn tất', 'Trạng thái xác thực/ký hợp đồng thành công theo backend, tách khỏi đăng ký. Hiện chưa có CPA tin cậy; để “chưa đo được”, không ghi 0.'],
            ['Chất lượng sau mở', 'Theo dõi lần dùng Demo/One, eKYC, nạp tiền, giao dịch nếu có event đáng tin cậy; báo theo cohort đủ tuổi.'],
            ['Chẩn đoán', 'Outbound click, landing view, bắt đầu form, OTP, hoàn tất, lỗi từng bước; CTR/CPC/view video không phải tiêu chí thắng cuối cùng.'],
        ]),
        sub('Thiết kế đo lường tối thiểu trước chạy'),
        bullets('Gắn UTM theo campaign, concept, format và version. Ví dụ: utm_source=facebook&utm_medium=paid_social&utm_campaign=dsc_fb_f0_test_14d&utm_content=A10_vid_v01. Không đưa CCCD, điện thoại, email hoặc dữ liệu tài khoản vào URL.', 'Lưu nguồn trong first-party session và nối tới ID tài khoản nội bộ khi backend tạo thành công. Truyền tiếp qua trang đăng ký, nút One và app nếu hạ tầng hỗ trợ; chưa mặc định cross-domain/deep-link đã hoạt động.', 'Đề xuất CompleteRegistration sau xác nhận backend. Khi cùng một kết quả gửi qua Pixel và CAPI, khớp tên event và ID: event/eventID ở Pixel tương ứng event_name/event_id ở CAPI. Kiểm thử dedup với cấu hình thực. [S14, S15]', 'Xác nhận quyền sử dụng dữ liệu, cấu hình consent đang áp dụng và cơ chế xử lý dữ liệu phía DSC. Không gửi CCCD, mật khẩu, OTP hoặc dữ liệu tài chính nhạy cảm vào event.', 'Kiểm thử đăng ký hợp lệ, trùng tài khoản, lỗi form, OTP thất bại, reload trang thành công và chuyển thiết bị. Chỉ ghi một conversion cho một tài khoản; không tự tạo tài khoản thật để QA khi chưa có luồng kiểm thử được phép.'),
        p('Quy tắc báo cáo đề xuất: mốc thời gian Asia/Ho_Chi_Minh; báo Meta theo attribution window thực được cấu hình, ghi rõ cửa sổ. Bản backend sử dụng nguồn paid cuối cùng được lưu trong cửa sổ 7 ngày trước đăng ký, nếu chưa đủ hạ tầng thì chỉ báo nguồn gắn được và tỷ lệ thiếu nguồn. Không cộng conversion Meta và backend với nhau. Đối soát cohort sau 24–48 giờ để nhận biết trễ dữ liệu; eKYC xem lại ngày +7/+14 khi có khả năng nối ID.'),
        sub('Nếu tracking chưa sẵn sàng'),
        p('Hoãn đợt media chuyển đổi chính; hoàn thành mapping và kiểm thử trước. Chưa thay bằng traffic rồi báo thành công. Có thể kiểm tra link/giao diện không trả phí; nếu DSC vẫn muốn một pilot trả phí chỉ đo click, phải ghi là pilot kỹ thuật riêng và xin chốt lại mục tiêu/ngân sách, không tính vào phép thử CPA này.'),
        sub('Ngưỡng điều hành đề xuất — cần hiệu chỉnh theo dữ liệu thực'),
        table(['Tín hiệu', 'Hành động'], [
            ['Sai link, sai lời hứa, lộ dữ liệu, event lỗi hoặc conversion không đối soát được', 'Tạm dừng phần liên quan ngay, sửa và QA trước khi tiếp tục.'],
            ['Một concept tiêu 500.000đ chưa có đăng ký backend gán nguồn, đã chờ đối soát 48 giờ', 'Tạm dừng để kiểm tra tracking và lỗi funnel. Nếu kỹ thuật tốt mà vẫn không có kết quả, sửa/thay concept; không coi 500.000đ là ngưỡng thống kê chứng minh angle thất bại.'],
            ['Có kết quả nhưng CPA >200.000đ sau ít nhất 10 đăng ký và dữ liệu đủ trễ', 'Giữ trần hiện tại, phân tích từng bước; chưa mở rộng. Ưu tiên sửa điểm nghẽn thay vì tăng chi tiêu.'],
            ['CPA ≤150.000đ và ít nhất 10 đăng ký hợp lệ/ concept, không có dấu hiệu chất lượng/lỗi bất thường', 'Có thể vào danh sách pha 2. Đây là ngưỡng chấp nhận thử nghiệm cao hơn mục tiêu, không thay mục tiêu dài hạn 100.000đ.'],
            ['CPA ≤100.000đ trong nhiều ngày đủ dữ liệu và đối soát ổn', 'Ưu tiên xác nhận lại ở pha 2; chỉ đề xuất tăng ngân sách trong hạn mức đã duyệt. Chưa gọi là tốt về eKYC/doanh thu.'],
            ['Chênh lệch Meta/backend >20% khi mỗi nguồn có ít nhất 20 kết quả, cùng cohort/cửa sổ đã chuẩn hóa', 'Kiểm tra attribution, trễ, dedup và thiếu nguồn; chưa quyết định tăng ngân sách cho đến khi giải thích được.'],
            ['Dữ liệu ít, chi tiêu phân phối lệch hoặc CPA 150–200k, chưa đủ điều kiện kết luận', 'Ghi “chưa đủ dữ liệu”; không chọn thắng vì CPM/CTR thấp. Kéo dài chỉ bằng ngân sách chưa dùng, có mốc kết thúc rõ.'],
        ]),
        p('Không thay cả hook, đích và tệp trong cùng một lần sửa. Ghi log thay đổi. Nếu không concept nào đáp ứng pha 2, giữ lại 8 triệu thay vì dồn tiền vào phương án chỉ ít xấu hơn. Ngưỡng 10 kết quả chỉ hỗ trợ vận hành, không chứng minh ý nghĩa thống kê hoặc khả năng thoát learning.'),
        sub('Bảng báo cáo tối thiểu'),
        table(['Ngày / campaign / Axx / format', 'Chi tiêu & funnel', 'Chất lượng & quyết định'], [
            ['Ghi ID và phiên bản ổn định; không đổi tên làm mất truy vết.', 'Impression, click ra ngoài, landing view, bắt đầu form, đăng ký Meta, đăng ký backend gán nguồn, CPA; tỷ lệ thiếu nguồn và chênh lệch.', 'eKYC cohort +7/+14 nếu đo được; lỗi; thay đổi đã làm; giữ/sửa/dừng; người phụ trách.'],
        ]),
    ])

    section('lich', '11 · Lịch, vai trò và các điểm cần chốt', [
        p('14 ngày là thời gian phân phối đề xuất, không tính chuẩn bị. Chưa ấn định ngày lịch vì tracking, quyền lợi và sản xuất chưa sẵn sàng. Ngày 1 chỉ bắt đầu sau checklist dưới đây.'),
        table(['Mốc', 'Việc chính', 'Đầu ra / vai trò'], [
            ['Chuẩn bị · khoảng 5–7 ngày làm việc', 'Xác nhận sản phẩm/ưu đãi, kiểm tra tracking, chốt 6 concept, sản xuất 12 asset; có thể kéo dài nếu kỹ thuật chưa đạt.', 'Marketing điều phối; Product xác nhận; kỹ thuật QA; nội dung/design sản xuất; người duyệt nội bộ rà thông điệp.'],
            ['Ngày 1–2', 'Bật pha 1; kiểm tra link, spend, source, event và đăng ký backend; chỉ sửa lỗi kỹ thuật khẩn cấp.', 'Media buyer + kỹ thuật; nhật ký QA hằng ngày.'],
            ['Ngày 3–7', 'Đối soát, dùng quy tắc giữ/sửa/dừng; review cuối pha sau khi tính trễ dữ liệu.', 'Marketing báo concept và nguyên nhân; quản lý chọn tối đa 3 concept đủ điều kiện.'],
            ['Ngày 8–14', 'Kiểm tra ảnh/video cho các concept chọn; giữ đích đăng ký. Không tự bật thêm thử One/landing.', 'Media buyer báo chi tiêu, chuyển đổi, mức không chắc chắn.'],
            ['Ngày 15–16', 'Đóng đối soát, báo số tiền thực dùng, kết quả và đề xuất bước tiếp; hoàn tất attribution trễ theo cửa sổ đã chọn.', 'Bản review cho lãnh đạo; không cam kết kết quả chưa có.'],
            ['Cohort +7/+14', 'Khi nối được dữ liệu, bổ sung eKYC/sử dụng/nạp tiền/giao dịch.', 'Data/Product; cập nhật quyết định chất lượng và kế hoạch giai đoạn sau.'],
        ]),
        table(['Vai trò', 'Chịu trách nhiệm', 'Người thực hiện'], [
            ['Chủ kế hoạch', 'Chốt brief, tổng hợp đề xuất, điều phối duyệt và review.', 'Đại diện marketing DSC — điền tên.'],
            ['Product / vận hành', 'Phí, quyền truy cập, tên sản phẩm, luồng sau đăng ký và điều kiện khách hàng.', 'Điền tên.'],
            ['Kỹ thuật / Data', 'Event, UTM, đối soát, thử nghiệm hợp lệ, bảo vệ dữ liệu.', 'Điền tên.'],
            ['Media buyer', 'Thiết lập thực tế, ngân sách, tệp, placement, kiểm tra chính sách hiện hành, log thay đổi.', 'Điền tên.'],
            ['Nội dung / Design / Video', 'Sản xuất theo brief, giữ rõ điều kiện và CTA, quản lý version.', 'Điền tên.'],
            ['Người duyệt nội bộ', 'Thông tin sản phẩm và thông điệp theo quy trình DSC; ngân sách.', 'Điền tên.'],
        ]),
        sub('Checklist trước phân phối'),
        bullets('☐ Chốt mức media 10/20/30 triệu, nguồn lực sản xuất, thuế/phí thanh toán và ngày bắt đầu.', '☐ Backend xác nhận trạng thái đăng ký; cùng cách tính với mốc Google; UTM/event hoạt động và được đối soát.', '☐ Link quảng cáo gán đúng nhóm quản lý để áp dụng mức phí; quyền lợi số tài khoản được xác nhận.', '☐ Quyền truy cập Demo/One và điều kiện eKYC rõ; tên DSC/HVS và link sản phẩm thống nhất.', '☐ A09/A10/A11 đủ bằng chứng và có cơ hội thử ngang nhau; không ngụ ý mở tài khoản mới được học công khai.', '☐ Nội dung, dữ liệu màn hình, CTA và điều kiện được duyệt; preview đầy đủ các placement.', '☐ Không có lời hứa 1:1, 24/7, thời gian mở, lợi nhuận hoặc quà chưa xác nhận.', '☐ Có người theo dõi spend/lỗi hằng ngày và quyền dừng trong hạn mức thử nghiệm.'),
    ])

    section('nguon', '12 · Nguồn, giả định và cách cập nhật', [
        p('Trạng thái bằng chứng: [S01–S10] nguồn DSC công khai; [S11] thông tin DSC cung cấp trong trao đổi; [S12–S13] dữ liệu đối thủ đã lưu; [S14–S15] tài liệu Meta. Funnel, điểm mạnh/yếu, lựa chọn creative, ngân sách và ngưỡng quyết định là đề xuất của người lập kế hoạch.'),
        *[dict(kind='source', code=code, title=title, url=url, detail=detail) for code,title,url,detail in SOURCES],
        sub('Quy ước sửa và đồng bộ'),
        p('Bản Word có văn bản và bảng chỉnh sửa trực tiếp. HTML và Word được xuất từ cùng dữ liệu tại thời điểm bàn giao. Sửa Word sau đó không tự cập nhật HTML; muốn đồng bộ, cập nhật nội dung nguồn rồi xuất lại hai bản. Không coi số tiền dự trù, số tài khoản minh họa hoặc ngưỡng vận hành là dữ liệu đã chạy.'),
        sub('Nhật ký phiên bản'),
        table(['Phiên bản', 'Nội dung', 'Trạng thái'], [['v1.0 · '+STAMP, 'Tổng hợp trao đổi, 8 mẫu đối thủ, 12 angle, ngân sách/đo lường và lịch đề xuất.', 'Bản làm việc để duyệt; chưa kích hoạt quảng cáo.']]),
    ])
    sections = revise(sections, ANGLE_DATA)
    return {'title': 'Kế hoạch Facebook Ads DSC', 'subtitle': 'Người trẻ F0 · Học, tập mô phỏng và trao đổi nhận định', 'date': STAMP, 'version': 'v1.2 · Cập nhật theo phản hồi', 'sections': sections}


def expand(block):
    """Expand rich cards into the exact same semantic blocks for both outputs."""
    kind = block['kind']
    if kind == 'angle':
        a = block['data']
        return [sub(a['id']+' · '+a['name']), p('Funnel: '+a['funnel']+' | Vai trò: '+a['phase']),
                table(['Trường brief', 'Nội dung đề xuất'], [[label,a[key]] for label,key in [
                    ('Rào cản / insight','insight'), ('Hook nháp','hook'), ('Bằng chứng DSC','proof'),
                    ('Ảnh đơn','image'), ('Video','video'), ('Carousel','carousel'),
                    ('Cầu nối mở tài khoản','bridge'), ('Điều kiện cần giữ','caveat'),
                    ('Tham chiếu đối thủ','reference'), ('Giả thuyết cần kiểm tra','hypothesis')]])]
    if kind == 'competitor':
        c = block['data']
        return [sub(c['id']+' · '+c['name']), p('Funnel: '+c['funnel']+' | Format: '+c['format']+' | Mốc tư liệu: '+c['date']),
                figure(PROJECT/c['image'], 'Tư liệu nội bộ · '+c['name']+' · ad ID '+c['ad']+'. Ảnh đại diện/storyboard không bao quát mọi biến thể.'),
                table(['Lát cắt', 'Nhận xét'], [[label,c[key]] for label,key in [
                    ('Hook','hook'), ('Cấu trúc','structure'), ('Bằng chứng','proof'), ('CTA và đích','cta'),
                    ('Điểm mạnh','strong'), ('Giới hạn','weak'), ('Ứng dụng cho DSC','apply')]]),
                link('Ad Library · '+c['ad']+' · có thể thay đổi theo thời gian', 'https://www.facebook.com/ads/library/?id='+c['ad'])]
    if kind == 'source':
        result = [sub(block['code']+' · '+block['title']),p(block['detail'])]
        if block['url']: result.append(link('Nguồn chính thức',block['url']))
        return result
    return [block]


def image_bytes(path):
    with Image.open(path) as im:
        im = im.convert('RGB')
        im.thumbnail((1400, 1600))
        buf = io.BytesIO()
        im.save(buf, format='JPEG', quality=85, optimize=True)
        return buf.getvalue()


CSS = """
.viz{display:block;padding:24px;background:#edf7f1;border:1px solid #c4ddce}.viz h3{margin:0 0 18px}.viz-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;width:100%}.viz-item{background:white;padding:18px;border-top:4px solid #1bbe72;position:relative}.viz-item strong,.viz-item span{display:block}.viz-item span{font-size:13px;margin-top:10px}.viz .bars{grid-template-columns:1fr}.viz-item i{display:block;height:14px;background:#1bbe72;margin-top:12px}.viz figcaption{margin-top:14px}.angle summary{cursor:pointer;padding:18px 8px;font-weight:700;background:var(--surface-alt)}.angle summary small{font-weight:400}.angle.card{margin:12px 0}.viz .flow .viz-item:not(:last-child):after{content:'→';position:absolute;right:-14px;top:35%;z-index:1;color:#1d4130}
html{scroll-behavior:smooth;scroll-padding-top:24px}
body{font-size:15px}button,input{font:inherit}button{cursor:pointer}
.shell{max-width:1500px;margin:auto;display:grid;grid-template-columns:238px minmax(0,1fr);gap:48px;padding:32px}
aside{position:sticky;top:24px;align-self:start;max-height:94vh;overflow:auto;border-right:1px solid var(--line);padding-right:20px}
.wordmark{font-size:29px;font-weight:700;letter-spacing:-1px;margin-bottom:6px}.wordmark span{color:var(--accent-text)}
.aside-label,.eyebrow{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.7px;color:var(--ink-muted)}
.mobile-toc{display:none}.mobile-toc summary{cursor:pointer;padding:10px 0;font-weight:600}.mobile-toc a{display:block;padding:8px 0;font-size:12px}
nav{margin-top:24px}nav a{display:block;text-decoration:none;font-size:12px;padding:9px 8px;border-bottom:1px solid var(--line);color:var(--ink)}
nav a:hover{background:var(--surface-alt)}main{min-width:0;max-width:1080px}.hero{background:#272d2b;color:white;padding:42px 40px;position:relative}
.hero .eyebrow{color:#8cffcc}.hero h1{font-size:46px;line-height:1.12;max-width:700px;margin:20px 0}.hero p{color:#d8dfdb;max-width:650px;font-size:17px}
.hero-meta{display:flex;gap:18px;flex-wrap:wrap;font-size:12px;color:#c2cbc6;border-top:1px solid #536058;padding-top:20px;margin-top:28px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--line);margin:24px 0 36px}.stat{padding:20px;border-right:1px solid var(--line)}.stat:last-child{border:0}.stat strong{display:block;font-size:29px;letter-spacing:-1px}.stat small{color:var(--ink-muted)}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}.toolbar button{background:var(--surface);border:1px solid var(--line);padding:8px 12px;color:var(--ink)}
.toolbar button.active{background:#2ad03d;color:#272d2b;border-color:#2ad03d;font-weight:700}.toolbar button:focus-visible{outline:2px solid var(--accent-text)}
.note{border-left:4px solid #1bbe72;background:var(--surface-alt);padding:18px 22px;margin:20px 0;font-size:14px}
p{margin:12px 0 16px}p,li,td,th{overflow-wrap:anywhere}li{margin:10px 0}h2{font-size:25px;line-height:1.3;margin-top:60px;scroll-margin-top:24px}h3{font-size:18px;margin-top:30px}
.table-wrap{overflow-x:auto;margin:18px 0 26px;border:1px solid var(--line)}table{min-width:500px}th{background:var(--surface-alt);font-size:12px;white-space:normal;text-transform:none}td,th{padding:13px 14px;line-height:1.55}tr:last-child td{border-bottom:0}
.card{border-top:2px solid var(--hairline);padding-top:0;margin:32px 0 46px}.card .table-wrap{margin-top:14px}.card td:first-child{width:24%;font-weight:600}.chip{display:inline-block;background:var(--chip);font-size:11px;padding:4px 8px;margin-right:6px}
figure{margin:20px 0;display:flex;flex-direction:column;align-items:flex-start;gap:10px}figure img{max-width:100%;height:auto;max-height:620px;object-fit:contain;background:#f3f4f4;border:1px solid var(--line)}figcaption{font-size:11px;color:var(--ink-muted);max-width:760px}
.slink{font-size:13px;overflow-wrap:anywhere}.foot{font-size:11px;margin-top:48px;padding:24px 0;border-top:1px solid var(--line);color:var(--ink-muted)}.hidden{display:none!important}
@media(max-width:980px){.shell{grid-template-columns:1fr;padding:20px;gap:16px}aside{position:relative;max-height:none;border:0;padding:0}nav{display:none}.mobile-toc{display:block}.aside-label{display:none}.hero{padding:28px}.hero h1{font-size:36px}.stats{grid-template-columns:repeat(2,1fr)}.stat{border-bottom:1px solid var(--line)}h2{font-size:23px}td,th{padding:10px}}
@media(max-width:480px){.shell{padding:12px}.hero{padding:24px 20px}.hero h1{font-size:31px}.stat{padding:14px}.stat strong{font-size:24px}}
@media print{@page{size:A4;margin:15mm}aside,.toolbar,.filter-count{display:none!important}.shell{display:block;padding:0}main{max-width:none}.hero{background:white!important;color:#272d2b!important;padding:0 0 20px}.hero p,.hero .eyebrow,.hero-meta{color:#272d2b!important}.hero h1{font-size:30px}.stats{margin:14px 0}.stat{padding:10px}.stat strong{font-size:23px}body{font-size:10pt;color:#272d2b;background:white}h2{break-before:page;font-size:19pt;margin-top:0}h3{break-after:avoid;font-size:12pt}p,li{orphans:3;widows:3}.table-wrap{overflow:visible}table{min-width:0;font-size:8.5pt}td,th{padding:6px}tr,figure{break-inside:avoid}thead{display:table-header-group}figure img{max-height:145mm}.note{font-size:9pt}.card{break-before:auto}.hidden{display:block!important}.foot{font-size:8pt}a{color:#1d4130}}
"""


def render_html(data, path):
    esc = html.escape

    def block_html(b):
        kind = b['kind']
        if kind == 'visual':
            items = ''.join('<div class="viz-item"><strong>'+esc(str(row[0]))+'</strong><span>'+esc(str(row[1]))+'</span>'+('<i style="width:'+str(row[2]/8*100)+'%"></i>' if b['mode']=='bars' else '')+'</div>' for row in b['items'])
            return '<figure class="viz"><h3>'+esc(b['title'])+'</h3><div class="viz-grid '+b['mode']+'">'+items+'</div><figcaption>'+esc(b['caption'])+'</figcaption></figure>'
        if kind in ('angle','competitor'):
            d = b['data']
            attrs = f' data-funnel="{esc(d["funnel"], quote=True)}"' if kind=='angle' else ''
            contents = ''.join(block_html(x) for x in expand(b))
            if kind == 'angle':
                return f'<details class="card {kind}" id="{d["id"]}"{attrs}><summary>{esc(d["id"]+" · "+d["name"])} <small>— {esc(d["phase"])} · mở brief</small></summary>'+contents+'</details>'
            return f'<article class="card {kind}" id="{d["id"]}"{attrs}>'+contents+'</article>'
        if kind == 'source': return ''.join(block_html(x) for x in expand(b))
        if kind == 'p': return '<p>'+esc(b['text'])+'</p>'
        if kind == 'note': return '<div class="note">'+esc(b['text'])+'</div>'
        if kind == 'sub': return '<h3>'+esc(b['text'])+'</h3>'
        if kind == 'list': return '<ul>'+''.join('<li>'+esc(s)+'</li>' for s in b['items'])+'</ul>'
        if kind == 'link': return '<p class="slink"><a href="'+esc(b['url'],quote=True)+'" target="_blank" rel="noopener">'+esc(b['label'])+'</a></p>'
        if kind == 'table':
            return '<div class="table-wrap"><table><thead><tr>'+''.join('<th scope="col">'+esc(str(s))+'</th>' for s in b['headers'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(s))+'</td>' for s in row)+'</tr>' for row in b['rows'])+'</tbody></table></div>'
        if kind == 'image':
            encoded = base64.b64encode(image_bytes(b['path'])).decode()
            return '<figure><img src="data:image/jpeg;base64,'+encoded+'" alt="'+esc(b['caption'],quote=True)+'"><figcaption>'+esc(b['caption'])+'</figcaption></figure>'
        raise ValueError(kind)

    font_rules=''
    for name,weight in [('Regular',400),('SemiBold',600),('Bold',700)]:
        font = base64.b64encode((ROOT/'fonts'/f'PlusJakartaSans-{name}.ttf').read_bytes()).decode()
        font_rules += f'@font-face{{font-family:"Plus Jakarta Sans";font-weight:{weight};font-style:normal;src:url(data:font/ttf;base64,{font}) format("truetype");font-display:swap}}'
    nav=''.join(f'<a href="#{s["id"]}">{esc(s["title"])}</a>' for s in data['sections'])
    sections=[]
    for s in data['sections']:
        filt=''
        if s['id']=='angles':
            filt='<div class="toolbar" aria-label="Lọc brief theo funnel">'+''.join(f'<button type="button" class="{"active" if f=="all" else ""}" data-filter="{f}" aria-pressed="{"true" if f=="all" else "false"}">{label}</button>' for f,label in [('all','Tất cả 12 angle'),('BOF','BOF thuần'),('MOF','Có MOF'),('TOF','Có TOF')])+'</div><p class="filter-count" aria-live="polite">Đang hiển thị 12/12 brief.</p>'
        sections.append(f'<section aria-labelledby="title-{s["id"]}"><h2 id="{s["id"]}"><span id="title-{s["id"]}">{esc(s["title"])}</span></h2>'+filt+''.join(block_html(b) for b in s['blocks'])+'</section>')
    script='''document.querySelectorAll('[data-filter]').forEach(btn=>btn.addEventListener('click',()=>{const f=btn.dataset.filter;let count=0;document.querySelectorAll('.angle').forEach(card=>{const v=card.dataset.funnel;const show=f==='all'||(f==='BOF'?v==='BOF':v.includes(f));card.classList.toggle('hidden',!show);if(show)count++});document.querySelectorAll('[data-filter]').forEach(x=>{const on=x===btn;x.classList.toggle('active',on);x.setAttribute('aria-pressed',String(on))});document.querySelector('.filter-count').textContent=`Đang hiển thị ${count}/12 brief.`}));'''
    document=f'''<!doctype html><html lang="vi" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(data['title'])}</title><style>{font_rules}{BASE_CSS}{CSS}</style></head><body>{BRAND_STRIP}<div class="shell"><aside><div class="wordmark">DSC<span> /</span></div><div class="aside-label">Facebook Ads · Working plan</div><div class="toolbar"><button type="button" onclick="window.print()">In / lưu PDF</button></div><nav aria-label="Mục lục">{nav}</nav><details class="mobile-toc"><summary>Mục lục kế hoạch</summary>{nav}</details></aside><main><header class="hero"><div class="eyebrow">Kế hoạch đề xuất · 2026</div><h1>{esc(data['title'])}</h1><p>{esc(data['subtitle'])}</p><div class="hero-meta"><span>{esc(data['version'])}</span><span>Lập ngày {STAMP}</span><span>Phục vụ duyệt và triển khai</span></div></header><div class="stats"><div class="stat"><strong>12</strong><small>angle có brief</small></div><div class="stat"><strong>8</strong><small>mẫu đối thủ minh họa</small></div><div class="stat"><strong>14 ngày</strong><small>thử nghiệm đề xuất</small></div><div class="stat"><strong>20 triệu</strong><small>media cơ sở · chưa duyệt</small></div></div>{''.join(sections)}<footer class="foot">DSC · {STAMP} · Bản đề xuất làm việc. Các giả định chưa phải kết quả đã chạy. HTML/Word đồng bộ tại thời điểm xuất.</footer></main></div><script>{script}</script></body></html>'''
    path.write_text(document,encoding='utf-8')


def render_docx(data,path):
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Mm(210); sec.page_height=Mm(297)
    sec.top_margin=Mm(18);sec.bottom_margin=Mm(18)
    sec.left_margin=Mm(18);sec.right_margin=Mm(18)
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10)
    normal.font.color.rgb=RGBColor.from_string('272D2B')
    normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.13
    for name,size in [('Title',30),('Subtitle',13),('Heading 1',18),('Heading 2',12)]:
        style=doc.styles[name];style.font.name='Arial';style.font.size=Pt(size)
        style.font.color.rgb=RGBColor.from_string('1D4130')
        if name.startswith('Heading'):
            style.paragraph_format.keep_with_next=True
            style.paragraph_format.space_before=Pt(12)
            style.paragraph_format.space_after=Pt(7)
    doc.styles['Heading 1'].paragraph_format.page_break_before=True
    for s in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
        rf=doc.styles[s].element.get_or_add_rPr()
        fonts=rf.find(qn('w:rFonts'))
        if fonts is not None:
            for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
                fonts.attrib.pop(qn('w:'+key),None)
    header=sec.header.paragraphs[0];header.text='DSC  /  FACEBOOK ADS · KẾ HOẠCH ĐỀ XUẤT'
    for run in header.runs:run.font.size=Pt(7);run.font.color.rgb=RGBColor.from_string('5B6260')
    footer=sec.footer.paragraphs[0];footer.text='v1.2 · '+STAMP+'   |   Bản làm việc, chưa phải số liệu đã chạy   |   '
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for run in footer.runs:run.font.size=Pt(7)
    doc.core_properties.title=data['title'];doc.core_properties.subject=data['subtitle'];doc.core_properties.author='DSC · Marketing'
    doc.add_paragraph('DSC / MARKETING',style='Subtitle')
    doc.add_paragraph(data['title'],style='Title')
    doc.add_paragraph(data['subtitle'],style='Subtitle')
    doc.add_paragraph(data['version']+'\nNgày lập: '+STAMP+'\nDùng cho duyệt và triển khai.')
    doc.add_paragraph('12 angle có brief  ·  8 mẫu đối thủ  ·  14 ngày thử đề xuất  ·  20 triệu media cơ sở')
    doc.add_paragraph('Bản Word chỉnh sửa được. Ngân sách và ngưỡng là đề xuất để DSC điều chỉnh; chưa phải cam kết hoặc kết quả đã chạy.')
    doc.add_paragraph('Mục lục',style='Heading 2')
    for s in data['sections']:doc.add_paragraph(s['title'])

    def hyperlink(par,label,url):
        el=OxmlElement('w:hyperlink');el.set(qn('r:id'),par.part.relate_to(url,RT.HYPERLINK,is_external=True))
        r=OxmlElement('w:r');pr=OxmlElement('w:rPr');col=OxmlElement('w:color');col.set(qn('w:val'),'1D4130');pr.append(col)
        underline=OxmlElement('w:u');underline.set(qn('w:val'),'single');pr.append(underline)
        r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);el.append(r);par._p.append(el)

    def shade(cell,color):
        el=OxmlElement('w:shd');el.set(qn('w:fill'),color);cell._tc.get_or_add_tcPr().append(el)

    def add_block(b):
        kind=b['kind']
        if kind=='visual':
            doc.add_paragraph(b['title'],style='Heading 2')
            add_block(table(['Bước / nhóm','Nội dung'], [row[:2] for row in b['items']]))
            doc.add_paragraph(b['caption'])
            return
        if kind in ('angle','competitor','source'):
            for index,item in enumerate(expand(b)):
                if kind=='competitor' and index==0:
                    par=doc.add_paragraph(item['text'],style='Heading 2')
                    par.paragraph_format.page_break_before=True
                elif kind in ('angle','competitor') and index==1:
                    par=doc.add_paragraph(item['text']);par.paragraph_format.keep_with_next=True
                else:add_block(item)
        elif kind=='p':doc.add_paragraph(b['text'])
        elif kind=='sub':doc.add_paragraph(b['text'],style='Heading 2')
        elif kind=='note':
            par=doc.add_paragraph(b['text']);pr=par._p.get_or_add_pPr();sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EAFFF4');pr.append(sh)
            for run in par.runs:run.font.size=Pt(8.5)
        elif kind=='list':
            for item in b['items']:doc.add_paragraph(item,style='List Bullet')
        elif kind=='link':hyperlink(doc.add_paragraph(),b['label'],b['url'])
        elif kind=='image':
            raw=image_bytes(b['path'])
            with Image.open(io.BytesIO(raw)) as im:w,h=im.size
            maxw,maxh=160,93
            width=min(maxw,maxh*w/h)
            par=doc.add_paragraph();par.paragraph_format.keep_with_next=True
            par.add_run().add_picture(io.BytesIO(raw),width=Mm(width))
            par=doc.add_paragraph(b['caption']);par.paragraph_format.space_after=Pt(7)
            for r in par.runs:r.font.size=Pt(7);r.font.color.rgb=RGBColor.from_string('5B6260')
        elif kind=='table':
            t=doc.add_table(rows=1,cols=len(b['headers']));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
            total=174
            weights={2:[.27,.73],3:[.22,.39,.39],4:[.22,.26,.26,.26]}[len(b['headers'])]
            for col,weight in zip(t.columns,weights):col.width=Mm(total*weight)
            repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
            for i,values in enumerate([b['headers']]+b['rows']):
                row=t.rows[0] if i==0 else t.add_row()
                cant=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant)
                for j,(cell,value) in enumerate(zip(row.cells,values)):
                    cell.width=Mm(total*weights[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
                    cell.text=str(value)
                    for par in cell.paragraphs:
                        par.paragraph_format.space_after=Pt(4);par.paragraph_format.space_before=Pt(3)
                        for run in par.runs:
                            run.font.size=Pt(9);run.bold=i==0
                    if i==0:shade(cell,'E7EDEA')
                    elif i%2:shade(cell,'F5F6F5')
            doc.add_paragraph().paragraph_format.space_after=Pt(2)
        else:raise ValueError(kind)

    for s in data['sections']:
        doc.add_paragraph(s['title'],style='Heading 1')
        for block in s['blocks']:add_block(block)
    doc.save(path)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    data=build_content()
    for a in ANGLE_DATA:
        assert len(a['id'])==3
    assert len(ANGLE_DATA)==12 and len(COMPETITORS)==8
    for c in COMPETITORS:
        assert (PROJECT/c['image']).is_file(), c['image']
        if c['date']=='22/11/2026':source_ad(c['ad'])
    (OUT/'plan_content.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    render_html(data,OUT/(STEM+'.html'))
    render_docx(data,OUT/(STEM+'.docx'))
    for suffix in ['html','docx']:
        target=OUT/(STEM+'.'+suffix)
        print(str(target.relative_to(ROOT)),target.stat().st_size,'bytes')


if __name__=='__main__':main()
