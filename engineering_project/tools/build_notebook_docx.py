"""Build the Word engineering notebook from 21_ENGINEERING_NOTEBOOK_DRAFT.md, styled like the old
DormMate notebook (TH Sarabun New, centred Week headings, "รูป ..." captions under figures).
Usage: python3 tools/build_notebook_docx.py [old_notebook.docx for member photos] [out.docx]
Run from engineering_project/.
"""
import re, sys, os, subprocess, tempfile, zipfile
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OLD = sys.argv[1] if len(sys.argv) > 1 else None
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_docx", "Engineering_Notebook_WARDEN.docx")
FONT = "TH Sarabun New"
tmp = tempfile.mkdtemp()

md = open(os.path.join(HERE, "21_ENGINEERING_NOTEBOOK_DRAFT.md"), encoding="utf-8").read()

# ---- drop draft-only parts ----
def drop_section(text, title_start):
    i = text.find("\n## " + title_start)
    if i < 0:
        return text
    j = text.find("\n## ", i + 4)
    return text[:i] + (text[j:] if j >= 0 else "\n")

md = md[md.index("\n## หน้าปก"):]                     # header + status notes
for t in ("หน้าปก", "สมาชิกและหน้าที่", "Week 4–14", "สิ่งที่ยังขาดก่อนทำเล่มส่ง"):
    md = drop_section(md, t)
md = re.sub(r"(?m)^---\s*$", "", md)
md = md.replace(" (ร่าง)", "").replace("(ร่าง ", "(")
# a line "รูป ..." directly under an image line becomes its own paragraph
md = re.sub(r"(!\[[^\]]*\]\([^)]*\))\n(รูป )", r"\1\n\n\2", md)
# images: own paragraph, size by orientation (portrait photos capped by height)
md = re.sub(r"(?m)([^\n])\n(!\[)", r"\1\n\n\2", md)
from PIL import Image as _I
def _sz(m):
    alt, path = m.group(1), m.group(2)
    try:
        w, h = _I.open(os.path.join(HERE, path)).size
    except Exception:
        w, h = 4, 3
    if "gantt" in path.lower():
        a = "width=6.2in"
    elif h > w * 1.05:
        a = "height=3.4in"
    else:
        a = "width=%.1fin" % min(5.2, 3.4 * w / h)
    return "![%s](%s){%s}" % (alt, path, a)
md = re.sub(r"!\[([^\]]*)\]\(([^)]*)\)", _sz, md)

# ---- cover + members ----
photos = {}
if OLD and os.path.exists(OLD):
    z = zipfile.ZipFile(OLD)
    for k, n in ((1, "p1"), (2, "p4"), (3, "p3")):          # old member table order: Joo, Gun, Sea
        name = "word/media/image%d.jpeg" % k
        if name in z.namelist():
            fp = os.path.join(tmp, n + ".jpeg"); open(fp, "wb").write(z.read(name)); photos[n] = fp

def ph(k):
    return "![](%s){width=1.2in}" % photos[k] if k in photos else "[รูป]"

cover = f"""::: {{custom-style="CoverTitle"}}
Engineering Notebook
:::

::: {{custom-style="CoverSub"}}
WARDEN (autoDrommate)
:::

::: {{custom-style="CoverSub"}}
หุ่นยนต์กวาดเศษและอ่านมิเตอร์น้ำ/ไฟฟ้าอัตโนมัติ
:::

::: {{custom-style="CoverText"}}
**Team Group: [เลขกลุ่ม]**
:::

::: {{custom-style="CoverText"}}
**Member:** 670610769 · 670610783 · 670610785
:::

| **Mechanic / CAD** | **Firmware** | **Web** | **OCR / AI** |
|---|---|---|---|
| 670610769 | 670610785 | 670610783 | 670610769 |

::: {{custom-style="CoverText"}}
**271391: REAI, CMU** · PROJECT 1-2 2569
:::

::: {{custom-style="CoverText"}}
กำหนดส่ง [รอวันจริง]
:::

# สมาชิกกลุ่ม

|  |  |
|---|---|
| {ph('p1')} | **ชื่อ:** เปี่ยมโชค พร้อมมิตร · **รหัสนักศึกษา:** 670610769 · **หน้าที่:** หัวหน้าโครงการ, Mechanic/CAD, จัดซื้อ, พิมพ์ 3D และประกอบ, ไฟฟ้าและเดินสาย, OCR/AI, Drawing set |
| {ph('p3')} | **ชื่อ:** ศุภณัฐ อุ่นหน้อย · **รหัสนักศึกษา:** 670610785 · **หน้าที่:** Firmware ESP32, ควบคุมมอเตอร์, ระบบนำทาง |
| {ph('p4')} | **ชื่อ:** ศิภูริช วิเศษศรี · **รหัสนักศึกษา:** 670610783 · **หน้าที่:** เว็บ (Start + อยู่มิเตอร์ไหน + ข้อมูลจากหุ่น) |

"""
md = cover + md.replace("\n## ", "\n# ").replace("\n### ", "\n## ").replace("\n#### ", "\n### ")

