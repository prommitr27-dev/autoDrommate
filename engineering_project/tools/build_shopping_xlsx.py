# สร้าง SHOPPING_LIST.xlsx จาก SHOPPING_LIST.md (หมวด A0 สั่งแล้ว, A, A2, B, ซื้อเมื่อทดสอบไม่ผ่าน) — รันใหม่ทุกครั้งที่แก้ .md
import os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'SHOPPING_LIST.md')
OUT = os.path.join(HERE, '..', 'SHOPPING_LIST.xlsx')
F = 'Arial'
lines = open(SRC, encoding='utf-8').read().splitlines()
sec = None; rows = []; extra = []
for ln in lines:
    if ln.startswith('## '):
        t = ln[3:].strip()
        sec = ('A0' if t.startswith('A0') else 'A' if t.startswith('A.') else 'A2' if t.startswith('A2') else 'B' if t.startswith('B.') else
               'IF' if t.startswith('ซื้อเฉพาะ') else 'F' if t.startswith('F.') else None)
        continue
    if sec == 'IF' and ln.startswith('- '):
        name, _, note = ln[2:].partition(':')
        rows.append(('ซื้อเมื่อทดสอบไม่ผ่าน', name.strip(), '1', '', note.strip()))
        continue
    if sec == 'A0' and ln.startswith('| ✔ | ') and not ln.startswith('| ✔ | ของ'):
        c = [x.strip() for x in ln.strip('|').split('|')]
        rows.append(('A0 ได้รับแล้ว', c[1], c[2], c[3], c[4]))
        continue
    if sec and ln.startswith('| ☐'):
        c = [x.strip() for x in ln.strip('|').split('|')]
        if sec == 'F':
            rows.append(('F น็อตซื้อหน้าร้าน', c[1], c[2], '', 'ใช้จริง ' + c[3] + ' · ' + c[4]))
        elif sec == 'B':
            rows.append(('B มอเตอร์แปรง', c[1], c[2], '', c[3]))
        else:
            rows.append(({'A': 'A ชุดเซนเซอร์ (ซื้อแน่นอน)', 'A2': 'A2 ไฟฟ้า / น็อต / วัสดุ'}[sec], c[1], c[2], c[3], c[4]))
def clean(s):
    return re.sub(r'\*\*|`', '', s)
def price_lo_hi(p):
    nums = [float(x.replace(',', '')) for x in re.findall(r'(\d[\d,]*)', p)] if '฿' in p else []
    if not nums: return None, None
    return nums[0], nums[-1]
