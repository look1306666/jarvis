import time
try:
    import speech_recognition as sr
except Exception:
    sr = None


def listen_loop(jarvis, voice=False, energy_threshold=300):
    if sr is None:
        print("SpeechRecognition is not installed. Install requirements and try again.")
        return

    r = sr.Recognizer()
    try:
        mic = sr.Microphone()
    except Exception as e:
        print("No microphone found or PyAudio not installed:", e)
        return

    with mic as source:
        print("Calibrating microphone for ambient noise...")
        r.adjust_for_ambient_noise(source, duration=1)
        r.energy_threshold = energy_threshold

    print("Listening via microphone (say 'exit' or 'quit' to stop)...")
    while True:
        try:
            with mic as source:
                audio = r.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            continue
        try:
            text = r.recognize_google(audio)
        except sr.UnknownValueError:
            print("(couldn't understand audio)")
            continue
        except sr.RequestError as e:
            print("Speech recognition error:", e)
            break

        print("You (mic):", text)
        if text.strip().lower() in ("exit", "quit"):
            print("Stopping microphone listener.")
            break

        resp = jarvis.respond(text)
        print("Jarvis:", resp)
        if voice:
            try:
                jarvis.speak(resp)
            except Exception:
                pass

        # small pause to avoid flooding
        time.sleep(0.2)
