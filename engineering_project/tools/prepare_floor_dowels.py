"""Build two trial alignment pins and collect the currently relevant print files."""
import hashlib
import json
import math
from pathlib import Path
import zipfile

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ROOT / 'cad/print_packages'
OUT = PACKAGES / 'next_print_floor_dowels_2026-12-22'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    receipt = ROOT / 'cad/bridge/results/268_check_floor_dowel_fit_readonly.json'
    native = json.loads(receipt.read_text(encoding='utf-8'))
    assert native['status'] == 'passed_readonly' and native['source_version'] == 121
    for p in native['positions']:
        assert p['assembly_thickness_mm'] == 5 and p['pin_length_mm'] == 4.8
        assert not p['native_intersections_above_0_001_mm3']
    # 96-sided rotational profile, including 0.3 x 0.3 mm end chamfers.
    profile = np.array([[0, 0], [1.15, 0], [1.45, .3], [1.45, 4.5], [1.15, 4.8], [0, 4.8]])
    pin = trimesh.creation.revolve(profile, sections=96)
    assert pin.is_watertight and pin.is_winding_consistent and pin.volume > 0
    analytic = math.pi * 1.45**2 * 4.2 + 2 * math.pi * .3 / 3 * (1.15**2 + 1.15*1.45 + 1.45**2)
    assert abs(pin.volume / analytic - 1) < .001
    pins = []
    for x in (1.45, 7.45):
        m = pin.copy()
        m.apply_translation([x, 1.45, 0])
        pins.append(m)
    pair = trimesh.util.concatenate(pins)
    first = OUT / '01_PRINT_FIRST'
    later = OUT / '02_IF_NOT_ALREADY_PRINTED'
    first.mkdir(parents=True, exist_ok=True)
    # Joo confirmed Floor_B already printed while this package was being prepared.
    obsolete = later / '02_Floor_B.stl'
    if obsolete.exists():
        assert obsolete.read_bytes() == (PACKAGES/'v118_2026-12-15/STL/02_Floor_B.stl').read_bytes()
        obsolete.unlink()  # Only this task's byte-identical staging copy, never the original.
    if later.exists() and not any(later.iterdir()):
        later.rmdir()
    target = first / 'Floor_AB_Dowel_D2p9_L4p8_PAIR_2pcs.stl'
    payload = pair.export(file_type='stl')
    if target.exists():
        assert target.read_bytes() == payload, 'Refuse to overwrite a different pin export'
    else:
        target.write_bytes(payload)
    reload = trimesh.load(target, force='mesh')
    components = list(reload.split(only_watertight=False))
    assert len(components) == 2 and reload.is_watertight and reload.is_winding_consistent
    assert np.allclose(reload.extents, [8.9, 2.9, 4.8], atol=1e-5)
    for c in components:
        assert c.is_watertight and np.allclose(c.extents, [2.9, 2.9, 4.8], atol=1e-5)
        assert abs(c.volume / analytic - 1) < .001
    assert components[1].bounds[0, 0] - components[0].bounds[1, 0] > 3 or components[0].bounds[0, 0] - components[1].bounds[1, 0] > 3
    copies = []
    requested = [
        ('v121_HeadHolder_12x11_2026-12-22', 'Brush_Head_Holder', first, 'trial print first'),
        ('v119_N20_clearance_2026-12-21', 'Brush_Motor_Holder_N20', first, 'print with holder; use v119 repair'),
        ('v118_2026-12-15', 'Brush_Guard', first, 'Joo requested companion part for both holders'),
    ]
    for folder, name, directory, status in requested:
        package = PACKAGES / folder
        source_manifest = json.loads((package/'print_manifest.json').read_text(encoding='utf-8'))
        p = next(p for p in source_manifest['parts'] if p['part'] == name)
        source = package / p['file']
        assert sha(source) == p['sha256']
        dest = directory / source.name
        if dest.exists():
            assert dest.read_bytes() == source.read_bytes()
        else:
            dest.write_bytes(source.read_bytes())
        m = trimesh.load(dest, force='mesh')
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
        assert len(m.split(only_watertight=False)) == 1
        assert np.allclose(m.extents, p['size_mm'], atol=.03)
        copies.append({'part':name, 'quantity':1, 'file':dest.relative_to(OUT).as_posix(),
                       'source':source.relative_to(ROOT).as_posix(), 'source_version':p.get('source_version', source_manifest.get('source_version',118)),
                       'sha256':sha(dest), 'size_mm':m.extents.tolist(), 'status':status,
                       'watertight':True,'mesh_solids':1})
    # Independently screen exported pin triangles in both current Floor STL files.
    import sys
    sys.path.insert(0, r'C:\Users\admin\AppData\Local\Temp\warden_mesh_audit_tools_2026-12-21')
    import manifold3d as mf
    def solid(mesh):
        s = mf.Manifold(mf.Mesh(np.asarray(mesh.vertices, dtype=np.float32), np.asarray(mesh.faces, dtype=np.uint32)))
        assert s.status() == mf.Error.NoError
        return s
    base = PACKAGES / 'v118_2026-12-15'
    entries = json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))['parts']
    screens = []
    for name in ('Floor_A', 'Floor_B'):
        p = next(p for p in entries if p['part'] == name)
        source = base/p['file']
        assert sha(source) == p['sha256']
        m = trimesh.load(source, force='mesh')
        m.apply_transform(np.diag([1.,-1.,1.,1.]) @ np.linalg.inv(np.array(p['transform_from_fusion'])))
        floor = solid(m)
        for x in (72.,178.):
            placed = components[0].copy()
            placed.apply_translation(np.array([x,190.,.1]) - np.array([*placed.bounds.mean(axis=0)[:2],0.]))
            intersection = max(0., (solid(placed)^floor).volume())
            assert intersection < .001, (name,x,intersection)
            screens.append({'part':name,'center_xy_mm':[x,190.],'intersection_mm3':intersection})
    report = {'status':'passed','units':'mm','native_receipt':receipt.relative_to(ROOT).as_posix(),
              'native_receipt_sha256':sha(receipt),'source_version':121,
              'pin':{'file':target.relative_to(OUT).as_posix(),'quantity_in_file':2,'slicer_copies':1,
                     'diameter_mm':2.9,'length_mm':4.8,'end_chamfer_mm':.3,'hole_diameter_mm':3.1,
                     'lap_thickness_each_mm':2.5,'assembly_thickness_mm':5.,
                     'recess_each_end_mm_if_centered':.1,'nominal_diametral_clearance_mm':.2,
                     'mesh_solids':2,'watertight':True,'sha256':sha(target),
                     'analytic_volume_per_pin_mm3':analytic,'mesh_volume_per_pin_mm3':pin.volume},
              'copied_parts':copies,'exported_pin_floor_screens':screens,
              'excluded':['Floor_B: Joo confirmed already printed22Dec','Floor_A: J4 IR mount pending','Deck_Rear: existing printed part for board/tie/wire trial',
                          'Brush_Adapter: reuse old physical part','insert coupons: result already provided'],
              'limitations':'Trial print clearance, no physical fit result. No original CAD edits, slicer settings, G-code or printing. M1 open.'}
    sizes = {p['part']:p['size_mm'][:2] for p in copies}
    rectangles = [('Brush_Guard',10,10,*sizes['Brush_Guard']),
                  ('Brush_Head_Holder',10,70,*sizes['Brush_Head_Holder']),
                  ('Brush_Motor_Holder_N20',40,70,*sizes['Brush_Motor_Holder_N20']),
                  ('Pins',80,70,8.9,2.9)]
    assert all(x>=0 and y>=0 and x+w<=220 and y+h<=220 for _,x,y,w,h in rectangles)
    assert all(a[1]+a[3]<=b[1] or b[1]+b[3]<=a[1] or a[2]+a[4]<=b[2] or b[2]+b[4]<=a[2]
               for i,a in enumerate(rectangles) for b in rectangles[i+1:])
    report['suggested_bounding_rectangles_only_not_sliced'] = [
        dict(zip(['part','x','y','width','height'],r)) for r in rectangles]
    (OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Portable print files and instructions only; original packages stay unchanged.
    archive = PACKAGES / (OUT.name+'.zip')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(OUT.rglob('*')):
            if path.is_file():
                z.write(path, path.relative_to(OUT.parent))
    print(json.dumps({'status':'passed','pin_file':str(target),'pin_solids':2,'copies':len(copies),
                      'pin_floor_mesh_intersections_mm3':[s['intersection_mm3'] for s in screens],
                      'zip':str(archive)},ensure_ascii=False))


if __name__ == '__main__':
    main()
