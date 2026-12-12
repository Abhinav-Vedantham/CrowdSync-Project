# CrowdSync AI

Smart queue and live crowd monitoring. A sensor unit at a venue's door counts people in and out, a second sensor estimates the queue, and a mobile app shows live occupancy and queue length before you travel.

> **Status:** working prototype. The app and the cloud link work. The sensor counting logic is still to be built. See [Project status](#project-status).

## What it does

- Counts people entering and leaving a doorway using two overhead time-of-flight sensors, and works out direction from which sensor fires first.
- Estimates the standing queue with an ultrasonic sensor.
- Stores live numbers in Firebase Realtime Database and shows them in a Flutter app with a color-coded crowd level.

## Screenshots

| Home | Map | Profile |
|---|---|---|
| ![Home](docs/images/screens/home.png) | ![Map](docs/images/screens/map.png) | ![Profile](docs/images/screens/profile.png) |

## How it works

```
  Sensor unit at the door                Cloud                     Phone
 +------------------------+     +----------------------+     +-------------+
 | ESP32                  |     | Firebase Realtime    |     | Flutter app |
 |  2x VL53L1X (in/out)   |---->| Database             |<----|             |
 |  1x HC-SR04 (queue)    |     | /venues/venue_1 ...  |     | polls every |
 +------------------------+     +----------------------+     | 3 seconds   |
   HTTPS PATCH + JSON                                        +-------------+
```

The ESP32 and the app never talk to each other. Both talk to Firebase and agree on one path (`/venues/<venue_id>`) and one set of field names.

**Counting people.** The two ToF sensors sit one after the other along the direction of travel. Entry sensor first, then exit sensor, is an **entry**. The reverse order is an **exit**. Occupancy is `entries - exits`.

**Estimating the queue.** The ultrasonic sensor sits at the tail end of the queue lane, facing the counter. The nearest thing it sees is the last person in line, so queue length is roughly `(lane length - measured distance) / space per person`. A reading must stay steady for about two seconds, so people walking past are ignored.

## Repository layout

```
CrowdSync/
  README.md
  .gitignore
  app/                           Flutter mobile app
    lib/
      main.dart                  entry point and login gate
      config.example.dart        copy to config.dart and add your keys
      Theme/                     colors and the raised/inset surface styles
      models/                    venue data model
      services/                  Firebase database and login calls
      ui/                        screens and reusable widgets
  firmware/                      ESP32 sketches (Arduino IDE)
    crowdsync_hardware_test/     checks all sensors and scans the I2C bus
    crowdsync_tof_single_test/   tests one ToF sensor at a time
    crowdsync_sensors/           merged sensor sketch (readings only)
    crowdsync_firebase_test/     Wi-Fi + Firebase test with fake counts
  database/
    seed_venues.json             sample data to import into Firebase
  tools/
    mock_data.py                 pushes fake crowd data, no hardware needed
  docs/
    README.md                    index of all documents
    reports/                     problem statement, initial report, timeline
    reviews/                     review reports
    learning/                    study notes
    images/                      circuit, layout, timeline, app screenshots
```

## Hardware

| Part | Purpose | Qty |
|---|---|---|
| ESP32 NodeMCU (30-pin) | Reads sensors, connects to Wi-Fi, sends data | 1 |
| VL53L1X ToF sensor | Detects people passing, with direction (up to 4 m) | 2 |
| HC-SR04 ultrasonic sensor | Detects the standing queue | 1 |
| 5 V 2 A USB power supply | Power | 1 |
| Enclosure and jumper wires | Mounting | 1 |

Estimated cost for one unit: about 2,150 to 3,000 INR. An e-paper status display is in the plan but not yet built.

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

Full wiring notes are in [firmware/README.md](firmware/README.md). The original circuit and layout drawings are in [docs/images](docs/images).

## Data model

Everything lives under `/venues/<venue_id>` in Firebase Realtime Database. A ready-to-import sample is in [database/seed_venues.json](database/seed_venues.json).

```json
{
  "venues": {
    "venue_1": {
      "name": "Retail Store",
      "category": "Retail",
      "address": "Sample address",
      "latitude": 12.9716,
      "longitude": 77.5946,
      "entryCount": 0,
      "exitCount": 0,
      "currentOccupancy": 0,
      "queueLength": 0,
      "lastUpdated": 1735500000
    }
  }
}
```

- **Static fields** (`name`, `category`, `address`, `latitude`, `longitude`) are set once by an admin.
- **Live fields** (`entryCount`, `exitCount`, `currentOccupancy`, `queueLength`, `lastUpdated`) are written by the ESP32.
- The ESP32 uses **PATCH**, which changes only the fields it sends. PUT would replace the whole venue and erase the static fields.
- Numbers must be JSON numbers, not strings.
- `lastUpdated` is filled in by Firebase with `{".sv":"timestamp"}`, because the ESP32 has no clock.

## Getting started

### 1. Firebase

1. Create a Firebase project and a **Realtime Database**.
2. Import [database/seed_venues.json](database/seed_venues.json) (Data tab, three-dot menu, Import JSON).
3. Enable **Authentication > Sign-in method > Email/Password**.
4. Note the database URL and the **Web API key** (Project settings > General).
5. Test-mode rules expire after 30 days and are open to everyone. Set proper rules before sharing the URL.

### 2. Flutter app

Needs Flutter (stable channel), Android Studio with the Android SDK, and an emulator or phone. Full steps are in [app/README.md](app/README.md).

```bash
cd app
cp lib/config.example.dart lib/config.dart   # then add your database URL and API key
flutter pub get
flutter run
```

### 3. Firmware

Install the **ESP32** board package and the **VL53L1X** library by Pololu in the Arduino IDE, wire the sensors as above, and upload `crowdsync_hardware_test` first. Full steps are in [firmware/README.md](firmware/README.md). The ESP32 supports **2.4 GHz** Wi-Fi only.

### 4. Try it without hardware

```bash
pip install -r tools/requirements.txt
set CROWDSYNC_DB_URL=https://YOUR-PROJECT-default-rtdb.REGION.firebasedatabase.app   # Windows
python tools/mock_data.py
```

The app's numbers change every few seconds.

## App screens

| Screen | What it does |
|---|---|
| Login | Email and password sign-in or sign-up through Firebase Authentication |
| Home | Mini map with a rotating category label, live venue card, queue length, shortcuts |
| Map | Search, color-coded pins by crowd level, venue list |
| Profile | Signed-in name and email, menu, log out |

Crowd level comes from occupancy: Low up to 5, Medium up to 15, High above. These thresholds are placeholders and should become per-venue capacity values.

## Project status

| Area | State |
|---|---|
| Flutter app: Home, Map, Profile, login | Working |
| Live data from Firebase into the app | Working |
| Ultrasonic distance reading | Working |
| Wi-Fi and Firebase push from the ESP32 | Working |
| ToF distance reading | In debugging: `init()` succeeds but measurements time out |
| Entry and exit counting logic | Working |
| Queue length from the ultrasonic sensor | Working |
| Offline caching when Wi-Fi drops | Planned |
| Real map tiles and category filtering | Planned |
| AI prediction engine and popular-times chart | Planned |

## Known limitations

- The map is a drawn placeholder. Pins are placed from real coordinates, but there are no map tiles.
- "Popular regions" and "Places to visit" on the Home screen are static text.
- The app polls Firebase every 3 seconds. It is not true real-time push.
- The login session lives in memory, so you sign in again after restarting the app.
- Login only identifies the user in the app. It does not protect the database. Add security rules.
- The ESP32 sketches use `setInsecure()`, which skips TLS certificate checks. Prototype only.

## Documentation

Reports, review documents, study notes and diagrams are listed in [docs/README.md](docs/README.md).

## Team

Built by three people, each owning a different part of the system.

<table>
<tr>
<td width="33%" valign="top">

### Abhinav Vedantham
*Firmware, cloud and app backend*

- Wrote the ESP32 firmware in Arduino C++
- Set up Firebase and the data model
- Wrote the Python tooling and mock data
- Built the app's data and login layer
- Researched and documented the project
- Worked out the sensor pin mapping
- Kept the team's work moving together

</td>
<td width="33%" valign="top">

### Nanda Gopika
*UI design and hardware prototype*

- Designed the app from scratch
- Chose the look and feel and color palette
- Designed every screen and widget
- Helped with the hardware connections
- Built the hardware prototype

</td>
<td width="33%" valign="top">

### Rakshana
*Hardware, code execution, testing and reports*

- Wired the hardware connections
- Prepared the project timeline and plans
- Worked on the reports
- Executed all the codes
- Tested the whole system end to end, from the sensors to the app
- Tested the hardware prototype

</td>
</tr>
</table>
