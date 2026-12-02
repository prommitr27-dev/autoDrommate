"""Draw C1/C2 capacitor hookup (22 V2/V3) -> wiring/capacitors_C1_C2.svg/.png
Run: python engineering_project/tools/draw_capacitors.py (needs playwright for png)"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / 'wiring'

def cap(x, y, label, val):
    # electrolytic can, stripe (-) on the right side
    return f'''
<g>
 <rect x="{x}" y="{y}" width="70" height="110" rx="10" fill="#1f4fa3" stroke="#000"/>
 <rect x="{x+50}" y="{y}" width="20" height="110" rx="6" fill="#c9d3e6"/>
 <text x="{x+60}" y="{y+40}" font-size="22" text-anchor="middle" fill="#000">−</text>
 <text x="{x+60}" y="{y+70}" font-size="22" text-anchor="middle" fill="#000">−</text>
 <text x="{x+25}" y="{y+50}" font-size="15" fill="#fff" text-anchor="middle">{val}</text>
 <text x="{x+25}" y="{y+70}" font-size="13" fill="#fff" text-anchor="middle">16V</text>
 <line x1="{x+18}" y1="{y+110}" x2="{x+18}" y2="{y+190}" stroke="#888" stroke-width="4"/>
 <line x1="{x+55}" y1="{y+110}" x2="{x+55}" y2="{y+165}" stroke="#888" stroke-width="4"/>
 <text x="{x+18}" y="{y+210}" font-size="16" text-anchor="middle">+ ขายาว</text>
 <text x="{x+62}" y="{y+185}" font-size="16" text-anchor="start">− ขาสั้น/ฝั่งแถบ</text>
 <text x="{x+35}" y="{y-12}" font-size="20" font-weight="bold" text-anchor="middle">{label}</text>
</g>'''

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="560" font-family="Loma, sans-serif">
<rect width="1100" height="560" fill="#fff"/>
<text x="550" y="40" font-size="26" font-weight="bold" text-anchor="middle">การต่อตัวเก็บประจุ C1 / C2 (WARDEN, 22 §V2 §V3)</text>
<!-- C1 -->
<text x="270" y="85" font-size="20" text-anchor="middle">C1 คร่อมขั้วสกรูเขียว PCA9685 (ไฟเซอร์โว)</text>
<rect x="110" y="380" width="320" height="120" fill="#2b6e3f" rx="8"/>
<text x="270" y="480" font-size="18" fill="#fff" text-anchor="middle">PCA9685</text>
<rect x="190" y="380" width="160" height="50" fill="#3aa35a" stroke="#000"/>
<text x="230" y="412" font-size="18" text-anchor="middle">V+</text><text x="310" y="412" font-size="18" text-anchor="middle">GND</text>
{cap(200,150,"C1","1000µF")}
<line x1="218" y1="340" x2="230" y2="390" stroke="#888" stroke-width="4"/>
<line x1="255" y1="315" x2="310" y2="390" stroke="#888" stroke-width="4"/>
<line x1="230" y1="430" x2="40" y2="430" stroke="#e07b00" stroke-width="5"/>
<line x1="310" y1="430" x2="310" y2="530" stroke="#000" stroke-width="5"/>
<line x1="310" y1="530" x2="40" y2="530" stroke="#000" stroke-width="5"/>
<text x="45" y="422" font-size="15">ส้ม จาก MINI560 OUT+</text>
<text x="45" y="522" font-size="15">ดำ จาก MINI560 OUT−</text>
<!-- C2 -->
<text x="820" y="85" font-size="20" text-anchor="middle">C2 คร่อมขา 5V–GND บอร์ดขยาย ESP32</text>
<rect x="660" y="380" width="320" height="120" fill="#333" rx="8"/>
<text x="820" y="480" font-size="18" fill="#fff" text-anchor="middle">บอร์ดขยาย ESP32</text>
<rect x="740" y="380" width="160" height="50" fill="#ffd34d" stroke="#000"/>
<text x="780" y="412" font-size="18" text-anchor="middle">5V</text><text x="860" y="412" font-size="18" text-anchor="middle">GND</text>
{cap(750,150,"C2","470µF")}
<line x1="768" y1="340" x2="780" y2="390" stroke="#888" stroke-width="4"/>
<line x1="805" y1="315" x2="860" y2="390" stroke="#888" stroke-width="4"/>
<line x1="780" y1="430" x2="560" y2="430" stroke="#e07b00" stroke-width="5"/>
<line x1="860" y1="430" x2="860" y2="530" stroke="#000" stroke-width="5"/>
<line x1="860" y1="530" x2="560" y2="530" stroke="#000" stroke-width="5"/>
<text x="565" y="422" font-size="15">ส้ม จาก Mini360 OUT+</text>
<text x="565" y="522" font-size="15">ดำ จาก Mini360 OUT−</text>
<text x="550" y="250" font-size="17" text-anchor="middle" fill="#b00000">กลับขั้ว = ร้อน บวม แตก</text>
<text x="550" y="275" font-size="17" text-anchor="middle" fill="#b00000">เช็กแถบ − ก่อนบัดกรี, ขาให้สั้นที่สุด</text>
</svg>'''
OUT.mkdir(exist_ok=True)
(OUT / 'capacitors_C1_C2.svg').write_text(svg, encoding='utf-8')
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1100, 'height': 560}, device_scale_factor=2)
        pg.set_content(svg); pg.screenshot(path=str(OUT / 'capacitors_C1_C2.png')); b.close()
except Exception as e:
    print('png skipped:', e)
print('done')
