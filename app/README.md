# CrowdSync app (Flutter)

Mobile app that shows live crowd and queue information for venues.

## Requirements

- Flutter, stable channel (developed on 3.47.2)
- Android Studio with the Android SDK, and an emulator or phone
- A Firebase project with a Realtime Database and Email/Password sign-in enabled

## Set up

1. Copy the config template and fill it in:

   ```bash
   cp lib/config.example.dart lib/config.dart
   ```

   `config.dart` is git-ignored, so your keys are never committed.

2. Point the services at it. In `lib/services/firebase_services.dart`:

   ```dart
   import '../config.dart';
   // ...
   static const String dbUrl = AppConfig.databaseUrl;
   ```

   In `lib/services/auth_service.dart`:

   ```dart
   import '../config.dart';
   // ...
   static const String _apiKey = AppConfig.firebaseApiKey;
   ```

3. Run it:

   ```bash
   flutter pub get
   flutter run
   ```

Create an account on the login screen. The Profile tab shows the name you signed up with.

## Code layout

| Folder | Job |
|---|---|
| `lib/Theme/` | `app_colors.dart` (palette) and `clay.dart` (raised and pressed-in surface styles) |
| `lib/models/` | `venue.dart`: turns Firebase JSON into a typed `Venue` |
| `lib/services/` | `firebase_services.dart` (database reads) and `auth_service.dart` (login) |
| `lib/ui/` | Screens: login, home, map, profile, and the root shell with the bottom bar |
| `lib/ui/widgets/` | Reusable pieces: stat card, crowd badge, mini map, venue popup, icon button |

Dependencies point one way: UI uses services, services use models.

## Notes

- Home and Map poll Firebase every 3 seconds.
- Data is read with plain REST calls through the `http` package, with no Firebase SDK.
- Login uses the Firebase Authentication REST API. The session is kept in memory only.
