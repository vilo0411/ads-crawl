# Kế hoạch hành động Facebook Ads – Thực Tập Số (DSC Tài Chính Số)

Ngày lập: 09/12/2026. Phạm vi: chỉ quảng cáo chuyển đổi (ra lead và ra học viên trả phí) cho khoá Thực Tập Số, lộ trình Nhà phân tích và Nhà tư vấn, giá 1.500.000đ.

**Bối cảnh (DSC xác nhận ngày 09/12/2026):**
- Khoá học online, đăng ký lúc nào học lúc đó, **không có ngày khai giảng**.
- Ưu đãi hiện tại **không có hạn**.
- Khoá **chưa có học viên**: chưa có đánh giá, câu chuyện học viên hay dữ liệu chuyển đổi nào, và chưa tính được giá trị trung bình một tài khoản.

Hệ quả: không dùng hạn chót hay "đợt khai giảng" để tạo lý do đăng ký ngay. Bằng chứng xã hội tạm thời dựa vào mentor, thương hiệu DSC và việc cho xem bên trong nền tảng. Mọi KPI đều phải tự đo từ đầu.

Tài liệu dùng kèm:
- `nghien-cuu-gia.md`: giá DSC so với thị trường.
- `noi-dung-chuyen-doi.md`: kịch bản và caption cho nội dung 2, 3, 6, 7, 8.
- `qc_nham_sinh_vien_08-12-2026.csv`: 38 quảng cáo đối thủ nhắm sinh viên.
- File asset `TaiChinhSo_Thuc_tap_so_Bo_noi_dung_quang_cao.xlsx`: 6 video ngắn, 4 ảnh đơn và 4 chuỗi ảnh cắt từ video gốc "Sale kit TTS".

Quy ước đọc file:
- `[ngoặc vuông]` là số liệu DSC cần điền.
- **"Giả định"** là con số mình đặt tạm để tính ngân sách. Phải thay bằng số thật sau tuần chạy đầu.
- Mọi đề xuất đều ở mức "nên thử", chưa có số liệu hiệu quả.

---

## 0. Tóm tắt một trang

| Hạng mục | Chốt |
|---|---|
| Mục tiêu | Ra học viên trả phí, không chỉ ra lead. KPI chính là **chi phí trên mỗi học viên trả phí (CAC)**. |
| Khách | Nhóm 1: sinh viên năm 2–4 khối kinh tế. Nhóm 2: mới tốt nghiệp hoặc trái ngành muốn vào nghề chứng khoán. Nhóm 3 và 4 (dân văn phòng, F0) chưa chạy. |
| Kênh chốt | **Thu lead chỉ qua landing page (LDP)**: người xem gửi form trên LDP, lead đổ về CRM, sale gọi chốt. Không dùng lead form Facebook và Messenger. **Thêm đường ② chạy thẳng về trang khoá học** (đã có nút mua, thanh toán online, Pixel Purchase) để test song song với LDP trong 2 tuần đầu; 29/12 dồn tiền cho đường có CAC thấp hơn. |
| Nội dung | Tệp lạnh dùng bộ asset từ video gốc (file xlsx). Tệp đã tương tác dùng nội dung 2, 3, 6B (xem bên trong nền tảng), 7 (gỡ lý do trì hoãn), 8. |
| Đo lường | Pixel và Conversions API qua GTM. UTM theo từng quảng cáo. CRM ghi trạng thái lead tới bước thanh toán, rồi gửi ngược về Meta. |
| Ngân sách thử | **Chưa chốt, chờ sếp duyệt.** 3 phương án cho 4 tuần: A tối thiểu ≈ 19,6 triệu (chỉ LDP), B đề xuất ≈ 47,6 triệu, C mở rộng ≈ 68,6 triệu (B và C test 2 đường). Chưa gồm sản xuất. Chi tiết ở mục 7.3 và trang `index.html` (trang kế hoạch Tài Chính Số). |
| Mốc | 09–15/12: chuẩn bị. 16/12–12/01: chạy thử rồi mở rộng. Tạm giảm quanh kỳ thi và Tết. Chạy lại sau Tết, hướng tới mùa thực tập hè. |

---

## 1. Nghiên cứu thị trường (tóm tắt từ dữ liệu đã có)

Nguồn: Meta Ad Library, cào ngày 08/12/2026, 311 quảng cáo ngành khoá học tài chính và chứng khoán, cùng file khảo sát giá.

