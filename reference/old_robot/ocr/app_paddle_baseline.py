import cv2
import glob
import json
import math
import os
import re
import secrets
import subprocess
import threading
import time
import numpy as np
from datetime import datetime, timezone
from urllib.parse import quote
from flask import Flask, Response, render_template_string, jsonify, request
from paddleocr import PaddleOCR

# DormMate integration is optional at import time so the local camera/OCR page
# still starts even before these two packages are installed.
try:
    import requests
except ImportError:
    requests = None

try:
    import websocket
except ImportError:
    websocket = None

app = Flask(__name__)

# ---------------- CONFIG ----------------
PREFERRED_VIDEO_DEVICE = "/dev/video0"
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
STREAM_WIDTH = 640
STREAM_HEIGHT = 360
STREAM_FPS = 15
STREAM_JPEG_QUALITY = 55

ZOOM_MIN = 100
ZOOM_MAX = 500
ZOOM_STEP = 10
ZOOM_DEFAULT = 250

# Baseline: no YOLO. Put the 4-digit window inside this green ROI.
ROI_X1, ROI_Y1 = 0.20, 0.25
ROI_X2, ROI_Y2 = 0.80, 0.70
EXPECTED_DIGITS = 4
MIN_OCR_CONFIDENCE = 0.50

ROBOT_PI_TOKEN = os.getenv("ROBOT_PI_TOKEN", "").strip()

# ตัวอักษรที่ OCR ชอบอ่านสลับกับตัวเลข (ใช้เฉพาะกล่องสั้นๆ ไม่แตะคำอย่าง REAI)
OCR_LOOKALIKE = str.maketrans({"O": "0", "o": "0", "D": "0", "Q": "0", "I": "1", "l": "1", "|": "1", "S": "5", "s": "5", "Z": "2", "z": "2", "B": "8", "G": "6"})
OCR_DET_LIMIT_SIDE = 640      # เดิม 480: ย่อภาพจนตัวเลขเล็กเกิน
OCR_DET_BOX_THRESH = 0.30     # ค่า default 0.6 ทิ้งกล่องตัวเลขบางช่องไป (เช่น 7 ตัวสุดท้าย)
OCR_DET_UNCLIP_RATIO = 2.0    # ขยายกล่องให้ติดขอบตัวเลขมากขึ้น
OCR_DEBUG = True              # พิมพ์ผลดิบของ Paddle ทุกครั้งที่กด READ
OCR_MIN_DESKEW_DEG = 3        # เอียงน้อยกว่านี้ไม่ต้องหมุน
OCR_FALLBACK_ANGLES = [-15, 15, -30, 30]  # มุมที่ลองหมุนเมื่อวัดมุมเอียงไม่ได้ (แต่ละมุมใช้เวลา OCR อีก 1 รอบ)
# ---------------- DORMMATE ----------------
# Keep the token out of source control. On the Pi, set it before starting:
#   export ROBOT_PI_TOKEN='the same value as the PC .env.demo file'
DORMMATE_PC_HOST = os.getenv("DORMMATE_PC_HOST", "").strip()
DORMMATE_PORT = int(os.getenv("DORMMATE_PORT", "8000"))
DORMMATE_API_PREFIX = os.getenv("DORMMATE_API_PREFIX", "/api").strip().rstrip("/")
DORMMATE_HEARTBEAT_SECONDS = 5
DORMMATE_RECONNECT_SECONDS = 2

# ---------------- PADDLE OCR ----------------
print("Loading PaddleOCR...")
ocr = PaddleOCR(
    lang="en",
    device="cpu",
    text_detection_model_name="PP-OCRv5_mobile_det",
    text_recognition_model_name="PP-OCRv5_mobile_rec",
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    cpu_threads=4,
)
print("PaddleOCR loaded")

# ---------------- STATE ----------------
camera = None
latest_frame = None
latest_roi_jpeg = None
frame_lock = threading.Lock()
ocr_lock = threading.Lock()
camera_running = True
zoom_lock = threading.Lock()
current_zoom = ZOOM_DEFAULT
target_zoom = ZOOM_DEFAULT


