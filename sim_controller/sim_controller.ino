// Simulator controller for PicaSim (or any PC flight sim)
// Arduino Nano ESP32 shows up on the PC as a USB game controller (HID gamepad).
//
// Board: Arduino IDE -> Tools -> Board -> "Arduino Nano ESP32"
//        (board package "Arduino ESP32 Boards"; USB HID is built in, no extra library)
//
// Wiring (power the joystick and pot from 3V3, NOT 5V):
//   Throttle 10k pot : middle pin -> A0, outer pins -> 3V3 and GND
//   Joystick VRx     -> A1   (aileron, left/right)
//   Joystick VRy     -> A2   (elevator, up/down)
//   Joystick SW      -> D2   (button, pressed = button 1 in the sim)
//   Joystick +5V pin -> 3V3, GND -> GND
//
// Do not touch the joystick for 1 second after plugging in: it measures the stick centre.
// If an axis moves the wrong way in the sim, flip it below (or use "invert" in the sim).

#include "USB.h"
#include "USBHIDGamepad.h"

USBHIDGamepad gamepad;

const int PIN_THR = A0;
const int PIN_AIL = A1;
const int PIN_ELE = A2;
const int PIN_BTN = D2;

const bool INVERT_AIL = false;
const bool INVERT_ELE = false;
const bool INVERT_THR = false;

const int DEADBAND = 40;     // ignore tiny stick noise around the centre (ADC counts, 0-4095)

// Set to true to print the raw pin readings on the USB serial port (115200) for wiring checks.
// Resting values should be steady: joystick about 1800-2300, pot anywhere but not jumping,
// button 1 (released) / 0 (pressed).
const bool DEBUG_SERIAL = true;

int centerAil = 2048;
int centerEle = 2048;

int readAvg(int pin) {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(pin);
  return sum / 8;
}

// Self-centering stick -> -127..127, with deadband and separate scaling each side of centre
int8_t stickAxis(int raw, int center, bool invert) {
  int d = raw - center;
  if (abs(d) < DEADBAND) d = 0;
  float x = d > 0 ? (float)d / (4095 - center) : (float)d / center;
  if (invert) x = -x;
  x = constrain(x, -1.0f, 1.0f);
  return (int8_t)(x * 127);
}

// Pot (no centre) -> -127 (throttle off) .. 127 (full)
int8_t potAxis(int raw, bool invert) {
  float x = raw / 4095.0f * 2.0f - 1.0f;
  if (invert) x = -x;
  x = constrain(x, -1.0f, 1.0f);
  return (int8_t)(x * 127);
}

void setup() {
  pinMode(PIN_BTN, INPUT_PULLUP);
  analogReadResolution(12);

  gamepad.begin();
  USB.begin();
  if (DEBUG_SERIAL) Serial.begin(115200);

  delay(1000);               // hands off the stick: measure the centre
  centerAil = readAvg(PIN_AIL);
  centerEle = readAvg(PIN_ELE);
}

void loop() {
  int rawAil = readAvg(PIN_AIL);
  int rawEle = readAvg(PIN_ELE);
  int rawThr = readAvg(PIN_THR);
  int rawBtn = digitalRead(PIN_BTN);

  int8_t ail = stickAxis(rawAil, centerAil, INVERT_AIL);
  int8_t ele = stickAxis(rawEle, centerEle, INVERT_ELE);
  int8_t thr = potAxis(rawThr, INVERT_THR);
  uint32_t buttons = (rawBtn == LOW) ? 1 : 0;

  static uint32_t lastPrint = 0;
  if (DEBUG_SERIAL && millis() - lastPrint > 100) {
    lastPrint = millis();
    Serial.printf("A0(thr)=%4d A1(ail)=%4d A2(ele)=%4d D2(btn)=%d | centre ail=%d ele=%d\n",
                  rawThr, rawAil, rawEle, rawBtn, centerAil, centerEle);
  }

  // send(x, y, z, rz, rx, ry, hat, buttons)
  //   X = aileron, Y = elevator, Z = throttle, the rest unused (centred)
  gamepad.send(ail, ele, thr, 0, 0, 0, HAT_CENTER, buttons);

  delay(10);                 // about 100 updates per second
}
