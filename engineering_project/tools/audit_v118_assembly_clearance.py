"""Offline audit of original v118 meshes; never edits CAD, STL or bridge queues.

Usage: python -B audit_v118_assembly_clearance.py --manifold-dir PATH
Legacy v108 hole axes are screening references, not current design acceptance.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'cad/print_packages/v118_2026-12-15'
OUT = ROOT / 'cad/review/v118_offline_clearance_2026-12-21.json'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--manifold-dir', type=Path, required=True)
    args = ap.parse_args()
    sys.path.insert(0, str(args.manifold_dir))
    import manifold3d as mf
    def solid(mesh):
        result = mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, dtype=np.float32),
                                    np.asarray(mesh.faces, dtype=np.uint32)))
        if result.status() != mf.Error.NoError:
            raise ValueError(f'Manifold rejected mesh: {result.status()}')
        return result
    def tube(axis, q, lo, hi, radius):
        direction = np.eye(3)[axis]
        start, end = np.array(q, dtype=float), np.array(q, dtype=float)
        start[axis], end[axis] = lo, hi
        mesh = trimesh.creation.cylinder(radius=radius, height=hi-lo, sections=48)
        transform = trimesh.geometry.align_vectors([0, 0, 1], direction)
        transform[:3, 3] = (start + end) / 2
        mesh.apply_transform(transform)
        return solid(mesh)
    def volume(a, b):
        intersection = a ^ b
        if intersection.status() != mf.Error.NoError:
            raise ValueError(f'Boolean failed: {intersection.status()}')
        return max(0., float(intersection.volume()))
    raw = json.loads((PACKAGE/'fusion_export_manifest.json').read_text(encoding='utf-8'))
    placement = json.loads((PACKAGE/'print_manifest.json').read_text(encoding='utf-8'))
    source = {p['part']: p for p in raw['parts']}
    meshes, solids, verified = {}, {}, []
    flip_y = np.diag([1., -1., 1., 1.])
    for part in placement['parts']:
        name = part['part']; path = PACKAGE / part['file']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == part['sha256'], name
        mesh = trimesh.load(path, force='mesh')
        mesh.apply_transform(flip_y @ np.linalg.inv(np.array(part['transform_from_fusion'])))
        expected = np.array(source[name]['source_bounds_fusion_mm'], dtype=float)
        expected = np.array([[expected[0,0], -expected[1,1], expected[2,0]],
                             [expected[0,1], -expected[1,0], expected[2,1]]])
        assert np.allclose(mesh.bounds, expected, atol=.03), (name, mesh.bounds, expected)
        meshes[name] = mesh; solids[name] = solid(mesh)
        verified.append(dict(part=name, sha256=digest, world_bounds_mm=mesh.bounds.tolist(),
                             manifold_status='NoError', volume_mm3=solids[name].volume()))
    overlaps=[]; candidate_count=0
    for a,b in itertools.combinations(meshes,2):
        extent = np.minimum(meshes[a].bounds[1],meshes[b].bounds[1])-np.maximum(meshes[a].bounds[0],meshes[b].bounds[0])
        if np.any(extent<=.001): continue
        candidate_count+=1
        cut=solids[a]^solids[b]
        if cut.status()!=mf.Error.NoError: raise ValueError(f'Pair boolean failed: {a}/{b}')
        v=max(0.,float(cut.volume()))
        if v>.01: overlaps.append(dict(parts=[a,b], intersection_mm3=round(v,6),
                                       intersection_bounds_mm=list(cut.bounding_box())))
    # Exact known standoff axes and legacy cover fastener clearances; no hardware
    # assumed from a photograph. Radius3 is a screening envelope, not a bolt spec.
    direct=[]
    for x,y in [(40,182),(210,182),(45,150),(205,150)]:
        for radius,label in [(1.5,'shaft_D3'),(3.,'head_or_driver_D6_SCREEN_ONLY')]:
            for a,b,side in [(50.01,53.99,'through_deck'),(54.01,66.,'above_deck')]:
                v=volume(solids['Deck_Rear'],tube(2,[x,y,0],a,b,radius))
                direct.append(dict(part='Deck_Rear',axis_xy_mm=[x,y],envelope=label,
                                   side=side,intersection_mm3=round(v,6)))
    # Screen existing mesh around orthogonal hole axes from the v108 BRep probe.
    # Changes since v108 may intentionally retire/move these axes. Report all
    # results, and do not call a legacy mismatch a confirmed current defect.
    text=(ROOT/'cad/bridge/results/228_probe_fasteners_cart.log').read_text(encoding='utf-8')
    axes=[]
    for block in re.split(r'\n-- แกน ',text)[1:]:
        header=re.match(r'(\d+) ([xyz]) ผ่าน \(([^)]+)\)',block)
        if not header: continue
        index,letter,coords=header.groups(); axis='xyz'.index(letter)
        q=list(map(float,coords.split(','))); holes={}
        for line in block.splitlines():
            h=re.match(r'\s+(?:cyl|cone45) Ø([\d.]+) t ([\d.-]+)–([\d.-]+)  (.+)$',line)
            if not h: continue
            diameter,low,high,name=h.groups()
            # Separate post body names contain descriptive suffixes.
            if name not in meshes: continue
            record=holes.setdefault(name,[]);record.extend([float(low),float(high)])
        for name,limits in holes.items():
            lo,hi=min(limits),max(limits)
            if hi-lo<.05:continue
            body=solids[name]
            shaft=volume(body,tube(axis,q,lo+.005,hi-.005,.65))
            sides={}
            for side,a,b in [('negative',lo-10,lo-.02),('positive',hi+.02,hi+10)]:
                sides[side]=round(volume(body,tube(axis,q,a,b,3.)),6)
            axes.append(dict(legacy_axis=int(index),axis=letter,q_mm=q,part=name,
                             historical_hole_extent_mm=[lo,hi],center_shaft_D1_3_material_mm3=round(shaft,6),
                             D6_approach_intersection_mm3=sides,
                             interpretation='screen only: historical axis; D6 envelope assumed, verify current hardware and insertion direction'))
    report=dict(source='original v118 33 STL files; no live Fusion query',
        methodology='SHA verification; reconstruct source assembly via manifest transforms; Manifold boolean volumes',
        verified_parts=verified, pair_candidates=candidate_count,
        part_intersections=sorted(overlaps,key=lambda x:-x['intersection_mm3']),
        deck_rear_standoff_screen=direct, legacy_hole_screens=axes,
        limitations=['Meshes exclude purchased hardware, wiring, tool shape and tolerances.',
            'Positive volume is not automatically a defect: designed contacts/overlaps need classification.',
            'v108 axes can be obsolete; D6 is a screening envelope and not a measured screw or driver.',
            'No edits, re-export, physical assembly pass or milestone closure.'])
    OUT.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(parts=len(verified),pair_candidates=candidate_count,
        intersecting_pairs=len(overlaps),legacy_hole_screens=len(axes),
        overlaps=report['part_intersections'],deck_rear_standoff_screen=direct),ensure_ascii=False))


if __name__=='__main__':main()
