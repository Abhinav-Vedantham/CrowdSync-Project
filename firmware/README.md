# CrowdSync firmware (ESP32)

Arduino IDE sketches for the sensor unit. Run them in this order.

| Sketch | What it does | Wi-Fi needed |
|---|---|---|
| `crowdsync_hardware_test` | Checks all three sensors and scans the I2C bus. Run this first. | No |
| `crowdsync_tof_single_test` | Tests one ToF sensor at a time with the other held in reset. Use it to isolate a faulty sensor or wire. | No |
| `crowdsync_sensors` | Merged sketch that prints both ToF distances and the ultrasonic distance. | No |
| `crowdsync_firebase_test` | Connects to Wi-Fi and pushes fake counts to Firebase every 3 seconds. | Yes |

Entry/exit counting and queue estimation are not written yet.

## Set up

1. In the Arduino IDE, install the **ESP32** board package and select **ESP32 Dev Module**.
2. Install the **VL53L1X** library by Pololu from the Library Manager. Wi-Fi and HTTP libraries come with the ESP32 package.
3. Wire the sensors as below.
4. Open Serial Monitor at **115200** baud.

## Wiring

| Signal | ESP32 pin |
|---|---|
| ToF ENT, XSHUT | D4 |
| ToF EXT, XSHUT | D2 |
| Both ToF, SDA | D21 |
| Both ToF, SCL | D22 |
| Both ToF, VCC | 3V3 |
| HC-SR04, Trig | D5 |
| HC-SR04, Echo | D18, through a 1 kOhm / 2 kOhm divider |
| HC-SR04, VCC | VIN (5 V) |
| All GND | GND |

- Each ToF sensor needs **its own XSHUT pin**. Both boards start on I2C address 0x29, so the sketch holds both in reset, wakes one, moves it to 0x30, then wakes the other.
- The `XSHUT_ENT` and `XSHUT_EXT` constants must match your physical wiring, or entry and exit will be reversed.
- HC-SR04 Echo outputs 5 V and the ESP32 pins are rated for 3.3 V, so use the divider.
- D2 is a boot-strapping pin. If an upload fails with "Wrong boot mode", unplug the D2 wire for the upload.
- A good `crowdsync_hardware_test` run shows `ENT ToF: OK`, `EXT ToF: OK` and an I2C scan listing `0x29` and `0x30`.

## Keeping Wi-Fi details out of the repo

In `crowdsync_firebase_test`, copy `secrets.example.h` to `secrets.h` and fill it in. `secrets.h` is git-ignored. Then replace the three constant lines at the top of the sketch:

```cpp
#include "secrets.h"        // defines WIFI_SSID, WIFI_PASS and DB_URL
const char* VENUE_ID = "venue_1";
```

The rest of the sketch already uses the names `WIFI_SSID`, `WIFI_PASS` and `DB_URL`.

## Known issue: ToF timeouts

During testing both ToF sensors passed `init()` but then timed out on every read, with I2C status `0`. That means the wiring to the bus is fine and the sensor is not completing measurements. Things to try:

1. Test one board alone with the library's own **Continuous** example, wired with only VIN, GND, SDA and SCL.
2. Add a 10 to 100 uF capacitor across each ToF board's VIN and GND.
3. Swap the two boards to see whether one is faulty.
4. Try a different USB cable or port, and shorter jumper wires.
