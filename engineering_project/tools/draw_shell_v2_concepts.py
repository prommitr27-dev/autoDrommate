"""Shell v2 styling concepts (2026-11-20): v1 box vs A (re-shaped cover + trim parts) vs B (add-on kit on v1).
Coordinates as in the Fusion scripts: x 0-250 left->right, y = distance from robot front, z from floor-A underside (ground -10).
Concept only: block-level geometry for looks, not a CAD source. Run: python3 draw_shell_v2_concepts.py
"""
import os
import numpy as np
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt, gp_Vec, gp_Ax2, gp_Dir

OUT = os.path.join(os.path.dirname(__file__), "..", "layout")

WHITE = (0.93, 0.94, 0.95)
DARK = (0.17, 0.18, 0.20)
TYRE = (0.10, 0.10, 0.11)
BLUE = (0.10, 0.45, 0.95)
LED = (0.75, 0.90, 1.00)
GLASS = (0.05, 0.06, 0.08)


def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()


def prism(pts, axis, a0, a1):
    """Extrude a 2D polygon. axis 'x': pts are (y,z); 'y': (x,z); 'z': (x,y)."""
    poly = BRepBuilderAPI_MakePolygon()
    for p in pts:
        if axis == "x":
            poly.Add(gp_Pnt(a0, p[0], p[1]))
        elif axis == "y":
            poly.Add(gp_Pnt(p[0], a0, p[1]))
        else:
            poly.Add(gp_Pnt(p[0], p[1], a0))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire()).Face()
    v = {"x": gp_Vec(a1 - a0, 0, 0), "y": gp_Vec(0, a1 - a0, 0), "z": gp_Vec(0, 0, a1 - a0)}[axis]
    return BRepPrimAPI_MakePrism(face, v).Shape()


def cyl_x(xc0, xc1, y, z, r):
    ax = gp_Ax2(gp_Pnt(xc0, y, z), gp_Dir(1, 0, 0))
    return BRepPrimAPI_MakeCylinder(ax, r, xc1 - xc0).Shape()


common = lambda a, b: BRepAlgoAPI_Common(a, b).Shape()
cut = lambda a, b: BRepAlgoAPI_Cut(a, b).Shape()
fuse = lambda a, b: BRepAlgoAPI_Fuse(a, b).Shape()


def tris(shape):
    BRepMesh_IncrementalMesh(shape, 0.8, False, 0.3, True)
    out = []
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        f = TopoDS.Face(exp.Current())
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(f, loc)
        if t is not None:
            tr = loc.Transformation()
            P = [t.Node(i).Transformed(tr) for i in range(1, t.NbNodes() + 1)]
            P = np.array([[p.X(), p.Y(), p.Z()] for p in P])
            rev = f.Orientation() == TopAbs_REVERSED
            for i in range(1, t.NbTriangles() + 1):
                a, b, c = t.Triangle(i).Get()
                tri = P[[a - 1, c - 1, b - 1]] if rev else P[[a - 1, b - 1, c - 1]]
                out.append(tri)
        exp.Next()
    return out


# ---------- common parts ----------
def lower_body(skirt_col):
    """Lower body as built in v1.1: skirt sides + rear, corner front faces, floor rib, brush guard, brush, deck edge."""
    sides = fuse(box(22.6, 0, 0, 25, 250, 45), box(225, 0, 0, 227.4, 250, 45))
    for xa, xb in ((0, 37), (213, 250)):
        sides = cut(sides, box(xa, 72, -20, xb, 148, 62))
    rear = box(25, 246, 0, 225, 250, 45)
    corners = fuse(box(25, 0, 15, 43.5, 2.4, 45), box(206.5, 0, 15, 225, 2.4, 45))
    floor = box(25, 0, 0, 225, 246, 5)
    floor = cut(floor, box(48, -1, -1, 202, 52, 6))               # brush slot in floor A
    rib = box(25, 0, 5, 225, 3, 15)
    guard = cut(cyl_x(50, 200, 30, 10, 24), cyl_x(49, 201, 30, 10, 22))
    guard = common(guard, box(50, 0, 5.5, 200, 52, 40))
    brush = cyl_x(50, 200, 30, 10, 19.5)
    deck = box(25, 10, 45, 225, 245, 49)
    inner = box(25.5, 4, 5, 224.5, 245, 45)                       # dark interior seen through gaps
    return [(sides, skirt_col), (rear, skirt_col), (corners, skirt_col), (floor, DARK), (rib, DARK),
            (guard, (0.35, 0.37, 0.40)), (brush, (0.08, 0.08, 0.09)), (deck, DARK), (inner, (0.12, 0.12, 0.13))]


