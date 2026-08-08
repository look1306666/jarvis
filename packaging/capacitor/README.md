Capacitor wrapper for Jarvis web UI

This folder contains starter files to build an Android APK using Capacitor.

Prerequisites
- Node.js + npm
- Java + Android SDK (Android Studio)

Steps

1. Export the web UI into `www` (this uses the Python helper):

```powershell
python ..\..\scripts\export_static.py
```

2. Initialize Capacitor (only first time):

```bash
npx cap init jarvis com.example.jarvis
# or use the included capacitor.config.json
```

3. Add Android platform and open Android Studio:

```bash
npx cap add android
npx cap open android
```

4. Build & sign the APK in Android Studio.

Notes
- The exported `www` folder contains `index.html` and `static/` assets from the Flask app. If your UI makes API calls to `localhost`, update those endpoints to point to a reachable server or implement a local bridge.
- If you want the Python backend on-device, consider Kivy/Buildozer instead — see the project README.
