# bridge — ให้ Claude สั่ง Fusion ผ่าน repo

1. ติดตั้งครั้งเดียว: Fusion > Shift+S > แท็บ **Add-Ins** > **+** > เลือกโฟลเดอร์ `cad/fusion_addins/ClaudeBridge` > กด **Run** และติ๊ก **Run on Startup**
2. Claude push ไฟล์งานไว้ที่ `cad/bridge/jobs/NNN_ชื่อ.py` → บนเครื่องที่เปิด Fusion ทำ `git pull`
3. add-in เห็นไฟล์ใหม่ (หรือไฟล์ที่แก้) ภายใน ~3 วินาที แล้วรันเอง
4. ผลอยู่ที่ `cad/bridge/results/NNN_ชื่อ.log` (ok/error) และ `.png` (ภาพหน้าจอ Fusion) → commit + push กลับ
- รายการงานที่รันแล้วเก็บที่ `~/.claudebridge_done.json` (นอก repo) ลบไฟล์นี้ถ้าอยากรันงานเดิมซ้ำ
