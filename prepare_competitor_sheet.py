import csv, json, pathlib, shutil, zipfile, collections
import xlsxwriter

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'deliverables' / 'DSC_competitor_research'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'media').mkdir(exist_ok=True)
src = list(csv.reader((ROOT / 'Untitled spreadsheet - Competitor Research.csv').open(encoding='utf-8-sig')))
original = [r[1:17] for r in src[5:] if len(r)>2 and r[1].isdigit()]
captions = list(csv.DictReader((ROOT/'projects/chung-khoan/bao-cao-media/Thu_vien_caption_day_du.csv').open(encoding='utf-8-sig')))
ev = json.loads((ROOT/'projects/chung-khoan/bao-cao-media/evidence_media.json').read_text(encoding='utf-8'))
ads = {a['ad_archive_id']: a for p in ev['profiles'] for a in p.get('fb', [])}
landings = [
 ('https://openaccount.vps.com.vn/','https://vps.com.vn/ca-nhan/ho-tro/cau-hoi-thuong-gap/toi-co-the-mo-tai-khoan-giao-dich-tai-vps-qua-hinh-thuc-nao'),
 ('https://iboard.ssi.com.vn/open-account/','https://iboard.ssi.com.vn/open-account/'),
 ('https://www.tcbs.com.vn/ca-nhan/uu-dai/mo-tai-khoan-chung-khoan-tcbs/','https://help.tcbs.com.vn/hoi-nhanh-dap-hay/tai-khoan-dau-tu-iwealth/mo-tai-khoan-chung-khoan/'),
 ('https://mydgo.vndirect.com.vn/mo-tai-khoan','https://www.vndirect.com.vn/mo-tai-khoan-chung-khoan/'),
 ('https://www.dnse.com.vn/mo-tai-khoan/marginx','https://www.dnse.com.vn/mo-tai-khoan/marginx'),
 ('https://www.masvn.com/open-account','https://www.masvn.com/open-account'),
 ('https://oap.maybanktrade.com.vn/','https://oap.maybanktrade.com.vn/docs/HDSD_MoTaiKhoanTrucTuyen.pdf'),
 ('https://register.hsc.com.vn/','https://www.hsc.com.vn/vi/mo-tai-khoan-online-lai-duoc-chon-so-dep-nhu-y')]
groups=[0,0,0,1,1,1,2,2,3,3,4,4,5,5,6,7]
offers=['O1 Phí giao dịch','O2 Lãi vay margin','O5 Kiến thức và cộng đồng','O5 Kiến thức và cộng đồng','O4 Tư vấn con người','O3 Quà và hoàn tiền','O2 Lãi vay margin','O6 Công cụ và công nghệ','O5 Kiến thức và cộng đồng','O1 Phí giao dịch','O6 Công cụ và công nghệ','O1 Phí giao dịch','O3 Quà và hoàn tiền','O2 Lãi vay margin','O4 Tư vấn con người','O5 Kiến thức và cộng đồng']
trends=['T1 Trải nghiệm sản phẩm','T2 Lợi ích định lượng','T3 Kiến thức thị trường','T3 Kiến thức thị trường','T4 Chuyên gia và uy tín','T5 Hoàn tất hành động','T2 Lợi ích định lượng','T1 Trải nghiệm sản phẩm','T4 Chuyên gia và uy tín','T2 Lợi ích định lượng','T1 Trải nghiệm sản phẩm','T2 Lợi ích định lượng','T5 Hoàn tất hành động','T2 Lợi ích định lượng','T6 Bằng chứng xã hội','T4 Chuyên gia và uy tín']
refs=['2142765359964424','', '1599092837985296','','','1361040839485955','','','', '1718700099193199','1055900334071662','1096839156179116','','','','1591260145526093']
byid={c['ad_id']:c for c in captions}
headers=src[4][1:17]+['Trạng thái nội dung plan','Loại link đích','Nguồn link đích','ID mẫu tham khảo','Độ tương ứng mẫu','Caption mẫu tham khảo nguyên văn','Định dạng mẫu tham khảo','URL đích mẫu tham khảo','Tình trạng ưu đãi','Ngày đối chiếu']
rows=[]
for i,r in enumerate(original):
 r=r.copy(); dest,source=landings[groups[i]]
 r[12]=offers[i]; r[13]=trends[i]; r[14]=dest
 c=byid.get(refs[i]); r[15]=c['source_url'] if c else ''
 rows.append(r+['Ý tưởng trong file gốc; chưa xác minh là quảng cáo đã chạy','Trang mở TK tham khảo; không xác nhận là URL CTA gốc',source,refs[i], 'Cùng thương hiệu; khác thông điệp/ưu đãi/định dạng; không phải mẫu gốc' if c else 'Chưa tìm được mẫu đủ căn cứ',c['caption'] if c else '',c['format'] if c else '',c['final_url'] if c else '', 'Chưa xác minh điều kiện và hiệu lực; không dùng số ưu đãi như dữ kiện đã kiểm chứng','2026-12-01'])