# ---------------- DORMMATE CONNECTION ----------------
def dormmate_pc_host():
    """Use an explicit override, otherwise discover the PC hotspot as the default gateway."""
    if DORMMATE_PC_HOST:
        return DORMMATE_PC_HOST

    result = subprocess.run(
        ["ip", "route", "show", "default"],
        capture_output=True,
        text=True,
        check=False,
    )
    match = re.search(r"\bdefault\s+via\s+(\S+)", result.stdout)
    if not match:
        raise RuntimeError(
            "Cannot discover the PC hotspot gateway. Set DORMMATE_PC_HOST explicitly."
        )
    return match.group(1)


def dormmate_http_url(path):
    return f"http://{dormmate_pc_host()}:{DORMMATE_PORT}{DORMMATE_API_PREFIX}{path}"


def dormmate_websocket_url(path):
    token = quote(ROBOT_PI_TOKEN, safe="")
    return (
        f"ws://{dormmate_pc_host()}:{DORMMATE_PORT}"
        f"{DORMMATE_API_PREFIX}{path}?token={token}"
    )


def dormmate_status_loop():
    """Maintain Pi online/last-seen status without affecting camera or OCR operation."""
    if not ROBOT_PI_TOKEN:
        print("DormMate disabled: ROBOT_PI_TOKEN is not set")
        return
    if websocket is None:
        print("DormMate status disabled: install websocket-client")
        return

    def heartbeat_loop(ws):
        while camera_running and ws.sock is not None and ws.sock.connected:
            try:
                with zoom_lock:
                    zoom = current_zoom
                ws.send(json.dumps({"type": "heartbeat", "zoom": zoom}))
            except Exception:
                break
            time.sleep(DORMMATE_HEARTBEAT_SECONDS)

    def trigger_local_capture():
        if requests is None:
            print("DormMate capture command ignored: install requests")
            return
        try:
            response = requests.post("http://127.0.0.1:5000/capture", timeout=120)
            response.raise_for_status()
            print("DormMate capture command completed")
        except Exception as exc:
            print("DormMate capture command failed:", type(exc).__name__)

    def on_message(_ws, message):
        global target_zoom
        try:
            payload = json.loads(message)
        except (TypeError, json.JSONDecodeError):
            return
        if payload.get("type") != "command":
            return
        if payload.get("command") == "CAPTURE_METER":
            threading.Thread(target=trigger_local_capture, daemon=True).start()
        elif payload.get("command") == "SET_ZOOM":
            try:
                requested_zoom = clamp_zoom(int(payload.get("zoom")))
            except (TypeError, ValueError):
                return
            with zoom_lock:
                target_zoom = requested_zoom
            print("DormMate zoom target:", requested_zoom)

    def on_open(ws):
        print("DormMate status connected")
        threading.Thread(target=heartbeat_loop, args=(ws,), daemon=True).start()

    def on_error(_ws, error):
        print("DormMate status unavailable:", type(error).__name__)

    def on_close(_ws, _status_code, _message):
        if camera_running:
            print("DormMate status disconnected; reconnecting")

    while camera_running:
        client = websocket.WebSocketApp(
            dormmate_websocket_url("/robot/device/pi"),
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
        )
        # run_forever continuously reads control frames, so server pings receive
        # pongs. The former send-only loop could be disconnected as unresponsive.
        client.run_forever(ping_interval=10, ping_timeout=5)
        if camera_running:
            time.sleep(DORMMATE_RECONNECT_SECONDS)


def upload_capture_to_dormmate(image_jpeg, value, confidence):
    """Upload one captured ROI and its Pi OCR result; failures remain non-fatal."""
    if not ROBOT_PI_TOKEN:
        print("DormMate capture not uploaded: ROBOT_PI_TOKEN is not set")
        return
    if requests is None:
        print("DormMate capture not uploaded: install requests")
        return

    data = {
        "pi_ocr_confidence": str(round(float(confidence), 4)),
        "captured_at": datetime.now(timezone.utc).isoformat(),
    }
    if value is not None:
        data["pi_ocr_value"] = str(value)

    try:
        response = requests.post(
            dormmate_http_url("/robot/device/pi/captures"),
            headers={"X-Robot-Token": ROBOT_PI_TOKEN},
            files={"image": ("meter-roi.jpg", image_jpeg, "image/jpeg")},
            data=data,
            timeout=20,
        )
        response.raise_for_status()
        print("DormMate capture uploaded")
    except Exception as exc:
        status_code = getattr(getattr(exc, "response", None), "status_code", None)
        suffix = f" HTTP {status_code}" if status_code is not None else ""
        print("DormMate capture upload failed:" + suffix, type(exc).__name__)

