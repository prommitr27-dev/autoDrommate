"""Create an isolated mesh candidate; never edit v118 originals or CAD queues."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'cad/print_packages/v118_2026-12-15'
OUT = ROOT / 'cad/print_candidates/N20_floor_clearance_2026-12-21'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifold-dir', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.manifold_dir))
    import manifold3d as mf

    def solid(mesh):
        result = mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, dtype=np.float32),
                                    np.asarray(mesh.faces, dtype=np.uint32)))
        assert result.status() == mf.Error.NoError, result.status()
        return result

    def mesh_of(body):
        raw = body.to_mesh()
        return trimesh.Trimesh(vertices=np.asarray(raw.vert_properties)[:, :3],
                               faces=np.asarray(raw.tri_verts), process=False)

    manifest = json.loads((PACKAGE / 'print_manifest.json').read_text(encoding='utf-8'))
    flip_y = np.diag([1., -1., 1., 1.])
    meshes, bodies, entries = {}, {}, {}
    hashes = {}
    for entry in manifest['parts']:
        path = PACKAGE / entry['file']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == entry['sha256'], path
        hashes[entry['part']] = digest
        mesh = trimesh.load(path, force='mesh')
        mesh.apply_transform(flip_y @ np.linalg.inv(np.array(entry['transform_from_fusion'])))
        meshes[entry['part']] = mesh
        bodies[entry['part']] = solid(mesh)
        entries[entry['part']] = entry
    assert len(hashes) == 33
    name = 'Brush_Motor_Holder_N20'
    original, floor = bodies[name], bodies['Floor_A']
    overlap = original ^ floor
    assert 30.59 < overlap.volume() < 30.62, overlap.volume()
    candidate = original - floor
    assert candidate.status() == mf.Error.NoError
    assert len(candidate.decompose()) == 1
    assert (candidate ^ floor).volume() < 1e-6
    removed = original - candidate
    assert (candidate - original).volume() < 1e-6
    assert abs(removed.volume() - overlap.volume()) < 1e-5
    bounds = np.array(removed.bounding_box()).reshape(2, 3)
    assert np.all(bounds[0] >= np.array([204.49, 23.77, 4.87]))
    assert np.all(bounds[1] <= np.array([225.01, 36.23, 5.001]))
    assert np.allclose(candidate.bounding_box(), original.bounding_box(), atol=1e-5)
    neighbours = []
    for other, body in bodies.items():
        if other == name:
            continue
        before = max(0., (original ^ body).volume())
        after = max(0., (candidate ^ body).volume())
        assert after <= before + 1e-5, (other, before, after)
        assert after < 1e-5, (other, after)
        neighbours.append({'part': other, 'before_mm3': before, 'after_mm3': after})
    printed = mesh_of(candidate)
    printed.apply_transform(np.array(entries[name]['transform_from_fusion']) @ flip_y)
    assert printed.is_watertight and printed.is_winding_consistent and printed.volume > 0
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / '06_Brush_Motor_Holder_N20_floor_clearance_CANDIDATE.stl'
    printed.export(target)
    reloaded = trimesh.load(target, force='mesh')
    assert reloaded.is_watertight and reloaded.is_winding_consistent
    reloaded.apply_transform(flip_y @ np.linalg.inv(np.array(entries[name]['transform_from_fusion'])))
    final = solid(reloaded)
    assert len(final.decompose()) == 1 and final.volume() > 0
    assert (final ^ floor).volume() < 1e-5
    assert (final - original).volume() < 1e-5
    assert (final - candidate).volume() + (candidate - final).volume() < 1e-4
    assert np.allclose(reloaded.bounds, meshes[name].bounds, atol=1e-5)
    for entry in manifest['parts']:
        assert hashlib.sha256((PACKAGE / entry['file']).read_bytes()).hexdigest() == hashes[entry['part']]
    report = {
        'status': 'mesh_candidate_only_native_Fusion_not_updated_not_printed',
        'source_version': 118,
        'method': 'holder minus actual Floor_A mesh; no translation, scaling, added material or tolerance offset',
        'units': 'mm',
        'output_file': target.name,
        'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
        'original_33_sha256_unchanged': hashes,
        'before_volume_mm3': original.volume(),
        'candidate_volume_mm3': final.volume(),
        'removed_volume_mm3': removed.volume(),
        'removed_world_bounds_mm': bounds.tolist(),
        'world_bounds_unchanged_mm': reloaded.bounds.tolist(),
        'print_size_mm': printed.extents.tolist(),
        'connected_solids': len(final.decompose()),
        'watertight': reloaded.is_watertight,
        'winding_consistent': reloaded.is_winding_consistent,
        'floor_intersection_after_export_mm3': max(0., (final ^ floor).volume()),
        'neighbour_intersections': neighbours,
        'limitations': [
            'No live Fusion/BRep verification or saved new native revision.',
            'Only nominal geometry clearance: no print tolerance or strength proof.',
            'Other Deck_Rear, battery/skirt and IR findings remain open; M1 remains open.',
            'Hold this candidate from the production plate until native reconciliation and slicer review.'
        ]
    }
    (OUT / 'verification.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ['status', 'removed_volume_mm3',
        'print_size_mm', 'connected_solids', 'watertight', 'floor_intersection_after_export_mm3',
        'output_sha256']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
