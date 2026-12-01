# งาน 216 อ่านอย่างเดียว: เนื้อ Cover_Rear ใกล้ปลั๊ก USB-C Pi (ไม่ save)
app = adsk.core.Application.get()
root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
M = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, -y / 10.0, z / 10.0)
B = [(o.component.name[:20], o.component.bRepBodies.item(j)) for o in root.occurrences for j in range(o.component.bRepBodies.count)
     if o.component.name.startswith(('Cover_Rear', 'Cover_Front', 'Fender_L', 'Wheel_Liner_L', 'Deck_Rear', 'Skirt_RL'))]
def line(a, b, ax):
    for n, body in B:
        rod = tbm.createCylinderOrCone(M(*a), 0.02, M(*b), 0.02)
        if not rod.boundingBox.intersects(body.boundingBox):
            continue
        tbm.booleanOperation(rod, tbm.copy(body), INT)
        for i in range(rod.lumps.count):
            k = rod.lumps.item(i).boundingBox
            s = {'x': (k.minPoint.x * 10, k.maxPoint.x * 10), 'z': (k.minPoint.z * 10, k.maxPoint.z * 10)}[ax]
            print('   %-20s %s %.1f..%.1f' % (n, ax, *s))
for y in (122, 126, 135, 145, 148, 150, 155):
    for z in (56, 60, 63, 67, 70, 80):
        print('y', y, 'z', z)
        line((15, y, z), (60, y, z), 'x')
