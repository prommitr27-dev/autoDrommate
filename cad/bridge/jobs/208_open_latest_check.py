# งาน 208 (2026-12-01, DESKTOP-QSI1HTA): เปิด autoDrommate chassis v1 เวอร์ชันล่าสุด อ่านอย่างเดียว ไม่ save
import time
NAME = 'autoDrommate chassis v1'
app = adsk.core.Application.get()
print('docs', [(d.name, d.isModified) for d in app.documents])
def walk(folder, depth=0):
    for f in folder.dataFiles:
        if f.name == NAME and f.fileExtension == 'f3d':
            return f
    if depth < 4:
        for s in folder.dataFolders:
            r = walk(s, depth + 1)
            if r:
                return r
    return None
cur = next((d for d in app.documents if d.name.startswith(NAME)), None)
if cur is None:
    hit = None
    for hub in app.data.dataHubs:
        for p in hub.dataProjects:
            hit = walk(p.rootFolder)
            if hit:
                print('hub', hub.name, 'project', p.name)
                break
        if hit:
            break
    if not hit:
        raise RuntimeError('ไม่พบไฟล์')
    print('file', hit.name, 'v', hit.versionNumber, 'latest', hit.latestVersionNumber)
    cur = app.documents.open(hit.latestVersion if hasattr(hit, 'latestVersion') and hit.latestVersion else hit, True)
else:
    cur.activate()
for _ in range(20):
    adsk.doEvents()
    time.sleep(0.2)
design = adsk.fusion.Design.cast(app.activeProduct)
df = app.activeDocument.dataFile
print('active', app.activeDocument.name, 'version', df.versionNumber, 'latest', df.latestVersionNumber, 'modified', app.activeDocument.isModified)
for v in df.versions:
    if v.versionNumber >= 99:
        print('V', v.versionNumber, v.dateCreated, v.description)
for t in ('caster_real_50x31_m3_p37_5', 'esp32_turn_180_hw777'):
    print('tag', t, bool(design.attributes.itemByName('autoDrommate', t)))
tl = design.timeline
print('timeline', tl.markerPosition, tl.count)
print('bodies', sum(o.bRepBodies.count for o in design.rootComponent.allOccurrences))
print('root occ', [o.component.name for o in design.rootComponent.occurrences])
# รอบ 2: หลัง Fusion อัปเดตเป็น 2707