1. **Ít đối thủ nhắm sinh viên.** Chỉ 38/311 quảng cáo nhắm sinh viên, và 28 trong số đó là của SAPP (ACCA, kế toán, kiểm toán). Trong dữ liệu đã cào, chưa thấy khoá nghề nghiệp nào dành riêng cho nghề trong công ty chứng khoán.
2. **Đối thủ trực tiếp là các khoá nghề nghiệp tài chính.** "Thực Tập Số" chỉ là tên gọi; bản chất là khoá học nghề nghiệp (vào nghề phân tích, tư vấn chứng khoán). Vì vậy sinh viên sẽ so với SAPP, UniTutor, FTMS, Fintech ĐH Bách khoa, Taca… Các khoá này bán "vào Big4, MNC" qua chứng chỉ quốc tế, dài và đắt (vài chục triệu). Điểm khác biệt của DSC: nghề cụ thể trong CTCK, người trong nghề dạy, 2–3 tháng, 1,5 triệu. Nên giới thiệu là **bổ trợ** cho CFA/ACCA, không thay thế. Không dùng luận điểm "chưa ai bán thực tập số".
3. **Đối thủ chốt bằng tin nhắn.** Trong 14 quảng cáo chuyển đổi nhắm sinh viên, 9 quảng cáo dẫn về Messenger. Khách sinh viên cần hỏi lại trước khi trả tiền. DSC chỉ thu lead qua LDP, nên LDP phải có phần hỏi đáp đủ dày và sale gọi lại nhanh.
4. **Mồi phổ biến là "học thử 0đ" hoặc "tư vấn miễn phí".** Hiếm ai đưa giá lên quảng cáo. SAPP chỉ ghi "nhận tư vấn học phí".
5. **Giá DSC thấp nhất nhóm.** Mức 1,5 triệu thấp hơn khoảng 4 lần so với khoá kỹ năng chứng khoán rẻ nhất có công bố giá (Fibonacci PTCB 6,2 triệu). Đây là lợi thế khi chốt. Nhưng người mua có thể nghi ngờ chất lượng, nên cần bằng chứng đi kèm. Khoá chưa có học viên, nên giai đoạn đầu dựa vào giảng viên, thương hiệu CTCK DSC và việc cho xem bên trong nền tảng.
6. **Góc nội dung bị dùng nhiều nhất trong ngành** là "phương pháp, nội dung khoá" (113/280 mẫu) và "nỗi đau, vấn đề" (67/280), theo taxonomy 280 mẫu. Với sinh viên, góc "khoảng cách giữa giảng đường và công việc" ít người dùng hơn. Bộ asset xlsx đang khai thác đúng góc này.

Còn thiếu:
- CPL và tỉ lệ chốt thật của đối thủ (không lấy được từ Ad Library).
- Giá chương trình sinh viên của các CTCK khác.
- Số học viên thật của DSC. Bộ đếm "người đã đăng ký" trên trang chỉ để hiển thị, **không dùng làm dữ liệu**.

### Tham khảo cách các đội performance đang làm (2026)

Đây là các nguyên tắc chung trên thị trường, không phải số liệu riêng cho ngành giáo dục Việt Nam:

