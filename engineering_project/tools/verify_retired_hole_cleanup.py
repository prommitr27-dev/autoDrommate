"""Verify retired-hole cleanup against the canonical v123 print meshes."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
import trimesh


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / 'cad/print_packages/v123_NoHandle_2026-12-23/assembly_print_catalog.json'
SOURCE_VERSION = 123
RECEIPT_STATUS = 'obsolete_cleanup_candidates_exported_source123_unchanged'
CHANGED_PARTS = {'Floor_B', 'Deck_Front', 'Deck_Rear', 'Cover_Front', 'Cover_Rear'}
PASS_STATUSES = {'passed', 'passed_with_tessellation_diagnostics'}
FLIP_Y = np.diag([1., -1., 1., 1.])
CIRCLE_SEGMENTS = 256
BOUNDS_TOL_MM = .001
CAP_PLANE_TOL_MM = .0001
SYMMETRIC_VOLUME_TOL_MM3 = .05
SURFACE_TOL_MM = .03
OCCUPANCY_TOL_MM3 = .001
AXIS_ROTATIONS = {'x': (0, 90, 0), 'y': (-90, 0, 0), 'z': (0, 0, 0)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def read_mesh(payload, label):
    mesh = trimesh.load_mesh(io.BytesIO(payload), file_type='stl')
    require(mesh.is_volume, f'{label}: expected a positive, watertight, consistently wound mesh')
    return mesh


def checked(solid, label):
    require(solid.status().name == 'NoError', f'{label}: {solid.status()}')
    return solid


def mesh_solid(mf, mesh, label):
    result = checked(mf.Manifold(mf.Mesh64(
        np.ascontiguousarray(mesh.vertices, dtype=np.float64),
        np.ascontiguousarray(mesh.faces, dtype=np.uint64),
    )), label)
    require(len(result.decompose()) == 1, f'{label}: expected one solid')
    return result


def solid_mesh(solid):
    mesh = solid.to_mesh64()
    return trimesh.Trimesh(vertices=mesh.vert_properties[:, :3], faces=mesh.tri_verts, process=False)


def volume(solid, label):
    return max(0., checked(solid, label).volume())


def overlap(a, b):
    return bool(np.all(a[0] <= b[1]) and np.all(b[0] <= a[1]))


def solid_bounds(solid):
    return np.asarray(solid.bounding_box()).reshape(2, 3)


def prism(section, z):
    lo, hi = z
    return section.extrude(hi - lo).translate((0, 0, lo))


def cylinder(mf, xy, z, diameter):
    x, y = xy
    lo, hi = z
    return mf.Manifold.cylinder(hi - lo, diameter / 2, quality=CIRCLE_SEGMENTS).translate((x, y, lo))


def protected_hole(mf, spec):
    require(spec['kind'] in ('cylinder', 'cone'), f'Unknown protected hole type: {spec}')
    axis = spec['axis']
    axis_index = ('x', 'y', 'z').index(axis)
    point = np.array(spec['axis_point_fusion_mm'], dtype=float) * [1, -1, 1]
    lo, hi = spec['extent_fusion_mm']
    r0, r1 = spec['radii_mm']
    if axis == 'y':
        lo, hi, r0, r1 = -hi, -lo, r1, r0
    point[axis_index] = lo
    return (mf.Manifold.cylinder(hi - lo, r0, r1, quality=CIRCLE_SEGMENTS)
            .rotate(AXIS_ROTATIONS[axis]).translate(point))


def wire_pass(mf, spec):
    x0, y0, x1, y1 = spec['rect_xy_mm']
    radius = spec['radius_mm']
    inner = mf.CrossSection.square((x1 - x0 - 2 * radius, y1 - y0 - 2 * radius))
    rounded = inner.offset(radius, quality=CIRCLE_SEGMENTS).translate((x0 + radius, y0 + radius))
    return prism(rounded, spec['z_mm'])


def protected_cores(mf, spec):
    margin = SURFACE_TOL_MM
    for hole in spec['protected_voids']:
        lo, hi = hole['extent_fusion_mm']
        r0, r1 = hole['radii_mm']
        slope = (r1 - r0) / (hi - lo)
        radial = margin * np.hypot(1., slope)
        # Test the full depth on very short features to keep a nonempty probe.
        axial = margin if hi - lo > 2 * margin else 0.
        yield protected_hole(mf, dict(hole, extent_fusion_mm=[lo + axial, hi - axial],
                                      radii_mm=[max(0., r0 + slope * axial - radial),
                                                max(0., r1 - slope * axial - radial)]))
    for wire in spec['wire_passes']:
        x0, y0, x1, y1 = wire['rect_xy_mm']
        lo, hi = wire['z_mm']
        yield wire_pass(mf, dict(wire, rect_xy_mm=[x0 + margin, y0 + margin, x1 - margin, y1 - margin],
                                 radius_mm=wire['radius_mm'] - margin, z_mm=[lo + margin, hi - margin]))


def chamfered_rectangle(mf, box, corner):
    x0, y0, x1, y1 = box
    return mf.CrossSection(np.array([
        [x0 + corner, y0], [x1 - corner, y0], [x1, y0 + corner], [x1, y1 - corner],
        [x1 - corner, y1], [x0 + corner, y1], [x0, y1 - corner], [x0, y0 + corner],
    ]))


def cover_plug_cut(mf, spec):
    box = np.array(spec['outer_box_xy_mm'])
    wall = spec['wall_mm']
    corner = spec['corner_mm']
    lo, hi = spec['z_mm']
    z = lo - CAP_PLANE_TOL_MM, hi + CAP_PLANE_TOL_MM
    outer = chamfered_rectangle(mf, box, corner)
    inner = chamfered_rectangle(mf, box + wall * np.array([1., 1., -1., -1.]),
                                corner + wall * (np.sqrt(2) - 2))
    lower_shell = prism(outer - inner, z)
    columns = [cylinder(mf, xy, z, spec['column_d_mm']) for xy in spec['new_column_xy_mm']]
    intended = lower_shell + (mf.Manifold.batch_boolean(columns, mf.OpType.Add) ^ prism(outer, z))
    # Enclose the old plug's outer vertices even when its STL angular grid
    # differs from ours. The small axial extension covers rounded STL planes.
    diameter = spec['diameter_mm'] / np.cos(np.pi / CIRCLE_SEGMENTS) + 2 * CAP_PLANE_TOL_MM
    return cylinder(mf, spec['old_xy_mm'], z, diameter) - intended


def cap_cut(mf, mesh, spec):
    plane = spec['plane_mm']
    sign = spec['outward_normal_z']
    require(sign in (-1, 1), f'Invalid cap normal: {spec}')
    at_plane = np.all(abs(mesh.triangles[:, :, 2] - plane) < CAP_PLANE_TOL_MM, axis=1)
    upward_winding = mesh.face_normals[:, 2] * sign > .99999
    triangles = mesh.triangles[at_plane & upward_winding, :, :2]
    require(len(triangles) > 0, f'No source cap triangles at {plane} mm (normal {sign})')
    if sign == -1:
        triangles = triangles[:, ::-1, :]
    section = mf.CrossSection(list(triangles))
    require(not section.is_empty(), f'No source cap footprint at {plane} mm (normal {sign})')
    lo, hi = spec['cut_z_mm']
    # End the tool outside the scanned plane so float32 STL rounding cannot
    # leave an isolated skin. Keep the target surface at its specified level.
    if sign == 1:
        hi = plane + CAP_PLANE_TOL_MM
    else:
        lo = plane - CAP_PLANE_TOL_MM
    return prism(section, (lo, hi)), {
        'plane_mm': plane, 'normal_z': sign, 'source_triangles': len(triangles),
        'area_mm2': section.area(),
    }


def reconstruct(mf, old_mesh, old_solid, spec):
    protected = [protected_hole(mf, hole) for hole in spec['protected_voids']]
    protected += [wire_pass(mf, wire) for wire in spec['wire_passes']]
    protected_bounds = [(tool, solid_bounds(tool)) for tool in protected]
    joins = []
    for join in spec['joins']:
        require(join['kind'] == 'cylinder', f'Unknown join type: {join}')
        plug = cylinder(mf, join['xy_mm'], join['z_mm'], join['diameter_mm'])
        bounds = solid_bounds(plug)
        nearby = [tool for tool, tool_bounds in protected_bounds if overlap(bounds, tool_bounds)]
        joins.append(mf.Manifold.batch_boolean([plug, *nearby], mf.OpType.Subtract))
    cuts = [cover_plug_cut(mf, wrong) for wrong in spec['wrong_plugs']]
    cap_metrics = []
    for cap in spec['cap_slices']:
        cutter, metrics = cap_cut(mf, old_mesh, cap)
        cuts.append(cutter)
        cap_metrics.append(metrics)
    require(joins or cuts, 'Receipt part has no specified geometry changes')
    joined = mf.Manifold.batch_boolean([old_solid, *joins], mf.OpType.Add)
    expected = checked(mf.Manifold.batch_boolean([joined, *cuts], mf.OpType.Subtract), 'reference')
    require(len(expected.decompose()) == 1, 'Reference reconstruction did not produce one solid')
    return expected, protected, cap_metrics


def sampled_error(source, target):
    samples = np.vstack((source.vertices, source.triangles_center,
                         source.vertices[source.edges_unique].mean(axis=1)))
    worst = 0.
    point = samples[0].tolist()
    for start in range(0, len(samples), 512):
        _, distances, _ = trimesh.proximity.closest_point(target, samples[start:start + 512])
        index = distances.argmax()
        if distances[index] > worst:
            worst = float(distances[index])
            point = samples[start + index].tolist()
    return worst, point


def largest_residuals(residual):
    components = sorted(residual.decompose(), key=lambda part: part.volume(), reverse=True)
    return {'components': len(components),
            'largest': [{'volume_mm3': part.volume(), 'bounds_robot_mm': solid_bounds(part).T.tolist()}
                        for part in components[:3]]}


def outside_envelope(mf, candidate, expected, name):
    # Every point of this cube is within .03 mm of its center, so its
    # Minkowski sum is contained in the requested Euclidean tolerance band.
    edge = 2 * np.nextafter(SURFACE_TOL_MM / np.sqrt(3.), 0.)
    cube = mf.Manifold.cube((edge, edge, edge), center=True)
    expected_envelope = checked(expected.minkowski_sum(cube), f'{name}: independent reference envelope')
    candidate_envelope = checked(candidate.minkowski_sum(cube), f'{name}: candidate envelope')
    return {
        'candidate_outside_reference_envelope_mm3': volume(candidate - expected_envelope, name),
        'reference_outside_candidate_envelope_mm3': volume(expected - candidate_envelope, name),
    }


def raw_path(receipt_path, raw_dir, name, spec):
    original = Path(spec['raw_file'])
    if raw_dir is None:
        return (receipt_path.parent / original).resolve()
    final = raw_dir / f'{name}.stl'
    return (final if final.is_file() else raw_dir / original.name).resolve()


def compare_part(mf, name, spec, source, path, verify_receipt_hash, report, tessellation_diagnostics):
    failures = report['failures']
    strict_failures = report['strict_comparison_failures']
    payload = path.read_bytes()
    raw_sha = digest(payload)
    if verify_receipt_hash:
        require(raw_sha == spec['raw_sha256'], f'{name}: candidate STL hash differs from receipt')
    raw_mesh = read_mesh(payload, path)
    candidate_mesh = raw_mesh.copy().apply_transform(FLIP_Y)
    candidate = mesh_solid(mf, candidate_mesh, name)
    receipt_bounds = np.asarray(spec['bounds_robot_mm']).T
    require(receipt_bounds.shape == (2, 3), f'{name}: invalid receipt bounds')
    bounds_error = float(np.max(abs(candidate_mesh.bounds - receipt_bounds)))
    if bounds_error > BOUNDS_TOL_MM:
        failures.append(f'{name}: measured STL bounds differ from receipt by {bounds_error:g} mm')

    old_mesh, old_solid, entry = source
    expected, protected, caps = reconstruct(mf, old_mesh, old_solid, spec)
    added = checked(candidate - old_solid, f'{name}: candidate addition')
    removed = checked(old_solid - candidate, f'{name}: candidate removal')
    excess_solid = candidate - expected
    missing_solid = expected - candidate
    extra = volume(excess_solid, f'{name}: excess vs reference')
    missing = volume(missing_solid, f'{name}: missing vs reference')
    symmetric = extra + missing
    if symmetric > SYMMETRIC_VOLUME_TOL_MM3:
        strict_failures.append(f'{name}: symmetric difference {symmetric:g} mm³')
    reference_mesh = solid_mesh(expected)
    candidate_error, candidate_point = sampled_error(candidate_mesh, reference_mesh)
    reference_error, reference_point = sampled_error(reference_mesh, candidate_mesh)
    surface_error = max(candidate_error, reference_error)
    if surface_error > SURFACE_TOL_MM:
        failures.append(f'{name}: sampled surface difference {surface_error:g} mm')

    voids = []
    for void_spec, tool in zip(spec['protected_voids'] + spec['wire_passes'], protected, strict=True):
        new_material = volume(added ^ tool, f'{name}: new material in protected void')
        if new_material > OCCUPANCY_TOL_MM3:
            strict_failures.append(f'{name}: added {new_material:g} mm³ inside nominal protected void {void_spec}')
        voids.append({'spec': void_spec, 'added_obstruction_mm3': new_material})

    diagnostics = {}
    if tessellation_diagnostics:
        envelope = outside_envelope(mf, candidate, expected, name)
        for metric, outside in envelope.items():
            if outside > OCCUPANCY_TOL_MM3:
                failures.append(f'{name}: {metric} is {outside:g} mm³')
        for result, core in zip(voids, protected_cores(mf, spec), strict=True):
            intrusion = volume(added ^ core, f'{name}: new material in eroded protected core')
            if intrusion > OCCUPANCY_TOL_MM3:
                failures.append(f"{name}: added {intrusion:g} mm³ inside protected core {result['spec']}")
            result['core_added_obstruction_mm3'] = intrusion
        diagnostics.update(envelope)
        diagnostics['largest_excess_components'] = largest_residuals(excess_solid)
        diagnostics['largest_missing_components'] = largest_residuals(missing_solid)

    transform = np.array(entry['transform_from_fusion'])
    if name == 'Floor_B':
        # The original print transform compensated for a removed -0.01 mm cap.
        transform[2, 3] -= raw_mesh.copy().apply_transform(transform).bounds[0, 2]
    printed = raw_mesh.copy().apply_transform(transform)
    print_payload = printed.export(file_type='stl')
    reread = read_mesh(print_payload, f'{name}: print-oriented export')
    mesh_solid(mf, reread, f'{name}: print-oriented export')
    return candidate, candidate_mesh.bounds, print_payload, {
        'raw_file': str(path), 'raw_sha256': raw_sha, 'watertight': True, 'solids': 1,
        'source_brep_mm3': spec['before_mm3'], 'candidate_brep_mm3': spec['candidate_mm3'],
        'added_brep_mm3': spec.get('added_mm3'), 'removed_brep_mm3': spec.get('removed_mm3'),
        'source_mesh_mm3': old_solid.volume(), 'candidate_mesh_mm3': candidate.volume(),
        'added_mesh_mm3': added.volume(), 'removed_mesh_mm3': removed.volume(),
        'reference_excess_mm3': extra, 'reference_missing_mm3': missing,
        'independent_symmetric_difference_mm3': symmetric, 'sampled_surface_difference_mm': surface_error,
        'strict_symmetric_difference_passed': symmetric <= SYMMETRIC_VOLUME_TOL_MM3,
        'candidate_to_reference_maximum': {'mm': candidate_error, 'sample_robot_mm': candidate_point},
        'reference_to_candidate_maximum': {'mm': reference_error, 'sample_robot_mm': reference_point},
        'bounds_robot_mm': candidate_mesh.bounds.T.tolist(), 'receipt_bounds_max_error_mm': bounds_error,
        'protected_voids': voids, 'cap_footprints': caps, 'size_mm': reread.extents.tolist(),
        'transform_from_fusion': transform.tolist(), 'print_sha256': digest(print_payload),
        'print_bytes': len(print_payload), **diagnostics,
    }


def write_once(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open('xb') as handle:
            handle.write(payload)
    except FileExistsError:
        require(path.read_bytes() == payload, f'Refusing to replace a different artifact: {path}')


def run(mf, args, report):
    receipt = json.loads(args.receipt.read_text(encoding='utf-8'))
    require(receipt['source_version'] == SOURCE_VERSION and receipt['status'] == RECEIPT_STATUS,
            'Expected a completed read-only v123 cleanup preflight receipt')
    if args.tessellation_diagnostics:
        require(receipt['protected_holes_checked'] and receipt['confirmed_retired_hole_count'] == 14
                and receipt['current_print_part_intersections'] == [],
                'Tessellation diagnostics require the complete native protection and fit checks')
    catalog_bytes = CATALOG.read_bytes()
    catalog = json.loads(catalog_bytes)
    entries = {entry['part']: entry for entry in catalog['parts']}
    require(catalog['source_native_version'] == SOURCE_VERSION and len(entries) == 32,
            'Expected the canonical 32-part v123 catalog')
    require(receipt['parts'].keys() == CHANGED_PARTS and CHANGED_PARTS <= entries.keys(),
            'Expected all five v123 cleanup parts in the receipt and canonical catalog')
    report['source_catalog'] = {'file': str(CATALOG), 'sha256': digest(catalog_bytes)}

    sources = {}
    for name, entry in entries.items():
        path = (CATALOG.parent / entry['file']).resolve()
        payload = path.read_bytes()
        require(digest(payload) == entry['sha256'], f'{name}: source hash differs from v123 catalog')
        old_mesh = read_mesh(payload, path).apply_transform(FLIP_Y @ np.linalg.inv(entry['transform_from_fusion']))
        sources[name] = old_mesh, mesh_solid(mf, old_mesh, name), entry
        report['source_parts'][name] = {'file': str(path), 'sha256': entry['sha256']}

    candidates = {}
    outputs = {}
    for name, spec in receipt['parts'].items():
        path = raw_path(args.receipt, args.raw_dir, name, spec)
        solid, bounds, payload, metrics = compare_part(mf, name, spec, sources[name], path,
                                                        args.raw_dir is None, report, args.tessellation_diagnostics)
        candidates[name] = solid, bounds
        report['parts'][name] = metrics
        filename = f"{sources[name][2]['index']:02d}_{name}_retired_holes.stl"
        outputs[name] = (args.output_dir / filename).resolve(), payload

    for index, (left, (left_mesh, left_old, _)) in enumerate(sources.items()):
        for right, (right_mesh, right_old, _) in list(sources.items())[index + 1:]:
            if left not in candidates and right not in candidates:
                continue
            left_new, left_bounds = candidates.get(left, (left_old, left_mesh.bounds))
            right_new, right_bounds = candidates.get(right, (right_old, right_mesh.bounds))
            old_near = overlap(left_mesh.bounds, right_mesh.bounds)
            new_near = overlap(left_bounds, right_bounds)
            label = f'{left} / {right}'
            before = volume(left_old ^ right_old, label) if old_near else 0.
            after = volume(left_new ^ right_new, label) if new_near else 0.
            if after > before + OCCUPANCY_TOL_MM3:
                report['failures'].append(f'{label}: assembly intersection increased by {after - before:g} mm³')
            report['assembly_pairs'].append({'parts': [left, right], 'before_mm3': before, 'after_mm3': after,
                                             'bounding_boxes_overlap': old_near or new_near})

    require(CATALOG.read_bytes() == catalog_bytes, 'Source catalog changed during validation')
    for source in report['source_parts'].values():
        require(digest(Path(source['file']).read_bytes()) == source['sha256'],
                f"Source STL changed during validation: {source['file']}")
    report['source_hashes_unchanged'] = True
    report['strict_comparison_status'] = 'failed' if report['strict_comparison_failures'] else 'passed'
    if not args.tessellation_diagnostics:
        report['failures'].extend(report['strict_comparison_failures'])
    if report['failures']:
        return
    for path, payload in outputs.values():
        require(not path.exists() or path.read_bytes() == payload, f'Output already exists: {path}')
    for name, (path, payload) in outputs.items():
        write_once(path, payload)
        report['parts'][name]['print_file'] = str(path)
    report['status'] = 'passed_with_tessellation_diagnostics' if report['strict_comparison_failures'] else 'passed'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--manifold-dir', type=Path, required=True)
    parser.add_argument('--raw-dir', type=Path, help='Verify final Fusion exports against the preflight specification')
    parser.add_argument('--tessellation-diagnostics', action='store_true',
                        help='Require exact tolerance envelopes and protected cores when STL tessellation differs')
    args = parser.parse_args()
    sys.path.insert(0, str(args.manifold_dir))
    import manifold3d as mf

    report = {'status': 'failed', 'receipt': str(args.receipt.resolve()), 'source_version': SOURCE_VERSION,
              'raw_mode': 'final_export' if args.raw_dir else 'preflight_candidate',
              'tessellation_diagnostics': args.tessellation_diagnostics,
              'source_parts': {}, 'parts': {}, 'assembly_pairs': [], 'failures': [], 'strict_comparison_failures': [],
              'thresholds': {'bounds_mm': BOUNDS_TOL_MM, 'symmetric_difference_mm3': SYMMETRIC_VOLUME_TOL_MM3,
                             'sampled_surface_mm': SURFACE_TOL_MM, 'occupancy_mm3': OCCUPANCY_TOL_MM3,
                             'envelope_radius_mm': SURFACE_TOL_MM, 'protected_core_margin_mm': SURFACE_TOL_MM},
              'envelope_method': 'Bidirectional Boolean subtraction after Minkowski dilation with a centered cube '
                                 'whose vertices are within 0.03 mm of its center. Manifold operations use '
                                 'floating-point mesh coordinates, so outside volume is compared to 0.001 mm³.',
              'scope': 'Digital mesh verification only. Physical fit, slicer settings and M1 remain unverified.'}
    try:
        run(mf, args, report)
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        report['failures'].append(str(error))
    write_once(args.report, (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    print(json.dumps({'status': report['status'], 'parts_compared': len(report['parts']),
                      'assembly_pairs_checked': len(report['assembly_pairs']), 'failures': report['failures'],
                      'strict_comparison_failures': len(report['strict_comparison_failures'])},
                     ensure_ascii=False))
    return int(report['status'] not in PASS_STATUSES)


if __name__ == '__main__':
    sys.exit(main())
