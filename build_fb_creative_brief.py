"""Build a portable creative brief with frozen competitor references."""
from pathlib import Path
import json
import shutil
from zipfile import ZipFile, ZIP_DEFLATED
from fb_creative_direction import CREATIVES, JOURNEY

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'projects/chung-khoan/ke-hoach-facebook-ads'
PROJECT = OUT.parent
REF_NOTES = {
    'C02': ('LPS · đóng gói ba lợi ích', 'Học bố cục điện thoại + ba thẻ và cách lần lượt phóng to từng quyền lợi. Storyboard có mốc 1,4–4,1s để thấy bố cục; 8,2–9,6s nhấn thẻ học–hành; khoảng 11s trở đi có CTA. DSC vào vấn đề ngay từ frame đầu, không giữ đoạn mở trống. Không dùng chữ tặng quà, margin, cổ phiếu hay màu vàng của mẫu.'),
    'C04': ('KBSV · gọi đúng thế hệ nhà đầu tư mới', 'Học thứ bậc headline gọi đối tượng → nhân vật trẻ → các thẻ lợi ích → CTA. Bản DSC dùng tình huống ngập ngừng/bỏ đó để tạo đồng cảm, không chỉ đặt người trẻ vào ảnh. Không dùng tên KB Bestie, người mẫu, mức phí/lãi vay hoặc bố cục y hệt.'),
    'C07': ('HDS · một câu hỏi F0 cụ thể', 'Học cách hỏi đúng điều người mới thắc mắc, chữ lớn và hình minh họa tình huống. Storyboard lưu có câu hỏi vốn ở khoảng 4,8s, cảnh hiểu lầm ở 9,6s; DSC đưa câu hỏi lên ngay 0–2s, rút còn một vấn đề và có CTA mở tài khoản. Mẫu HDS kêu gọi theo dõi, không mặc định đó là video mở tài khoản.'),
    'C03': ('Shinhan · hierarchy thông tin chi phí', 'Học headline ưu thế, thông tin phụ và CTA có thứ tự rõ. A02 chỉ dùng hai cột phân biệt loại phí, không sao chép 0%, trọn đời, tư vấn 1:1, hạn mức hoặc ưu đãi trong ảnh.'),
}