libheaders=['Thương hiệu','Ad ID','Định dạng','Nội dung đầy đủ từ bản lưu','CTA','Link đích đã lưu','Link nguồn quảng cáo','Ảnh cục bộ','URL video đã lưu','Trạng thái nguồn']
lib=[]
for c in captions:
 a=ads.get(c['ad_id'],{}); image=ROOT/'projects/chung-khoan/bao-cao-media'/c['image_file']
 if not image.exists(): image=ROOT/a.get('image_local','__missing__')
 rel=''
 if image.is_file():
  rel=f"media/{c['company'].replace('/','_').replace(' ','_')}_{c['ad_id']}{image.suffix}"
  shutil.copy2(image,OUT/rel)
 lib.append([c['company'],c['ad_id'],c['format'],c['caption'],c['cta'],c['final_url'],c['source_url'],rel,a.get('video_urls',''),'Bản lưu 2026-10-29; chưa kiểm tra live. URL CDN có thể hết hạn. Caption đầy đủ theo bản lưu, không gồm lời thoại/OCR.'])
taxonomy=[['Trục','Mã','Định nghĩa / quy tắc'],['Ưu đãi','O1','Giảm/miễn phí giao dịch'],['Ưu đãi','O2','Giảm/miễn lãi vay margin'],['Ưu đãi','O3','Tiền, voucher, cổ phiếu, hoàn tiền/hoàn phí'],['Ưu đãi','O4','Tư vấn cá nhân do con người cung cấp'],['Ưu đãi','O5','Báo cáo, đào tạo, webinar, cộng đồng kiến thức'],['Ưu đãi','O6','Công cụ, AI, tính năng nền tảng'],['Ưu đãi','O0','Không có ưu đãi rõ ràng hoặc chưa đủ dữ liệu'],['Xu hướng','T1','Trình diễn thao tác/tính năng sản phẩm'],['Xu hướng','T2','Dẫn dắt bằng phí, lãi, con số hoặc nhiều quyền lợi'],['Xu hướng','T3','Dẫn dắt bằng phân tích/kiến thức thị trường'],['Xu hướng','T4','Dẫn dắt bằng chuyên gia/uy tín tổ chức'],['Xu hướng','T5','Nhắc hoàn tất hành động cá nhân'],['Xu hướng','T6','Chứng thực khách hàng/kết quả được dẫn chứng'],['Xu hướng','T0','Khác/chưa đủ dữ liệu'],['Quy tắc','MECE','Mỗi dòng đúng 1 nhóm chính trên mỗi trục. Ưu đãi = quyền lợi; xu hướng = cách dẫn dắt thông điệp. Nhóm phụ không được tính vào tổng.'],['Quy tắc','Ưu tiên ưu đãi','Chọn quyền lợi chính của sản phẩm trong plan; đồng hạng theo CTA, rồi hook, rồi thứ tự O3 > O2 > O1 > O4 > O5 > O6; không có thì O0.'],['Quy tắc','Ưu tiên xu hướng','Chọn cơ chế chính của hook; đồng hạng T5 > T6 > T1 > T2 > T4 > T3; không có thì T0.'],['Lưu ý','Phạm vi','Phân nhóm 16 dòng dựa trên ý tưởng gốc. Không dùng để kết luận xu hướng thị trường hay hiệu quả quảng cáo.']]
notes=[['Mục','Hướng dẫn'],['File ưu tiên','Import DSC_Competitor_Research.xlsx vào Google Sheets để giữ nhiều tab, liên kết và ảnh xem trước.'],['CSV','UTF-8 BOM; dấu phẩy; hàng đầu là tên cột; dữ liệu nhiều dòng nằm trong dấu ngoặc kép. File > Import > Upload, chọn separator Comma và tắt Convert text to numbers, dates, and formulas nếu có.'],['Liên kết','URL được giữ dưới dạng văn bản thuần trong CSV; trong XLSX các URL HTTP/HTTPS là hyperlink. Ad ID giữ kiểu text.'],['Ảnh','Ảnh thumbnail được nhúng trong tab Media_preview của XLSX và có bản gốc trong thư mục media của ZIP. Google Sheets có thể thay đổi vị trí ảnh khi chuyển đổi; ZIP giữ bản sao để chèn lại.'],['Video','Google Sheets không phát video trong ô. Dùng link Ads Library để xem nguồn; URL video CDN là bản lưu có thể hết hạn. Không cam kết link bên thứ ba tồn tại vĩnh viễn.'],['16 dòng plan','Giữ đầy đủ nội dung và phân tích gốc; các khẳng định về ưu đãi, hiệu quả, targeting và định dạng chưa được xác minh. Không đổi mẫu khác thành mẫu gốc.'],['Link đích','Đã thêm trang mở tài khoản tham khảo của 8 thương hiệu. Không phải URL CTA gốc được khôi phục; xem cột Loại link đích. Với webinar/Zalo/margin có thể không trùng đích của ý tưởng.'],['Thư viện mẫu','36 mẫu quảng cáo từ dữ liệu dự án đã lưu. Giữ caption, nguồn, CTA, link đích có sẵn và thumbnail. Không xác nhận còn chạy tại ngày đối chiếu.'],['Các ô thiếu','Để trống khi chưa có nguồn đủ căn cứ; không chèn link giả hoặc media khác thương hiệu.'],['Hiệu lực','Nguồn mẫu lưu 2026-10-29; nguồn web mở TK đối chiếu 2026-12-01. Ưu đãi có thể hết hạn; cần thể lệ chiến dịch trước khi sử dụng.']]
def write_csv(name,head,data):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f); w.writerow(head); w.writerows(data)
write_csv('Competitor_Research.csv',headers,rows)
write_csv('Thu_vien_quang_cao.csv',libheaders,lib)
write_csv('Quy_tac_MECE.csv',taxonomy[0],taxonomy[1:])
wb=xlsxwriter.Workbook(OUT/'DSC_Competitor_Research.xlsx')
fmt=wb.add_format({'text_wrap':True,'valign':'top','font_name':'Arial','font_size':10})
hf=wb.add_format({'bold':True,'bg_color':'#123B56','font_color':'white','text_wrap':True})
urlfmt=wb.add_format({'font_color':'blue','underline':True,'text_wrap':True,'valign':'top'})
for name,head,data in [('Huong_dan',notes[0],notes[1:]),('Competitor_Research',headers,rows),('Thu_vien_mau',libheaders,lib),('Quy_tac_MECE',taxonomy[0],taxonomy[1:])]:
 ws=wb.add_worksheet(name); ws.freeze_panes(1,2); ws.write_row(0,0,head,hf); ws.set_row(0,42)
 ws.set_column(0,len(head)-1,27,fmt)
 if name=='Huong_dan': ws.set_column(1,1,110,fmt)
 if name=='Competitor_Research': ws.set_column(7,11,65,fmt); ws.set_column(21,21,70,fmt)
 if name=='Thu_vien_mau': ws.set_column(3,3,100,fmt)
 for n,row in enumerate(data,1):
  ws.set_row(n,150 if name in ('Competitor_Research','Thu_vien_mau') else 65)
  for j,v in enumerate(row):
   if str(v).startswith(('https://','http://')) and len(str(v))<2079: ws.write_url(n,j,v,urlfmt,string=v)
   else: ws.write_string(n,j,str(v),fmt)
 ws.autofilter(0,0,len(data),len(head)-1)