- **Đủ tín hiệu để máy học.** Meta cần khoảng 50 sự kiện tối ưu mỗi nhóm quảng cáo trong 7 ngày để ra khỏi giai đoạn học. Theo phân tích Meta công bố, nhóm dưới mức này có chi phí mỗi lượt mua cao hơn khoảng 28% ([PPC Land](https://ppc.land/meta-says-ad-sets-under-50-weekly-conversions-cost-28-more-per-purchase/)). Hệ quả cho DSC: ít nhóm quảng cáo, tối ưu theo Lead chứ không theo Purchase.
- **Tính ngân sách ngược từ CPA:** ngân sách tối thiểu mỗi ngày = CPA mục tiêu × 50 ÷ 7.
- **Không bật tắt chiến dịch liên tục.** Mỗi lần sửa lớn, chiến dịch quay lại giai đoạn học.
- **Pixel phải chạy cùng Conversions API.** Đây là điều kiện bắt buộc để Meta đếm đúng sự kiện ([Cometly](https://www.cometly.com/post/facebook-ads-learning-phase-optimization)).
- **Lead form thường có tỉ lệ chuyển đổi cao hơn trang đích.** Một nguồn ghi nhận lead form đạt 6–10%, trang đích ngoài 1,5–4%, nhưng chất lượng lead thường thấp hơn ([Foundry CRO](https://foundrycro.com/blog/facebook-ads-benchmarks-by-industry-2026/)). DSC chọn LDP để đo được tới thanh toán, chấp nhận CPL cao hơn; vì vậy giả định CPL ở mục 7 tính từ CPC ÷ tỉ lệ chuyển đổi LDP.
- **Giáo dục có tỉ lệ chuyển đổi cao vì mồi nhẹ** (học thử, tài liệu). Nhưng nhiều lead không có nghĩa nhiều học viên, nên phải đo tới bước trả tiền và có bước chăm sóc lead ([Sapo](https://www.sapo.vn/blog/toi-uu-quang-cao-facebook), [WordStream 2026](https://www.wordstream.com/blog/facebook-ads-benchmarks-2026)).
- **Benchmark quốc tế** (thị trường Mỹ, chỉ để tham khảo, không dùng làm mục tiêu): CPL chiến dịch lead trung bình khoảng 27 USD. Ngành giáo dục dao động 8–80 USD tuỳ loại chương trình ([Webtonic](https://www.webtonic.io/blog/education-coaching-facebook-ads-statistics)). Mức CPL ở Việt Nam thấp hơn nhiều, nên phải tự đo trong 1–2 tuần đầu.

---

## 2. Đối tượng khách hàng

| | Nhóm 1 – Sinh viên năm 2–4 khối kinh tế | Nhóm 2 – Mới tốt nghiệp hoặc trái ngành |
|---|---|---|
| Tuổi | 19–23 | 22–27 |
| Nỗi lo chính | Sắp ra trường mà CV chưa có kinh nghiệm. Chưa biết chọn Phân tích hay Tư vấn. | Đang tìm việc ngành chứng khoán nhưng thiếu kinh nghiệm. Muốn đổi ngành mà không biết bắt đầu từ đâu. |
| Rào cản | Tiền (phải xin bố mẹ). Nghi ngờ "khoá rẻ có thật không". Lịch học. | Thời gian. Nghi ngờ chứng nhận có được nhà tuyển dụng công nhận không. |
| Lý do mua mạnh nhất (giả thuyết) | Có thứ để ghi vào CV, học từ người trong nghề, học online kể cả ở tỉnh. | Lộ trình rõ ràng, thực hành thật (viết báo cáo, giao dịch demo). |
| Thời điểm | Trước mùa thực tập hè (tháng 3–5) và đầu kỳ học. | Quanh năm. Cao điểm sau Tết, mùa tuyển dụng. |
| Asset xlsx hợp nhất | Video 1, 2, 4, 6. Ảnh 1, 2, 4. Chuỗi 1, 3. | Video 3, 5. Ảnh 3. Chuỗi 2, 4. |

### Cách dựng tệp trong Ads Manager

Ưu tiên tệp rộng và để nội dung tự lọc người xem, đúng xu hướng 2026. Chia ít nhóm để đủ 50 sự kiện mỗi tuần.

- **Tệp lạnh A (nhóm 1):** 19–23 tuổi, toàn quốc, bật Advantage+ audience. Gợi ý sở thích: chứng khoán, đầu tư, tài chính, ngân hàng, CFA, sinh viên các trường khối kinh tế (NEU, FTU, HVNH, HVTC, UEH, UEL, BAV…). Nếu Meta không còn hỗ trợ trường học như một tiêu chí, dùng sở thích thay thế.
- **Tệp lạnh B (nhóm 2):** 22–27 tuổi, sở thích chứng khoán, tìm việc, tuyển dụng ngành tài chính. Loại trừ người đã là học viên.
- **Tệp ấm C (remarketing, 30 ngày):** người xem ≥50% video, người tương tác với Page/Instagram, người vào LDP mà chưa gửi form. Loại trừ người đã gửi form (sự kiện Lead).
- **Loại trừ:** học viên đã thanh toán (danh sách từ CRM, cập nhật hằng tuần).
- **Lookalike 1–3%:** khoá chưa có học viên, nên giai đoạn đầu chưa có nguồn. Khi có từ 100 học viên trả phí trở lên thì dựng từ danh sách đó. Nếu lâu chưa đủ, thử nguồn tạm là lead "Đủ chuẩn". Không dùng toàn bộ lead làm nguồn, vì chưa qua lọc chất lượng.

Nhóm 3 và 4 chưa chạy. Chỉ mở khi đã có nghiên cứu riêng (xem `dsc-tcs-target-audiences`).

---

## 3. Định hướng nội dung

### 3.1 Vai trò của từng bộ nội dung

| Vị trí trong phễu | Bộ nội dung | Mục đích |
|---|---|---|
| Tệp lạnh A, B | Asset xlsx: 6 video, 4 ảnh đơn, 4 chuỗi ảnh | Chặn lướt bằng vấn đề và số liệu, rồi giới thiệu chương trình và kêu gọi để lại thông tin. |
| Tệp ấm C | Nội dung 3 (mentor trả lời câu hỏi), 6B (xem bên trong nền tảng), 2 (carousel 7 thẻ) | Gỡ nghi ngờ về giá, chất lượng, giá trị của chứng nhận. Câu chuyện học viên (nội dung 6) để sau, khi có người học xong. |
| Chốt | Nội dung 7 (gỡ lý do trì hoãn: "để đợt sau", "còn sớm", "để dành tiền") | Tạo lý do đăng ký ngay mà không dùng hạn giả. |
| Chạy theo mùa | Nội dung 8 (tính ngược từ mùa thực tập hè) | Lý do đăng ký ngay mạnh nhất hiện có. Đẩy mạnh từ tháng 12 đến khoảng 2–3 tháng trước mùa tuyển. |

### 3.2 Vòng thử nghiệm nội dung

Cách làm phổ biến là thử **góc nội dung trước, rồi tới hook, rồi tới định dạng**. Mỗi vòng chỉ đổi một biến.

**Vòng 1 – thử 6 góc (tuần 1–2).** Mỗi góc dùng một định dạng mạnh nhất trong xlsx, hook bản A:

| Mã QC | Góc | Asset | Tệp |
|---|---|---|---|
| G1 | Số liệu: 37% sinh viên tài chính không tìm được việc | Video 1 | A |
| G2 | Không biết bắt đầu từ đâu, học được cả ở tỉnh xa | Video 2 | A |
| G3 | Học từ người đang làm nghề | Video 3 | A + B |
| G4 | Thêm một dòng kinh nghiệm thực tế vào CV | Video 4 | A |
| G5 | Nhà phân tích hay Nhà tư vấn | Chuỗi ảnh 2 | B |
| G6 | Kiến thức đại học đã đủ chưa | Video 6 | A |

**Vòng 2 (tuần 3).** Lấy 2 góc có CAC hoặc chi phí lead đủ chuẩn thấp nhất. Chạy thêm hook B và C có sẵn trong xlsx.

**Vòng 3 (tuần 4).** Đổi định dạng của góc thắng: video, ảnh đơn, chuỗi ảnh.

### 3.3 Những chỗ cần sửa trong bộ asset xlsx trước khi chạy

1. **Nút và đích đến.** Xlsx đang để "Tìm hiểu thêm → trang Tài Chính Số". Với chiến dịch chuyển đổi, đổi thành "Đăng ký", dẫn về LDP Thực Tập Số (có form ngay màn đầu). Thêm 1 dòng mồi trước dòng 👉, ví dụ "Làm bài trắc nghiệm 2 phút: bạn hợp Nhà phân tích hay Nhà tư vấn?" hoặc "Nhận tài khoản Đấu trường DSC Demo 2 tỷ ảo".
2. **"Chứng chỉ".** Đã thống nhất gọi là **"chứng nhận hoàn thành chương trình"**. Chứng chỉ hành nghề chứng khoán do UBCKNN cấp, nên dùng chữ "chứng chỉ" dễ gây hiểu nhầm. Cần sửa ở video 4, ảnh 2, chuỗi 2 và 3, và cả khung chữ trong video. Nếu video gốc đã đọc chữ "chứng chỉ", thì chữ trên hình và caption phải ghi rõ "chứng nhận hoàn thành chương trình".
3. **"Tăng cơ hội việc làm" và "sẵn sàng làm việc ngay sau khi tốt nghiệp"** (video 4 và 6). Hai câu này gần với lời hứa việc làm. Nên viết mềm lại, ví dụ "có kinh nghiệm thực hành để đưa vào CV".
4. **Số liệu khảo sát** (UNICEF–VCCI 2022, Navigos 2024). Kiểm tra lại nguồn gốc trước khi chạy, như chính xlsx đã ghi. Nếu không tìm được bản gốc, chỉ dùng video 1 và chuỗi 1 sau khi xác minh.
5. **Giảng viên đang là TGĐ CTCK HVS.** Cần DSC xác nhận được phép nêu chức danh ở công ty khác trên quảng cáo của DSC. Trang đích đang có lỗi hiển thị thương hiệu HVS, đã ghi trong `index.html`.
6. **Hook dạng câu hỏi trực tiếp** ("Sắp ra trường mà vẫn chưa biết…"). Câu này hợp lệ vì không khẳng định đặc điểm cá nhân. Giữ quy tắc trong sheet "Quy chuẩn chung" của xlsx.
7. **Chưa có giá và ưu đãi trong caption.** Thêm 1 dòng "Học online, đăng ký xong là học ngay · 1.500.000đ cho cả lộ trình" trên dòng 👉, như xlsx đã quy định. Không có ngày khai giảng nên không ghi ngày. Ưu đãi không có hạn nên không viết "chỉ còn", "hôm nay". Không đưa giá gạch cho tới khi pháp chế xác nhận (xem `nghien-cuu-gia.md` mục 3.4).

### 3.4 Mồi chuyển đổi

| Mồi | Dùng ở đâu | Ghi chú |
|---|---|---|
| Trắc nghiệm "Bạn hợp Nhà phân tích hay Nhà tư vấn?" | Trên LDP, trước form đăng ký | Nối thẳng với góc G5. Câu trả lời giúp phân loại lead cho sale. |
| Tài khoản Đấu trường DSC Demo (2 tỷ ảo) | Tệp lạnh | Gắn với mục tiêu mở tài khoản của CTCK. |
| Học thử 1 bài, hoặc xem video bài giảng mẫu | Tệp ấm | Bản đáp trả trực tiếp mồi "học thử 0đ" của đối thủ. |
| Ưu đãi không thời hạn (ví dụ nhóm 2–3 bạn cùng trường, combo 2 lộ trình) | Chốt, nội dung 7 | Thay cho giá gạch cố định. Chỉ ghi thời hạn khi DSC thật sự đặt hạn. |

---

## 4. Cấu trúc chiến dịch

```
CD1  TCS_TTS_Prospecting           Tuần 1–2: test 2 đường, cùng tệp, cùng bộ QC
     ├─ NQC ①_LDP_Lead              600.000đ/ngày · Mục tiêu Leads · tối ưu Lead trên LDP
     └─ NQC ②_Web_Checkout          600.000đ/ngày · Mục tiêu Sales · tối ưu InitiateCheckout trên trang khoá học
                                    (chuyển sang Purchase khi đủ ~50 lượt mua/tuần)
     Tuần 3–4: dồn ngân sách cho đường thắng (CAC thấp hơn ở mốc 29/12), tách tệp A_SinhVien / B_TotNghiep trong đường đó.

CD2  TCS_TTS_Retarget_30d         Mục tiêu Sales · về trang khoá học (nút "Mua ngay")
     └─ NQC C_Am30d                Nội dung 3, 6B, 2, 7, 8 · loại trừ người đã gửi form và người đã mua
```

- Hai nhóm ở CD1 dùng **chung bộ QC và chung tệp** để so công bằng; chỉ khác đích và sự kiện tối ưu. Mỗi nhóm 3–6 QC.
- Tuần 1–2 hai nhóm chạy chung tệp A+B (gộp để đủ tín hiệu). Tách tệp A/B từ tuần 3 trong đường thắng.
- Đường ② không qua sale nên không trả hoa hồng; người bấm mua mà chưa thanh toán được remarketing ở CD2, không gọi điện.
- Form trên LDP: họ tên, SĐT, email, năm học hoặc tình trạng (năm 2 / 3 / 4 / đã tốt nghiệp / đi làm), lộ trình quan tâm. Đặt form ở màn đầu và cuối trang; sau khi gửi chuyển sang trang cảm ơn riêng để đo.
- Khi CRM đã gửi được trạng thái lead về Meta (mục 5), tạo sự kiện tuỳ chỉnh `QualifiedLead` (gửi từ CRM qua CAPI) và chuyển CD1 sang tối ưu sự kiện này khi đủ khoảng 50 lần/tuần, để Meta tìm người giống lead đủ chuẩn, không chỉ người hay điền form.
- LDP chưa có Pixel, CAPI và chưa sửa các lỗi ở mục 6 thì lùi ngày chạy nhóm ①, không chuyển sang lead form hay Messenger. Nhóm ② có thể chạy trước nếu trang khoá học đã bắn đủ InitiateCheckout và Purchase.

### Quy tắc đặt tên (dùng luôn cho UTM)

`TCS_[SP]_[Tệp]_[Đích]_[Góc]_[Định dạng]_[Hook]_[Ngày]`, ví dụ `TCS_TTS_AB_LDP_G1_Vid_HA_1612` / `TCS_TTS_AB_WEB_G1_Vid_HA_1612`.

---

## 5. Tracking

### 5.1 Sự kiện

| Sự kiện | Khi nào bắn | Gửi qua | Giá trị |
|---|---|---|---|
| PageView, ViewContent | Vào trang khoá TTS | Pixel (GTM) + CAPI | – |
| Lead | Gửi form trên LDP (dùng để tối ưu CD1, CD2) | Pixel + CAPI | – |
| Contact | Bấm nút nhắn tin hoặc gọi trên web | Pixel | – |
| QuizComplete (tuỳ chỉnh) | Hoàn thành trắc nghiệm trên web | Pixel + CAPI | – |
| InitiateCheckout | Bấm "Đăng ký học" hoặc vào bước thanh toán | Pixel + CAPI | 1.500.000 VND |
| Purchase | Thanh toán thành công | **CAPI từ server hoặc CRM** (không phụ thuộc trình duyệt) | 1.500.000 VND |

- **Chống đếm trùng:** Pixel và CAPI dùng chung `event_id`.
- **Dữ liệu khớp người dùng** gửi kèm CAPI, đã băm SHA-256: email, SĐT, fbp, fbc. Mục tiêu Event Match Quality ≥ 6.
- **Kiểm tra trước khi chạy:** Events Manager → Test Events. Mỗi sự kiện bắn đúng một lần.

### 5.2 CRM và trạng thái lead

Lead từ form LDP đổ về một bảng hoặc CRM, mỗi lead có các cột:

`ngày | nguồn (LDP/khác) | campaign | adset | ad | utm_content | năm học | lộ trình | trạng thái | ngày thanh toán | doanh thu | mở TK DSC (có/không)`

Trạng thái: `Mới → Đã liên hệ → Đủ chuẩn → Hẹn học thử / gửi link thanh toán → Đã thanh toán / Mất`.

- Định nghĩa **"Đủ chuẩn"** (giả định, sale chốt lại): liên hệ được, đúng nhóm 1 hoặc 2, quan tâm thật, có khả năng tự trả hoặc xin được học phí.
- Form LDP: đẩy lead tự động về CRM (webhook, Zapier/Make), kèm UTM ẩn trong form. Mục tiêu là sale gọi trong **15 phút** giờ hành chính.
- Hằng ngày gửi trạng thái `Đủ chuẩn` và `Đã thanh toán` về Meta qua CAPI (sự kiện `QualifiedLead`, `Purchase`, dùng chung `event_id`/thông tin khách đã mã hoá). Bước này là điều kiện để tối ưu theo chất lượng lead.

### 5.3 UTM

```
utm_source=facebook&utm_medium=paid_social
&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}
```

Dùng tham số động của Meta. Form LDP lưu UTM vào trường ẩn để mỗi lead gắn được với quảng cáo.

### 5.4 Báo cáo

- **Ads Manager (hằng ngày):** chi tiêu, CPM, CTR link, tỉ lệ xem 3 giây, CPL.
- **Bảng CRM nối số liệu Ads (hằng tuần, theo từng quảng cáo):** lead → đủ chuẩn → thanh toán → CAC → doanh thu. Cắt quảng cáo dựa theo bảng này, không dựa theo CPL.

---

## 6. Việc cần làm ở trang đích và vận hành trước khi tăng ngân sách

Lấy từ danh sách trong `index.html`, chỉ giữ các việc ảnh hưởng tới chuyển đổi:

1. Gắn Pixel qua GTM, dựng CAPI. Hiện các trang chưa có Pixel.
2. Bỏ hoặc sửa phần "0 lượt đánh giá", lỗi hiển thị thương hiệu HVS và các khối trống.
3. Không dùng bộ đếm "người đã đăng ký" làm bằng chứng xã hội vì không phải số thật. Khoá chưa có học viên, nên tạm thay bằng: video xem bên trong nền tảng (6B), hồ sơ mentor, bài mẫu. Thêm lời kể học viên khi có.
4. Tăng tốc tải trang trên di động.
5. Pháp chế xác nhận giá gạch (Nghị định 81/2018, giới hạn giảm 50%) và cách gọi "chứng nhận".
6. Viết phần hỏi đáp trên LDP (và kịch bản gọi cho sale) cho 10 câu hỏi hay gặp: giá, lịch học, mentor, chứng nhận, học ở tỉnh, hoàn tiền, cách thanh toán…
7. Ghi rõ trên trang: "Học online, đăng ký xong học ngay", thời lượng lộ trình, số giờ mỗi tuần.
8. Nên thử: mời 5–10 học viên đầu tiên (CLB đầu tư, cộng tác viên) để sớm có đánh giá thật. Nếu họ được học miễn phí hoặc giảm giá, phải ghi rõ khi đăng lời kể.

---

## 7. Chi phí và KPI

Bản trực quan (thác nước, dải CAC, bảng nhiệt, biểu đồ lãi/lỗ) ở phần B của `index.html` (trang kế hoạch Tài Chính Số). Mọi số dưới đây tính bằng script, không gõ tay.

### 7.1 Một học viên 1,5 triệu đi đâu (giả định, kế toán cần xác nhận)

| Dòng | Số | Vì sao |
|---|---|---|
| Học phí | 1.500.000đ | Giá bán hiện tại. Coi như không chịu thuế GTGT (dịch vụ đào tạo), kế toán xác nhận. |
| − Phí thanh toán | 25.000đ | Cổng thanh toán, ví thường thu 1–2%; lấy ≈ 1,7%. |
| − Hoa hồng sale | 150.000đ | 10% học phí. Nếu sale ăn lương cố định thì dòng này về 0, chuyển sang chi phí cố định. |
| − Mentor, chấm bài, hỗ trợ | 200.000đ | Chi phí tăng theo số học viên, ví dụ 2 giờ × 100.000đ. |
| **= Còn lại để trả quảng cáo** | **1.125.000đ** | Đây là **CAC hoà vốn đường ① (LDP)**: chi quảng cáo quá số này cho 1 học viên là lỗ. |
| Đường ② (trang khoá học) | **1.275.000đ** | Không qua sale nên không trừ hoa hồng 150.000đ. Cùng CAC, đường ② lãi hơn 150.000đ/học viên; đổi lại không giữ được SĐT người chưa mua. |
| CAC mục tiêu | 750.000đ | = 50% học phí = 2/3 phần còn lại. Giữ 375.000đ/học viên để trả chi phí cố định (sản xuất, CRM, giờ làm) và có lãi. |

- Nếu học phí đã gồm thuế GTGT 10%: phần còn lại ≈ 989.000đ, CAC hoà vốn hạ theo.
- Giá trị tài khoản DSC: khoá chưa có học viên nên **chưa tính**. CRM ghi cột "mở TK DSC" từ ngày đầu; sau 3–6 tháng xem lại trần CAC.
- **Vùng CAC:** ≤ 750.000đ tăng ngân sách · 750.000đ–1.125.000đ giữ, tối ưu · > 1.125.000đ lỗ, dừng góc đó.

### 7.2 CAC sinh ra từ đâu

Đường ① LDP: CPL = CPC ÷ tỉ lệ chuyển đổi LDP. CAC = CPL ÷ tỉ lệ lead → học viên.
Đường ② trang khoá học: CAC = CPC ÷ tỉ lệ mua (người vào trang → thanh toán).

| Kịch bản | CPC | ① Tỉ lệ LDP | ① CPL | ① Lead → HV | ① CAC | ① Lãi/HV | ② Tỉ lệ mua | ② CAC | ② Lãi/HV |
|---|---|---|---|---|---|---|---|---|---|
| Xấu | 5.000đ | 3% | ≈ 167.000đ | 5% | ≈ 3.333.000đ | −2.208.000đ | 0,25% | 2.000.000đ | −725.000đ |
| Cơ sở | 4.000đ | 5% | 80.000đ | 8% | 1.000.000đ | +125.000đ | 0,4% | 1.000.000đ | +275.000đ |
| Tốt | 3.000đ | 8% | 37.500đ | 12% | 312.500đ | +812.500đ | 0,8% | 375.000đ | +900.000đ |

- CPC là giả định cho tệp sinh viên. Tỉ lệ LDP: trang đích ngoài thường 1,5–4% (Foundry CRO); 5% đòi hỏi LDP tốt hơn mức chung. Thay bằng số thật sau 3–7 ngày.
- Tỉ lệ mua trên trang khoá học là giả định: khách lạnh mua thẳng 1,5 triệu thường thấp. Thay bằng số thật sau 3–7 ngày.
- Kịch bản cơ sở cả hai đường CAC ≈ 1.000.000đ: có lãi nhưng mỏng (vùng "giữ"). Để về mục tiêu 750.000đ: CPL 80.000đ cần chốt ≥ 10,7%, hoặc trang khoá học bán được ≥ 0,53% (CPC 4.000đ).
- Hoà vốn đường ②: tỉ lệ mua ≥ 0,31% ở CPC 4.000đ.
- Ví dụ đọc nhanh đường ①: CPL 80.000đ cần chốt ≥ 7,1% mới hoà vốn; CPL 120.000đ cần ≥ 10,7%.

### 7.3 Ngân sách 4 tuần (16/12–12/01): 3 phương án chờ sếp duyệt

Ngưỡng máy học: Meta cần khoảng 50 sự kiện/tuần mỗi nhóm quảng cáo. Ở CPL cơ sở 80.000đ: 80.000 × 50 ÷ 7 ≈ 571.000đ → **600.000đ/ngày cho mỗi nhóm**. Nhóm ② tối ưu InitiateCheckout vì lượt mua quá ít để máy học.

B và C: tuần 1–2 chia đôi cho ① và ②; tuần 3–4 dồn cho đường thắng. Ở cả 3 kịch bản giả định, đường ② có CAC thấp hơn nên số dưới đây tính tuần 3–4 theo đường ②. A chỉ chạy ①.

| Phương án | Tổng | Mỗi ngày | Cấu trúc | Học viên (xấu / cơ sở / tốt) | Lãi/lỗ sau QC (xấu / cơ sở / tốt) |
|---|---|---|---|---|---|
| A · Tối thiểu | ≈ 19,6 triệu | 700.000đ (1 nhóm LDP 600k + RT 100k) | Chỉ đường ①, thử 3–4 góc, không tách tệp | 5,9 / 19,6 / 62,7 | −13,0 / +2,5 / +51,0 triệu |
| **B · Đề xuất** | **≈ 47,6 triệu** | 1,4 triệu (① 600k + ② 600k + RT 200k) tuần 1–2; 2 triệu tuần 3–4 | Test 2 đường, rồi dồn cho đường thắng và tách tệp A/B | 21,8 / 47,6 / 132,2 | −20,2 / +11,6 / +116,2 triệu |
| C · Mở rộng | ≈ 68,6 triệu | 1,4 triệu tuần 1–2; 3,5 triệu tuần 3–4 | Như B, dồn thêm cho góc thắng | 32,3 / 68,6 / 188,2 | −27,8 / +17,4 / +166,6 triệu |

- **Mốc quyết định 29/12** (đọc CAC thật 2 tuần đầu của từng đường): chọn đường có CAC thấp hơn. CAC đường thắng ≤ 750.000đ thì tăng (B → C). Trong vùng hoà vốn (① ≤ 1.125.000đ, ② ≤ 1.275.000đ) thì giữ mức, tối ưu trang đích và nội dung. Vượt hoà vốn ở cả 2 đường thì không tăng, giảm về mức A, sửa trang đích và nội dung.
- **Vì sao đề xuất B:** 2 tuần đầu của B và C chi giống nhau (19,6 triệu). Nếu kịch bản xấu xảy ra và dừng đúng mốc 29/12, lỗ tối đa của B và C như nhau, ≈ 10 triệu. C chỉ chi thêm khi đã đạt CAC mục tiêu. A lỗ tối đa ít hơn (≈ 6,5 triệu) nhưng không so được 2 đường và không tách được tệp.
- **Không tính trong bảng:** dựng 6 video và thiết kế từ xlsx, quay nội dung 3 và 6 `[báo giá]`, công cụ CRM (vài trăm nghìn/tháng). Ví dụ: chi phí cố định 10 triệu, CAC 750.000đ → cần thêm 10 triệu ÷ 375.000đ ≈ 27 học viên để trả hết.
- **Phân bổ khi đã ổn định:** 70% cho quảng cáo đang thắng, 20% cho biến thể, 10% cho góc mới. Tệp ấm chiếm 25–30% từ tuần 3.

### 7.4 KPI và quy tắc ra quyết định (ngưỡng khởi điểm, điều chỉnh theo số thật)

| Chỉ số | Ngưỡng tốt | Hành động |
|---|---|---|
| Tỉ lệ xem 3 giây (video) | ≥ 25% | Nếu < 15% sau 3.000 lượt hiển thị: thay hook. |
| CTR link | ≥ 1% | Nếu < 0,5%: xem lại góc hoặc ảnh đầu. |
| CPC vào LDP | ≤ 4.000đ | Trên 6.000đ: đổi hook, ảnh. |
| Tỉ lệ chuyển đổi LDP | ≥ 5% | Dưới 3%: sửa LDP (form màn đầu, hỏi đáp, tốc độ) trước khi tăng tiền. |
| CPL | ≤ 80.000đ | Một quảng cáo đã tiêu 160.000đ mà chưa có lead: tắt. |
| Tỉ lệ lead → học viên (①) | ≥ 8% | Thấp: xem lại tốc độ gọi, kịch bản sale, câu hỏi lọc trên form. |
| Tỉ lệ mua trên trang khoá học (②) | ≥ 0,53% (hoà vốn 0,31%) | Nhiều người bấm mua mà ít thanh toán: kiểm tra bước thanh toán, thêm remarketing CD2. |
| CAC | ≤ 750.000đ | Thắng: tăng ngân sách 20% mỗi 3 ngày. Từ 750.000đ tới hoà vốn (① 1.125.000đ, ② 1.275.000đ): giữ và tối ưu. Vượt hoà vốn sau 2 tuần: dừng góc đó. |
| Thời gian phản hồi lead | ≤ 15 phút | Theo dõi hằng ngày cùng sale. |

Không sửa nhóm quảng cáo trong 3 ngày đầu, trừ khi tracking lỗi.

---

## 8. Lịch hành động

| Thời gian | Việc | Người làm |
|---|---|---|
| **09–15/12** | Pixel và CAPI qua GTM, test sự kiện | Kỹ thuật |
| | Dựng CRM hoặc bảng lead, nối form LDP về CRM, viết phần hỏi đáp trên LDP và kịch bản gọi | Marketing + Sale |
| | Sửa asset xlsx theo 3.3, dựng 6 video và 2 chuỗi ảnh cho vòng 1 | Thiết kế/dựng |
| | Kế toán xác nhận các dòng chi phí ở 7.1 (thuế GTGT, phí thanh toán, hoa hồng sale, mentor) | Kế toán |
| | Pháp chế duyệt: giá gạch, chữ "chứng nhận", chức danh giảng viên, nguồn số liệu | Pháp chế |
| | Sửa trang đích (mục 6, bước 2–4) | Kỹ thuật |
| **16–22/12** | Chạy CD1 với 6 góc, 2 nhóm ① LDP và ② trang khoá học. Bật CD2 khi tệp ấm ≥ 1.000 người | Ads |
| **23–29/12** | Đọc CPC, tỉ lệ LDP, CPL, tỉ lệ chốt, tỉ lệ mua, CAC từng đường. Sửa LDP nếu tỉ lệ LDP < 3%. 29/12: so 2 đường, chọn đường thắng (7.3) | Ads + Sale |
| **30/12–05/01** | Vòng 2: hook B và C của góc thắng. Tăng ngân sách quảng cáo thắng. Phỏng vấn những học viên đầu tiên, xin phép quay hành trình học | Ads + Nội dung |
| **06–12/01** | Vòng 3: đổi định dạng. Tổng kết 4 tuần, chốt CPL và CAC thật | Ads |
| **Giữa 01 – Tết (06/02/2027)** | Giảm ngân sách hoặc chỉ chạy tệp ấm. Sinh viên thi học kỳ rồi nghỉ Tết (giả thuyết, nên kiểm tra theo số liệu tuần) | Ads |
| **Sau Tết – 04/2027** | Chạy lại với ngân sách tính theo CAC thật. Đẩy nội dung 8 (mùa thực tập hè). Dựng lookalike nếu có ≥ 100 học viên | Ads |

---

## 9. Checklist trước khi bấm chạy

- [ ] Pixel và CAPI bắn đủ sự kiện, không trùng, EMQ ≥ 6
- [ ] Form LDP đổ về CRM tự động (kèm UTM), sale nhận thông báo; trang cảm ơn bắn sự kiện Lead
- [ ] UTM và tên quảng cáo theo quy ước
- [ ] Asset đã sửa: "chứng nhận hoàn thành chương trình", không hứa việc làm, có nguồn số liệu, có phụ đề
- [ ] Pháp chế đã duyệt giá và ưu đãi
- [ ] Tệp loại trừ học viên đã mua
- [ ] Bảng báo cáo tuần: lead → đủ chuẩn → thanh toán → CAC theo từng quảng cáo
- [ ] Không có câu nào tạo hạn giả ("còn x ngày", "đợt khai giảng", "chỉ hôm nay") hoặc ngụ ý đã có học viên
- [ ] DSC đã điền: `[chi phí sản xuất]`, `[thời lượng lộ trình, số giờ mỗi tuần]`