wb = Workbook(); ws = wb.active; ws.title = 'ของที่ต้องซื้อ'
ws['A1'] = 'รายการของที่ต้องซื้อ — autoDrommate'; ws['A1'].font = Font(name=F, bold=True, size=14)
ws['A2'] = 'สร้างจาก engineering_project/SHOPPING_LIST.md · ราคา = ราคาเว็บ 23 พ.ย. 2026 [ต้องเช็กอีกครั้ง] ยกเว้น A0 = ราคาจริงตามออเดอร์ 3 ธ.ค. · ช่องเหลือง = กรอกเองได้'
ws['A2'].font = Font(name=F, size=9, italic=True)
ws['A3'] = 'บัญชีรายจ่าย: ตารางบันทึกรายจ่าย_หาร3 (ภายนอก Git; รายการนี้เป็นแผนซื้อ)'
ws['A3'].hyperlink = 'https://docs.google.com/spreadsheets/d/1wDNVgA-la2651TVkEt3lhcoY6j3q00uALXXpvXfmnJU/edit'
ws['A3'].font = Font(name=F, size=10, color='0563C1', underline='single')
H = ['ซื้อแล้ว', 'หมวด', 'ของ', 'จำนวน', 'ราคาประมาณ (ข้อความ)', 'ราคาต่ำ ฿', 'ราคาสูง ฿', 'ราคาจริง ฿', 'ร้าน / ลิงก์', 'หมายเหตุ']
for i, h in enumerate(H, 1):
    c = ws.cell(4, i, h); c.font = Font(name=F, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='404040')
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
thin = Side(style='thin', color='BFBFBF'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
yel = PatternFill('solid', fgColor='FFF2CC')
dv = DataValidation(type='list', formula1='"☐,✔"', allow_blank=True); ws.add_data_validation(dv)
r = 5; first = r
colors = {'F': 'FFF2CC', 'A0': 'C6E0B4', 'A': 'DDEBF7', 'A2': 'E2EFDA', 'B': 'FCE4D6', 'ซ': 'EDEDED'}
for cat, name, qty, price, note in rows:
    done = cat.startswith('A0')
    lo, hi = price_lo_hi(price)
    real = None
    if done:  # ราคาจริงตามออเดอร์: ตัวเลขหลัง "=" ถ้ามี ไม่งั้นตัวเลขเดียว
        real = hi if '=' in price else lo; lo = hi = real
    vals = ['✔' if done else '☐', cat, clean(name), clean(qty), clean(price), lo, hi, real,
            'Shopee MASSMORE (ยอดออเดอร์ ฿729)' if done else None, clean(note)]
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.font = Font(name=F, size=10); c.border = bd
        c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if i in (1, 4) else None)
    ws.cell(r, 2).fill = PatternFill('solid', fgColor=colors.get(cat.split()[0] if cat[0] != 'ซ' else 'ซ', 'FFFFFF'))
    for i in (1, 8, 9): ws.cell(r, i).fill = yel
    dv.add(ws.cell(r, 1))
    for i in (6, 7, 8): ws.cell(r, i).number_format = '#,##0'
    r += 1
last = r - 1
ws.cell(r + 1, 3, 'รวมเฉพาะรายการที่มีราคา (ไม่รวม "ซื้อเมื่อทดสอบไม่ผ่าน")').font = Font(name=F, bold=True)
for col in (6, 7, 8):
    L = 'FGH'[col - 6]
    c = ws.cell(r + 1, col, f'=SUMIFS({L}{first}:{L}{last},B{first}:B{last},"<>ซื้อเมื่อทดสอบไม่ผ่าน")'); c.font = Font(name=F, bold=True); c.number_format = '#,##0'
ws.cell(r + 2, 3, 'จำนวนรายการ / ซื้อแล้ว').font = Font(name=F, bold=True)
ws.cell(r + 2, 6, f'=COUNTA(C{first}:C{last})'); ws.cell(r + 2, 7, f'=COUNTIF(A{first}:A{last},"✔")')
ws.cell(r + 3, 3, 'งบรวมโครงการ ฿6,000 (ไม่รวม ESP32, Pi 5, กล้อง) [จริง Joo]').font = Font(name=F, size=9, italic=True)
for k, w in zip('ABCDEFGHIJ', (8, 24, 46, 14, 16, 10, 10, 11, 22, 60)): ws.column_dimensions[k].width = w
ws.freeze_panes = 'C5'
ws.auto_filter.ref = f'A4:J{last}'
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
# แผ่น 2: มีแล้ว
w2 = wb.create_sheet('มีแล้ว')
w2['A1'] = 'ของที่มีแล้ว (ไม่ต้องซื้อ)'; w2['A1'].font = Font(name=F, bold=True, size=13)
txt = next((l for l in lines if l.startswith('Pi 5 (')), '')
for i, it in enumerate([x.strip() for x in txt.split('·') if x.strip()], 3):
    w2.cell(i, 1, clean(it)).font = Font(name=F, size=10)
w2.column_dimensions['A'].width = 90
insert_row = w2.max_row + 2
w2.cell(insert_row, 1, 'อินเสิร์ต M3 OD4 L5: ได้รับ10ตัว [Joo17ธ.ค.2026]; ทดลอง6รู+ใช้จริง4=10 ไม่มีสำรอง')
w2.cell(insert_row, 1).font = Font(name=F, size=10)
w2.cell(insert_row, 1).alignment = Alignment(wrap_text=True, vertical='top')
w2.row_dimensions[insert_row].height = 32
wb.save(OUT)
print('รายการ', len(rows), '→', OUT)