ws=wb.add_worksheet('Media_preview'); ws.write_row(0,0,['Thương hiệu','Ad ID','Ảnh xem trước (thumbnail, không phải video)','Nguồn'],hf); ws.set_column(0,1,23); ws.set_column(2,2,48); ws.set_column(3,3,60); ws.freeze_panes(1,2)
from PIL import Image
for i,r in enumerate(lib,1):
 ws.set_row(i,150); ws.write_string(i,0,r[0]); ws.write_string(i,1,r[1]); ws.write_url(i,3,r[6])
 if r[7]:
  p=OUT/r[7]
  with Image.open(p) as im: w,h=im.size
  scale=min(320/w,185/h); ws.insert_image(i,2,str(p),{'x_scale':scale,'y_scale':scale,'object_position':1})
wb.close()
write_csv('Huong_dan.csv',notes[0],notes[1:])
for name,head,data in [('Competitor_Research.csv',headers,rows),('Thu_vien_quang_cao.csv',libheaders,lib)]:
 restored=list(csv.reader((OUT/name).open(encoding='utf-8-sig',newline='')))
 assert restored == [head]+data
assert len(rows)==16 and len(set(r[1] for r in rows))==8
assert all(r[12] in offers and r[13] in trends for r in rows)
assert all(r[14].startswith('https://') for r in rows)
validation={'plan_rows':len(rows),'brands':8,'reference_ads':len(lib),'local_thumbnails':sum(bool(r[7]) for r in lib),'plan_rows_with_related_reference':sum(bool(r[19]) for r in rows),'csv_roundtrip':'PASS','xlsx_zip_integrity':zipfile.ZipFile(OUT/'DSC_Competitor_Research.xlsx').testzip(),'offer_counts':dict(collections.Counter(offers)),'trend_counts':dict(collections.Counter(trends))}
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
with zipfile.ZipFile(OUT.parent/'DSC_Competitor_Research_bundle.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in OUT.rglob('*'):
  if p.is_file(): z.write(p,p.relative_to(OUT.parent))
print(json.dumps(validation,ensure_ascii=False,indent=2))

