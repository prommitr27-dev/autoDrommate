# ============================================================
# DormMate OCR fix — วางทับของเดิมในไฟล์ Flask บน Pi
# 1) แทนบรรทัด ROBOT_PI_TOKEN = "..." ด้วยบล็อก TOKEN ด้านล่าง
# 2) เพิ่มค่าคงที่ OCR ใต้ MIN_OCR_CONFIDENCE
# 3) แทนฟังก์ชัน read_four_digits() ทั้งฟังก์ชัน ด้วยทุกฟังก์ชันในส่วนที่ 3 (result_dict เดิมใช้ได้ ไม่ต้องแก้)
# ============================================================

# ---------- 1) TOKEN: อ่านจาก env แทนการฝังในโค้ด ----------
ROBOT_PI_TOKEN = os.getenv("ROBOT_PI_TOKEN", "").strip()

# ---------- 2) ค่าคงที่ OCR (และ import ที่ต้องใช้เพิ่ม) ----------
import math
import numpy as np

# ตัวอักษรที่ OCR ชอบอ่านสลับกับตัวเลข (ใช้เฉพาะกล่องสั้นๆ ไม่แตะคำอย่าง REAI)
OCR_LOOKALIKE = str.maketrans({"O": "0", "o": "0", "D": "0", "Q": "0", "I": "1", "l": "1", "|": "1", "S": "5", "s": "5", "Z": "2", "z": "2", "B": "8", "G": "6"})
OCR_DET_LIMIT_SIDE = 640      # เดิม 480: ย่อภาพจนตัวเลขเล็กเกิน
OCR_DET_BOX_THRESH = 0.30     # ค่า default 0.6 ทิ้งกล่องตัวเลขบางช่องไป (เช่น 7 ตัวสุดท้าย)
OCR_DET_UNCLIP_RATIO = 2.0    # ขยายกล่องให้ติดขอบตัวเลขมากขึ้น
OCR_DEBUG = True              # พิมพ์ผลดิบของ Paddle ทุกครั้งที่กด READ
OCR_MIN_DESKEW_DEG = 3        # เอียงน้อยกว่านี้ไม่ต้องหมุน
OCR_FALLBACK_ANGLES = [-15, 15, -30, 30]  # มุมที่ลองหมุนเมื่อวัดมุมเอียงไม่ได้ (แต่ละมุมใช้เวลา OCR อีก 1 รอบ)


# ---------- 3) read_four_digits ใหม่ ----------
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
        if OCR_DEBUG:
            print("PADDLE RAW texts=", texts, "scores=", [round(float(s), 3) for s in scores], "boxes=", boxes)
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
    if OCR_DEBUG:
        print("%s tilt=%s ->" % (tag, None if tilt is None else round(tilt, 1)), value, round(conf, 3))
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
