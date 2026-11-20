# ClaudeBridge — add-in ให้ Fusion รันงานจาก repo เอง (ไม่ต้องคลิก)
# ทำงาน: ทุก 3 วินาทีดูโฟลเดอร์ cad/bridge/jobs ใน repo นี้ ถ้ามีไฟล์ .py ที่ยังไม่เคยรัน
# (เช็กด้วยชื่อ + sha256) จะรันใน Fusion แล้วเขียนผลไว้ที่ cad/bridge/results/<ชื่องาน>.log และ .png
# รันแค่ไฟล์ในโฟลเดอร์ jobs ของ repo นี้เท่านั้น · ปิดได้ที่ Shift+S > Add-Ins > ClaudeBridge > Stop
import adsk.core, adsk.fusion
import os, io, json, time, hashlib, threading, traceback, contextlib

app = None
_handlers = []
_stop = None
_busy = False
EVENT_ID = 'ClaudeBridgePoll'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_CAD = os.path.abspath(os.path.join(HERE, '..', '..'))      # .../cad
JOBS = os.path.join(REPO_CAD, 'bridge', 'jobs')
RESULTS = os.path.join(REPO_CAD, 'bridge', 'results')
STATE = os.path.join(os.path.expanduser('~'), '.claudebridge_done.json')  # อยู่นอก repo


def _load_state():
    try:
        with open(STATE, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_state(s):
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(s, f, indent=1)


def _run_job(path):
    name = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(RESULTS, exist_ok=True)
    buf = io.StringIO()
    ok = True
    t0 = time.time()
    g = {'__name__': '__bridge__', '__file__': path, 'BRIDGE': True, 'adsk': adsk, 'app': app,
         'REPO_CAD': REPO_CAD, 'RESULT_PREFIX': os.path.join(RESULTS, name)}
    try:
        with contextlib.redirect_stdout(buf):
            src = open(path, encoding='utf-8').read()
            exec(compile(src, path, 'exec'), g)
            if callable(g.get('run')):
                g['run'](None)
    except Exception:
        ok = False
        buf.write('\n' + traceback.format_exc())
    png = os.path.join(RESULTS, name + '.png')
    try:
        vp = app.activeViewport
        vp.refresh()
        vp.saveAsImageFile(png, 1600, 1000)
    except Exception:
        buf.write('\n[screenshot failed]\n' + traceback.format_exc())
    with open(os.path.join(RESULTS, name + '.log'), 'w', encoding='utf-8') as f:
        f.write('ok=%s time=%.1fs at=%s\n' % (ok, time.time() - t0, time.strftime('%Y-%m-%d %H:%M:%S')))
        f.write(buf.getvalue())


class _Poll(adsk.core.CustomEventHandler):
    def notify(self, args):
        global _busy
        if _busy or not os.path.isdir(JOBS):
            return
        _busy = True
        try:
            state = _load_state()
            for fn in sorted(os.listdir(JOBS)):
                if not fn.endswith('.py'):
                    continue
                p = os.path.join(JOBS, fn)
                h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
                if state.get(fn) == h:
                    continue
                state[fn] = h
                _save_state(state)   # บันทึกก่อนรัน กันรันซ้ำถ้า Fusion ค้าง
                _run_job(p)
        except Exception:
            pass
        finally:
            _busy = False


class _Ticker(threading.Thread):
    def run(self):
        while not _stop.wait(3):
            app.fireCustomEvent(EVENT_ID, '')


def run(context):
    global app, _stop
    app = adsk.core.Application.get()
    ev = app.registerCustomEvent(EVENT_ID)
    h = _Poll()
    ev.add(h)
    _handlers.append(h)
    _stop = threading.Event()
    t = _Ticker()
    t.daemon = True
    t.start()


def stop(context):
    try:
        if _stop:
            _stop.set()
        app.unregisterCustomEvent(EVENT_ID)
    except Exception:
        pass