# ---------------- CAMERA ----------------
active_video_device = None


def camera_candidates():
    """Try the preferred BRIO node first, then other V4L2 video nodes."""
    candidates = [PREFERRED_VIDEO_DEVICE]

    for device in sorted(glob.glob("/dev/video*")):
        if device not in candidates:
            candidates.append(device)

    return candidates


def open_one_camera(device):
    """
    Open by device PATH, not integer index.
    This is more reliable on Raspberry Pi when a USB camera exposes
    several /dev/video* nodes.
    """
    cap = cv2.VideoCapture(
        device,
        cv2.CAP_V4L2,
    )

    if not cap.isOpened():
        cap.release()
        return None

    cap.set(
        cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"MJPG"),
    )
    cap.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        CAMERA_WIDTH,
    )
    cap.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        CAMERA_HEIGHT,
    )
    cap.set(
        cv2.CAP_PROP_FPS,
        CAMERA_FPS,
    )
    cap.set(
        cv2.CAP_PROP_BUFFERSIZE,
        1,
    )

    # Give the USB camera a moment to start streaming.
    for _ in range(12):
        ok, frame = cap.read()

        if ok and frame is not None and frame.size:
            return cap

        time.sleep(0.08)

    cap.release()
    return None


def open_camera():
    global camera
    global active_video_device

    print("Searching for Logitech BRIO / V4L2 capture node...")

    candidates = camera_candidates()

    if not candidates:
        raise RuntimeError(
            "No /dev/video* devices found"
        )

    for device in candidates:
        print("Trying camera:", device)

        cap = open_one_camera(device)

        if cap is None:
            print("  -> cannot capture")
            continue

        camera = cap
        active_video_device = device

        ok, frame = camera.read()

        if ok and frame is not None:
            print(
                "Camera OK:",
                active_video_device,
                frame.shape,
            )
            return

        camera.release()
        camera = None

    raise RuntimeError(
        "Cannot open a usable camera. "
        "The BRIO may be busy, disconnected, or on a different V4L2 node."
    )


def camera_loop():
    global latest_frame

    while camera_running:
        ok, frame = camera.read()

        if ok and frame is not None:
            with frame_lock:
                latest_frame = frame
        else:
            time.sleep(0.02)


def get_frame():
    with frame_lock:
        return (
            None
            if latest_frame is None
            else latest_frame.copy()
        )

# ---------------- BRIO ZOOM ----------------
zoom_video_device = None


def clamp_zoom(v):
    return max(
        ZOOM_MIN,
        min(
            ZOOM_MAX,
            int(v),
        ),
    )


def find_zoom_device():
    """
    BRIO can expose several /dev/video* nodes.
    The capture node and UVC-control node are not always the same.
    """
    global zoom_video_device

    candidates = []

    if active_video_device:
        candidates.append(
            active_video_device
        )

    for device in camera_candidates():
        if device not in candidates:
            candidates.append(device)

    for device in candidates:
        p = subprocess.run(
            [
                "v4l2-ctl",
                "-d",
                device,
                "--get-ctrl=zoom_absolute",
            ],
            capture_output=True,
            text=True,
        )

        if (
            p.returncode == 0
            and ":" in p.stdout
        ):
            zoom_video_device = device
            print(
                "BRIO zoom control:",
                device,
            )
            return device

    zoom_video_device = None
    return None


def get_zoom_device():
    if (
        zoom_video_device
        and os.path.exists(
            zoom_video_device
        )
    ):
        return zoom_video_device

    return find_zoom_device()


def set_zoom_hw(v):
    v = clamp_zoom(v)

    device = get_zoom_device()

    if not device:
        raise RuntimeError(
            "No V4L2 node with zoom_absolute found"
        )

    p = subprocess.run(
        [
            "v4l2-ctl",
            "-d",
            device,
            "--set-ctrl",
            f"zoom_absolute={v}",
        ],
        capture_output=True,
        text=True,
    )

    if p.returncode != 0:
        raise RuntimeError(
            p.stderr.strip()
            or "Unable to set zoom"
        )

    return v


