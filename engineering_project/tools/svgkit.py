"""ตัวช่วยวาด SVG สำหรับผังไฟ/layout (ใช้ฟอนต์ Loma สำหรับภาษาไทย)"""
COLORS = ["#c0392b", "#1f618d", "#239b56", "#7d3c98", "#555", "#d35400"]

class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []
    def add(self, s): self.items.append(s)
    def text(self, x, y, s, fs=12, fill="#000", anchor="start", bold=False):
        b = ' font-weight="bold"' if bold else ''
        self.add(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{fill}" text-anchor="{anchor}"{b}>{s}</text>')
    def box(self, x, y, w, h, lines, fill="#eee", fs=12, tc="#000", dash=False, stroke="#333", rx=8):
        d = ' stroke-dasharray="6,4"' if dash else ''
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{d}/>')
        lh = fs * 1.2
        y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + fs * 0.35
        for i, s in enumerate(lines):
            self.text(x + w / 2, round(y0 + i * lh, 1), s, fs, tc, "middle")
    def line(self, pts, color="#c0392b", w=3, arrow=True, dash=False):
        p = " ".join(f"{a},{b}" for a, b in pts)
        m = f' marker-end="url(#a{color[1:]})"' if arrow else ''
        d = ' stroke-dasharray="7,5"' if dash else ''
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}"{d}{m}/>')
    def save(self, path):
        defs = "".join(
            f'<marker id="a{c[1:]}" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">'
            f'<path d="M0,0 L10,4 L0,8 z" fill="{c}"/></marker>' for c in COLORS)
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" font-family="Loma, sans-serif"><defs>{defs}</defs>'
               f'<rect width="100%" height="100%" fill="white"/>' + "".join(self.items) + '</svg>')
        open(path, "w", encoding="utf-8").write(out)
