// RC plane RECEIVER (inside the plane) with battery telemetry
// Board: ESP32-S3-WROOM dev board
//   Arduino IDE: Tools > Board > "ESP32S3 Dev Module"
// Library: "ESP32Servo" by Kevin Harrington (install from Library Manager)
//
// Wiring
//   ESC signal (white/yellow) -> GPIO 4
//   Aileron servo signal      -> GPIO 5   (use a Y-cable for 2 aileron servos)
//   Elevator servo signal     -> GPIO 6
//   Rudder servo signal       -> GPIO 7
//   ESC BEC 5V (red)          -> 5V pin of the board AND servo red wires
//   ESC GND (black/brown)     -> GND of the board AND servo GND wires (all grounds joined)
//   Battery sense (optional)  -> 3S battery + -> 47k resistor -> GPIO 1 -> 10k resistor -> GND
//   Do NOT also power the board from USB while the ESC is connected.
//
// Failsafe: if no packet arrives for 500 ms, the motor stops and all servos center.

#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <ESP32Servo.h>

#define USE_LR 1               // Must match the transmitter
#define WIFI_CH 1              // Must match the transmitter
const uint8_t LINK_ID = 0x5A;  // Must match the transmitter
const uint32_t FAILSAFE_MS = 500;

const int PIN_ESC = 4;
const int PIN_AIL = 5;
const int PIN_ELE = 6;
const int PIN_RUD = 7;
const int PIN_BATT = 1;  // ADC1 pin

// Voltage divider 47k (top) + 10k (bottom): battery = pin voltage * (47 + 10) / 10.
// If the screen shows a slightly wrong voltage, measure the battery with a multimeter and adjust this.
const float BATT_SCALE = 5.7f;

enum : uint8_t { PKT_CONTROL = 1, PKT_TELEM = 2 };

struct __attribute__((packed)) ControlPacket {
  uint8_t id;
  uint8_t type;
  uint8_t armed;
  uint16_t thr, ail, ele, rud;
  uint32_t seq;
};

struct __attribute__((packed)) TelemPacket {
  uint8_t id;
  uint8_t type;
  uint16_t battMv;
  uint8_t lq;
  uint8_t failsafe;
  uint32_t seq;
};

uint8_t bcast[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
Servo esc, sAil, sEle, sRud;

portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
ControlPacket latest;
uint32_t lastRx = 0;
bool gotAny = false;
uint32_t rxCount = 0;  // packets received in the current 1 s window

static void handlePacket(const uint8_t *data, int len) {
  if (len != (int)sizeof(ControlPacket)) return;
  ControlPacket p;
  memcpy(&p, data, sizeof(p));
  if (p.id != LINK_ID || p.type != PKT_CONTROL) return;  // ignore other ESP-NOW devices
  portENTER_CRITICAL(&mux);
  latest = p;
  lastRx = millis();
  gotAny = true;
  rxCount++;
  portEXIT_CRITICAL(&mux);
}

#if ESP_ARDUINO_VERSION_MAJOR >= 3
void onRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len) { handlePacket(data, len); }
#else
void onRecv(const uint8_t *mac, const uint8_t *data, int len) { handlePacket(data, len); }
#endif

uint16_t clampUs(uint16_t v) { return constrain(v, 1000, 2000); }

uint16_t readBattMv() {
  uint32_t sum = 0;
  for (int i = 0; i < 8; i++) sum += analogReadMilliVolts(PIN_BATT);
  return (uint16_t)((sum / 8) * BATT_SCALE);
}

void setup() {
  Serial.begin(115200);

  // Start outputs first so the ESC sees "throttle low" right away
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  ESP32PWM::allocateTimer(2);
  ESP32PWM::allocateTimer(3);
  esc.setPeriodHertz(50);
  sAil.setPeriodHertz(50);
  sEle.setPeriodHertz(50);
  sRud.setPeriodHertz(50);
  esc.attach(PIN_ESC, 1000, 2000);
  sAil.attach(PIN_AIL, 1000, 2000);
  sEle.attach(PIN_ELE, 1000, 2000);
  sRud.attach(PIN_RUD, 1000, 2000);
  esc.writeMicroseconds(1000);
  sAil.writeMicroseconds(1500);
  sEle.writeMicroseconds(1500);
  sRud.writeMicroseconds(1500);

  analogSetPinAttenuation(PIN_BATT, ADC_11db);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
#if USE_LR
  esp_wifi_set_protocol(WIFI_IF_STA, WIFI_PROTOCOL_LR);
#endif
  esp_wifi_set_channel(WIFI_CH, WIFI_SECOND_CHAN_NONE);

  if (esp_now_init() != ESP_OK) {
    Serial.println("ESP-NOW init failed");
    while (true) delay(1000);  // outputs stay at safe values
  }
  esp_now_register_recv_cb(onRecv);

  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, bcast, 6);
  peer.channel = WIFI_CH;
  peer.encrypt = false;
  esp_now_add_peer(&peer);

  Serial.println("RX ready");
}

void loop() {
  ControlPacket p;
  uint32_t t;
  bool any;
  portENTER_CRITICAL(&mux);
  p = latest;
  t = lastRx;
  any = gotAny;
  portEXIT_CRITICAL(&mux);

  bool lost = !any || (millis() - t > FAILSAFE_MS);

  if (lost) {
    esc.writeMicroseconds(1000);
    sAil.writeMicroseconds(1500);
    sEle.writeMicroseconds(1500);
    sRud.writeMicroseconds(1500);
  } else {
    esc.writeMicroseconds(p.armed ? clampUs(p.thr) : 1000);
    sAil.writeMicroseconds(clampUs(p.ail));
    sEle.writeMicroseconds(clampUs(p.ele));
    sRud.writeMicroseconds(clampUs(p.rud));
  }

  // Link quality: packets received per second vs the 50 the controller sends
  static uint32_t lqWindow = 0;
  static uint8_t lq = 0;
  if (millis() - lqWindow >= 1000) {
    lqWindow = millis();
    portENTER_CRITICAL(&mux);
    uint32_t c = rxCount;
    rxCount = 0;
    portEXIT_CRITICAL(&mux);
    lq = (uint8_t)(c * 2 > 100 ? 100 : c * 2);
  }

  // Telemetry back to the controller, 10x per second
  static uint32_t lastTelem = 0;
  static uint32_t tseq = 0;
  if (millis() - lastTelem >= 100) {
    lastTelem = millis();
    TelemPacket tp;
    tp.id = LINK_ID;
    tp.type = PKT_TELEM;
    tp.battMv = readBattMv();
    tp.lq = lq;
    tp.failsafe = lost ? 1 : 0;
    tp.seq = tseq++;
    esp_now_send(bcast, (uint8_t *)&tp, sizeof(tp));
  }

  static uint32_t lastPrint = 0;
  if (millis() - lastPrint > 500) {
    lastPrint = millis();
    if (lost) Serial.println("NO SIGNAL - failsafe");
    else Serial.printf("seq=%lu armed=%d thr=%u ail=%u ele=%u rud=%u lq=%u%%\n",
                       (unsigned long)p.seq, p.armed, p.thr, p.ail, p.ele, p.rud, lq);
  }

  delay(5);
}
