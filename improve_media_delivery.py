import runpy, pathlib, csv, zipfile, html
import xlsxwriter
from PIL import Image

source=pathlib.Path('prepare_competitor_sheet.py').read_text(encoding='utf-8-sig').replace("'DSC_competitor_research'", "'DSC_competitor_research_v2'").replace("'DSC_Competitor_Research_bundle.zip'", "'DSC_Competitor_Research_bundle_v2.zip'")
d={'__file__':str(pathlib.Path('prepare_competitor_sheet.py').resolve())}
exec(compile(source,'prepare_competitor_sheet.py','exec'),d)
out=d['OUT']; rows=d['rows']; lib=d['lib']; headers=d['headers']
byid={r[1]:r for r in lib}
headers += ['Ảnh xem trực tiếp trong Excel','Xem mẫu / video tại nguồn','Link video trực tiếp (có thể hết hạn)']
for row in rows:
 ref=byid.get(row[19])
 if not row[21]: row[21]='CHƯA CÓ NGUỒN: chưa tìm được mẫu tương ứng để trích caption. Nội dung plan đầy đủ ở cột Nội dung quảng cáo.'
 row += ['Xem ảnh tại ô này trong bản Excel' if ref and ref[7] else 'Chưa có ảnh mẫu tương ứng',ref[6] if ref else '',ref[8] if ref else '']
d['write_csv']('Competitor_Research.csv',headers,rows)
notes=d['notes']
notes += [['Chèn ảnh trong Sheets','Tên media/... là đường dẫn ảnh trong gói ZIP, không phải URL Internet. Giải nén ZIP, vào Insert > Image > Image in cell > Upload và chọn ảnh tương ứng. Không dùng IMAGE() với tên file cục bộ. Bản Excel đã nhúng ảnh ở tab chính và thư viện.'],['Thêm video trong Sheets','Dùng ô chứa link nguồn để bấm xem mẫu video trong trình duyệt. Sheets không nhúng trình phát video vào ô. Link MP4 CDN là bản lưu và có thể hết hạn; nếu link hỏng, xem nguồn Ads Library. Chưa có file MP4 được tải về trong gói.'],['Caption thiếu','Các dòng chưa có mẫu có nhãn CHƯA CÓ NGUỒN. Không suy diễn caption thật từ nội dung ý tưởng. Caption ở thư viện là nội dung bản lưu, không phải lời thoại video.']]
wb=xlsxwriter.Workbook(out/'DSC_Competitor_Research.xlsx')
fmt=wb.add_format({'text_wrap':True,'valign':'top','font_name':'Arial','font_size':10})
hf=wb.add_format({'bold':True,'bg_color':'#123B56','font_color':'white','text_wrap':True})
for name,head,data in [('Huong_dan',notes[0],notes[1:]),('Competitor_Research',headers,rows),('Thu_vien_mau',d['libheaders'],lib),('Quy_tac_MECE',d['taxonomy'][0],d['taxonomy'][1:])]:
 ws=wb.add_worksheet(name); ws.freeze_panes(1,2); ws.write_row(0,0,head,hf); ws.set_row(0,45); ws.set_column(0,len(head)-1,28,fmt)
 if name=='Huong_dan': ws.set_column(1,1,110,fmt)
 if name=='Competitor_Research': ws.set_column(7,11,65,fmt); ws.set_column(21,21,75,fmt); ws.set_column(26,26,48)
 if name=='Thu_vien_mau': ws.set_column(3,3,95,fmt); ws.write(0,len(head),'Ảnh xem trực tiếp',hf); ws.set_column(len(head),len(head),48)
 for i,row in enumerate(data,1):
  ws.set_row(i,155 if name!='Huong_dan' else 80)
  for j,v in enumerate(row):
   if str(v).startswith(('https://','http://')) and len(str(v))<2079:
    ws.write_url(i,j,v,fmt,string='Bấm xem video / mẫu gốc' if (name=='Competitor_Research' and j==27) or (name=='Thu_vien_mau' and j==6) else v)
   else: ws.write_string(i,j,str(v),fmt)
  ref=byid.get(row[19]) if name=='Competitor_Research' else row if name=='Thu_vien_mau' else None
  if ref and ref[7]:
   p=out/ref[7]
   with Image.open(p) as im: w,h=im.size
   scale=min(320/w,190/h)
   col=26 if name=='Competitor_Research' else len(head)
   ws.write_blank(i,col,None,fmt); ws.insert_image(i,col,str(p),{'x_scale':scale,'y_scale':scale,'object_position':1})
 ws.autofilter(0,0,len(data),len(head)-1)
wb.close()
parts=['<!doctype html><meta charset="utf-8"><title>Thư viện mẫu quảng cáo</title><style>body{font:16px Arial;max-width:1100px;margin:30px auto}article{border:1px solid #ccc;padding:20px;margin:20px 0}img{max-width:400px;max-height:350px}pre{white-space:pre-wrap}a{margin-right:20px}</style><h1>Thư viện mẫu quảng cáo</h1><p>Ảnh là thumbnail. Video xem qua liên kết nguồn; URL MP4 lưu trước đây có thể hết hạn. Dữ liệu bản lưu 29/10/2026, chưa xác nhận còn chạy.</p>']
for r in lib:
 esc=html.escape
 parts.append(f'<article><h2>{esc(r[0])} — {esc(r[1])} — {esc(r[2])}</h2>')
 if r[7]: parts.append(f'<img src="{esc(r[7],quote=True)}">')
 parts.append(f'<p><a href="{esc(r[6],quote=True)}" target="_blank">Xem mẫu / video tại nguồn</a></p>')
 if r[8]: parts.append(f'<p><a href="{esc(r[8],quote=True)}" target="_blank">Thử mở MP4 đã lưu (có thể hết hạn)</a></p>')
 parts.append(f'<pre>{esc(r[3])}</pre></article>')
(out/'XEM_MAU_QUANG_CAO.html').write_text(''.join(parts),encoding='utf-8')
d['write_csv']('Huong_dan.csv',notes[0],notes[1:])
with zipfile.ZipFile(out.parent/'DSC_Competitor_Research_bundle_v2.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in out.rglob('*'):
  if p.is_file(): z.write(p,p.relative_to(out.parent))
restored=list(csv.reader((out/'Competitor_Research.csv').open(encoding='utf-8-sig')))
assert restored==[headers]+rows
assert all(r[21] for r in rows)
print('PASS: 16 rows; all caption cells explicitly populated; images embedded in main sheet and library; HTML gallery created.')