def get_zoom_hw():
    device = get_zoom_device()

    if not device:
        raise RuntimeError(
            "No V4L2 node with zoom_absolute found"
        )

    p = subprocess.run(
        [
            "v4l2-ctl",
            "-d",
            device,
            "--get-ctrl=zoom_absolute",
        ],
        capture_output=True,
        text=True,
    )

    if p.returncode != 0:
        raise RuntimeError(
            p.stderr.strip()
            or "Unable to read zoom"
        )

    output = p.stdout.strip()

    if ":" not in output:
        raise RuntimeError(
            f"Unexpected zoom response: {output}"
        )

    return int(
        output.split(":", 1)[1].strip()
    )


def zoom_loop():
    global current_zoom

    while camera_running:
        with zoom_lock:
            target = target_zoom
            cur = current_zoom

        if cur == target:
            time.sleep(0.08)
            continue

        nxt = (
            min(
                target,
                cur + ZOOM_STEP,
            )
            if cur < target
            else max(
                target,
                cur - ZOOM_STEP,
            )
        )

        try:
            actual = set_zoom_hw(
                nxt
            )

            with zoom_lock:
                current_zoom = actual

        except Exception as e:
            print(
                "Zoom error:",
                e,
            )
            time.sleep(0.3)

        time.sleep(0.08)

# ---------------- ROI + OCR ----------------
ocr_debug_log = []  # ข้อความ debug ของการกด READ ครั้งล่าสุด (โชว์บนหน้าเว็บด้วย)


def dbg(*parts):
    line = " ".join(str(p) for p in parts)
    ocr_debug_log.append(line)
    if OCR_DEBUG:
        print(line)


def crop_roi(frame):
    h, w = frame.shape[:2]
    x1, y1 = int(w * ROI_X1), int(h * ROI_Y1)
    x2, y2 = int(w * ROI_X2), int(h * ROI_Y2)
    return frame[y1:y2, x1:x2].copy()


def result_dict(res):
    data = getattr(res, "json", None)
    if callable(data):
        data = data()
    if not isinstance(data, dict):
        return {}
    return data.get("res", data) if isinstance(data.get("res", data), dict) else data


def _group_digit_runs(items):
    """
    มิเตอร์มีเส้นคั่นระหว่างช่อง Paddle จึงมักแยกเป็น 4 กล่อง กล่องละหลัก
    รวมกล่องที่อยู่แถวเดียวกันและชิดกันเป็นกลุ่ม แล้วคืนสตริงตัวเลขของแต่ละกลุ่ม
    """
    if not items:
        return []

    def cy(it):
        return (it["box"][1] + it["box"][3]) / 2.0

    def hgt(it):
        return max(1, it["box"][3] - it["box"][1])

    rows = []
    for it in sorted(items, key=cy):
        for row in rows:
            ref = row[0]
            if abs(cy(it) - cy(ref)) < 0.6 * max(hgt(it), hgt(ref)):
                row.append(it)
                break
        else:
            rows.append([it])

    groups = []
    for row in rows:
        row.sort(key=lambda it: it["box"][0])
        current = [row[0]]
        for it in row[1:]:
            gap = it["box"][0] - current[-1]["box"][2]
            if gap < 1.5 * max(hgt(it), hgt(current[-1])):
                current.append(it)
            else:
                groups.append(current)
                current = [it]
        groups.append(current)
    return groups