def wheels():
    return [cyl_x(4, 33, 110, 25.5, 32.5), cyl_x(217, 246, 110, 25.5, 32.5)]


def hubs():
    return [cyl_x(2.5, 4.5, 110, 25.5, 18), cyl_x(245.5, 247.5, 110, 25.5, 18)]


def pantilt():
    parts = [(box(103, 76, 110, 147, 108, 122), DARK),      # base
             (box(113, 84, 122, 137, 100, 150), DARK),      # servo stack
             (box(74, 79, 152, 176, 106, 178.5), DARK),     # Brio OCR 102 x 26.5 x 27 [spec]
             (cyl_x(124, 126, 78, 165, 1), GLASS)]
    lens = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(125, 79.5, 165), gp_Dir(0, -1, 0)), 7, 1.5).Shape()
    parts.append((lens, GLASS))
    return parts


def brio_nav(y_face):
    # visible part of the nav Brio behind the front window
    return [(box(80, y_face - 0.6, 80, 170, y_face + 0.4, 101), GLASS)]


# ---------- v1 ----------
def model_v1():
    cover = box(26, 7.6, 49, 224, 245, 110)
    cover = cut(cover, box(93, 70, 100, 157, 114, 120))
    parts = lower_body(DARK) + [(cover, WHITE)]
    parts += [(w, TYRE) for w in wheels()] + [(h, (0.5, 0.5, 0.52)) for h in hubs()]
    parts += pantilt() + brio_nav(7.6)
    return parts


# ---------- A: re-shaped cover + trim parts ----------
SIDE_CH = 15     # 45 deg chamfer on the long top edges
REAR_CH = 18
FRONT_CH = 6     # small: nav Brio sits up to z 104 behind the front wall


def cover_a():
    # side profile (y,z): small front chamfer, long rear chamfer, front face leans back 4 mm at the top
    side = [(7.6, 49), (7.6, 96), (11.6, 104), (11.6 + FRONT_CH, 110), (245 - REAR_CH, 110), (245, 92), (245, 49)]
    front = [(26, 49), (26, 110 - SIDE_CH), (26 + SIDE_CH, 110), (224 - SIDE_CH, 110), (224, 110 - SIDE_CH), (224, 49)]
    c = common(prism(side, "x", 20, 230), prism(front, "y", 0, 250))
    # top view: corner cuts 10 x 10 at the four vertical edges
    top = [(36, 7.6), (214, 7.6), (224, 17.6), (224, 235), (214, 245), (36, 245), (26, 235), (26, 17.6)]
    c = common(c, prism(top, "z", 40, 120))
    c = cut(c, box(93, 70, 100, 157, 114, 120))                   # pan-tilt opening (as v1)
    c = cut(c, box(60, 140, 109, 190, 200, 111))                  # 1 mm recessed top panel line
    return c


