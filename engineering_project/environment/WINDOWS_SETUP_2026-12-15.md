# Windows development setup — 15 December 2026

The existing autoDrommate repository is `C:\Users\admin\Desktop\robot\autoDrommate`.
This setup continues WARDEN; it does not rebuild the robot model or rerun CAD jobs.

## Start work

Open this repository folder in VS Code. Its default interpreter is Python 3.12 in
`.venv`. Microsoft Python, Pylance, Python Environments and Python Debugger are installed.

From PowerShell at the repository root:

```powershell
. .\scripts\Enter-Project.ps1 core
# For OCR instead:
. .\scripts\Enter-Project.ps1 ocr
# For YOLO instead:
. .\scripts\Enter-Project.ps1 yolo
```

The helper changes only the current PowerShell session. It also exposes the bundled
Pandoc and Arduino CLI. The three environments are ignored by Git.

| Environment | Purpose | Verified components |
|---|---|---|
| `.venv` | Engineering calculations, notebook tools, existing backend | Python 3.12.10; NumPy, SciPy, trimesh, rtree, openpyxl, python-docx, Pillow 11.3, matplotlib, pypdf, Pandoc 3.9, pyserial; backend and its dev/ocr/robot extras |
| `venv/ocr` | Existing PaddleOCR API and camera development | PaddlePaddle 3.2.0 CPU, PaddleOCR 3.8.0, OpenCV contrib 4.10, Flask, requests, websocket-client, pyserial |
| `venv/yolo` | YOLO development with this laptop GPU | PyTorch 2.11.0+cu128, torchvision 0.26.0+cu128, Ultralytics 8.4.239, OpenCV 5.1; RTX 3060 Laptop GPU, CUDA runtime 12.8 |

Resolved versions are recorded in `requirements/windows-*.lock.txt`. These locks are
for this Windows development machine, not Raspberry Pi deployment. Restore the core
environment from the repository root with:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements/windows-core.lock.txt
```

Use the corresponding interpreter and lock for the other environments. The YOLO lock
includes the official PyTorch CUDA 12.8 wheel index. Frontend packages come from
`pi/dormmate_web_legacy/frontend/package-lock.json`; install them with `npm ci`.

Separating the environments preserves the backend's Pillow `<12` constraint and avoids
mixing PaddleOCR's OpenCV contrib build with YOLO's OpenCV build.

## Fusion and CAD Bridge verification

- Fusion 2707.1.23 is installed and signed in with the existing education account.
- The original `autoDrommate chassis v1` **v112** was opened from history as a separate
  read-only document. The API returned version 112 and the job 233 Mini360 description.
- `isModified` was false before and after inspection. No document was saved or promoted.
- ClaudeBridge is running, with Run on Startup enabled, from
  `cad/fusion_addins/ClaudeBridge` in this checkout.
- All 106 files in `cad/bridge/jobs` match the existing done-state hashes: pending = 0.
  The done-state SHA256 remained
  `881f0eb2e2ee9981899ecd40885b1c9b36c60d314fbe8029cc9215c645d1745a`.
  Existing job results were not rewritten.
- The new `CheckEnvironmentV1` script is a manual, read-only diagnostic outside the
  Bridge jobs folder. It writes only `venv/setup-logs/fusion-readiness.json`.
- A portable verification receipt is saved beside this document as
  `fusion-readiness-2026-12-15.json`.

**Newer cloud work was found:** v113 already existed, saved on 15 December around
06:13 Bangkok time, with description:
`TCRT5000: mount two remote PCBs on Floor_A from v112 probe (237)`.
Both v112 and v113 were unmodified during inspection. The latest document was left
active and v112 remains available in its read-only tab.

The job 236/237 sources and results are absent from this Git checkout. A subsequent
[read-only v112/v113 comparison](CAD_RECOVERY_236_237_2026-12-15.md) confirmed that
the job-237 mount geometry exists, with no overlap above 0.5 mm³ in the represented
geometry. Original source/result recovery is still blocked. Do not reuse 236/237,
treat v112 as the newest cloud version or rerun job 237 merely because its source
or done-state entry is missing here.

## Validation and limits

- Core `pip check`: passed; trimesh signed-distance probe returned positive inside
  a box and negative outside, exercising NumPy/SciPy/rtree together.
- Existing backend tests: **26 passed, 82 skipped**. The test process used a temporary
  random JWT key; no credentials were committed. PostgreSQL/GCS integration tests
  were skipped because external test services were not configured.
- Existing frontend: production build passed; **34 tests passed**.
- OCR: PaddleOCR imported, OpenCV resized an in-memory image, and Paddle computed
  tensor sum 6 on CPU. Model weights, camera capture and meter accuracy were not tested.
- YOLO: CUDA tensor computation and torchvision CUDA NMS passed on RTX 3060. No
  model weights were downloaded and no training or inference mission was started.
- Arduino IDE 2.3.11 and ESP32 core 3.3.7 were retained. Added Adafruit BNO055 1.6.4,
  Adafruit Unified Sensor 1.1.15, VL53L0X 1.3.1 and VL53L1X 1.3.1; existing BusIO and
  PCA9685 libraries were retained. A temporary ESP32 sketch including all four sensor/
  servo libraries compiled successfully (300,796 bytes flash). No firmware was uploaded.
- Optional legacy Tesseract executable: the winget installer was canceled with
  `0x800704c7`; it is not installed. `pytesseract` is installed in the core environment,
  but that optional backend OCR path still needs the executable. PaddleOCR is ready
  independently. No installer was retried after cancellation.
- The stale-fact checker now excludes installed environments and `node_modules`
  before walking directories; third-party package documentation is not project state.

Hardware calibration, database/service credentials, robot connection and the newer
cloud CAD work are separate from installing the development dependencies.

Installation references: [PaddleOCR](https://www.paddleocr.ai/main/en/quick_start.html),
[PyTorch](https://pytorch.org/get-started/locally/),
[Ultralytics](https://docs.ultralytics.com/quickstart/).
