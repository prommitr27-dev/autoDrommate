"""Inspection preview from saved Fusion v114's job-240 mesh; no CAD edits."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
source = ROOT / 'cad/bridge/results/240_verify_power_board_tray_inspection_mesh.json'
deck = next(b for b in json.loads(source.read_text()) if b['name'] == 'Deck_Rear')
mesh = trimesh.Trimesh(vertices=deck['vertices_mm'], faces=np.asarray(deck['triangles'])[:, [0, 2, 1]], process=False)
for axis, lo, hi in ((0,151,209),(1,160,212),(2,49.8,63)):
    for location, direction in ((lo,1),(hi,-1)):
        origin=np.zeros(3); origin[axis]=location
        normal=np.zeros(3); normal[axis]=direction
        vertices,faces,_=trimesh.intersections.slice_faces_plane(mesh.vertices,mesh.faces,normal,origin)
        mesh=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)

fig=plt.figure(figsize=(12,6.3),facecolor='white')
ax=fig.add_subplot(121,projection='3d',computed_zorder=False)
light=np.array([.4,-.3,.85]); light=light/np.linalg.norm(light)
shade=.65+.35*np.clip(mesh.face_normals@light,0,1)
colors=np.column_stack((shade[:,None]*np.array([.22,.49,.72]),np.ones(len(shade))))
ax.add_collection3d(Poly3DCollection(mesh.triangles,facecolor=colors,edgecolor='#235982',linewidth=0.06,alpha=1,zorder=1))
outline=np.array([[157,166,59],[203,166,59],[203,206,59],[157,206,59],[157,166,59]])
ax.plot(*outline.T,color='#f29c38',lw=2,ls='--',label='PCB outline at support height',zorder=5)
ax.set(xlim=(151,209),ylim=(160,212),zlim=(50,64),xlabel='X (mm)',ylabel='Y (mm)',zlabel='Z (mm)')
ax.set_box_aspect((58,52,20))
ax.view_init(elev=37,azim=-62)
ax.set_title('Integral tray on Deck_Rear\nActual v114 inspection mesh',loc='left',fontsize=12)
ax.legend(loc='lower left',fontsize=8)
ax2=fig.add_subplot(122)
# A plan of the same measured coordinates; ledge/slot annotations supplement mesh.
ax2.add_patch(plt.Rectangle((154.7,165.7),2,40.6,color='#387db7'))
ax2.add_patch(plt.Rectangle((203.3,165.7),2,40.6,color='#387db7'))
ax2.add_patch(plt.Rectangle((154.7,206.3),50.6,2,color='#387db7'))
ax2.add_patch(plt.Rectangle((201.5,163.7),3.8,2,color='#387db7'))
for x,y,w,h in ((156.7,165.7,1.5,40.6),(201.8,165.7,1.5,40.6),(156.7,165.7,46.6,1.5),(156.7,204.8,46.6,1.5)):
    ax2.add_patch(plt.Rectangle((x,y),w,h,color='#9dc3df'))
for x in (158.5,201.5):
    for y in (168.5,203.5):
        ax2.add_patch(plt.Rectangle((x-1.75,y-1.25),3.5,2.5,facecolor='white',edgecolor='#235982',lw=.8))
ax2.add_patch(plt.Rectangle((157,166),46,40,fill=False,edgecolor='#e5831c',ls='--',lw=1.8))
ax2.annotate('',xy=(156.7,211),xytext=(203.3,211),arrowprops=dict(arrowstyle='<->',color='#333'))
ax2.text(180,212,'46.6 mm cavity',ha='center',fontsize=10)
ax2.annotate('',xy=(208,165.7),xytext=(208,206.3),arrowprops=dict(arrowstyle='<->',color='#333'))
ax2.text(209,186,'40.6 mm',va='center',rotation=90,fontsize=10)
ax2.text(180,187,'PCB 46 x 40 mm\nTotal height 14 mm incl. solder\nRecess below PCB',ha='center',va='center',fontsize=10,color='#4a4a4a')
ax2.text(180,159,'Front access / small right stop',ha='center',fontsize=9)
ax2.set(xlim=(151,214),ylim=(156,216))
ax2.set_aspect('equal'); ax2.axis('off')
ax2.set_title('Plan: edge supports + four tie slots',loc='left',fontsize=12)
fig.text(.05,.025,'Design assumptions: 0.3 mm side clearance; 5 mm edge supports; 3 mm underside solder allowance. Physical fit pending.',fontsize=9,color='#555')
fig.subplots_adjust(left=.025,right=.97,bottom=.12,top=.88,wspace=.15)
out=ROOT/'engineering_project/renders/2026-12-15_power_board_tray_239.png'
out.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(out,dpi=170)
print(out)