src = os.path.join(tmp, "nb.md"); open(src, "w", encoding="utf-8").write(md)
mid = os.path.join(tmp, "nb.docx")
subprocess.run(["pandoc", "-f", "markdown-implicit_figures", src, "-o", mid, "--resource-path", HERE], check=True, cwd=HERE)

# ---- post-process ----
d = Document(mid)
sec = d.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.left_margin = sec.right_margin = Inches(1); sec.bottom_margin = Inches(0.79)

def set_font(rpr_owner, size=None, bold=None):
    f = rpr_owner.font
    f.name = FONT
    rpr = rpr_owner.element.get_or_add_rPr() if hasattr(rpr_owner, "element") else None
    if rpr is not None:
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), FONT)
        if size:
            f.size = Pt(size)
            szcs = rpr.find(qn("w:szCs"))
            if szcs is None:
                szcs = OxmlElement("w:szCs"); rpr.append(szcs)
            szcs.set(qn("w:val"), str(int(size * 2)))
        if bold is not None:
            f.bold = bold
            if bold:
                if rpr.find(qn("w:bCs")) is None:
                    rpr.append(OxmlElement("w:bCs"))

SIZES = {"Heading 1": (20, True), "Heading 2": (18, True), "Heading 3": (16, True), "Title": (28, True)}
for st in d.styles:
    try:
        sz, b = SIZES.get(st.name, (16, None))
        set_font(st, sz, b)
        if st.name.startswith("Heading"):
            st.font.color.rgb = RGBColor(0, 0, 0)
            st.font.italic = False
    except Exception:
        pass

def para_has_image(p):
    return bool(p._p.findall(".//" + qn("w:drawing")))

paras = d.paragraphs
prev_img = False
first_h1 = True
for p in paras:
    sname = p.style.name
    pf = p.paragraph_format
    pf.space_after = Pt(4)
    if sname == "Heading 1":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.page_break_before = True
    elif sname == "CoverTitle":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER; pf.space_before = Pt(120 if first_h1 else 0)
        for r in p.runs: set_font(r, 28, True)
        first_h1 = False
    elif sname == "CoverSub":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs: set_font(r, 20, True)
    elif sname == "CoverText":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER; pf.space_before = Pt(10)
        for r in p.runs: set_font(r, 18)
    if para_has_image(p) and sname not in ("Heading 1",):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.keep_with_next = True
        prev_img = True
        continue
    if prev_img and p.text.startswith("รูป"):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    prev_img = False
    for r in p.runs:
        if sname not in ("CoverTitle", "CoverSub", "CoverText"):
            set_font(r, None)

def border_table(t):
    tbl = t._tbl
    tblPr = tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
        b.append(e)
    tblPr.append(b)

for ti, t in enumerate(d.tables):
    border_table(t)
    member = ti == 1
    for ri, row in enumerate(t.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    set_font(r, 14)
                    if ri == 0 and not member:
                        r.bold = True
            if ri == 0 and not member:
                tcPr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "D9E2F3")
                tcPr.append(shd)
    if ti == 0:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
# member table: name / id / role on separate lines
mt = d.tables[1]
for row in mt.rows:
    cell = row.cells[1]
    for p in cell.paragraphs:
        for r in p.runs:
            if r.text.strip() in ("รหัสนักศึกษา:", "หน้าที่:"):
                nr = OxmlElement("w:r"); nr.append(OxmlElement("w:br")); r._r.addprevious(nr)
            if "·" in r.text:
                r.text = r.text.replace(" · ", "").replace(" ·", "").replace("· ", "")
    row.cells[0].width = Inches(1.5); row.cells[1].width = Inches(4.7)
# page number top right
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = hp.add_run()
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); run._r.append(fc)
    else:
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
set_font(run, 14)
sec.different_first_page_header_footer = True

os.makedirs(os.path.dirname(OUT), exist_ok=True)
d.save(OUT)
print(OUT)
