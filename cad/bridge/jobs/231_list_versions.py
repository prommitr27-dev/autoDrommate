# งาน 231 (2026-12-12) อ่านอย่างเดียว: แสดงประวัติเวอร์ชันของเอกสาร (หาว่า v109/v110 ใครเซฟ เซฟอะไร)
app = adsk.core.Application.get()
df = app.activeDocument.dataFile
print('current version', df.versionNumber)
vs = df.versions
rows = []
for i in range(vs.count):
    v = vs.item(i)
    n = v.versionNumber
    if n < 100:
        continue
    try:
        who = v.lastUpdatedBy.displayName
    except Exception:
        who = '?'
    try:
        import datetime
        when = datetime.datetime.fromtimestamp(v.dateModified).strftime('%Y-%m-%d %H:%M')
    except Exception:
        when = '?'
    try:
        desc = v.description
    except Exception:
        desc = '?'
    rows.append((n, when, who, desc))
for r in sorted(rows):
    print('v%d | %s | %s | %s' % r)
