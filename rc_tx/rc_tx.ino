// RC plane TRANSMITTER (controller) with 16x2 I2C LCD
// Board: Arduino Nano ESP32 (ESP32-S3)
//   Arduino IDE: Tools > Board > "Arduino Nano ESP32", Tools > Pin Numbering > "By Arduino pin (default)"
// Library (Library Manager): "LiquidCrystal I2C" by Frank de Brabander
// Link: ESP-NOW broadcast, 50 control packets per second. The plane sends back telemetry 10x per second.
//
// Wiring (A0-A3 are ADC1 pins; ADC2 pins do not work for analogRead while the radio is on)
//   Throttle  : 10k potentiometer middle pin -> A0 (outer pins to 3V3 and GND)
//   Aileron   : joystick 1 X -> A1
//   Elevator  : joystick 1 Y -> A2
//   Rudder    : joystick 2 X -> A3
//   Arm switch: switch between D2 and GND (closed = armed)
//   LCD 16x2 with I2C board: SDA -> A4, SCL -> A5, VCC -> 3V3, GND -> GND
//     Power the LCD from 3V3, NOT 5V: at 5V the I2C board pulls SDA/SCL to 5V, which can damage the Nano ESP32.
//     If the text is faint at 3V3, turn the small blue contrast screw on the I2C board.
//   Joysticks VCC -> 3V3 (NOT 5V), GND -> GND
//   Power: 18650 -> TP4056 (charging) -> MT3608 boost set to 7V -> VIN and GND
//
// Do not touch the sticks while powering on: the stick centers are measured at startup.

#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

#define USE_LR 1               // ESP32 Long Range mode. Must match the receiver.
#define WIFI_CH 1              // Radio channel. Must match the receiver.
const uint8_t LINK_ID = 0x5A;  // Pick any number 1-255. Must match the receiver.

const int PIN_THR = A0;
const int PIN_AIL = A1;
const int PIN_ELE = A2;
const int PIN_RUD = A3;
const int PIN_ARM = D2;

// Set to true if a control surface moves the wrong way
const bool REV_AIL = false;
const bool REV_ELE = false;
const bool REV_RUD = false;

const uint16_t LOW_CELL_MV = 3500;  // warn when plane battery drops below 3.5 V per cell
const uint8_t PLANE_CELLS = 3;      // 3S LiPo

const uint8_t LCD_ADDR = 0x27;      // most I2C LCD boards use 0x27, some use 0x3F
LiquidCrystal_I2C lcd(LCD_ADDR, 16, 2);
bool lcdOk = false;

enum : uint8_t { PKT_CONTROL = 1, PKT_TELEM = 2 };

struct __attribute__((packed)) ControlPacket {
  uint8_t id;
  uint8_t type;
  uint8_t armed;
  uint16_t thr, ail, ele, rud;  // pulse width in microseconds, 1000-2000
  uint32_t seq;
};

struct __attribute__((packed)) TelemPacket {
  uint8_t id;
  uint8_t type;
  uint16_t battMv;   // plane battery in millivolts (0 = no sensor)
  uint8_t lq;        // link quality 0-100 %, as seen by the plane
  uint8_t failsafe;  // 1 = plane is in failsafe
  uint32_t seq;
};

uint8_t bcast[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
int centerAil, centerEle, centerRud;
uint32_t seq = 0;
bool armed = false;
bool needThrottleLow = false;

portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
TelemPacket telem = {};
uint32_t lastTelemMs = 0;
bool gotTelem = false;

static void handlePacket(const uint8_t *data, int len) {
  if (len != (int)sizeof(TelemPacket)) return;
  TelemPacket t;
  memcpy(&t, data, sizeof(t));
  if (t.id != LINK_ID || t.type != PKT_TELEM) return;
  portENTER_CRITICAL(&mux);
  telem = t;
  lastTelemMs = millis();
  gotTelem = true;
  portEXIT_CRITICAL(&mux);
}

#if ESP_ARDUINO_VERSION_MAJOR >= 3
void onRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len) { handlePacket(data, len); }
#else
void onRecv(const uint8_t *mac, const uint8_t *data, int len) { handlePacket(data, len); }
#endif

int readAvg(int pin) {
  long sum = 0;
  for (int i = 0; i < 4; i++) sum += analogRead(pin);
  return sum / 4;
}

// Convert a self-centering stick reading to 1000-2000 us with a small deadband
uint16_t stickToUs(int raw, int center, bool rev) {
  const int dead = 60;
  int d = raw - center;
  if (abs(d) < dead) d = 0;
  float x = d > 0 ? (float)d / (4095 - center) : (float)d / center;  // -1..1
  if (rev) x = -x;
  x = constrain(x, -1.0f, 1.0f);
  return 1500 + (int)(x * 500);
}

bool i2cDevicePresent(uint8_t addr) {
  Wire.beginTransmission(addr);
  return Wire.endTransmission() == 0;
}

