"""Validate a new native N20 export against preserved v118 geometry."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT/'cad/print_packages/v118_2026-12-15'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    ap.add_argument('--manifold-dir', type=Path, required=True)
    args = ap.parse_args()
    sys.path.insert(0, str(args.manifold_dir))
    import manifold3d as mf

    def solid(mesh):
        body = mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, dtype=np.float32),
                                    np.asarray(mesh.faces, dtype=np.uint32)))
        assert body.status() == mf.Error.NoError, body.status()
        return body

    manifest = json.loads((PACKAGE/'print_manifest.json').read_text(encoding='utf-8'))
    flip = np.diag([1., -1., 1., 1.])
    entries = {p['part']: p for p in manifest['parts']}
    originals = {}
    for name, entry in entries.items():
        path = PACKAGE/entry['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], name
        mesh = trimesh.load(path, force='mesh')
        mesh.apply_transform(flip @ np.linalg.inv(np.array(entry['transform_from_fusion'])))
        originals[name] = solid(mesh)
    name = 'Brush_Motor_Holder_N20'
    original, floor = originals[name], originals['Floor_A']
    raw = trimesh.load(args.raw, force='mesh')
    assert raw.is_watertight and raw.is_winding_consistent and raw.volume > 0
    world = raw.copy()
    world.apply_transform(flip)
    candidate = solid(world)
    assert len(candidate.decompose()) == 1
    assert np.allclose(candidate.bounding_box(), original.bounding_box(), atol=.001)
    pre = json.loads((ROOT/'cad/bridge/results/253_inspect_v118_before_n20_edit.json').read_text(encoding='utf-8'))
    expected = pre['n20_temporary_brep_candidate']
    # Curved STL facets already differ from exact BRep by ~0.09546 mm3 in v118.
    # Preserve that measured baseline; compare the change, not unlike volume types.
    old_mesh_error = original.volume()-expected['before_mm3']
    new_mesh_error = candidate.volume()-expected['candidate_mm3']
    assert abs(new_mesh_error-old_mesh_error) < .001
    reference = trimesh.load(ROOT/'cad/print_candidates/N20_floor_clearance_2026-12-21/06_Brush_Motor_Holder_N20_floor_clearance_CANDIDATE.stl', force='mesh')
    reference.apply_transform(flip @ np.linalg.inv(np.array(entries[name]['transform_from_fusion'])))
    reference_solid = solid(reference)
    symmetric_difference = (candidate-reference_solid).volume()+(reference_solid-candidate).volume()
    assert symmetric_difference < .001
    removed = original-candidate
    added = candidate-original
    assert added.volume() < .001, added.volume()
    assert abs(removed.volume()-expected['removed_mm3']) < .001
    bb = np.array(removed.bounding_box()).reshape(2, 3)
    assert np.all(bb[0] >= [204.49, 23.77, 4.87])
    assert np.all(bb[1] <= [225.01, 36.23, 5.001])
    intersections = []
    for other, body in originals.items():
        if other == name:
            continue
        volume = max(0., (candidate ^ body).volume())
        assert volume < .001, (other, volume)
        intersections.append({'part': other, 'intersection_mm3': volume})
    printed = raw.copy()
    printed.apply_transform(np.array(entries[name]['transform_from_fusion']))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    assert not args.output.exists(), 'Do not overwrite an existing export'
    printed.export(args.output)
    reload = trimesh.load(args.output, force='mesh')
    assert reload.is_watertight and reload.is_winding_consistent and reload.volume > 0
    assert np.allclose(reload.extents, [28., 34., 16.2], atol=.001)
    reload.apply_transform(flip @ np.linalg.inv(np.array(entries[name]['transform_from_fusion'])))
    final = solid(reload)
    assert len(final.decompose()) == 1
    assert (final ^ floor).volume() < .001
    assert (final-candidate).volume()+(candidate-final).volume() < .001
    report = {'status': 'passed', 'raw_file': str(args.raw),
              'raw_sha256': hashlib.sha256(args.raw.read_bytes()).hexdigest(),
              'print_file': str(args.output),
              'print_sha256': hashlib.sha256(args.output.read_bytes()).hexdigest(),
              'mesh_volume_mm3': final.volume(), 'removed_mesh_mm3': removed.volume(),
              'added_mesh_mm3': added.volume(), 'removed_world_bounds_mm': bb.tolist(),
              'v118_mesh_minus_brep_volume_mm3': old_mesh_error,
              'candidate_mesh_minus_brep_volume_mm3': new_mesh_error,
              'independent_candidate_symmetric_difference_mm3': symmetric_difference,
              'print_size_mm': printed.extents.tolist(), 'watertight': True,
              'connected_solids': 1, 'floor_intersection_mm3': max(0., (final ^ floor).volume()),
              'other_32_print_part_intersections': intersections,
              'original_33_stl_sha256_unchanged': True,
              'transform_from_fusion': entries[name]['transform_from_fusion'],
              'limitations': 'Digital geometry checks only; slicer/support and physical fit remain pending.'}
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ['status', 'removed_mesh_mm3', 'added_mesh_mm3',
        'print_size_mm', 'floor_intersection_mm3', 'print_sha256']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
