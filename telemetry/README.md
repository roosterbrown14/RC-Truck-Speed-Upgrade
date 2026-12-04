# Telemetry and data logging (optional, listen-only)

`firmware/rc_telemetry/rc_telemetry.ino` for an ESP32 DevKit V1 logs GPS speed, 3-axis acceleration, motor and ESC
temperatures and battery voltage at 10 Hz to micro-SD and shows them live on its own Wi-Fi page. **It has no connection
to throttle or steering.**

![Wiring](wiring.png)

## Build and upload

```bash
arduino-cli core install esp32:esp32 --additional-urls https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
arduino-cli lib install TinyGPSPlus OneWire DallasTemperature
arduino-cli compile --fqbn esp32:esp32:esp32 telemetry/firmware/rc_telemetry
arduino-cli upload  --fqbn esp32:esp32:esp32 -p /dev/ttyUSB0 telemetry/firmware/rc_telemetry
```

Compile-checked with esp32 core 4.0.0 (82 % flash). Not yet run on hardware.

## Calibration

1. **Battery voltage:** with a charged pack connected, compare the logged `V_batt` to a multimeter at the balance lead.
   Set `VREF_CAL = V_multimeter / V_logged` in the sketch and re-upload.
2. **Temperatures:** both DS18B20s in a cup of ice water should read 0 ± 0.5 °C. If the motor and ESC sensors are swapped,
   swap them physically (index 0 = motor).
3. **IMU:** with the truck level and still, `az` should read about 1.00 g and `ax`, `ay` about 0. Note offsets in the logbook.
4. **GPS:** wait for >= 6 satellites; the sketch rejects single-sample speed jumps > 8 km/h when updating the maximum.

## Using the data

* Live view: join Wi-Fi `rc-telemetry` (change `AP_PASS` first), open `http://192.168.4.1`.
* Logs: `/runNNN.csv` on the SD card. `python tools/plot_log.py runNNN.csv` plots a run;
  `python tools/coastdown_fit.py runNNN.csv --mass 1.81 --t0 .. --t1 ..` measures Cd A and Crr.
* Always average passes in both directions for top speed.

## Parts

ESP32 DevKit V1, u-blox NEO-M8N GPS (10 Hz), MPU-6050, 2 x DS18B20, micro-SD SPI module, 47 k + 10 k resistors, 100 nF,
4.7 k, 5 V buck. Housed in the printed telemetry box on top of the battery.
