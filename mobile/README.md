# Digital Tailor — Mobile (Flutter)

Native mobile client for the AI Digital Tailor backend: guided 3-pose camera
capture with server-side pose-quality gating, measurements, size
probabilities, try-on preview, and a shareable skin-tone-matched 3D avatar.

## Run

```bash
# backend first (from repo root, reachable from your phone):
uvicorn digital_tailor.api.main:app --host 0.0.0.0

# app:
cd mobile
flutter pub get
flutter test          # pure-Dart tests for flow + model parsing
flutter run           # enter your PC's LAN IP as backend URL, e.g. http://192.168.1.10:8000
```

Android: camera permission is requested automatically by the camera plugin.
iOS: add `NSCameraUsageDescription` to `ios/Runner/Info.plist`.

## Architecture

```
lib/
├── domain/models.dart          backend payloads (pure Dart)
├── application/capture_flow.dart  pose-sequence state machine (pure Dart, tested)
├── core/api_client.dart        multipart HTTP client
└── presentation/               setup → capture → results screens
```

The state machine and models are Flutter-free by design, mirroring the
backend's testable-core philosophy.
