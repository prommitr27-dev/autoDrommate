import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==127
vp=app.activeViewport;old=vp.camera
cam=vp.camera
cam.eye=adsk.core.Point3D.create(12.5,-10,-28)
cam.target=adsk.core.Point3D.create(12.5,-10,0)
cam.upVector=adsk.core.Vector3D.create(0,1,0)
vp.camera=cam;vp.refresh()
out=Path(REPO_CAD)/'cad/print_packages/v127_Ruby_carrier_2026-12-25/Floor_A_v127_underside_carrier_view.png';out.parent.mkdir(parents=True,exist_ok=True);assert vp.saveAsImageFile(str(out),1800,1100)
# restore previous camera after capture
vp.camera=old;vp.refresh()
report={'status':'v127_underside_carrier_view','version':127,'image':str(out),'source_modified':doc.isModified,'scope':'View capture only; geometry unchanged'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
