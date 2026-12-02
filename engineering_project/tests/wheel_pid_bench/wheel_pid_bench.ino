// wheel_pid_bench.ino — WARDEN bench test: make both wheels run at the same speed (20 §6 step 1)
// Board: ESP32 Dev Module (Arduino core 2.x or 3.x). Serial 115200, line ending = Newline.
// Bench test only (wheels in the air) — the real firmware is Sea's (firmware/, PCNT).
// Control per wheel @100 Hz:  duty% = feedforward(rpm) + Kp*err + Ki*∫err   (+ optional "sync" term
// that pulls the two wheel distances together so the robot drives straight).
// Feedforward from the encoder_bench sweep 2026-12-02 [จริง]:
//   L: 30%→49.9  100%→252.4 rpm   →  duty% ≈ rpm/2.89 + 12.7
//   R: 30%→64.6  100%→265.9 rpm   →  duty% ≈ rpm/2.88 + 7.5
//
// Commands (type in the Serial Monitor input box, Enter):
//   v N    target speed in rpm (default 70 = 0.25 m/s with Ø68 wheel), e.g. "v 100"
//   f / b  run forward / backward (ramped at 0.5 m/s² = 140 rpm/s)     s  stop
//   y      toggle sync (straight-line lock) on/off (default on)
//   k P I  set PI gains, e.g. "k 0.25 2.0"        x C  set sync gain (rpm per count)
//   t      auto test: 70 rpm 6 s, then 120 rpm 6 s, prints mean/err per wheel + distance diff
//   c L R  set counts per wheel rev for left/right (after hand-turn test), e.g. "c 940 938"
//   z      zero counters

#include <Arduino.h>

// ---------- pins (19_PINMAP_AGV.md) ----------
const int L_A = 34, L_B = 35, R_A = 25, R_B = 26;
const int M1A = 16, M1B = 17, M2A = 18, M2B = 19;
// ---------- direction (encoder_bench result 2026-12-02 [จริง]) ----------
const bool REV_MOTOR_R = true;   // right motor is mirrored
const bool INVERT_ENC_R = true;  // right encoder counts the other way
// ---------- settings ----------
float CPR_L = 937.0f, CPR_R = 937.0f;   // counts per wheel rev [สเปก 11 PPR x 21.3 x 4] → replace with hand-turn result
float KP = 0.25f;     // % duty per rpm error      [สมมติ: plant ≈ 2.9 rpm/% → loop gain ≈ 0.7]
float KI = 2.0f;      // % duty per (rpm·s)        [สมมติ]
float KSYNC = 0.5f;   // rpm correction per count of L-R distance difference [สมมติ]
bool  syncOn = true;
const float FF_SLOPE_L = 1 / 2.89f, FF_OFF_L = 12.7f;
const float FF_SLOPE_R = 1 / 2.88f, FF_OFF_R = 7.5f;
const float RAMP_RPM_S = 140.0f;   // 0.5 m/s² / (π·0.068 m) x 60 = 140 rpm/s  (04 / 20 §1)
const uint32_t RUN_MS = 15000;     // auto-stop
const int PWM_FREQ = 20000, PWM_BITS = 8;
const uint32_t DT_US = 10000;      // 100 Hz
const int WIN = 5;                 // speed measured over last 5 samples = 50 ms (1 count ≈ 1.3 rpm)

// ---------- encoders (x4 quadrature, interrupts) ----------
volatile int32_t cntL = 0, cntR = 0; volatile uint32_t badL = 0, badR = 0;
volatile uint8_t stL = 0, stR = 0;
const int8_t QT[16] = {0,-1,1,2, 1,0,2,-1, -1,2,0,1, 2,1,-1,0};
void IRAM_ATTR isrL() { uint8_t n = (digitalRead(L_A) << 1) | digitalRead(L_B); int8_t d = QT[(stL << 2) | n]; stL = n; if (d == 2) badL++; else cntL += d; }
void IRAM_ATTR isrR() { uint8_t n = (digitalRead(R_A) << 1) | digitalRead(R_B); int8_t d = QT[(stR << 2) | n]; stR = n; if (d == 2) badR++; else cntR += d; }
int32_t readL() { return cntL; }
int32_t readR() { int32_t r = cntR; return INVERT_ENC_R ? -r : r; }

// ---------- motor PWM (MDD3A sign-magnitude) ----------
void pwmPin(int pin, int ch) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)ch; ledcAttach(pin, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(ch, PWM_FREQ, PWM_BITS); ledcAttachPin(pin, ch);
#endif
}
void pwmWrite(int pin, int ch, int v) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)ch; ledcWrite(pin, v);
#else
  (void)pin; ledcWrite(ch, v);
