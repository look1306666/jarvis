# Jarvis-like Assistant

This is a minimal, extensible Python assistant inspired by "Jarvis". It supports an optional OpenAI integration and local text-to-speech.

Quick start

1. Copy `config.example.json` to `config.json` and add your `OPENAI_API_KEY` (optional).
2. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. Run the assistant (text only):

```bash
python main.py
```

4. Run with voice (if `pyttsx3` installed and working):

```bash
python main.py --voice
```

Notes

- If you provide an OpenAI API key in `config.json` the assistant will use the ChatCompletion API for better responses.
- `SpeechRecognition` and microphone support require additional system dependencies like `PyAudio` on Windows.
- This is a starter scaffold — extend `assistant.py` to add actions, command handlers, and integrations (calendar, email, system control).

Microphone usage

- To enable microphone input run:

```bash
python main.py --mic
```

- On Windows installing `PyAudio` can be difficult with plain `pip`. If `pip install pyaudio` fails, install with `pipwin`:

```bash
pip install pipwin
pipwin install pyaudio
```

- The assistant uses the Google Web Speech API via `SpeechRecognition` by default; this requires network access.
 
Web UI

1. Install Flask (it's already in `requirements.txt`).
2. Run the web server:

```bash
python webapp.py
```

3. Open `http://localhost:5000` in your browser to access the chat UI. The browser can perform TTS (check "Speak").

Compatibility notes

- The web UI uses progressive enhancement — features degrade gracefully on older or low-power devices.
- Browser TTS uses the `speechSynthesis` API; if unavailable the `Speak` checkbox is hidden.
- The browser microphone button uses the Web Speech API (`SpeechRecognition`/`webkitSpeechRecognition`) which has better support in Chromium-based browsers. If it's not available, the mic button is hidden.
- For low-power or reduced-motion devices, particle animations are automatically disabled and reduced.
- The Brave extension uses the browser's SpeechRecognition if supported by the popup context.

Supported voice/text commands

- `open https://example.com` or `open example.com` — opens a URL in the default browser.
- `open brave` — attempts to launch Brave (Windows common paths), falls back to opening Brave website.
- `open notepad` — opens Notepad on Windows.
- `search <query>` or `google <query>` — opens a Google search for `<query>`.
- `play youtube <query or url>` — opens YouTube search for `<query>` or plays a URL.
- `what time is it` or `time` — replies with the current time.
- `short mode` or `show short` — triggers the fullscreen short-mode caption.

Notes

- Commands are parsed with a simple rule-based parser in `assistant.py`. You can extend `parse_command()` for more commands.
- For safety, the assistant does not execute arbitrary shell commands by default. `open_app` supports a small whitelist mapping; extend with caution.

Extension deep-integration

- The Brave/Chrome extension now attempts to find an open `http://localhost:5000` tab and send a short-mode message to it via a content script; if no tab is found it opens the web UI as a fallback.
- To enable this behavior: load the extension (Developer -> Load unpacked) and keep the web UI running at `http://localhost:5000`.

Additional app mappings (built-in)

- `notepad`, `calculator`, `explorer`, `cmd`, `powershell` (Windows)
- `vscode` opens via `code` CLI or falls back to VSCode website
- `brave`, `chrome`, `edge` try common install paths then fallback to opening the browser website
- `spotify` opens the Spotify web player

Run as a desktop app

You can run the assistant as a native desktop app using `pywebview`. This launcher starts the Flask server in the background and opens a native window to the UI.

Run locally:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
.venv\Scripts\python app.py
```

Build a single executable (Windows) with PyInstaller:

```powershell
pip install pyinstaller
pyinstaller --noconfirm --onefile --add-data "templates;templates" --add-data "static;static" app.py
```

Note: Packaging GUI toolkits can require extra flags for `pywebview` (backend selection). If you want an Electron-based desktop app instead, I can scaffold that as well.

Build an Android APK

There are multiple practical ways to package this project as an Android APK. Pick one based on whether you want the app to host the server locally (fully offline) or simply wrap the web UI (preferred for smaller APKs).

1) Trusted Web Activity (TWA) — recommended when you can host the web UI remotely

- Overview: Use the hosted web UI (or serve the Flask app from a hosted server) and wrap it with an Android TWA. This produces a lightweight APK using Chrome as the renderer and supports automatic updates when you update the hosted site.
- Tools: Android Studio + Bubblewrap (for CLI generation).
- Quick steps:

```bash
# Install bubblewrap (node required)
npm install -g @bubblewrap/cli
# Initialize a TWA project (replace origin / start URL)
bubblewrap init --manifest "https://your-hosted-url.com/manifest.json"
# Build Android project
bubblewrap build
# Open in Android Studio, sign & generate APK
```

2) Capacitor / Ionic — wrap the web UI into a native WebView

- Overview: Bundle the frontend assets (build a static copy of the UI) and use Capacitor to compile to Android. This is good when you want the UI packaged inside the APK but don't need a Python runtime on device.
- Tools: Node.js, Capacitor, Android Studio.
- Quick steps:

```bash
# from project root, create a static build of your frontend (copy templates/static into a separate web app folder)
# then in that folder:
npm init -y
npm install @capacitor/core @capacitor/cli
npx cap init jarvis com.example.jarvis
# copy your built static site into the 'www' folder
npx cap add android
npx cap open android
# build/sign APK in Android Studio
```

3) Kivy + Buildozer — run Python on-device (fully local), more effort

- Overview: If you require the Python backend (Flask or assistant logic) to run on-device, you can port the UI to Kivy or run a small Flask server inside the app (advanced). Use Buildozer to compile to an APK. This route is more complex and may require adapting code for Android limitations (PyAudio support, permissions, background threads).
- Tools: Kivy, Buildozer (Linux or WSL recommended), Android SDK/NDK.
- Quick steps (Linux/WSL):

```bash
# Install buildozer and dependencies (on Linux)
python -m pip install buildozer
# Initialize
buildozer init
# Edit buildozer.spec to include requirements (flask, requests, etc.)
buildozer -v android debug
```

Notes and caveats
- Local Python runtime on Android is limited: many native libraries (PyAudio, pyaudio, some TTS engines) are not available. Prefer wrapping the UI (TWA/Capacitor) and keeping the heavy Python logic on a server.
- For offline capability with minimal native code, consider creating a small Android WebView app that bundles the frontend assets and communicates with an online microservice for heavier tasks.
- If you'd like, I can scaffold a TWA project (fast) or a Capacitor wrapper (local assets). If you need the assistant to run fully offline on the device, we should discuss which Python features must run on-device so I can assess feasibility and create a Kivy/Buildozer plan.

Tell me which approach you want and I will scaffold the starter files and step-by-step build commands.



Browser microphone

- The web UI now includes a browser mic button (🎤) that uses the Web Speech API for speech-to-text. Click it to start listening; recognized speech is sent automatically.
- This works in modern Chromium-based browsers and Firefox with varying support (look for `SpeechRecognition` / `webkitSpeechRecognition`).

Hotword detection (server-side)

- A basic example hotword listener is included in `hotword_listener.py`. It uses `SpeechRecognition` + `PyAudio` to listen continuously and call a callback when the wake word (default `jarvis`) is heard.
- Install `SpeechRecognition` and `PyAudio` in your venv and run:

```bash
.venv\Scripts\python hotword_listener.py
```

Note: server-side hotword detection depends on `PyAudio` and may require platform-specific installs; consider using browser-based mic or third-party wake-word libraries (Porcupine, Snowboy, Vosk) for more robust detection.

Brave extension

- A lightweight Brave/Chrome extension is included in the `extension/` folder. It provides a popup you can use to chat with the local assistant and open tabs directly in Brave.
- Load it in Brave (Developer -> Extensions -> Load unpacked) and select the `extension/` folder.
- The extension calls `http://localhost:5000/api/message` — ensure `webapp.py` is running and CORS is enabled (it's set up already).