def model_a():
    parts = lower_body(WHITE) + [(cover_a(), WHITE)]
    # front grille (decor, 10 % infill): closes the gap above the brush guard, z 18-45, in front of the guard
    gr = box(43.5, -0.5, 18, 206.5, 2.4, 45)
    for zz in (23, 30, 37):
        gr = cut(gr, box(60, -2, zz, 190, 1.2, zz + 3))
    parts.append((gr, DARK))
    parts += [(w, TYRE) for w in wheels()] + [(h, (0.5, 0.5, 0.52)) for h in hubs()]
    # dark face plate (decor, 10 % infill): framed window + two LED bar slots
    face = prism([(40, 52), (210, 52), (210, 96), (196, 103), (54, 103), (40, 96)], "y", 4.6, 7.6)
    face = cut(face, box(78, 0, 78, 172, 10, 103))
    parts.append((face, DARK))
    parts += [(prism([(46, 86), (72, 86), (68, 92), (46, 92)], 'y', 4.2, 4.8), LED), (prism([(178, 86), (204, 86), (204, 92), (182, 92)], 'y', 4.2, 4.8), LED)]
    parts += brio_nav(5.0)
    # wheel fenders (decor, 10 % infill): arch pods over the tyres
    for xa, xb in ((3, 34), (216, 247)):
        f = cut(cyl_x(xa, xb, 110, 25.5, 41), cyl_x(xa - 1, xb + 1, 110, 25.5, 37))
        f = common(f, box(xa, 60, 46, xb, 160, 80))
        parts.append((f, DARK))
    # blue accent stripes in the side chamfer / side wall (insert strip, decor)
    for x in (25.6, 224.4):
        s = prism([(150, 62), (205, 92), (213, 92), (158, 62)], "x", x - 0.6, x + 0.6)
        parts.append((s, BLUE))
    parts += pantilt()
    return parts


# ---------- B: add-on kit on the v1 box ----------
def model_b():
    parts = model_v1()
    # front visor plate with bevelled top, LED slots
    vis = prism([(30, 50), (220, 50), (220, 104), (205, 114), (45, 114), (30, 104)], "y", 3.6, 7.6)
    vis = cut(vis, box(78, 0, 78, 172, 10, 103))
    parts.append((vis, DARK))
    parts += [(box(40, 3.2, 58, 76, 3.8, 64), LED), (box(174, 3.2, 58, 210, 3.8, 64), LED)]
    parts += brio_nav(4.0)
    # side trim fins along the top edges (fake chamfer look)
    for x0, x1 in ((22, 26), (224, 228)):
        fin = prism([(20, 100), (230, 100), (230, 112), (20, 112)], "x", x0, x1)
        parts.append((fin, DARK))
    for xa, xb in ((3, 34), (216, 247)):
        f = cut(cyl_x(xa, xb, 110, 25.5, 41), cyl_x(xa - 1, xb + 1, 110, 25.5, 37))
        f = common(f, box(xa, 60, 46, xb, 160, 80))
        parts.append((f, DARK))
    for x in (21.4, 228.6):
        parts.append((prism([(150, 62), (205, 92), (213, 92), (158, 62)], "x", x - 0.6, x + 0.6), BLUE))
    return parts


# ---------- export for tools/render_shell_v2.js (three.js in headless Chromium) ----------
EXTRA = {}


def estop():
    return [(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(200, 210, 109), gp_Dir(0, 0, 1)), 14, 4).Shape(), (0.95, 0.80, 0.10)),
            (BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(200, 210, 113), gp_Dir(0, 0, 1)), 11, 9).Shape(), (0.85, 0.08, 0.08))]


def export(models, path):
    import json
    out = []
    for name, parts in models:
        ps = []
        for shape, col in parts:
            pos = []
            for t in tris(shape):
                for v in t:
                    # three.js: X = x - 125, Y = z + 10 (ground 0), Z = 125 - y (front = +Z)
                    pos += [round(v[0] - 125, 2), round(v[2] + 10, 2), round(125 - v[1], 2)]
            if pos:
                ps.append({"c": col, "p": pos})
        out.append({"name": name, "parts": ps})
    json.dump(out, open(path, "w"))
    print(path, sum(len(p["p"]) for m in out for p in m["parts"]) // 9, "triangles")


def main():
    import sys
    models = [("v1", model_v1() + estop()), ("A", model_a() + estop()), ("B", model_b() + estop())]
    export(models, sys.argv[1] if len(sys.argv) > 1 else "shell_v2_scene.json")


if __name__ == "__main__":
    main()
