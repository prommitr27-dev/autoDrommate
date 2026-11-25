# งาน 120 (2026-11-25): แก้ชื่อเสา MDD3A จาก M3 เป็น M2.5 ตาม AddMDD3AMountV1 (แก้แค่ชื่อ) → save
app = adsk.core.Application.get()
design = adsk.fusion.Design.cast(app.activeProduct)
n = 0
for occ in design.rootComponent.allOccurrences:
    c = occ.component
    for i in range(c.bRepBodies.count):
        b = c.bRepBodies.item(i)
        if b.name.startswith('MDD3A standoff M3 '):
            old = b.name
            b.name = b.name.replace('MDD3A standoff M3 ', 'MDD3A standoff M2.5 brass ')
            print(old, '→', b.name)
            n += 1
print('แก้', n)
if n:
    app.activeDocument.save('autoDrommate: MDD3A standoff labels M2.5 (120)')
    print('saved')
