"""Calculations for doc 26 (new feature feasibility, 2026-12-01).
Run: python engineering_project/tools/calc_new_features.py
Every input carries its label: [จริง] measured, [สเปก] datasheet, [สมมติ] assumption.
"""
import math

# ---------- inputs ----------
V_RUN = 0.25        # m/s sweep speed (20 §5) [สมมติ แผน]
V_SLOW = 0.10       # m/s slow tier (20 §4) [สมมติ แผน]
A_ACC = 0.5         # m/s^2 accel limit (04, torque) [คำนวณ]
A_DEC = 1.0         # m/s^2 decel limit (20 §5), tip-over at 3.46 (06 CG v10) [คำนวณ]
JERK = 5.0          # m/s^3 S-curve jerk [สมมติ เสนอ]
T_TOF = 0.033       # s VL53L0X default timing budget [สเปก ST VL53L0X]
T_LOOP = 0.010      # s ESP32 control loop 100 Hz (20 §1) [สมมติ แผน]
H_TOF = 45.5        # mm front ToF centre above floor (job 152 chip z35.5 + 10) [จริง CAD]
FOV_L0X = 25.0      # deg full cone, VL53L0X has no ROI [สเปก ST VL53L0X]
CUBE = 5.0          # mm debris cube [SPEC p5]
WM_H = 50.0         # mm water meter height [SPEC p6-7]


def stop_dist_scurve(v, a, j):
    """Distance & time to go from v to 0 with jerk-limited decel (S-curve)."""
    if v >= a * a / j:          # reaches a_max -> trapezoid accel profile
        t = v / a + a / j
    else:                       # triangle accel profile
        t = 2 * math.sqrt(v / j)
    return v * t / 2, t         # symmetric profile -> mean speed v/2


def slow_dist_scurve(v0, v1, a, j):
    dv = v0 - v1
    t = dv / a + a / j if dv >= a * a / j else 2 * math.sqrt(dv / j)
    return (v0 + v1) / 2 * t, t


print('== 1) S-curve + ToF tiers ==')
t_lat = 2 * T_TOF + T_LOOP     # worst: sample just missed + new measurement + loop
print(f'latency worst {t_lat*1000:.0f} ms')
for v in (V_RUN, V_SLOW):
    d_tr = v * v / (2 * A_DEC)
    d_s, t_s = stop_dist_scurve(v, A_DEC, JERK)
    print(f'v {v:.2f}: trapezoid stop {d_tr*1000:.0f} mm | S-curve {d_s*1000:.0f} mm in {t_s:.2f} s'
          f' | + latency {v*t_lat*1000:.0f} mm = {(d_s+v*t_lat)*1000:.0f} mm')
d_sl, t_sl = slow_dist_scurve(V_RUN, V_SLOW, A_DEC, JERK)
print(f'slow 0.25->0.10: {d_sl*1000:.0f} mm + latency {V_RUN*t_lat*1000:.0f} mm')
# extra time per start/stop vs plain trapezoid
for name, a in (('accel', A_ACC), ('decel', A_DEC)):
    print(f'S-curve extra time per {name}: {a/JERK:.2f} s')

print('\n== 2) front ToF vs cube / water meter ==')
half = math.radians(FOV_L0X / 2)
floor_hit = H_TOF / math.tan(half)
cube_in = (H_TOF - CUBE) / math.tan(half)
print(f'beam lower edge hits floor at {floor_hit:.0f} mm; cube top enters cone at {cube_in:.0f} mm')
d = 190.0
cone_d = 2 * d * math.tan(half)
frac = CUBE * CUBE / (math.pi * cone_d ** 2 / 4)
print(f'at {d:.0f} mm cone dia {cone_d:.0f} mm, cube face fills {frac*100:.2f} % of spot')
for d in (100, 150, 200):
    lo, hi = H_TOF - d * math.tan(half), H_TOF + d * math.tan(half)
    print(f'at {d} mm beam covers z {max(lo,0):.0f}..{hi:.0f} mm -> water meter (0..{WM_H:.0f}) in beam: {lo < WM_H}')

print('\n== 3) WS2812 / buzzer power ==')
n_led, i_full, bright = 8, 0.060, 0.20     # [สเปก WS2812B 20 mA/colour] [สมมติ 8 ดวง, 20 %]
print(f'WS2812 x{n_led}: full white {n_led*i_full:.2f} A, at {bright*100:.0f}% {n_led*i_full*bright:.3f} A')
print(f'5V via 1N5819 ~0.3 V -> VDD 4.7 V, VIH 0.7*VDD = {0.7*4.7:.2f} V vs ESP32 3.3 V; 1N4007 0.7 V -> {0.7*4.3:.2f} V')

print('\n== 4) Pi 5 rail ==')
loads = {'Pi 5 4 cores busy': 6.5, 'Brio streaming': 2.0, 'Active Cooler': 0.6, 'ESP32 USB data (VBUS cut)': 0.0}
p = sum(loads.values())
print(loads, f'total {p:.1f} W -> {p/5:.2f} A at 5 V; battery side {p/0.9/11.1:.2f} A')
print(f'YOLO-nano 320 ~ 94 ms@640 x (320/640)^2 = {94*0.25:.0f} ms/frame (1 model, 4 threads)')

print('\n== 5) phone link / odometry ==')
for v in (V_RUN, 0.15):
    print(f'link-loss 0.5 s at {v} m/s: travel {v*0.5*1000:.0f} mm before stop')
for L in (1.0, 2.5):
    for slip, yaw in ((0.02, 1.5), (0.03, 3.0)):
        print(f'edge {L} m slip {slip*100:.0f}% yaw err {yaw} deg -> along {L*slip*1000:.0f} mm, lateral {L*math.sin(math.radians(yaw))*1000:.0f} mm')
px_per_mm = 1920 / (2 * 500 * math.tan(math.radians(41)))
print(f'Brio 1080p at 0.5 m: {px_per_mm:.2f} px/mm -> 50 mm marker {50*px_per_mm:.0f} px; at 320 px wide {50*px_per_mm/6:.0f} px')
