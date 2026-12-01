# งาน 211 อ่านอย่างเดียว: activate เอกสาร + ภาพหลังงาน 204 (ไม่ save)
app = adsk.core.Application.get()
d = app.activeDocument
print(d.name, d.dataFile.versionNumber, d.isModified, 'viewport', app.activeViewport is not None, 'ws', app.userInterface.activeWorkspace.name if app.userInterface.activeWorkspace else None)
for x in app.documents:
    if x.name.startswith('autoDrommate chassis v1'):
        x.activate()
for _ in range(10):
    adsk.doEvents()
vp = app.activeViewport
print('viewport after', vp is not None)
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
HIDE = ('Cover_Front', 'Cover_Rear', 'Old PanTilt', 'Cover parts', 'Face_Plate', 'Eye_', 'Front_Grille', 'Fan_Cover', 'Stripe_', 'Fender_',
        'Front_Bumper', 'PanTilt_Shroud', 'Top_Handle', 'Camera_Window_Cap', 'Cover_Post')
if vp:
    hidden = [o for o in root.occurrences if any(o.component.name.startswith(k) for k in HIDE) and o.isLightBulbOn]
    for o in hidden:
        o.isLightBulbOn = False
    for tag, tgt, eye, up in (('top', (125, 125, 60), (125, 125, 420), (0, 1, 0)), ('iso_esp32', (185, 55, 62), (330, -60, 200), (0, 0, 1)), ('iso_rear_ports', (185, 80, 62), (260, 260, 190), (0, 0, 1))):
        cam = vp.camera
        cam.target = M(*tgt); cam.eye = M(*eye); cam.upVector = adsk.core.Vector3D.create(*up); cam.isFitView = False
        vp.camera = cam
        vp.refresh(); adsk.doEvents()
        vp.saveAsImageFile(RESULT_PREFIX + '_%s.png' % tag, 1600, 1000)
    for o in hidden:
        o.isLightBulbOn = True
