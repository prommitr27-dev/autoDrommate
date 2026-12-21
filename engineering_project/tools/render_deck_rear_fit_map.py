"""Render an assembly reference from the existing v118 STL and archived CAD bounds.

Does not open Fusion, run bridge jobs, or change printable geometry.
"""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
STL = ROOT / 'cad/print_packages/v118_2026-12-15/STL/04_Deck_Rear.stl'
OUT = ROOT / 'engineering_project/renders/2026-12-21_Deck_Rear_board_fit_map.png'


def main():
    manifest = json.loads((STL.parents[1] / 'print_manifest.json').read_text(encoding='utf-8'))
    part = next(p for p in manifest['parts'] if p['part'] == 'Deck_Rear')
    assert hashlib.sha256(STL.read_bytes()).hexdigest() == part['sha256']
    mesh = trimesh.load(STL, force='mesh')
    # Native reference bounds: X25..225, Y120..245, Z50..64 (probe238).
    # Print orientation is Xlocal+25, Y245-local, Zlocal+50; confirmed against
    # tray239 inspection mesh (x157..203, y166..206) and asymmetric tray features.
    points = mesh.vertices.copy()
    points[:, 0] += 25
    points[:, 1] = 245 - points[:, 1]
    points[:, 2] += 50
    assert np.allclose(points.min(0), [25, 120, 50], atol=.02)
    assert np.allclose(points.max(0), [225, 245, 64], atol=.02)
    triangles = points[mesh.faces]
    faces = np.flatnonzero(np.abs(mesh.face_normals[:, 2]) > .05)
    faces = faces[np.argsort(triangles[faces, :, 2].mean(axis=1))]
    colors = plt.cm.Blues(.18 + .42 * (triangles[faces, :, 2].mean(axis=1) - 50) / 14)
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.add_collection(PolyCollection(triangles[faces, :, :2], facecolors=colors,
                                     edgecolors='none', linewidths=0))
    # Board1 bounds: tray239 PCB; board2: probe238 unchanged MINI560;
    # board3: corrected HW517 bounds verified247, replacing the old 34x17 dummy.
    hw = json.loads((ROOT / 'cad/bridge/results/247_verify_hw517_and_handoff.json').read_text())
    raw = hw['module_bounds_mm']
    bounds = np.array(raw, dtype=float)
    if bounds.shape == (2, 3):
        bounds = bounds.T
    assert bounds.shape == (3, 2)
    assert np.allclose(bounds[:2], [[184.7, 200.7], [126.7, 159.7]], atol=.02)
    boards = [
        ('1', (157, 166, 46, 40), 'Power board: 46 x 40 mm', '#f28e2b'),
        ('2', (146.2, 145.2, 33, 18), 'MINI560: servo 5 V', '#59a14f'),
        ('3', (184.7, 126.7, 16, 33), 'HW-517: brush MOSFET, 16 x 33 mm', '#b07aa1'),
    ]
    for number, (x, y, w, h), label, color in boards:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, alpha=.35,
                               edgecolor=color, linewidth=2.4))
        ax.text(x + w/2, y + h/2, number, ha='center', va='center', fontsize=19,
                weight='bold', color='#172b39', bbox=dict(boxstyle='circle,pad=.2', fc='white', ec=color))
    for x, y in [(158.5,168.5),(201.5,168.5),(158.5,203.5),(201.5,203.5)]:
        ax.add_patch(Rectangle((x-1.75, y-1.25), 3.5, 2.5, fill=False, ec='#d62728', lw=1.6))
    ax.annotate('PCB rests on the raised rim.\nLeave the solder joints clear below.',
                xy=(180, 204), xytext=(88, 227), fontsize=10, ha='center',
                arrowprops=dict(arrowstyle='->', color='#a65e13'),
                bbox=dict(boxstyle='round,pad=.4', fc='white', ec='#e4bb8e'))
    ax.annotate('FRONT / joint to Deck_Front', xy=(125, 120), xytext=(125, 112),
                ha='center', fontsize=12, weight='bold', arrowprops=dict(arrowstyle='->'))
    ax.text(125, 252, 'REAR edge', ha='center', fontsize=12, weight='bold')
    ax.set(xlim=(19, 231), ylim=(256, 108), aspect='equal')
    ax.axis('off')
    fig.suptitle('Deck_Rear v118 - board placement / TOP VIEW', fontsize=19, weight='bold', y=.96)
    labels = '\n'.join(f'{n}. {label}' for n, _, label, _ in boards)
    fig.text(.085, .075, labels, fontsize=11, va='bottom')
    fig.text(.60, .075, 'Red boxes: four power-board tie slots\nPCB outlines only; connector / wire direction must be checked\nFit reference, not a wiring diagram. Battery disconnected.', fontsize=10, va='bottom')
    fig.text(.085, .025, 'Sources: v118 STL SHA verified; tray239 / probe238; HW517 verification247. No live CAD changes.', fontsize=9, color='#555555')
    fig.subplots_adjust(left=.04, right=.98, bottom=.20, top=.89)
    OUT.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(OUT, dpi=180, facecolor='white')
    plt.close(fig)
    print(OUT)


if __name__ == '__main__':
    main()
