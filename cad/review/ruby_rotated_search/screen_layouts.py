"""Screen temporary Ruby layouts against robot-space v125 mesh slices and seat estimates.

Native CAD is still needed for exact face guards, solids and floor roof checks.
Angles are measured from robot +X toward +Y, along the PCB toward the JST.
The nominal head is the transverse PCB centre at the measured head station.
"""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
import trimesh


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "cad" / "bridge" / "results"
CATALOG = ROOT / "cad" / "print_packages" / "v125_hole_cleanup_2026-12-23" / "assembly_print_catalog.json"
CELL = .2
X0, Y0 = 16, -12
GRID = (1091, 431)
SLICES = {
    "module": (-4, 3),
    "wire": (-1, 3),
    "tool": (5.01, 20),
    "roof": (4.87, 4.92),
    "fixed_floor": (-4, 3),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def mesh_robot(part):
    path = CATALOG.parent / part["file"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == part["sha256"], path
    mesh = trimesh.load_mesh(path)
    assert mesh.is_watertight, path
    transform = np.diag([1, -1, 1, 1]) @ np.linalg.inv(part["transform_from_fusion"])
    mesh.apply_transform(transform)
    return mesh


def clip(vertices, z, keep_above):
    if len(vertices) == 0:
        return vertices
    clipped = []
    prior = vertices[-1]
    for point in vertices:
        prior_in = (prior[2] >= z) if keep_above else (prior[2] <= z)
        point_in = (point[2] >= z) if keep_above else (point[2] <= z)
        if prior_in != point_in:
            clipped.append(prior + (point - prior) * ((z - prior[2]) / (point[2] - prior[2])))
        if point_in:
            clipped.append(point)
        prior = point
    return np.asarray(clipped)


def polygon(draw, contour):
    pixel_xy = (np.asarray(contour)[:, :2] - [X0, Y0]) / CELL
    draw.polygon([tuple(p) for p in pixel_xy], fill=1)


def blank():
    return Image.new("1", GRID)


def section_mask(mesh, z):
    segments = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    mask = np.zeros(GRID[::-1], dtype=bool)
    if not len(segments):
        return mask
    x0, x1 = segments[:, 0, 0], segments[:, 1, 0]
    y0, y1 = segments[:, 0, 1], segments[:, 1, 1]
    for row in range(GRID[1]):
        y = Y0 + CELL * row + 1e-9
        cross = ((y0 <= y) & (y < y1)) | ((y1 <= y) & (y < y0))
        crossings = np.sort(x0[cross] + (x1[cross] - x0[cross]) * (y - y0[cross]) / (y1[cross] - y0[cross]))
        if len(crossings) % 2:
            raise ValueError(f"Inconsistent watertight slice at y={y}, z={z}")
        for start, end in crossings.reshape(-1, 2):
            first = max(0, math.ceil((start - X0) / CELL))
            last = min(GRID[0] - 1, math.floor((end - X0) / CELL))
            mask[row, first:last+1] = True
    return mask


def projected_slab(mesh, zmin, zmax):
    # For a closed solid, occupied X/Y intersects a surface in the slab or
    # reaches one of its horizontal ends. Use sliced loops to find the latter.
    surface = Image.fromarray(section_mask(mesh, zmin) | section_mask(mesh, zmax))
    draw = ImageDraw.Draw(surface)
    triangles = mesh.triangles
    hits = (np.max(triangles[:, :, 2], axis=1) >= zmin) & (np.min(triangles[:, :, 2], axis=1) <= zmax)
    for triangle in triangles[hits]:
        clipped = clip(clip(triangle, zmin, True), zmax, False)
        if len(clipped) >= 3:
            polygon(draw, clipped)
    return np.asarray(surface).copy()


def rect_mask(x0, x1, y0, y1):
    surface = blank()
    polygon(ImageDraw.Draw(surface), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return np.asarray(surface)


def occupied(source, parts):
    masks = {name: np.zeros(GRID[::-1], dtype=bool) for name in SLICES}
    layers = {name: {} for name in SLICES}
    for body, record in source["source_snapshot"].items():
        bounds = np.round(record[0], 8)
        (xmin, xmax), (ymin, ymax), (zmin, zmax) = bounds
        if xmax < X0 or xmin > X0 + CELL * GRID[0] or ymax < Y0 or ymin > Y0 + CELL * GRID[1]:
            continue
        part = body.rsplit(" | ", 1)[-1]
        active = {k: (low, high) for k, (low, high) in SLICES.items() if low < zmax and high > zmin}
        if not active or "TCRT5000 IR tape sensor FRONT" in part:
            continue
        if part == "Floor_A":
            mesh = mesh_robot(parts[part])
            np.testing.assert_allclose(mesh.bounds, bounds.T, atol=.12)
            masks["roof"] = projected_slab(mesh, *SLICES["roof"])
            masks["fixed_floor"] = projected_slab(mesh, *SLICES["fixed_floor"])
            # Front lip/rails can obstruct a top driver even after the slot is cut.
            active = {"tool": SLICES["tool"]}
        elif part in parts:
            mesh = mesh_robot(parts[part])
            np.testing.assert_allclose(mesh.bounds, bounds.T, atol=.12)
            active.pop("roof", None)
            active.pop("fixed_floor", None)
        else:
            mesh = None
            active.pop("roof", None)
            active.pop("fixed_floor", None)
        for name, (low, high) in active.items():
            if mesh is not None:
                mask = projected_slab(mesh, low, high)
            elif part == "brush":
                # Native bounds and name describe the D40 roller, axis along X.
                # If the slab spans the axis, its XY projection has full diameter.
                offset = max(low - 10, 10 - high, 0)
                dy = math.sqrt(20**2 - offset**2)
                mask = rect_mask(xmin, xmax, 30 - dy, 30 + dy)
            else:
                mask = rect_mask(xmin, xmax, ymin, ymax)
            layers[name][part] = mask
            masks[name] |= mask
    return masks, layers


def seat_regions(source):
    native = RESULTS / "297_export_ruby_interface_guard_descriptors.json"
    if native.exists():
        data = read_json(native)
        assert data["version"] == 126 and data["source_unchanged"]
        guard_bounds = [row["guard_bounds_robot_mm"] for row in data["guards"] if row["part"] == "Floor_A"]
        assert len(guard_bounds) == 88
        return [(x0, x1, y0, y1) for (x0, x1), (y0, y1), (z0, z1) in guard_bounds
                if z0 < 5.2 and z1 > -4.5]
    # 291 reports straight bore faces and circular transition shoulders.
    # At the low-side M3 countersinks use a conservative r=3.2 mm estimate plus
    # 1 mm of surrounding material, approximated by the native square guards.
    floor = source["interfaces"][0]
    guards = []
    for cyl in floor["vertical_cylindrical_surfaces"]:
        if cyl["diameter_mm"] >= 20:
            continue  # Large clipped front external rounding, not a screw seat.
        (x0, x1), (y0, y1), (z0, z1) = cyl["bounds_robot_mm"]
        if y0 > 72 or z0 > 4.3:
            continue
        if abs(z0 - 1.5) < 1e-6 and abs(cyl["diameter_mm"] - 3.2) < 1e-6:
            cx, cy = cyl["xy_robot_mm"]
            guards.append((cx-4.2, cx+4.2, cy-4.2, cy+4.2))
        else:
            guards.append((x0-1, x1+1, y0-1, y1+1))
    return guards


def sample_points(rect, spacing=.45, capsule=None):
    longitudinal, transverse = rect
    u = np.linspace(*longitudinal, math.ceil(np.ptp(longitudinal) / spacing) + 1)
    v = np.linspace(*transverse, math.ceil(np.ptp(transverse) / spacing) + 1)
    uu, vv = np.meshgrid(u, v)
    values = np.column_stack([uu.ravel(), vv.ravel()])
    if capsule is not None:
        station, radius, half_travel = capsule
        dlong = values[:, 0] - station
        dtrans = np.maximum(0, np.abs(values[:, 1]) - half_travel)
        values = values[dlong**2 + dtrans**2 <= radius**2 + 1e-8]
    return values


def at(field, xy):
    idx = np.rint((xy - [X0, Y0]) / CELL).astype(np.int32)
    x = np.clip(idx[..., 0], 0, GRID[0] - 1)
    y = np.clip(idx[..., 1], 0, GRID[1] - 1)
    return field[y, x]


def minimum(field, locations, offsets):
    return np.concatenate([at(field, batch[:, None, :] + offsets).min(axis=1)
                           for batch in np.array_split(locations, len(locations)//250 + 1)])


def signed_distance(mask):
    return (distance_transform_edt(~mask) - distance_transform_edt(mask)) * CELL


def rotated_offset(points, longitudinal):
    ux, uy = longitudinal
    return points @ np.array([[ux, uy], [-uy, ux]])


def scan(masks, guards, side, require_tool, mode, angles):
    overshoot = 4 if mode == "fixed-floor" else 0
    xspan = np.arange(25 - overshoot, 78.01, .5) if side == "L" else np.arange(172, 225.01 + overshoot, .5)
    yspan = np.arange(3 - 2*overshoot, 34.01, .5)
    xx, yy = np.meshgrid(xspan, yspan)
    locations = np.column_stack([xx.ravel(), yy.ravel()])
    seat = np.zeros(GRID[::-1], dtype=bool)
    for limits in guards:
        seat |= rect_mask(*limits)
    fields = {name: signed_distance(mask) for name, mask in masks.items()}
    fields["seat"] = signed_distance(seat)
    rect = ((-4.7, 27.7), (-4.45, 4.45))
    wire = ((27.5, 39.7), (-2.25, 2.25))
    test_points = {
        "seat": sample_points(rect, .6),
        "module": sample_points(((-4.5, 27.5), (-4.25, 4.25)), .6),
        "wire": sample_points(((27.4, 39.5), (-2, 2)), .6),
        "wire_seat": sample_points(wire, .5),
        "tool": sample_points(((1, 9), (-6.85, 6.85)), .4, (5, 4, 2.85)),
        "roof_slot": sample_points(((3.4, 6.6), (-4.45, 4.45)), .4, (5, 1.6, 2.85)),
        "roof_pocket": sample_points(rect, .7),
    }
    if mode == "fixed-floor":
        test_points["module_floor"] = test_points["module"]
        test_points["wire_floor"] = test_points["wire"]
        fields["module_floor"] = fields["fixed_floor"]
        fields["wire_floor"] = fields["fixed_floor"]
        tests = ["module", "module_floor", "wire", "wire_floor"]
    else:
        tests = ["seat", "module", "wire", "wire_seat"]
        if mode == "integrated":
            tests.insert(0, "roof_slot")
    if require_tool:
        tests.append("tool")
    output = []
    target_x = 34.4 if side == "L" else 215.6
    for angle in angles:
        theta = math.radians(angle)
        u = np.array([math.cos(theta), math.sin(theta)])
        corners = rotated_offset(np.array([[-4.7, -4.45], [-4.7, 4.45],
                                           [27.7, -4.45], [27.7, 4.45]]), u)
        extents = locations[:, None, :] + corners
        # Pocket starts just inside the floor perimeter. The roof check uses the
        # local floor mesh and rejects a support slot hanging into an opening.
        viable = (extents[:, :, 0].min(axis=1) >= 25 - overshoot) & (extents[:, :, 0].max(axis=1) <= 225 + overshoot)
        viable &= extents[:, :, 1].min(axis=1) >= .2 - overshoot
        centers = locations[viable]
        if not len(centers):
            continue
        offsets = {name: rotated_offset(points, u) for name, points in test_points.items()}
        for label in tests:
            field = fields["seat" if label == "wire_seat" else "roof" if label == "roof_slot" else label]
            indices = minimum(-field if label == "roof_slot" else field, centers, offsets[label]) > .25
            centers = centers[indices]
            if not len(centers):
                break
        if not len(centers):
            continue
        clearances = {}
        for label, points in offsets.items():
            field = fields["roof"] if label.startswith("roof") else fields["seat"] if label == "wire_seat" else fields[label]
            if label == "roof_pocket":
                values = at(field, centers[:, None, :] + points)
                clearances[label] = (values < 0).mean(axis=1)
            else:
                clearances[label] = minimum(-field if label == "roof_slot" else field, centers, points)
        for i, (x, y) in enumerate(centers):
            xy_shift = math.hypot(x-target_x, y-8)
            min_clearance = min(v[i] for n, v in clearances.items() if n in tests and not n.startswith("roof") and n != "tool")
            tool_overlap_cost = max(0, .35 - clearances["tool"][i]) * (2 if mode == "integrated" else 0)
            lost_roof_cost = (1 - clearances["roof_pocket"][i]) * (12 if mode == "integrated" else 0)
            optical_cost = xy_shift + max(0, y-8) * 1.8
            score = optical_cost + tool_overlap_cost + lost_roof_cost - min(2, min_clearance)
            output.append({"score": round(score, 3), "head_station_xy": [x, y], "long_deg": angle,
                           "long_unit_xy": u.round(6).tolist(), "shift_mm": round(xy_shift, 3),
                           "clearances_mm": {n: round(float(v[i]), 3) for n, v in clearances.items() if n != "roof_pocket"},
                           "roof_fraction": round(float(clearances["roof_pocket"][i]), 3)})
    return sorted(output, key=lambda row: row["score"])


def diverse(rows, max_rows):
    chosen = []
    for candidate in rows:
        xy = np.asarray(candidate["head_station_xy"])
        angle = candidate["long_deg"]
        if any(np.linalg.norm(xy - r["head_station_xy"]) < 2.0 and
               abs((angle - r["long_deg"] + 180) % 360 - 180) < 7 for r in chosen):
            continue
        chosen.append(candidate)
        if len(chosen) == max_rows:
            break
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-blocked-top-tool", action="store_true")
    parser.add_argument("--mode", choices=["integrated", "bridge", "fixed-floor"], default="integrated")
    parser.add_argument("--angle", type=int, action="append", help="Screen one angle, repeat for several")
    parser.add_argument("--side", choices=["L", "R", "both"], default="both")
    parser.add_argument("--max", type=int, default=10)
    parser.add_argument("--output", type=Path, help="Also write the JSON screening result to this file")
    args = parser.parse_args()
    source = read_json(RESULTS / "291_open_v125_ruby_interfaces_read_only.json")
    catalog = read_json(CATALOG)
    parts = {part["part"]: part for part in catalog["parts"]}
    masks, _ = occupied(source, parts)
    guards = seat_regions(source)
    summary = {"mode": args.mode, "top_tool_required": not args.allow_blocked_top_tool,
               "raster_cell_mm": CELL, "center_grid_mm": .5,
               "angles_deg": args.angle if args.angle else {"min": -180, "max": 178, "step": 2},
               "native_floor_guard_descriptor": "297" if (RESULTS / "297_export_ruby_interface_guard_descriptors.json").exists() else None}
    for side in ("L", "R") if args.side == "both" else (args.side,):
        rows = scan(masks, guards, side, require_tool=not args.allow_blocked_top_tool,
                    mode=args.mode, angles=args.angle or range(-180, 180, 2))
        summary[side] = {"feasible": len(rows), "candidates": diverse(rows, args.max)}
    report = json.dumps(summary, indent=2)
    if args.output:
        args.output.write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