def main():
    refs_dir = OUT/'creative_refs'
    refs_dir.mkdir(exist_ok=True)
    data=json.loads((OUT/'plan_content.json').read_text(encoding='utf-8'))
    competitors={b['data']['id']:b['data'] for s in data['sections'] for b in s['blocks'] if b['kind']=='competitor'}
    ref_blocks=[]
    manifest=[]
    for cid,(title,note) in REF_NOTES.items():
        c=competitors[cid]
        source=PROJECT/c['image']
        image_name=cid+('_storyboard.jpg' if source.name=='storyboard.jpg' else '_image.jpg')
        shutil.copy2(source, refs_dir/image_name)
        files=[image_name]
        video=source.parent/'video.mp4'
        video_link=''
        if source.name=='storyboard.jpg' and video.exists():
            video_name=cid+'_video.mp4'
            shutil.copy2(video, refs_dir/video_name)
            files.append(video_name)
            video_link=f' · [Video gốc đã lưu](creative_refs/{video_name})'
        library='https://www.facebook.com/ads/library/?id='+c['ad']
        ref_blocks.append(f'''### {cid} — {title}

![{cid} — reference nội bộ](creative_refs/{image_name})

[Mở ảnh/storyboard](creative_refs/{image_name}){video_link} · [Ad Library gốc]({library})

**Học gì / đổi gì cho DSC:** {note}

Nguồn: {c['name']} · ad ID `{c['ad']}` · tư liệu {c['date']}. Dùng bản lưu để quan sát hình ảnh; link live có thể thay đổi. Đây là ref về cách truyền đạt, không phải bằng chứng hiệu quả.
''')
        manifest.append(dict(id=cid, source_image=str(source.relative_to(ROOT)).replace('\\','/'), ad_library=library, files=files, use=note))
    (refs_dir/'references.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

    intro='''# DSC — Brief creative demo cho quản lý

Phiên bản 1.2 · 02/12/2026 · Học / Tập mô phỏng / Trao đổi nhận định.

## 1. Nhiệm vụ và thông điệp

Tạo demo quảng cáo cho người trẻ F0 để quản lý hình dung ý tưởng. Chọn cách nói khiến người xem thấy đúng băn khoăn của mình trước, rồi mới đưa lợi ích DSC. Đây là bản trình ý tưởng, chưa duyệt chạy.

**Trục giá trị: Học kiến thức → tập bằng tiền mô phỏng → trao đổi nhận định qua DSC Forum/Zalo.** Ba nhu cầu bổ trợ nhau, không phải ba bước bắt buộc. **DSC One là trading app mới của DSC**, vẫn có vai trò giao dịch khi đủ điều kiện nhưng không thay thế lợi ích trao đổi trong bộ ba này.

**CTA chung: Mở tài khoản chứng khoán DSC.** Không dùng “tham gia nhóm” hoặc “học miễn phí” để đưa khách vào form mở tài khoản mà thiếu giải thích. Không nói phải mở DSC mới được học/đọc kênh nếu nội dung công khai.

### Đầu ra

| Đầu ra | Số lượng | Quy cách |
|---|---:|---|
| Ảnh key visual | 6 | Mỗi A06/A11/A04/A05/A01/A02 một ảnh, 1080×1350 |
| Video demo | 2 | A06 và A04, khoảng 24s, 1080×1920, MP4 H.264 |
| Storyboard 4 khung có thời gian | 6 | Mỗi concept một board; A06/A04 trùng cảnh video |
| Contact sheet | 1 | Sáu ảnh theo G1/G2/G3, mã concept ngoài artwork |
| Handoff | 1 MD | File, prompt, nguồn tài nguyên, placeholder và điểm cần xác nhận |

Duyệt style A06/A04 trước rồi làm bộ còn lại. Không tự tăng số asset để thử mọi hook. Video chưa tạo được thì giao board và ghi rõ thiếu video. Gói chạy thật sau duyệt là 6 ảnh + 6 video; gói demo lần này chỉ có 2 video.

## 2. Người xem và cách giữ sự chú ý

Người trẻ khoảng 22–35 tại Việt Nam, mới tìm hiểu đầu tư/chưa có tài khoản DSC. Họ đang cân nhắc bắt đầu nhưng vướng “không biết học ở đâu”, “chưa biết đặt lệnh”, “không biết trao đổi nhận định ở đâu”, hoặc “mở xong để làm gì”. Tuổi là đề xuất creative, không phải toàn bộ F0.

**Quy tắc 0–3 giây:** đưa tình huống và headline lên ngay frame đầu. Không mở bằng logo, cảnh app trôi hoặc lời giới thiệu công ty. Không dùng lợi nhuận, mất tiền hay câu chuyện có lãi giả để giật chú ý.

- Một câu hỏi đúng tình huống + một chi tiết hình ảnh dễ nhận: ngón tay dừng trước nút mua, câu hỏi gõ rồi xóa, màn hình đăng ký thành công đứng im.
- 3–8s đã phải có lời giải đầu tiên. Mỗi cảnh một ý; bản không bật tiếng vẫn hiểu.
- Chữ lớn, tương phản; cảnh chat chỉ có nội dung ngắn trung tính, không khuyến nghị mã/giá, không dựng testimonial.
- Chỉ dùng **hook chính** trong bộ demo. Hook dự phòng ở mỗi concept là lựa chọn khi duyệt chưa đạt, không tự dựng thêm biến thể.
- Đây là giả thuyết tăng khả năng dừng xem. Hiệu quả phải xác nhận bằng đăng ký khi chạy test, không coi giật chú ý là chuyển đổi.

## 3. Bằng chứng và giới hạn sản phẩm

| Thành phần | Được thể hiện | Cần lưu ý |
|---|---|---|
| Khóa tân thủ | Học nền tảng qua livestream công khai | Không hứa thư viện course hoàn chỉnh hoặc độc quyền sau mở |
| Demo | Tập thao tác bằng tiền mô phỏng | Nhãn “Tiền mô phỏng” rõ; không lẫn với tài khoản thật |
| DSC Forum + Zalo | Có kênh trao đổi nhận định, theo DSC xác nhận | Chưa có link Zalo chính thức trong brief. Không tự tạo link/QR, số người, badge chuyên gia, tín hiệu mua bán hoặc hứa phản hồi 1:1/24/7 |
| DSC One | Trading app mới của DSC | Không đưa vào thẻ lợi ích thứ ba thay Forum/Zalo; không cần xuất hiện ở demo A06/A05 |
| Đăng ký / phí | Luồng mẫu; phân biệt phí mở và giao dịch | Đăng ký chưa đồng nghĩa eKYC. Không thêm mức phí/ưu đãi chưa chốt |

Nếu chưa có screenshot thật, dùng panel trung tính có nhãn **“Giao diện minh họa”**. Với Forum/Zalo, có thể dùng hai biểu tượng kênh đơn giản và một luồng chủ đề “Trao đổi về thị trường”; không dựng chat giả như bằng chứng người dùng thật. Nội dung trao đổi không được biến thành lời hứa chọn cổ phiếu giúp khách.

## 4. Reference nhìn trực tiếp

Ảnh và video đã đóng kèm trong `creative_refs/`. Khi giao cho AI khác, gửi cả brief và thư mục này hoặc file ZIP, vì chỉ gửi Markdown sẽ thiếu ảnh local. Mỗi concept bên dưới có ref ưu tiên và chỉ dẫn áp dụng.

Chỉ học cách tổ chức thông tin, nhịp dựng và cách gọi người xem. Dùng thiết kế/nhân vật nguyên bản của DSC; không đưa ảnh/video/logo đối thủ vào creative đầu ra. Các ưu đãi trong reference là nội dung đối thủ ở thời điểm lưu, không phải quyền lợi DSC.

'''
    styling='''
## 5. Hệ thiết kế DSC

- Gunmetal `#272D2B`, Pine Teal `#1D4130`, Lime `#2AD03D`, Emerald `#1BBE72`, Mint `#8CFFCC`, trắng `#FFFFFF`.
- Nền sáng, khối phẳng, đường kẻ rõ; xanh nhấn lợi ích/CTA. Chữ trên nền xanh dùng Gunmetal; không gradient hoặc bóng đổ nặng.
- Plus Jakarta Sans nếu có; tiếng Việt đúng dấu. Nếu model vẽ chữ kém, sinh hình rồi dàn text bằng công cụ layout.
- Một headline lớn, một lời giải ngắn, CTA rõ. Thông tin điều kiện đặt gần lợi ích liên quan; bản trình có nhãn “DEMO Ý TƯỞNG · CHƯA DUYỆT CHẠY”.
- Nhân vật minh họa người Việt trẻ trong bối cảnh bàn học/làm việc tối giản, biểu cảm tự nhiên. Không cần stock trader trước màn hình dày đặc biểu đồ.
- Video dùng chung typography, nhịp motion và CTA; chuyển cảnh phục vụ câu chuyện, không dùng hiệu ứng nhiều để che thiếu ý tưởng. Chừa vùng an toàn cho giao diện nền tảng.
- Logo DSC lấy từ asset được cấp; thiếu thì dùng wordmark placeholder trung tính và ghi trong handoff. Không tự thiết kế logo mới.
- Nhạc/voice nếu có phải có quyền sử dụng. Demo có thể chỉ dùng motion + chữ, không cần voice.

## 6. Sáu concept để dựng demo

G1: bộ lợi ích A06 so với học–tập A11. G2: gỡ ngại A04 so với có việc tiếp nối A05. G3: thủ tục A01 so với chi phí A02. Giữ chất lượng hình và CTA ngang nhau, không làm đối chứng sơ sài.

'''
    beats={
        'A06': [
            ('0–3s', 'Ba câu hỏi bật lên quanh nhân vật: Học ở đâu? / Tập thế nào? / Trao đổi với ai? Khuôn mặt đang ngơ, không hoảng sợ.', 'Mới vào chứng khoán, cái gì cũng phải tự mò?'),
            ('3–11s', 'Thẻ khóa học rồi thẻ Demo lật mở; mỗi thẻ có một minh họa cụ thể, không chỉ logo.', 'Học kiến thức nền tảng. Tập bằng tiền mô phỏng.'),
            ('11–20s', 'Thẻ DSC Forum + Zalo xuất hiện với chủ đề trao đổi minh họa; ba câu hỏi đầu chuyển thành ba lợi ích.', 'Có nơi học. Có chỗ tập. Có kênh trao đổi.'),
            ('20–24s', 'Giữ bộ ba trong khung, CTA tài khoản nổi bật, điều kiện dễ đọc.', 'Mở tài khoản chứng khoán DSC'),
        ],
        'A04': [
            ('0–3s', 'Nhân vật gõ câu hỏi rồi xóa. Chữ Để mai tìm hiểu… lặp lại thành ba dòng, dừng hình ở dòng cuối.', 'Muốn bắt đầu. Ngại nhất là không biết bắt đầu.'),
            ('3–11s', 'Xóa phần rối, giữ một bước đăng ký; checklist ngắn trên màn hình mẫu.', 'Bắt đầu từ một bước rõ ràng.'),
            ('11–20s', 'Lộ trình đăng ký → làm quen; ba điểm tựa học / tập / trao đổi hiện cạnh nhân vật. Xác thực và giao dịch là bước tiếp theo theo điều kiện.', 'Tài khoản đầu tiên, làm quen từng bước với DSC.'),
            ('20–24s', 'CTA trong cùng style G1, không hứa tốc độ mở.', 'Mở tài khoản chứng khoán DSC'),
        ],
    }
    concept_blocks=[]
    for c in CREATIVES:
        cid=c['id']
        block=f'''### {c['group']} / {cid} — {c['name']}

**Hook chính:** “{c['hook']}”

**Lời giải / subline:** {c['support']}

**Khách / funnel:** {c['audience']}.

**Ảnh 4:5:** {c['image']}

**Video / motion:** {c['video']}

**Ref ưu tiên:** {', '.join('['+r+'](#'+r.lower()+'-ref)' for r in c['refs'])}. Xem ảnh và ghi chú mục 4; A06 học thẻ lợi ích C02, A04 học nhân vật/đối tượng C04, A11/A01 học câu hỏi cụ thể C07, A02 học hierarchy C03.

**Hook dự phòng khi cần duyệt lại:** “{c['alt']}”

'''
        if cid in beats:
            block+='| Thời gian | Hình ảnh / nhịp dựng | Chữ chính |\n|---|---|---|\n'
            block+='\n'.join('| '+' | '.join(row)+' |' for row in beats[cid])+'\n\n**Đầu ra: ảnh + storyboard + video demo.**\n\n'
        else:
            block+=f"**Storyboard 4 khung:** 0–3s hook; 3–8s tình huống; 8–20s bằng chứng theo mô tả video; 20–24s CTA mở tài khoản DSC.\n\n**Đầu ra: ảnh + storyboard; chưa cần dựng video hoàn chỉnh.**\n\n"
        block+='CTA ảnh/video: **Mở tài khoản DSC**; chữ gần CTA hoặc trong lời thoại phải rõ đây là tài khoản chứng khoán.\n\n'
        concept_blocks.append(block)
    ending='''## 7. Điều kiện riêng của A06/A05: lời hứa phải tiếp nối được

- Forum/Zalo là kênh trao đổi nhận định, không hứa môi giới riêng hay ai đó bảo đảm quyết định đúng.
- A06 nhấn “có những gì để bắt đầu”; A05 nhấn “mở xong có việc gì làm tiếp”. Không dựng hai ảnh như cùng một headline đổi tên.
- Trước chạy thật cần link Forum/Zalo chính thức, cách tham gia, phạm vi nội dung và hướng dẫn sau đăng ký đúng như quảng cáo.
- Nội dung công khai vẫn là công khai: không tạo khóa giả buộc mở tài khoản. Nếu hỏi tại sao cần mở DSC, giải thích đúng việc đăng ký tài khoản và trải nghiệm hệ sinh thái theo điều kiện thực tế; không tự gắn quyền lợi độc quyền.

## 8. Bàn giao và gắn demo vào kế hoạch

Đặt tên theo mã, ví dụ `DSC_DEMO_G1_A06_IMG_V01.png`, `DSC_DEMO_G1_A06_VID_9x16_V01.mp4`, `DSC_DEMO_G2_A04_BOARD_V01.png`. Giao file xuất, file dựng/layer nếu có, prompt và danh sách tài nguyên.

Đặt demo trong thư mục `demo/` cạnh HTML. Bản kế hoạch đã có hai ô mỗi concept: `demo-A06-image`, `demo-A06-video`, tương tự A11/A04/A05/A01/A02. Khi tích hợp thay nội dung ô bằng `img` hoặc `video controls` với đường dẫn tương đối; nếu dùng board thì ghi rõ “Storyboard”. Cập nhật hàm `concept_cards()` trong `build_fb_plan_summary.py` để xuất lại không mất media.

Chưa có link Zalo/screenshot/logo thật thì ghi vào handoff, dùng placeholder minh bạch; không tự bịa. Agent demo không cần bật quảng cáo hoặc thu dữ liệu.

## 9. Tiêu chí duyệt nhanh

1. Frame đầu có tình huống khiến F0 nhận ra mình, không chỉ câu giới thiệu sản phẩm?
2. Trong 8s đã thấy một lời giải cụ thể và biết DSC liên quan thế nào?
3. A06/A05 thể hiện rõ Học / Tập mô phỏng / Trao đổi trên DSC Forum + Zalo, không thay bằng app giao dịch?
4. Không bật tiếng vẫn hiểu, không nhầm tiền mô phỏng với tiền thật, biết CTA là mở tài khoản?
5. Sáu concept khác nhau về lý do thuyết phục và đủ nhất quán để so sánh? Quyết định hiệu quả cuối cùng vẫn dựa trên test media.

[Kế hoạch rút gọn](DSC_Facebook_Ads_Plan_Summary.html) · [Kế hoạch đầy đủ](DSC_Facebook_Ads_Plan.html)
'''
    for cid in REF_NOTES:
        idx=list(REF_NOTES).index(cid)
        ref_blocks[idx]=f'<a id="{cid.lower()}-ref"></a>\n\n'+ref_blocks[idx]
    brief=intro+'\n'.join(ref_blocks)+styling+''.join(concept_blocks)+ending
    brief_path=OUT/'DSC_Creative_Demo_Brief.md'
    brief_path.write_text(brief,encoding='utf-8')
    zip_path=OUT/'DSC_Creative_Demo_Brief_With_Refs.zip'
    with ZipFile(zip_path,'w',ZIP_DEFLATED) as bundle:
        bundle.write(brief_path,brief_path.name)
        for name in ['DSC_Facebook_Ads_Plan_Summary.html','DSC_Facebook_Ads_Plan.html']:
            bundle.write(OUT/name,name)
        for ref in sorted(refs_dir.iterdir()):
            if ref.is_file(): bundle.write(ref,'creative_refs/'+ref.name)
    print('Created brief, 4 visual references, 2 reference videos and ZIP:',zip_path.stat().st_size,'bytes')


if __name__ == '__main__': main()
