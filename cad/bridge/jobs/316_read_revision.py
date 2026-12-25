import adsk.core,adsk.fusion
app=adsk.core.Application.get();doc=next(d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1');design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));print({'version':doc.dataFile.versionNumber,'latest':doc.dataFile.latestVersion.versionNumber,'modified':doc.isModified,'timeline':design.timeline.count})
