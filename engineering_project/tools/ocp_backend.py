"""OCP backend matching the G interface used by the Fusion scripts' *_geometry(G) functions (robot coords, mm)."""
import math
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_Copy
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir, gp_Trsf, gp_Ax3
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID


class G:
    @staticmethod
    def box(x0, y0, z0, x1, y1, z1):
        return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(y0, y1), min(z0, z1)), gp_Pnt(max(x0, x1), max(y0, y1), max(z0, z1))).Shape()

    @staticmethod
    def obox(c, u, v, lu, lv, lw):
        w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        b = BRepPrimAPI_MakeBox(gp_Pnt(-lu / 2, -lv / 2, -lw / 2), lu, lv, lw).Shape()
        t = gp_Trsf()
        t.SetTransformation(gp_Ax3(gp_Pnt(*c), gp_Dir(*w), gp_Dir(*u)), gp_Ax3())
        return BRepBuilderAPI_Transform(b, t, True).Shape()

    @staticmethod
    def cyl(p0, p1, d):
        v = [p1[i] - p0[i] for i in range(3)]
        L = math.sqrt(sum(k * k for k in v))
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p0), gp_Dir(*v)), d / 2, L).Shape()

    @staticmethod
    def cone(p0, p1, d0, d1):
        v = [p1[i] - p0[i] for i in range(3)]
        L = math.sqrt(sum(k * k for k in v))
        return BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(*p0), gp_Dir(*v)), d0 / 2, d1 / 2, L).Shape()

    union = staticmethod(lambda a, b: BRepAlgoAPI_Fuse(a, b).Shape())
    diff = staticmethod(lambda a, b: BRepAlgoAPI_Cut(a, b).Shape())
    inter = staticmethod(lambda a, b: BRepAlgoAPI_Common(a, b).Shape())
    copy = staticmethod(lambda a: BRepBuilderAPI_Copy(a).Shape())


def vol(s):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, g)
    return g.Mass() / 1000.0


def nsolids(s):
    e, n = TopExp_Explorer(s, TopAbs_SOLID), 0
    while e.More():
        n += 1
        e.Next()
    return n


def load_script(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("fscript", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
