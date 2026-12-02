// encoder_bench.ino — WARDEN (autoDrommate) bench test: 2x GA370 hall encoders (J6)
// Board: ESP32-WROOM-32 DevKit (Arduino core 2.x or 3.x). Serial 115200, line ending any.
// Bench test only — NOT the robot firmware (that is Sea's firmware/, which will use PCNT).
// Here we count with pin-change interrupts + a quadrature table (x4) so it compiles on
// every Arduino-ESP32 version. Max rate ≈ 280 rpm x 21.3 x 44 / 60 ≈ 4.4 k edges/s per wheel: fine.
//
// Pins from engineering_project/19_PINMAP_AGV.md §2:
//   Left  enc A/B = GPIO34/35 (input-only, NO internal pull-up)   Right enc A/B = GPIO25/26
//   MDD3A M1A/M1B = GPIO16/17 (left)   M2A/M2B = GPIO18/19 (right)
//
// Serial commands (type a letter, press Enter):
//   z  zero both counters            p  print raw A/B pin levels once
//   f  both wheels forward           b  both wheels backward
//   l  left wheel only forward       r  right wheel only forward
//   s  stop (also auto-stop after RUN_MS)
//   1..9  set duty 10..90 %, 0 = 100 %   (default 30 %)
//   t  auto sweep: duty 30/50/80/100 %, 3 s each, both forward, prints mean rpm + ripple
//   c  set COUNTS_PER_REV used for rpm (e.g. "c 937"), from your 10-turn hand test
//   i  toggle invert of right encoder sign (mirror-mounted motor)

#include <Arduino.h>

// ---------- pins (19_PINMAP_AGV.md) ----------
const int L_A = 34, L_B = 35, R_A = 25, R_B = 26;
const int M1A = 16, M1B = 17, M2A = 18, M2B = 19;

// ---------- settings ----------
// Expected counts per WHEEL rev at x4 = 11 PPR x 21.3 gear x 4 ≈ 937 [สเปก ทั่วไป, 04 §1] — replace with your measured value
float COUNTS_PER_REV = 937.0f;
const uint32_t PRINT_MS = 200;        // print / rpm window
const uint32_t RUN_MS   = 10000;      // auto-stop for safety
const int PWM_FREQ = 20000, PWM_BITS = 8;   // MDD3A accepts PWM up to 20 kHz [สเปก MDD3A datasheet]
bool invertR = true;                  // right motor is mirrored → flip so "forward" counts up on both
const bool REV_MOTOR_R = true;        // right wheel ran backward on 'f' [จริง Joo 2026-12-02] → reverse in software, no rewiring

// ---------- encoder state ----------
volatile int32_t cntL = 0, cntR = 0;
volatile uint32_t badL = 0, badR = 0;     // illegal transitions (both pins changed at once = missed edge)
volatile uint8_t stL = 0, stR = 0;
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
// index = (old<<2)|new, value = step  (0 = no move, 2 = illegal)
const int8_t QT[16] = {0,-1,1,2, 1,0,2,-1, -1,2,0,1, 2,1,-1,0};

void IRAM_ATTR isrL() {
  uint8_t n = (digitalRead(L_A) << 1) | digitalRead(L_B);
  int8_t d = QT[(stL << 2) | n]; stL = n;
  if (d == 2) badL++; else cntL += d;
}
void IRAM_ATTR isrR() {
  uint8_t n = (digitalRead(R_A) << 1) | digitalRead(R_B);
  int8_t d = QT[(stR << 2) | n]; stR = n;
  if (d == 2) badR++; else cntR += d;
}

// ---------- motor (MDD3A sign-magnitude: A=PWM,B=0 forward; A=0,B=PWM back) ----------
void pwmPin(int pin) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(pin, PWM_FREQ, PWM_BITS);
#else
  static int ch = 0; ledcSetup(ch, PWM_FREQ, PWM_BITS); ledcAttachPin(pin, ch); ch++;
#endif
}
void pwmWrite(int pin, int v) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pin, v);
#else
  const int pins[4] = {M1A, M1B, M2A, M2B};
  for (int i = 0; i < 4; i++) if (pins[i] == pin) ledcWrite(i, v);
#endif
}
void motor(int a, int b, int duty255) {      // duty255 > 0 forward, < 0 back, 0 coast
  pwmWrite(a, duty255 > 0 ? duty255 : 0);
  pwmWrite(b, duty255 < 0 ? -duty255 : 0);
}
int duty = 77;            // 30 %
int dirL = 0, dirR = 0;   // -1, 0, +1
uint32_t runStart = 0;
void apply() {
  motor(M1A, M1B, dirL * duty);
  motor(M2A, M2B, (REV_MOTOR_R ? -dirR : dirR) * duty);
  if (dirL || dirR) runStart = millis();
}

void readCounts(int32_t &l, int32_t &r, uint32_t &bl, uint32_t &br) {
  portENTER_CRITICAL(&mux);
  l = cntL; r = cntR; bl = badL; br = badR;
  portEXIT_CRITICAL(&mux);
  if (invertR) r = -r;
}

void printPins() {
  Serial.printf("RAW  L A=%d B=%d | R A=%d B=%d   (turn slowly: each must change 0<->1; stuck 0 = add 10k pull-up to 3V3)\n",
    digitalRead(L_A), digitalRead(L_B), digitalRead(R_A), digitalRead(R_B));
}