#endif
}
void setMotor(int a, int cha, int b, int chb, float dutyPct) {   // -100..100
  int v = (int)(fabsf(dutyPct) * 255.0f / 100.0f + 0.5f); if (v > 255) v = 255;
  pwmWrite(a, cha, dutyPct > 0 ? v : 0);
  pwmWrite(b, chb, dutyPct < 0 ? v : 0);
}
void driveL(float d) { setMotor(M1A, 0, M1B, 1, d); }
void driveR(float d) { if (REV_MOTOR_R) d = -d; setMotor(M2A, 2, M2B, 3, d); }

// ---------- controller state ----------
float target = 70.0f;      // rpm, magnitude
int   dir = 0;             // +1 / -1 / 0
float ref = 0;             // ramped reference rpm (signed)
float iL = 0, iR = 0;      // integrators (% duty)
float rpmL = 0, rpmR = 0, dutyL = 0, dutyR = 0;
int32_t histL[WIN + 1], histR[WIN + 1]; uint32_t histT[WIN + 1]; int hi = 0;
int32_t baseL = 0, baseR = 0;   // distance reference for sync (reset when starting)
uint32_t runStart = 0, nextUs = 0;

float ff(float rpm, float slope, float off) {
  if (fabsf(rpm) < 1.0f) return 0;
  float d = fabsf(rpm) * slope + off;
  return rpm > 0 ? d : -d;
}

void start(int d) {
  dir = d; runStart = millis(); iL = iR = 0;
  baseL = readL(); baseR = readR();
}
void stopAll() { dir = 0; }

void control() {
  // measure speed over the last WIN samples
  int32_t l = readL(), r = readR();
  uint32_t nowUs = micros();
  hi = (hi + 1) % (WIN + 1); histL[hi] = l; histR[hi] = r; histT[hi] = nowUs;
  int old = (hi + 1) % (WIN + 1);
  float winS = (nowUs - histT[old]) / 1e6f;     // real elapsed time (printing can delay a step)
  if (winS < 0.02f || winS > 0.5f) winS = WIN * DT_US / 1e6f;
  rpmL = (l - histL[old]) / CPR_L / winS * 60.0f;
  rpmR = (r - histR[old]) / CPR_R / winS * 60.0f;

  // ramp reference (0.5 m/s²); stopping uses the same ramp
  float goal = dir * target;
  float step = RAMP_RPM_S * DT_US / 1e6f;
  if (ref < goal) ref = fminf(ref + step, goal); else if (ref > goal) ref = fmaxf(ref - step, goal);

  if (dir == 0 && fabsf(ref) < 0.5f) { ref = 0; iL = iR = 0; dutyL = dutyR = 0; driveL(0); driveR(0); return; }

  // sync: distance difference in wheel revs → counts on a common scale (use left CPR)
  float refL = ref, refR = ref;
  if (syncOn && dir != 0) {
    float diffCounts = (l - baseL) - (r - baseR) * (CPR_L / CPR_R);   // >0 = left ahead
    float corr = KSYNC * diffCounts;   // forward: left ahead → diff>0 → slow left; backward works with the same sign
    corr = constrain(corr, -15.0f, 15.0f);
    refL -= corr; refR += corr;
  }

  float eL = refL - rpmL, eR = refR - rpmR, dt = DT_US / 1e6f;
  iL = constrain(iL + KI * eL * dt, -30.0f, 30.0f);
  iR = constrain(iR + KI * eR * dt, -30.0f, 30.0f);
  dutyL = constrain(ff(refL, FF_SLOPE_L, FF_OFF_L) + KP * eL + iL, -100.0f, 100.0f);
  dutyR = constrain(ff(refR, FF_SLOPE_R, FF_OFF_R) + KP * eR + iR, -100.0f, 100.0f);
  driveL(dutyL); driveR(dutyR);
}

