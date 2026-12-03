# Electronics

![Power distribution](power_distribution.png)

## Control (safety-critical, commercial)

| Function | Device | Signal |
|---|---|---|
| Steering | stock servo | receiver CH1 (PWM 1000-2000 us) |
| Throttle / brake | ESC | receiver CH2 |
| Failsafe | receiver | throttle to neutral on signal loss: **set and test** |
| E-stop | ESC switch + XT60 disconnect; transmitter off triggers failsafe | |

## Power

| Path | Voltage | Current (peak, model) | Wire / connector |
|---|---|---|---|
| Battery -> ESC | 3S, 12.6 V max | 30-60 A depending on config | 12 AWG silicone, XT60 |
| ESC -> motor | 3-phase | same | 14 AWG, 3.5 mm bullets |
| ESC BEC -> RX / servo | 6 V | < 3 A | stock lead |
| BEC -> telemetry | 5 V via buck | < 0.3 A | 22 AWG |

Wire sizes are typical recommendations; follow the ESC manual.

## Telemetry pin table (ESP32 DevKit V1)

| ESP32 pin | Connected to |
|---|---|
| VIN | 5 V from BEC (via 5 V buck) or 1S + boost |
| 3V3 | GPS, IMU, DS18B20, SD |
| GPIO16 (RX2) | GPS TX |
| GPIO17 (TX2) | GPS RX |
| GPIO21 / 22 | IMU SDA / SCL |
| GPIO4 | DS18B20 data (4.7 k pull-up) |
| GPIO34 | battery divider node (47 k / 10 k) |
| GPIO5 / 18 / 19 / 23 | SD CS / SCK / MISO / MOSI |

**Why an ESP32 instead of an Arduino Uno:** the logger needs a second hardware UART for 10 Hz GPS, an SD card and a
Wi-Fi live view, and must be small and light. The Uno has one UART (shared with USB), 2 kB of RAM (marginal for SD + GPS
parsing) and no wireless. The ESP32 runs on the same Arduino toolchain.
