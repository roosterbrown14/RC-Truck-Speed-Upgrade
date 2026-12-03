// rc_telemetry.ino - OPTIONAL data logger for the RC truck speed study (ESP32 DevKit V1).
//
// IMPORTANT: this board only LISTENS. It is not connected to the receiver, ESC or servo signal lines and
// cannot command throttle or steering. The vehicle is controlled solely by its commercial 2.4 GHz radio,
// whose failsafe (throttle to neutral/brake on signal loss) must be set and tested before every session.
//
// Logs at 10 Hz to a micro-SD card (CSV) and serves a live JSON / web page on its own Wi-Fi AP:
//   t_ms, gps_fix, sats, speed_kmh, lat, lon, ax_g, ay_g, az_g, T_motor_C, T_esc_C, V_batt, max_speed_kmh
// Wiring (see telemetry/wiring.png):
//   GPS u-blox NEO-M8N  TX -> GPIO16 (RX2), RX <- GPIO17 (TX2), 3V3, GND  (set to 10 Hz, 57600 baud, below)
//   MPU-6050            SDA GPIO21, SCL GPIO22, 3V3, GND (address 0x68)
//   DS18B20 x2          data GPIO4 + 4.7 k pull-up to 3V3 (index 0 = motor can, 1 = ESC heatsink)
//   Battery divider     47 k / 10 k from the balance lead's top cell tap to GPIO34 (ADC1), 100 nF to GND
//   micro-SD (SPI)      CS GPIO5, SCK 18, MISO 19, MOSI 23
//   Power               from the ESC BEC 5 V into VIN (or a separate 1S cell + boost), common GND
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <WiFi.h>
#include <WebServer.h>
#include <TinyGPSPlus.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const int PIN_GPS_RX = 16, PIN_GPS_TX = 17, PIN_ONEWIRE = 4, PIN_VBAT = 34, PIN_SD_CS = 5;
const float VDIV = (47.0f + 10.0f) / 10.0f;      // divider ratio (calibrate against a multimeter: see README)
const float VREF_CAL = 1.0f;                     // ADC trim factor after calibration
const uint32_t LOG_MS = 100;
const char *AP_SSID = "rc-telemetry";
const char *AP_PASS = "change-me-123";           // change before use

TinyGPSPlus gps;
HardwareSerial GPS(2);
OneWire ow(PIN_ONEWIRE);
DallasTemperature temps(&ow);
WebServer server(80);
File logFile;
bool sdOk = false;
float ax = 0, ay = 0, az = 0, tMotor = NAN, tEsc = NAN, vBatt = 0, maxSpeed = 0;
uint32_t lastLog = 0, lastTemp = 0;

// ---- MPU-6050 (raw registers, +-8 g range)
void mpuWrite(uint8_t reg, uint8_t val) { Wire.beginTransmission(0x68); Wire.write(reg); Wire.write(val); Wire.endTransmission(); }
bool mpuBegin() {
  Wire.begin(21, 22);
  mpuWrite(0x6B, 0x00);       // wake
  mpuWrite(0x1C, 0x10);       // accel +-8 g
  mpuWrite(0x1A, 0x03);       // DLPF ~44 Hz
  Wire.beginTransmission(0x68);
  return Wire.endTransmission() == 0;
}
void mpuRead() {
  Wire.beginTransmission(0x68); Wire.write(0x3B); Wire.endTransmission(false);
  Wire.requestFrom(0x68, 6);
  if (Wire.available() < 6) return;
  int16_t x = (Wire.read() << 8) | Wire.read();
  int16_t y = (Wire.read() << 8) | Wire.read();
  int16_t z = (Wire.read() << 8) | Wire.read();
  ax = x / 4096.0f; ay = y / 4096.0f; az = z / 4096.0f;
}

// ---- u-blox: 10 Hz, 57600 baud (UBX CFG-RATE / CFG-PRT)
void ubx(const uint8_t *msg, size_t n) {
  uint8_t a = 0, b = 0;
  for (size_t i = 2; i < n; i++) { a += msg[i]; b += a; }
  GPS.write(msg, n); GPS.write(a); GPS.write(b);
}
void gpsSetup() {
  GPS.begin(9600, SERIAL_8N1, PIN_GPS_RX, PIN_GPS_TX);
  delay(200);
  const uint8_t prt[] = {0xB5, 0x62, 0x06, 0x00, 0x14, 0x00, 0x01, 0x00, 0x00, 0x00, 0xD0, 0x08, 0x00, 0x00,
                         0x00, 0xE1, 0x00, 0x00, 0x07, 0x00, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00};   // 57600
  ubx(prt, sizeof(prt));
  delay(100);
  GPS.updateBaudRate(57600);
  const uint8_t rate[] = {0xB5, 0x62, 0x06, 0x08, 0x06, 0x00, 0x64, 0x00, 0x01, 0x00, 0x01, 0x00};  // 100 ms
  ubx(rate, sizeof(rate));
}