// ---------- auto test ----------
bool tick();
void runPhase(float rpm, uint32_t ms) {
  target = rpm; if (dir == 0) start(1);
  runStart = millis();   // keep auto-stop from cutting the test
  uint32_t t0 = millis(); while (millis() - t0 < 2000) tick();   // settle (ramp + PI)
  int32_t l0 = readL(), r0 = readR();
  double sL = 0, sR = 0, qL = 0, qR = 0; long n = 0;
  t0 = millis();
  while (millis() - t0 < ms) { if (tick()) { sL += rpmL; sR += rpmR; qL += rpmL * rpmL; qR += rpmR * rpmR; n++; } }
  float mL = sL / n, mR = sR / n;
  float sdL = sqrt(fmax(qL / n - mL * mL, 0)), sdR = sqrt(fmax(qR / n - mR * mR, 0));
  float revL = (readL() - l0) / CPR_L, revR = (readR() - r0) / CPR_R;
  Serial.printf("TEST %5.0f rpm | L %6.1f (err %+5.1f%%, sd %4.1f) | R %6.1f (err %+5.1f%%, sd %4.1f) | rev L %.3f R %.3f diff %+.2f%%\n",
    rpm, mL, 100 * (mL - rpm) / rpm, sdL, mR, 100 * (mR - rpm) / rpm, sdR, revL, revR,
    revR != 0 ? 100 * (revL - revR) / revR : 0);
}
void autoTest() {
  Serial.println("TEST start (wheels in the air!)");
  runPhase(70, 6000);
  runPhase(120, 6000);
  stopAll(); uint32_t t0 = millis(); while (millis() - t0 < 1500) tick();
  target = 70;
  Serial.println("TEST done. Pass [สมมติ]: |err| <= 3% each wheel, rev diff <= 1%, sd <= 3 rpm");
}

bool tick() {   // returns true when a control step ran
  uint32_t now = micros();
  if ((int32_t)(now - nextUs) < 0) return false;
  nextUs += DT_US;
  if ((int32_t)(now - nextUs) > (int32_t)DT_US) nextUs = now + DT_US;   // fell behind (printing) → resync
  if (dir != 0 && millis() - runStart > RUN_MS) { stopAll(); Serial.println("auto-stop (RUN_MS)"); }
  control();
  return true;
}

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);
  pinMode(L_A, INPUT); pinMode(L_B, INPUT); pinMode(R_A, INPUT_PULLUP); pinMode(R_B, INPUT_PULLUP);
  stL = (digitalRead(L_A) << 1) | digitalRead(L_B); stR = (digitalRead(R_A) << 1) | digitalRead(R_B);
  attachInterrupt(digitalPinToInterrupt(L_A), isrL, CHANGE); attachInterrupt(digitalPinToInterrupt(L_B), isrL, CHANGE);
  attachInterrupt(digitalPinToInterrupt(R_A), isrR, CHANGE); attachInterrupt(digitalPinToInterrupt(R_B), isrR, CHANGE);
  pwmPin(M1A, 0); pwmPin(M1B, 1); pwmPin(M2A, 2); pwmPin(M2B, 3);
  driveL(0); driveR(0);
  for (int i = 0; i <= WIN; i++) { histL[i] = 0; histR[i] = 0; histT[i] = micros(); }
  nextUs = micros();
  delay(200);
  Serial.println("\nwheel_pid_bench ready. v N | f b s | y sync | k P I | x C | t test | c L R | z");
}

void loop() {
  static uint32_t lastPrint = 0;
  tick();

  if (Serial.available()) {
    String s = Serial.readStringUntil('\n'); s.trim();
    if (s.length()) {
      char c = s[0]; String a = s.substring(1); a.trim();
      if (c == 'v') { float v = a.toFloat(); if (v >= 10 && v <= 250) target = v; Serial.printf("target %.0f rpm\n", target); }
      else if (c == 'f') start(1);
      else if (c == 'b') start(-1);
      else if (c == 's') { stopAll(); Serial.println("stop"); }
      else if (c == 'y') { syncOn = !syncOn; Serial.printf("sync %s\n", syncOn ? "ON" : "OFF"); }
      else if (c == 'k') { int sp = a.indexOf(' '); if (sp > 0) { KP = a.substring(0, sp).toFloat(); KI = a.substring(sp + 1).toFloat(); } Serial.printf("KP %.3f KI %.3f\n", KP, KI); }
      else if (c == 'x') { KSYNC = a.toFloat(); Serial.printf("KSYNC %.3f\n", KSYNC); }
      else if (c == 'c') { int sp = a.indexOf(' '); if (sp > 0) { CPR_L = a.substring(0, sp).toFloat(); CPR_R = a.substring(sp + 1).toFloat(); } Serial.printf("CPR L %.1f R %.1f\n", CPR_L, CPR_R); }
      else if (c == 't') autoTest();
      else if (c == 'z') { cntL = cntR = 0; for (int i = 0; i <= WIN; i++) histL[i] = histR[i] = 0; ref = 0; baseL = baseR = 0; Serial.println("zeroed"); }
    }
  }

  if (millis() - lastPrint >= 200) {
    lastPrint = millis();
    Serial.printf("ref %6.1f | L %6.1f rpm duty %5.1f%% | R %6.1f rpm duty %5.1f%% | dist L-R %+ld cnt | bad %lu/%lu | sync %d\n",
      ref, rpmL, dutyL, rpmR, dutyR, (long)((readL() - baseL) - (readR() - baseR)),
      (unsigned long)badL, (unsigned long)badR, syncOn);
  }
}
