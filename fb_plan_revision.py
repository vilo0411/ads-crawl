"""Editorial revision: grouped F0 creative, production handoff and visual plan."""
from fb_creative_direction import CREATIVES, JOURNEY

GROUPS = [
    ('G1', 'Bộ khởi đầu cho F0', 'C02 · gói quyền lợi', ['A06', 'A09', 'A10', 'A11'], 'A06, A11 chạy trước; A09, A10 tách lợi ích ở vòng sau.'),
    ('G2', 'Người trẻ bắt đầu cùng DSC', 'C04 · nhận diện người mới', ['A04', 'A05', 'A12'], 'A04, A05 chạy trước; A12 chờ xác nhận hỗ trợ.'),
    ('G3', 'Rõ thủ tục, rõ chi phí', 'Nhóm đối chứng', ['A01', 'A02'], 'A01, A02 chạy trước để so với hai hướng ưu tiên.'),
    ('G4', 'Khám phá và nuôi dưỡng', 'Vòng sau', ['A07', 'A08', 'A13'], 'Chưa phân bổ media đợt đầu.'),
]


def revise(sections, angles):
    def p(t): return dict(kind='p', text=t)
    def sub(t): return dict(kind='sub', text=t)
    def table(h, r): return dict(kind='table', headers=h, rows=r)
    def visual(title, items, mode='flow', caption='Sơ đồ đề xuất; không phải số liệu đã chạy.'):
        return dict(kind='visual', title=title, items=items, mode=mode, caption=caption)
    by_id = {s['id']: s for s in sections}
    amap = {a['id']: a for a in angles}
    hooks = {
        'A04': ('Tài khoản đầu tiên, bắt đầu từng bước', 'Mới tìm hiểu đầu tư? Bắt đầu với một tài khoản và từng bước làm quen.'),
        'A05': ('Mở tài khoản rồi, bắt đầu ở đâu?', 'Tài khoản đầu tiên: biết học gì, thử gì và làm gì tiếp theo.'),
        'A06': ('Bộ khởi đầu: học · tập · tìm hiểu', 'Mới vào chứng khoán? Có nơi học, nơi tập và công cụ tìm hiểu.'),
    }
    for a in angles:
        a['phase'] = 'Đợt 1' if a['id'] in ['A06','A11','A04','A05','A01','A02'] else ('Vòng sau' if a['id'] not in ['A12'] else 'Chờ xác nhận')
        if a['id'] in hooks: a['name'], a['hook'] = hooks[a['id']]
    amap['A04']['reference'] = 'C04, C07'
    amap['A05']['reference'] = 'C04, C02'
    amap['A06']['hypothesis'] = 'Bộ ba lợi ích dễ hiểu có tạo đăng ký tốt hơn học–hành A11 và nhóm đối chứng G3 không?'
    amap['A04']['hypothesis'] = 'Thông điệp tài khoản đầu tiên có giảm ngại bắt đầu ở người trẻ F0 không? So với A05 và G3 bằng CPA đăng ký.'
    amap['A05']['hypothesis'] = 'Biết rõ việc làm tiếp sau đăng ký có tạo động lực mở tài khoản hơn thông điệp từng bước A04 không?'
    for c in CREATIVES:
        a = amap[c['id']]
        a.update(name=c['name'], hook=c['hook'], image=c['image'], video=c['video'], reference=', '.join(c['refs']))
    for aid in ['A06', 'A05']:
        amap[aid]['proof'] = 'Khóa tân thủ, Demo tiền mô phỏng, DSC Forum và kênh Zalo trao đổi nhận định theo xác nhận DSC [S03, S11, S10]. Chốt link và hình kênh thật trước chạy; không dựng lời khuyên mua bán.'
        amap[aid]['caveat'] = 'Không hứa phản hồi 1:1/24/7 hoặc tín hiệu mua bán. Không gọi cộng đồng là độc quyền sau mở tài khoản nếu kênh công khai. Link Zalo chính thức và điều kiện tham gia cần DSC xác nhận; không tự tạo link.'
        amap[aid]['bridge'] = 'Mời mở tài khoản DSC với hướng dẫn tiếp nối học, tập mô phỏng và tham gia trao đổi nhận định; nói rõ đăng ký tài khoản, không dùng CTA tham gia nhóm để che đích mở tài khoản.'
        amap[aid]['carousel'] = '4 thẻ: học kiến thức / tập mô phỏng / trao đổi qua DSC Forum + Zalo / CTA mở tài khoản và điều kiện truy cập.'
    by_id['san-pham']['blocks'].insert(0, p('Trục nội dung F0 theo cập nhật của DSC: '+JOURNEY+'. DSC One là trading app mới của DSC, không phải lợi ích thứ ba của bộ ba này. DSC xác nhận có Forum và Zalo trao đổi nhận định; link Zalo cụ thể và điều kiện tham gia cần chốt, không suy diễn có tư vấn cá nhân.'))

    by_id['tom-tat']['blocks'].insert(1, visual('Hai hướng ưu tiên → một hành động', [
        ['C02 → G1', 'Bộ khởi đầu: học · tập mô phỏng · trao đổi nhận định qua DSC Forum/Zalo'],
        ['C04 → G2', 'Người trẻ: bắt đầu từng bước, biết làm gì tiếp'],
        ['CTA chung', 'Mở tài khoản chứng khoán DSC'],
    ]))
    for b in by_id['tom-tat']['blocks']:
        if b['kind'] == 'table':
            for row in b['rows']:
                if row[0] == 'Concept đợt 1': row[1] = 'G1: A06/A11; G2: A04/A05; G3 đối chứng: A01/A02. Mỗi nhóm hai concept, mỗi concept 2 triệu ở pha 1.'
    by_id['boi-canh']['blocks'].insert(0, p('Ưu tiên theo phản hồi 02/12: người dùng trẻ, nhà đầu tư F0. Đề xuất brief hình ảnh/giọng nói cho người trưởng thành trẻ khoảng 22–35 tuổi; đây là giả định sáng tạo để thử, chưa phải cấu hình tuổi đã chốt. Dùng tình huống đời thường, từ ngữ dễ hiểu, không mặc định F0 ít vốn.'))
    by_id['doi-thu' if 'doi-thu' in by_id else 'angles']['blocks'].insert(0, p('Ưu tiên tham chiếu C02 và C04 theo lựa chọn của DSC: học cách đóng gói quyền lợi và nói đúng người mới; dùng lợi ích DSC thật, thiết kế nguyên bản. Sự phù hợp này là giả thuyết, chưa chứng minh hiệu quả quảng cáo.'))

    grouped = [p('12 angle được gom theo câu hỏi cần test. G1 và G2 là hai hướng ưu tiên từ C02/C04; G3 làm đối chứng; G4 để vòng sau. Giữ nguyên mã cũ để truy vết, không đánh lại số sau khi bỏ angle chọn số tài khoản.'),
        visual('Bản đồ creative · 4 nhóm', [[g[0]+' · '+g[1], g[2]+' | '+', '.join(g[3])] for g in GROUPS], 'cards')]
    for gid, title, ref, ids, role in GROUPS:
        grouped.extend([sub(gid+' · '+title), p(ref+' — '+role), table(['Mã / angle', 'Hook đề xuất', 'Vai trò'], [[aid+' · '+amap[aid]['name'], amap[aid]['hook'], amap[aid]['phase']] for aid in ids])])
        grouped.extend(dict(kind='angle', data=amap[aid]) for aid in ids)
    by_id['angles']['title'] = '05 · Bản đồ 4 nhóm creative và 12 brief'
    by_id['angles']['blocks'] = grouped

    specs = [[c['group']+' · '+c['id'], 'Motion tình huống + bằng chứng · 24s', '0–3s: '+c['hook']+'; 3–20s: '+c['video']+'; 20–24s: CTA mở tài khoản DSC.', c['image']] for c in CREATIVES]
    old = by_id['creative']['blocks']
    standards = old[next(i for i,b in enumerate(old) if b.get('text') == 'Quy chuẩn sản xuất đề xuất'):]
    by_id['creative']['blocks'] = [
        p('Đề xuất sản xuất để giao agent khác: 6 video motion 24 giây và 6 ảnh đối ứng. Cùng hệ chữ, nhịp dựng, phụ đề, CTA; dùng nhân vật minh họa người trẻ và màn hình DSC thật. Chưa sản xuất media trong lần chỉnh kế hoạch này.'),
        visual('Lộ trình test · tổng media 20 triệu', [['Pha 1 · ngày 1–7', '12 triệu · 6 video · 2 triệu/concept'], ['Đọc kết quả', 'CPA đăng ký backend + lỗi funnel + mức đủ dữ liệu'], ['Pha 2 · ngày 8–14', 'Tối đa 8 triệu · tối đa 3 concept · ảnh so với video']]),
        table(['Câu hỏi test', 'Cặp so sánh', 'Giữ cố định / cách đọc'], [
            ['G1 · Bộ quyền lợi hay học–hành?', 'A06 vs A11', 'Cùng motion 24s, tệp, CTA, đích và ngân sách.'],
            ['G2 · Bớt ngại hay biết bước tiếp?', 'A04 vs A05', 'Cùng style người trẻ; thay lời hứa chính và bằng chứng tương ứng.'],
            ['G3 · Thủ tục hay chi phí?', 'A01 vs A02', 'Đối chứng cho hai hướng ưu tiên. Chưa xác nhận phí: hoãn A02, không dùng thông điệp chưa đúng.'],
            ['Giữa nhóm · hướng nào đáng phát triển?', 'G1 vs G2 vs G3', 'Mỗi nhóm 4 triệu. CPA nhóm = tổng spend / tổng đăng ký hợp lệ; xem thêm từng concept để tránh trung bình che lệch phân phối.'],
            ['Pha 2 · format nào phù hợp?', 'Ảnh vs video của cùng concept', 'Tối đa 3 concept đủ dữ liệu; không ép mỗi nhóm một suất. Cùng lợi ích và đích; ưu tiên split test nếu khả dụng.'],
        ]),
        sub('Đề xuất format cụ thể · brief bàn giao sản xuất'),
        table(['Concept', 'Format chính', 'Storyboard / nội dung', 'Ảnh đối ứng'], specs),
        p('Xuất video 1080×1920 (9:16) và bản chuyển khung 1080×1350 (4:5); ảnh 1080×1350. Bản chuyển khung không tính là concept mới. Carousel 4 thẻ là format vòng sau cho A06/A05, chưa nằm trong 12 asset cơ sở. Nếu thử UGC người nói ở vòng sau, tách thành phép thử format riêng.'),
        sub('Đầu vào và đầu ra cho agent sản xuất'),
        p('Bàn giao mã G/A, hook, storyboard ở trên, brief chi tiết mục 05, bộ nhận diện DSC, ảnh/quay màn hình sản phẩm và xác nhận quyền truy cập. Agent trả 6 storyboard, 6 video, 6 ảnh, bản chuyển khung, file dựng và danh sách nguồn tài nguyên; không tự thêm quà, ưu đãi hay lời hứa hỗ trợ. Ưu tiên duyệt storyboard A06 và A04 làm mẫu cho hai hướng trước khi triển khai cả bộ.'),
        p('Pha 1 là sàng lọc định hướng sáng tạo: thay angle và bằng chứng đi kèm, không phải thí nghiệm cô lập một câu chữ. Cùng nhóm broad có thể chồng lấn. Nếu sản phẩm chưa đủ bằng chứng, dời concept liên quan và ghi rõ ma trận thực chạy; không tự chuyển tiền sang hướng khác rồi coi là so sánh ngang.'),
    ] + standards
    by_id['ngan-sach']['blocks'].insert(0, visual('Pha 1 · ngân sách ngang nhau theo nhóm', [['G1 · bộ khởi đầu', '4 triệu', 4], ['G2 · người trẻ', '4 triệu', 4], ['G3 · đối chứng', '4 triệu', 4], ['Pha 2 · xác nhận', 'Tối đa 8 triệu', 8]], 'bars', 'Phân bổ đề xuất, đơn vị triệu đồng; pha 2 chỉ dùng khi có concept đủ điều kiện.'))
    by_id['hanh-trinh']['blocks'].insert(0, visual('Hành trình và điểm đo', [['Quảng cáo', 'G/A + format + version'], ['Trang đăng ký', 'Xem trang → bắt đầu form → OTP'], ['Đăng ký thành công', 'KPI chính · backend xác nhận'], ['Sau đăng ký', 'Dùng sản phẩm → eKYC → sử dụng tiếp; đo riêng']]))
    by_id['nguon']['blocks'].extend([sub('v1.1 · Phản hồi nội dung 02/12/2026'), p('Ưu tiên người trẻ F0; phát triển C02/C04 thành G1/G2; bỏ angle chọn số; gom 12 brief thành 4 nhóm; thay bộ test đầu bằng A06/A11/A04/A05/A01/A02; thêm format và storyboard bàn giao, bản đồ creative, luồng test, hành trình và biểu đồ ngân sách. Đồng bộ HTML/Word từ nguồn.')])
    def clean(value):
        if isinstance(value, str):
            return value.replace('A09/A10/A11 đủ bằng chứng và có cơ hội thử ngang nhau', 'A06/A11/A04/A05/A01/A02 đủ bằng chứng và có cơ hội thử ngang nhau').replace('quyền lợi số tài khoản được xác nhận.', 'điều kiện phí được xác nhận.').replace('A09–A11 cần liên kết', 'G1/G2 cần liên kết').replace('Không mặc định tất cả F0 đều ít vốn hoặc là người trẻ.', 'Đợt này ưu tiên người trẻ F0 theo brief; không mặc định mọi F0 đều ít vốn.').replace('dùng quyền lợi thật như chọn số hoặc tính năng', 'dùng quyền lợi thật như học, thực hành hoặc tính năng')
        if isinstance(value, list): return [clean(v) for v in value]
        if isinstance(value, dict): return {k: clean(v) for k,v in value.items()}
        return value
    sections = clean(sections)
    by_id = {s['id']:s for s in sections}
    by_id['nguon']['blocks'].extend([sub('v1.2 · Học / Tập / Trao đổi'), p('Theo xác nhận bổ sung của DSC: có kênh DSC Forum và Zalo để trao đổi nhận định. Thay lợi ích thứ ba trong A06/A05 bằng kênh trao đổi; DSC One vẫn là trading app. Cập nhật hook, cảnh mở đầu và reference trong brief demo. Ngân sách và phạm vi test giữ nguyên.')])
    return sections