float readVbatt() {
  uint32_t mv = analogReadMilliVolts(PIN_VBAT);
  return mv / 1000.0f * VDIV * VREF_CAL;
}

String jsonNow() {
  char b[256];
  snprintf(b, sizeof(b), "{\"fix\":%d,\"sats\":%u,\"speed_kmh\":%.1f,\"max_kmh\":%.1f,\"ax\":%.2f,\"ay\":%.2f,\"az\":%.2f,"
           "\"T_motor\":%.1f,\"T_esc\":%.1f,\"V_batt\":%.2f,\"sd\":%d}",
           gps.location.isValid(), (unsigned)gps.satellites.value(), gps.speed.kmph(), maxSpeed, ax, ay, az, tMotor, tEsc, vBatt, sdOk);
  return String(b);
}

const char PAGE[] PROGMEM = R"HTML(<!doctype html><html><head><meta name=viewport content="width=device-width">
<title>RC telemetry</title><style>body{font-family:sans-serif;margin:1em}b{font-size:2em}</style></head><body>
<h3>RC telemetry (logging only)</h3><p>Speed <b id=s>-</b> km/h &nbsp; max <span id=m>-</span></p>
<p>Motor <span id=tm>-</span> C &nbsp; ESC <span id=te>-</span> C &nbsp; Battery <span id=v>-</span> V</p>
<p>Accel x/y/z <span id=a>-</span> g &nbsp; sats <span id=n>-</span> &nbsp; SD <span id=sd>-</span></p>
<p><button onclick="fetch('/reset')">reset max</button></p>
<script>setInterval(async()=>{const j=await (await fetch('/j')).json();
s.textContent=j.speed_kmh.toFixed(1);m.textContent=j.max_kmh.toFixed(1);tm.textContent=j.T_motor;te.textContent=j.T_esc;
v.textContent=j.V_batt.toFixed(2);a.textContent=[j.ax,j.ay,j.az].map(x=>x.toFixed(2)).join(' / ');n.textContent=j.sats;sd.textContent=j.sd},250)</script>
</body></html>)HTML";

void setup() {
  Serial.begin(115200);
  analogSetPinAttenuation(PIN_VBAT, ADC_11db);
  gpsSetup();
  if (!mpuBegin()) Serial.println("# MPU-6050 not found");
  temps.begin();
  temps.setWaitForConversion(false);
  temps.requestTemperatures();
  sdOk = SD.begin(PIN_SD_CS);
  if (sdOk) {
    char name[24];
    for (int i = 0; i < 1000; i++) {
      snprintf(name, sizeof(name), "/run%03d.csv", i);
      if (!SD.exists(name)) break;
    }
    logFile = SD.open(name, FILE_WRITE);
    logFile.println("t_ms,gps_fix,sats,speed_kmh,lat,lon,ax_g,ay_g,az_g,T_motor_C,T_esc_C,V_batt,max_speed_kmh");
    Serial.print("# logging to "); Serial.println(name);
  } else {
    Serial.println("# no SD card: serial + Wi-Fi only");
  }
  WiFi.softAP(AP_SSID, AP_PASS);
  server.on("/", []() { server.send_P(200, "text/html", PAGE); });
  server.on("/j", []() { server.send(200, "application/json", jsonNow()); });
  server.on("/reset", []() { maxSpeed = 0; server.send(200, "text/plain", "ok"); });
  server.begin();
}

void loop() {
  while (GPS.available()) gps.encode(GPS.read());
  server.handleClient();
  uint32_t now = millis();
  if (now - lastTemp >= 1000) {
    lastTemp = now;
    tMotor = temps.getTempCByIndex(0);
    tEsc = temps.getTempCByIndex(1);
    temps.requestTemperatures();
  }
  if (now - lastLog >= LOG_MS) {
    lastLog = now;
    mpuRead();
    vBatt = 0.9f * vBatt + 0.1f * readVbatt();
    float spd = gps.speed.isValid() ? gps.speed.kmph() : 0.0f;
    // reject single-sample GPS spikes: only accept a new maximum confirmed by the previous fix
    static float prev = 0;
    if (gps.location.isValid() && gps.satellites.value() >= 6 && spd < prev + 8.0f) maxSpeed = max(maxSpeed, spd);
    prev = spd;
    char line[200];
    snprintf(line, sizeof(line), "%lu,%d,%u,%.2f,%.6f,%.6f,%.3f,%.3f,%.3f,%.1f,%.1f,%.2f,%.1f", (unsigned long)now,
             gps.location.isValid(), (unsigned)gps.satellites.value(), spd, gps.location.lat(), gps.location.lng(),
             ax, ay, az, tMotor, tEsc, vBatt, maxSpeed);
    Serial.println(line);
    if (sdOk) {
      logFile.println(line);
      static uint8_t n = 0;
      if (++n >= 10) { logFile.flush(); n = 0; }
    }
  }
}