def _rotate_keep_all(img, angle_deg):
    """หมุนภาพรอบจุดกลาง โดยขยายผืนภาพไม่ให้มุมตัวเลขถูกตัดทิ้ง"""
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    cos, sin = abs(m[0, 0]), abs(m[0, 1])
    nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
    m[0, 2] += nw / 2.0 - w / 2.0
    m[1, 2] += nh / 2.0 - h / 2.0
    return cv2.warpAffine(img, m, (nw, nh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def _run_ocr(img):
    """รัน Paddle 1 รอบ คืน items (digits/score/box/poly) และ polys ของทุกข้อความ"""
    results = ocr.predict(
        input=img,
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        text_det_limit_side_len=OCR_DET_LIMIT_SIDE,
        text_det_limit_type="max",
        text_det_box_thresh=OCR_DET_BOX_THRESH,
        text_det_unclip_ratio=OCR_DET_UNCLIP_RATIO,
        text_rec_score_thresh=0.20,
    )
    items, all_polys = [], []
    for res in results:
        d = result_dict(res)
        texts = list(d.get("rec_texts") or [])
        scores = list(d.get("rec_scores") or [])
        boxes = list(d.get("rec_boxes") or [])
        polys = list(d.get("rec_polys") or [])
        dbg("  raw:", list(zip([str(t) for t in texts], [round(float(s), 2) for s in scores])))
        for i, raw in enumerate(texts):
            poly = polys[i] if i < len(polys) else None
            if poly is not None and len(poly) >= 4:
                all_polys.append(poly)
            text = str(raw).strip()
            if 0 < len(text) <= 2:
                text = text.translate(OCR_LOOKALIKE)  # เช่น "O" -> "0"
            digits = re.sub(r"[^0-9]", "", text)
            if not digits:
                continue
            score = float(scores[i]) if i < len(scores) else 0.0
            try:
                box = [int(v) for v in boxes[i]] if i < len(boxes) else [0, 0, 0, 0]
            except Exception:
                box = [0, 0, 0, 0]
            items.append({"digits": digits, "score": score, "box": box, "poly": poly})
    return items, all_polys


def _pick_value(items, img_shape):
    exact = [x for x in items if len(x["digits"]) == EXPECTED_DIGITS]
    if exact:
        best = max(exact, key=lambda x: x["score"])
        return best["digits"], best["score"]

    # แยกช่องละหลัก: รวมเฉพาะกล่องที่อยู่แถวเดียวกันและติดกัน
    # (กันเลขของมิเตอร์ข้างๆ ที่โผล่เข้ามาในกรอบมาปนกัน)
    h, w = img_shape[:2]
    candidates = []
    for group in _group_digit_runs(items):
        combined = "".join(x["digits"] for x in group)
        if len(combined) != EXPECTED_DIGITS:
            continue
        weights = [len(x["digits"]) for x in group]
        conf = sum(x["score"] * wt for x, wt in zip(group, weights)) / sum(weights)
        gx = (group[0]["box"][0] + group[-1]["box"][2]) / 2.0
        gy = (group[0]["box"][1] + group[0]["box"][3]) / 2.0
        candidates.append(((gx - w / 2.0) ** 2 + (gy - h / 2.0) ** 2, combined, conf))
    if candidates:
        _, combined, conf = min(candidates)
        return combined, conf
    return None, 0.0


def _estimate_tilt(items, all_polys):
    """
    หามุมเอียงของแถวตัวเลข (องศา, + = ลาดลงทางขวา)
    - มีกล่องตัวเลข >= 2 กล่อง: ลากเส้นผ่านจุดกลางกล่อง
    - ไม่งั้น: ใช้มุมขอบบนของ polygon ข้อความ (เช่น REAI)
    """
    centers = [((x["box"][0] + x["box"][2]) / 2.0, (x["box"][1] + x["box"][3]) / 2.0) for x in items]
    if len(centers) >= 2:
        xs = np.array([c[0] for c in centers], dtype=float)
        ys = np.array([c[1] for c in centers], dtype=float)
        if xs.max() - xs.min() > 1:
            slope = np.polyfit(xs, ys, 1)[0]
            return math.degrees(math.atan(slope))
    angles = []
    for poly in all_polys:
        (x0, y0), (x1, y1) = poly[0], poly[1]
        if abs(x1 - x0) > 1:
            angles.append(math.degrees(math.atan2(y1 - y0, x1 - x0)))
    return float(np.median(angles)) if angles else None


def _straighten_items(items, tilt_deg):
    """
    หมุนพิกัดกล่องตัวเลข (ไม่ใช่ภาพ) ให้แถวตัวเลขกลับมาแนวนอน
    เพื่อให้จัดกลุ่ม/เรียงซ้ายไปขวาได้ถูก โดยไม่ต้อง OCR ซ้ำ
    """
    t = math.radians(tilt_deg)
    c, s_ = math.cos(t), math.sin(t)
    out = []
    for x in items:
        pts = x.get("poly")
        if pts is None or len(pts) < 4:
            b = x["box"]
            pts = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
        rx = [px * c + py * s_ for px, py in pts]
        ry = [-px * s_ + py * c for px, py in pts]
        y = dict(x)
        y["box"] = [int(min(rx)), int(min(ry)), int(max(rx)), int(max(ry))]
        out.append(y)
    return out


def _pick_value_centered(items):
    """เหมือน _pick_value แต่ใช้กึ่งกลางของกล่องทั้งหมดเป็นจุดอ้างอิง"""
    if not items:
        return None, 0.0
    xs = [v for x in items for v in (x["box"][0], x["box"][2])]
    ys = [v for x in items for v in (x["box"][1], x["box"][3])]
    shifted = []
    for x in items:
        y = dict(x)
        y["box"] = [x["box"][0] - min(xs), x["box"][1] - min(ys), x["box"][2] - min(xs), x["box"][3] - min(ys)]
        shifted.append(y)
    return _pick_value(shifted, (max(ys) - min(ys), max(xs) - min(xs)))


def _decide(items, all_polys, img_shape, tag):
    """ลองแบบแถวตรงก่อน ถ้าไม่ได้ วัดมุมเอียงแล้วเรียงกล่องใหม่ตามแนวเอียง"""
    value, conf = _pick_value(items, img_shape)
    tilt = None
    if value is None:
        tilt = _estimate_tilt(items, all_polys)
        if tilt is not None and abs(tilt) >= OCR_MIN_DESKEW_DEG:
            value, conf = _pick_value_centered(_straighten_items(items, tilt))
    dbg("%s tilt=%s -> %s conf=%.3f" % (tag, None if tilt is None else round(tilt, 1), value, conf))
    return value, conf, tilt


def read_four_digits(frame):
    roi = crop_roi(frame)
    if roi.size == 0:
        return None, 0.0, roi, 0.0, []

    ocr_img = roi
    if roi.shape[1] < 700:
        scale = min(1.6, 700.0 / max(1, roi.shape[1]))
        if scale > 1.05:
            ocr_img = cv2.resize(roi, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    ocr_debug_log.clear()
    dbg("ROI size=%dx%d  OCR input=%dx%d" % (roi.shape[1], roi.shape[0], ocr_img.shape[1], ocr_img.shape[0]))
    t0 = time.perf_counter()

    # รอบ 1: อ่านภาพตรงๆ (ถ้าเอียงเล็กน้อยจะเรียงกล่องใหม่ตามแนวเอียงให้เอง)
    items, all_polys = _run_ocr(ocr_img)
    all_items = list(items)
    value, conf, tilt = _decide(items, all_polys, ocr_img.shape, "PASS1")

    # รอบ 2: หมุนภาพตามมุมที่วัดได้ แล้วอ่านใหม่
    # รอบ 3: ยังไม่ได้ ลองหมุนเป็นมุมตายตัว (กรณีเอียงมากจนรอบแรกหากล่องได้ไม่ครบ)
    angles = []
    if tilt is not None and abs(tilt) >= OCR_MIN_DESKEW_DEG:
        angles.append(round(tilt))
    angles += [a for a in OCR_FALLBACK_ANGLES if a not in angles]
    for angle in angles:
        if value is not None:
            break
        rotated = _rotate_keep_all(ocr_img, angle)
        items, all_polys = _run_ocr(rotated)
        all_items += items
        value, conf, _ = _decide(items, all_polys, rotated.shape, "ROTATE %+d" % angle)

    elapsed = time.perf_counter() - t0
    for x in all_items:
        x.pop("poly", None)  # ไม่ต้องส่ง polygon ออกไปใน log/JSON
    return value, conf, roi, elapsed, all_items


# ---------------- STREAM ----------------
def stream_frames():
    interval = 1.0 / STREAM_FPS
    while True:
        t0 = time.perf_counter()
        frame = get_frame()
        if frame is None:
            time.sleep(0.03)
            continue

        preview = cv2.resize(frame, (STREAM_WIDTH, STREAM_HEIGHT), interpolation=cv2.INTER_AREA)
        h, w = preview.shape[:2]
        cv2.rectangle(
            preview,
            (int(w * ROI_X1), int(h * ROI_Y1)),
            (int(w * ROI_X2), int(h * ROI_Y2)),
            (0, 255, 0), 2
        )
        ok, buf = cv2.imencode(".jpg", preview, [cv2.IMWRITE_JPEG_QUALITY, STREAM_JPEG_QUALITY])
        if ok:
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n"
        time.sleep(max(0.0, interval - (time.perf_counter() - t0)))

# ---------------- UI ----------------
HTML = r'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>DormMate PaddleOCR</title>
<style>
body{background:#141414;color:#fff;font-family:Arial;text-align:center;margin:16px}
.panel{max-width:900px;margin:0 auto 16px;background:#222;padding:15px;border-radius:10px}
img{width:100%;max-width:820px;background:#000;border-radius:8px}
button{border:0;border-radius:8px;padding:12px 20px;font-size:18px;cursor:pointer}
.read{background:#00c853;color:#fff;font-weight:bold;margin:15px}.small{background:#2979ff;color:#fff}
button:disabled{background:#555}.zoom{display:flex;gap:12px;justify-content:center;align-items:center;flex-wrap:wrap}
#zoomSlider{width:min(520px,70vw)}.reading{font-size:56px;font-weight:bold;color:#00e676}.bad{color:#ff5252}.detail{color:#ccc;margin-top:6px}
</style></head><body>
<h2>DormMate — BRIO + PaddleOCR Baseline</h2>
<div class="panel"><h3>Live Robot Monitor</h3><img src="/video_feed"><div class="detail">วางเลข 4 หลักให้อยู่ในกรอบสีเขียว</div></div>
<div class="panel"><h3>BRIO Zoom</h3><div class="zoom">
<button class="small" onclick="nudge(-10)">−</button>
<input id="zoomSlider" type="range" min="100" max="500" step="10" value="250" oninput="queueZoom(this.value)">
<button class="small" onclick="nudge(10)">+</button><button class="small" onclick="queueZoom(100)">Reset</button></div>
<div id="zoomText" class="detail">Zoom: 250</div></div>
<button id="readBtn" class="read" onclick="readMeter()">📸 READ 4-DIGIT METER</button>
<div class="panel"><div id="reading" class="reading">READY</div><div id="status" class="detail">Status: READY</div>
<div id="conf" class="detail">Confidence: -</div><div id="speed" class="detail">OCR time: -</div></div>
<div class="panel"><h3>OCR Debug</h3><pre id="dbg" style="text-align:left;white-space:pre-wrap;font-size:13px;color:#bbb">-</pre></div>
<div class="panel"><h3>Last OCR ROI</h3><img id="roi" src="" alt="Press READ"></div>
<script>
let ztimer=null;
function updateZoom(v){document.getElementById('zoomSlider').value=v;document.getElementById('zoomText').innerText='Zoom: '+v;}
function queueZoom(v){v=Math.max(100,Math.min(500,parseInt(v)));updateZoom(v);clearTimeout(ztimer);ztimer=setTimeout(()=>fetch('/camera/zoom',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({zoom:v})}),80);}
function nudge(d){queueZoom(parseInt(document.getElementById('zoomSlider').value)+d);}
function readMeter(){const b=document.getElementById('readBtn');const r=document.getElementById('reading');b.disabled=true;b.innerText='Processing...';r.innerText='…';r.className='reading';fetch('/capture',{method:'POST'}).then(x=>x.json()).then(d=>{document.getElementById('dbg').innerText=(d.debug||[]).join('\n')||'-';r.innerText=d.value||'RETRY';r.className=d.ok?'reading':'reading bad';document.getElementById('status').innerText='Status: '+d.status+(d.error?' ('+d.error+')':'');document.getElementById('conf').innerText='Confidence: '+((d.confidence||0)*100).toFixed(1)+'%';document.getElementById('speed').innerText='OCR time: '+(d.ocr_seconds||0).toFixed(3)+' s';if(d.has_roi)document.getElementById('roi').src='/last_roi?t='+Date.now();}).catch(()=>{r.innerText='ERROR';r.className='reading bad';}).finally(()=>{b.disabled=false;b.innerText='📸 READ 4-DIGIT METER';});}
window.addEventListener('load',()=>fetch('/camera/zoom').then(r=>r.json()).then(d=>{if(d.ok)updateZoom(d.zoom);}));
</script></body></html>'''

# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/video_feed")
def video_feed():
    return Response(stream_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/dormmate_frame")
def dormmate_frame():
    """Return one authenticated preview frame for the DormMate server-side bridge."""
    supplied_token = request.headers.get("X-Robot-Token", "")
    if not ROBOT_PI_TOKEN or not secrets.compare_digest(supplied_token, ROBOT_PI_TOKEN):
        return "", 401

    frame = get_frame()
    if frame is None:
        return "", 503

    preview = cv2.resize(
        frame,
        (STREAM_WIDTH, STREAM_HEIGHT),
        interpolation=cv2.INTER_AREA,
    )
    h, w = preview.shape[:2]
    cv2.rectangle(
        preview,
        (int(w * ROI_X1), int(h * ROI_Y1)),
        (int(w * ROI_X2), int(h * ROI_Y2)),
        (0, 255, 0),
        2,
    )
    ok, buf = cv2.imencode(
        ".jpg",
        preview,
        [cv2.IMWRITE_JPEG_QUALITY, STREAM_JPEG_QUALITY],
    )
    if not ok:
        return "", 503
    return Response(buf.tobytes(), mimetype="image/jpeg")


@app.route("/dormmate_video")
def dormmate_video():
    """Authenticated MJPEG stream consumed only by the DormMate backend."""
    supplied_token = request.headers.get("X-Robot-Token", "")
    if not ROBOT_PI_TOKEN or not secrets.compare_digest(supplied_token, ROBOT_PI_TOKEN):
        return "", 401
    return Response(stream_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/camera/zoom", methods=["GET", "POST"])
def camera_zoom():
    global target_zoom
    if request.method == "GET":
        with zoom_lock:
            return jsonify({"ok": True, "zoom": current_zoom})
    data = request.get_json(silent=True) or {}
    with zoom_lock:
        target_zoom = clamp_zoom(data.get("zoom", ZOOM_DEFAULT))
    return jsonify({"ok": True, "zoom": target_zoom})

@app.route("/capture", methods=["POST"])
def capture():
    global latest_roi_jpeg
    if not ocr_lock.acquire(blocking=False):
        return jsonify({"ok": False, "status": "BUSY", "value": None, "confidence": 0.0, "ocr_seconds": 0.0, "has_roi": latest_roi_jpeg is not None})
    try:
        frame = get_frame()
        if frame is None:
            return jsonify({"ok": False, "status": "NO_FRAME", "value": None, "confidence": 0.0, "ocr_seconds": 0.0, "has_roi": False})

        value, conf, roi, sec, items = read_four_digits(frame)
        capture_jpeg = None
        if roi is not None and roi.size:
            ok, buf = cv2.imencode(".jpg", roi, [cv2.IMWRITE_JPEG_QUALITY, 95])
            if ok:
                capture_jpeg = buf.tobytes()
                latest_roi_jpeg = capture_jpeg

        if value is None:
            status, ok_result = "NOT_FOUND", False
        elif conf < MIN_OCR_CONFIDENCE:
            status, ok_result = "LOW_CONFIDENCE", False
        else:
            status, ok_result = "OK", True

        print("OCR:", status, "value=", value, "conf=", round(conf, 4), "time=", round(sec, 3), "items=", items)
        if capture_jpeg is not None:
            threading.Thread(
                target=upload_capture_to_dormmate,
                args=(capture_jpeg, value, conf),
                daemon=True,
            ).start()
        return jsonify({"ok": ok_result, "status": status, "value": value, "confidence": round(conf, 4), "ocr_seconds": round(sec, 3), "has_roi": latest_roi_jpeg is not None, "debug": ocr_debug_log})
    except Exception as e:
        print("OCR ERROR:", repr(e))
        return jsonify({"ok": False, "status": "OCR_ERROR", "value": None, "confidence": 0.0, "ocr_seconds": 0.0, "error": str(e), "debug": ocr_debug_log + [repr(e)], "has_roi": latest_roi_jpeg is not None}), 500
    finally:
        ocr_lock.release()

@app.route("/last_roi")
def last_roi():
    if latest_roi_jpeg is None:
        return "", 404
    return Response(latest_roi_jpeg, mimetype="image/jpeg")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    try:
        open_camera()
        try:
            z = get_zoom_hw()
            print("Current BRIO zoom:", z)
        except Exception as exc:
            print("Zoom read warning:", exc)

            try:
                z = set_zoom_hw(
                    ZOOM_DEFAULT
                )
                print(
                    "Startup BRIO zoom:",
                    z,
                )
            except Exception as zoom_exc:
                print(
                    "Zoom disabled:",
                    zoom_exc,
                )
                z = ZOOM_DEFAULT

        with zoom_lock:
            current_zoom = z
            target_zoom = z

        threading.Thread(target=camera_loop, daemon=True).start()
        threading.Thread(target=zoom_loop, daemon=True).start()
        threading.Thread(target=dormmate_status_loop, daemon=True).start()
        time.sleep(0.5)

        print("DormMate PaddleOCR baseline ready")
        print("Open: http://<PI-IP>:5000")
        app.run(host="0.0.0.0", port=5000, threaded=True, use_reloader=False)
    finally:
        camera_running = False
        if camera is not None:
            camera.release()
        # Headless OpenCV: do not call cv2.destroyAllWindows().