// Write a full 16-character line (padding with spaces) so old text never stays behind
void lcdLine(uint8_t row, const char *text) {
  char buf[17];
  snprintf(buf, sizeof(buf), "%-16s", text);
  lcd.setCursor(0, row);
  lcd.print(buf);
}

// Screen layout (16x2):
//   ARMED   LQ  98%      or   SAFE    NO LINK
//   T 45%  11.4V         or a warning: LOWER THROTTLE / PLANE FAILSAFE / LOW BATTERY!
void drawScreen(const ControlPacket &p) {
  if (!lcdOk) return;

  TelemPacket t;
  uint32_t tMs;
  bool any;
  portENTER_CRITICAL(&mux);
  t = telem;
  tMs = lastTelemMs;
  any = gotTelem;
  portEXIT_CRITICAL(&mux);
  bool link = any && (millis() - tMs < 1000);
  bool hasBatt = link && t.battMv > 1000;
  bool lowBatt = hasBatt && t.battMv < (uint32_t)LOW_CELL_MV * PLANE_CELLS;
  bool blink = (millis() / 400) % 2;

  char line[24];

  if (link) snprintf(line, sizeof(line), "%-6s  LQ %3u%%", p.armed ? "ARMED" : "SAFE", t.lq);
  else snprintf(line, sizeof(line), "%-6s  NO LINK", p.armed ? "ARMED" : "SAFE");
  lcdLine(0, line);

  int pct = (p.thr - 1000) / 10;
  if (needThrottleLow) {
    lcdLine(1, "LOWER THROTTLE");
  } else if (link && t.failsafe) {
    lcdLine(1, "PLANE FAILSAFE");
  } else if (lowBatt && blink) {
    lcdLine(1, "LOW BATTERY!");
  } else if (hasBatt) {
    snprintf(line, sizeof(line), "T%3d%%  %5.2fV", pct, t.battMv / 1000.0f);
    lcdLine(1, line);
  } else {
    snprintf(line, sizeof(line), "T%3d%%  --.--V", pct);
    lcdLine(1, line);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_ARM, INPUT_PULLUP);
  analogReadResolution(12);

  Wire.begin();
  lcdOk = i2cDevicePresent(LCD_ADDR);
  if (lcdOk) {
    lcd.init();
    lcd.backlight();
    lcdLine(0, "RC TX starting");
    lcdLine(1, "Hands off stick");
  } else {
    Serial.println("LCD not found: check wiring, or try LCD_ADDR 0x3F");
  }

  delay(500);
  centerAil = readAvg(PIN_AIL);
  centerEle = readAvg(PIN_ELE);
  centerRud = readAvg(PIN_RUD);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
#if USE_LR
  esp_wifi_set_protocol(WIFI_IF_STA, WIFI_PROTOCOL_LR);
#endif
  esp_wifi_set_channel(WIFI_CH, WIFI_SECOND_CHAN_NONE);

  if (esp_now_init() != ESP_OK) {
    Serial.println("ESP-NOW init failed");
    if (lcdOk) lcdLine(1, "RADIO ERROR");
    while (true) delay(1000);
  }
  esp_now_register_recv_cb(onRecv);

  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, bcast, 6);
  peer.channel = WIFI_CH;
  peer.encrypt = false;
  esp_now_add_peer(&peer);

  Serial.println("TX ready");
}

void loop() {
  static uint32_t lastSend = 0;
  static uint32_t lastDraw = 0;
  static ControlPacket p = {};

  if (millis() - lastSend >= 20) {  // 50 Hz
    lastSend = millis();

    p.id = LINK_ID;
    p.type = PKT_CONTROL;
    p.thr = map(readAvg(PIN_THR), 0, 4095, 1000, 2000);
    p.ail = stickToUs(readAvg(PIN_AIL), centerAil, REV_AIL);
    p.ele = stickToUs(readAvg(PIN_ELE), centerEle, REV_ELE);
    p.rud = stickToUs(readAvg(PIN_RUD), centerRud, REV_RUD);

    // Arming: switch must be on AND throttle must be low at the moment of arming.
    // This stops the motor from jumping to full power if you flip the switch with throttle up.
    bool sw = digitalRead(PIN_ARM) == LOW;
    if (!sw) {
      armed = false;
      needThrottleLow = false;
    } else if (!armed) {
      if (p.thr < 1050) {
        armed = true;
        needThrottleLow = false;
      } else {
        needThrottleLow = true;
      }
    }

    p.armed = armed ? 1 : 0;
    if (!armed) p.thr = 1000;
    p.seq = seq++;

    esp_now_send(bcast, (uint8_t *)&p, sizeof(p));
  }

  if (millis() - lastDraw >= 250) {  // LCD refresh 4x per second
    lastDraw = millis();
    drawScreen(p);
  }
}