// ---------- auto sweep ----------
void sweep() {
  const int duties[4] = {30, 50, 80, 100};
  Serial.println("SWEEP  duty%  rpmL  rpmR  rippleL%  rippleR%  badL  badR   (wheels in the air!)");
  for (int k = 0; k < 4; k++) {
    duty = duties[k] * 255 / 100; dirL = dirR = 1; apply();
    delay(1000);                                   // settle
    int32_t l0, r0; uint32_t bl0, br0; readCounts(l0, r0, bl0, br0);
    float sL = 0, sL2 = 0, sR = 0, sR2 = 0; int n = 0;
    int32_t pl = l0, pr = r0;
    for (int i = 0; i < 20; i++) {                 // 20 x 100 ms = 2 s
      delay(100);
      int32_t l, r; uint32_t bl, br; readCounts(l, r, bl, br);
      float rl = (l - pl) / COUNTS_PER_REV * 600.0f, rr = (r - pr) / COUNTS_PER_REV * 600.0f;
      sL += rl; sL2 += rl * rl; sR += rr; sR2 += rr * rr; n++; pl = l; pr = r;
    }
    int32_t l1, r1; uint32_t bl1, br1; readCounts(l1, r1, bl1, br1);
    float mL = sL / n, mR = sR / n;
    float dL = sqrtf(fmaxf(sL2 / n - mL * mL, 0)), dR = sqrtf(fmaxf(sR2 / n - mR * mR, 0));
    Serial.printf("SWEEP  %3d   %6.1f %6.1f   %5.1f    %5.1f   %4lu  %4lu\n", duties[k], mL, mR,
      mL ? 100 * dL / fabsf(mL) : 0, mR ? 100 * dR / fabsf(mR) : 0,
      (unsigned long)(bl1 - bl0), (unsigned long)(br1 - br0));
  }
  dirL = dirR = 0; duty = 77; apply();
  Serial.println("SWEEP  done, motors stopped");
}

void setup() {
  Serial.begin(115200);
  pinMode(L_A, INPUT); pinMode(L_B, INPUT);              // 34/35 have no pull-up: board or external 10k
  pinMode(R_A, INPUT_PULLUP); pinMode(R_B, INPUT_PULLUP);
  stL = (digitalRead(L_A) << 1) | digitalRead(L_B);
  stR = (digitalRead(R_A) << 1) | digitalRead(R_B);
  attachInterrupt(digitalPinToInterrupt(L_A), isrL, CHANGE);
  attachInterrupt(digitalPinToInterrupt(L_B), isrL, CHANGE);
  attachInterrupt(digitalPinToInterrupt(R_A), isrR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(R_B), isrR, CHANGE);
  pwmPin(M1A); pwmPin(M1B); pwmPin(M2A); pwmPin(M2B);
  dirL = dirR = 0; apply();
  delay(300);
  Serial.println("\nencoder_bench ready. z=zero p=pins f/b/l/r/s=motor 1-9,0=duty t=sweep c N=counts/rev i=invert R");
  printPins();
}

void loop() {
  static int32_t pl = 0, pr = 0;
  static uint32_t last = 0;

  if (Serial.available()) {
    String s = Serial.readStringUntil('\n'); s.trim();
    if (s.length()) {
      char c = s[0];
      if (c == 'z') { portENTER_CRITICAL(&mux); cntL = cntR = 0; badL = badR = 0; portEXIT_CRITICAL(&mux); pl = pr = 0; Serial.println("zeroed"); }
      else if (c == 'p') printPins();
      else if (c == 'f') { dirL = dirR = 1; apply(); }
      else if (c == 'b') { dirL = dirR = -1; apply(); }
      else if (c == 'l') { dirL = 1; dirR = 0; apply(); }
      else if (c == 'r') { dirL = 0; dirR = 1; apply(); }
      else if (c == 's') { dirL = dirR = 0; apply(); Serial.println("stop"); }
      else if (c >= '0' && c <= '9') { int pc = (c == '0') ? 100 : (c - '0') * 10; duty = pc * 255 / 100; apply(); Serial.printf("duty %d %%\n", pc); }
      else if (c == 't') { sweep(); uint32_t b1, b2; readCounts(pl, pr, b1, b2); last = millis(); }
      else if (c == 'c') { float v = s.substring(1).toFloat(); if (v > 10) COUNTS_PER_REV = v; Serial.printf("COUNTS_PER_REV = %.1f\n", COUNTS_PER_REV); }
      else if (c == 'i') { invertR = !invertR; Serial.printf("invertR = %d\n", invertR); }
    }
  }

  if ((dirL || dirR) && millis() - runStart > RUN_MS) { dirL = dirR = 0; apply(); Serial.println("auto-stop (RUN_MS)"); }

  if (millis() - last >= PRINT_MS) {
    uint32_t dt = millis() - last; last = millis();
    int32_t l, r; uint32_t bl, br; readCounts(l, r, bl, br);
    float rpmL = (l - pl) / COUNTS_PER_REV * 60000.0f / dt;
    float rpmR = (r - pr) / COUNTS_PER_REV * 60000.0f / dt;
    pl = l; pr = r;
    Serial.printf("L %8ld (%6.2f rev) %7.1f rpm bad %lu | R %8ld (%6.2f rev) %7.1f rpm bad %lu | duty %d%% dir %d/%d\n",
      (long)l, l / COUNTS_PER_REV, rpmL, (unsigned long)bl,
      (long)r, r / COUNTS_PER_REV, rpmR, (unsigned long)br,
      duty * 100 / 255, dirL, dirR);
  }
}
