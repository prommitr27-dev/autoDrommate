"""Render a PNG preview of the Gantt sheet (reads the built xlsx, paints the same fills).
Usage: python3 render_gantt_png.py <gantt.xlsx> <out.png>
"""
import sys, datetime as dt
from openpyxl import load_workbook
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
wb = load_workbook(src)
ws = wb["Gantt"]
team = {r[0]: r[1] for r in wb["ทีม"].iter_rows(min_row=4, max_row=8, values_only=True) if r[0]}
DC = 11; ND = 98; START = dt.date(2026, 11, 25)
FONT = "/usr/share/fonts/opentype/tlwg/Loma.otf"; FONTB = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
f = ImageFont.truetype(FONT, 15); fb = ImageFont.truetype(FONTB, 15); ft = ImageFont.truetype(FONTB, 22); fs = ImageFont.truetype(FONT, 11)

def rgb(cell):
    c = cell.fill.fgColor.rgb if cell.fill and cell.fill.fill_type == "solid" else None
    if not isinstance(c, str) or c in ("00000000",):
        return None
    return "#" + c[-6:]

def fix(t):  # Loma lacks these glyphs
    for a, b in (("≤", "<="), ("≥", ">="), ("→", "->"), ("↔", "<->"), ("–", "-")):
        t = t.replace(a, b)
    return t

def who(r):
    a, b = ws.cell(r, 3).value, ws.cell(r, 4).value
    s = team.get(a, a or "")
    return s + (" / " + team.get(b, b) if b else "")

# collect rows: section headers and task pairs, until legend
rows = []
r = 7
while r <= ws.max_row:
    a = ws.cell(r, 1).value
    if a is None and ws.cell(r, 11).value is None:
        break
    if ws.cell(r, 11).value == "แผน":
        rows.append(("task", r)); r += 2
    elif a:
        rows.append(("sec", r)); r += 1
    else:
        r += 1

W_NUM, W_TASK, W_WHO, W_PCT, W_LBL, DW = 48, 470, 105, 60, 44, 13
X0 = W_NUM + W_TASK + W_WHO + W_PCT + W_LBL + 10
RH = 18; HDR = 110
H = HDR + sum(2 * RH if k == "task" else RH + 4 for k, _ in rows) + 60
W = X0 + ND * DW + 10
img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
d.text((10, 8), ws["A1"].value, font=ft, fill="black")
d.text((10, 40), ws["A2"].value, font=f, fill="#444")
# week + day headers
for w in range(14):
    x = X0 + w * 7 * DW
    d.rectangle([x, 66, x + 7 * DW, 84], fill="#404040", outline="white")
    d.text((x + 4, 67), f"สัปดาห์ {w+1}", font=fs, fill="white")
for i in range(ND):
    day = START + dt.timedelta(days=i); x = X0 + i * DW
    hc = rgb(ws.cell(5, DC + i)) or "#F2F2F2"
    d.rectangle([x, 86, x + DW - 1, 104], fill=hc, outline="#DDD")
    d.text((x + 1, 88), str(day.day), font=ImageFont.truetype(FONT, 9), fill="black")
for t, xx in (("ลำดับ", 6), ("งาน", W_NUM + 6), ("ผู้รับผิดชอบ", W_NUM + W_TASK + 4), ("% เสร็จ", W_NUM + W_TASK + W_WHO + 4)):
    d.text((xx, 86), t, font=fb, fill="black")
today_i = (dt.date.today() - START).days
y = HDR
for kind, r in rows:
    if kind == "sec":
        col = rgb(ws.cell(r, 1)) or "#404040"
        d.rectangle([0, y, W, y + RH + 2], fill=col)
        d.text((6, y + 1), str(ws.cell(r, 1).value), font=fb, fill="white")
        y += RH + 4; continue
    num, task = ws.cell(r, 1).value, fix(ws.cell(r, 2).value or "")
    pct = ws.cell(r, 9).value or 0
    while d.textlength(task, font=f) > W_TASK - 10:
        task = task[:-2]
    if task != fix(ws.cell(r, 2).value or ""):
        task = task.rstrip() + "…"
    d.rectangle([0, y, X0 - 2, y + 2 * RH - 1], fill="#FAFAFA" if rows.index((kind, r)) % 2 else "white")
    d.text((6, y + 9), str(num), font=f, fill="black")
    d.text((W_NUM + 4, y + 9), task, font=f, fill="black")
    d.text((W_NUM + W_TASK + 4, y + 9), who(r), font=f, fill="black")
    d.text((W_NUM + W_TASK + W_WHO + 6, y + 9), f"{round(pct*100)}%", font=fb if pct >= 1 else f, fill="#2E7D32" if pct >= 1 else "black")
    d.text((X0 - W_LBL - 6, y + 1), "แผน", font=fs, fill="#666"); d.text((X0 - W_LBL - 6, y + RH + 1), "จริง", font=fs, fill="#666")
    for k in range(2):
        for i in range(ND):
            c = ws.cell(r + k, DC + i); fc = rgb(c); x = X0 + i * DW; yy = y + k * RH
            d.rectangle([x, yy, x + DW - 1, yy + RH - 1], fill=fc or "white", outline="#EEE")
            if c.value == "◆":
                d.text((x + 1, yy + 1), "◆", font=fs, fill="white")
    d.line([0, y + 2 * RH - 1, W, y + 2 * RH - 1], fill="#DDD")
    y += 2 * RH
if 0 <= today_i < ND:
    x = X0 + today_i * DW + DW // 2
    d.line([x, 84, x, y], fill="#E91E63", width=2)
# legend
lx = 10; ly = y + 18
for col, t in (("#A9D08E", "แผน"), ("#B4A7D6", "ทำจริงตามแผน"), ("#F4B183", "ทำจริงเลยกำหนด"), ("#FF5B5B", "เลยวันในแผน ยังไม่ได้ทำ"), ("#404040", "จุดสำคัญ (milestone)"), ("#E91E63", "วันนี้")):
    d.rectangle([lx, ly, lx + 18, ly + 16], fill=col); d.text((lx + 24, ly - 1), t, font=f, fill="black"); lx += 40 + int(d.textlength(t, font=f))
img.save(out)
print(out, img.size)
