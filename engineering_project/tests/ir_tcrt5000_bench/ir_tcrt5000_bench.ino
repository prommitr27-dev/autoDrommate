// J4 bench only. Sources: engineering_project/19_PINMAP_AGV.md section 4.
// ESP32-WROOM-32 Dev Module, USB power only, robot battery disconnected.
// Each TCRT module: VCC=3V3, GND=GND, AO=32(left)/33(right), DO unused.
#include <Arduino.h>
constexpr uint8_t IR_LEFT = 32;
constexpr uint8_t IR_RIGHT = 33;
constexpr uint8_t SAMPLE_COUNT = 16; // Averaging for observation, not a detection threshold.
struct Reading { uint16_t mean; uint16_t low; uint16_t high; };
Reading sample(uint8_t pin) {
  uint32_t total = 0;
  uint16_t low = 4095, high = 0;
  for (uint8_t i = 0; i < SAMPLE_COUNT; ++i) {
    uint16_t value = analogRead(pin);
    total += value;
    if (value < low) low = value;
    if (value > high) high = value;
    delay(2);
  }
  return {static_cast<uint16_t>(total / SAMPLE_COUNT), low, high};
}
void setup() {
  Serial.begin(115200);
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_RIGHT, INPUT);
  analogReadResolution(12);
  analogSetPinAttenuation(IR_LEFT, ADC_11db);
  analogSetPinAttenuation(IR_RIGHT, ADC_11db);
  Serial.println("ms,L_avg,L_min,L_max,R_avg,R_min,R_max");
}
void loop() {
  Reading left = sample(IR_LEFT);
  Reading right = sample(IR_RIGHT);
  Serial.printf("%lu,%u,%u,%u,%u,%u,%u\n", static_cast<unsigned long>(millis()),
                left.mean, left.low, left.high, right.mean, right.low, right.high);
  delay(100);
}
