"""Simple hotword listener using SpeechRecognition + Microphone.

This example listens continuously and triggers a callback when a wake word is detected.
Requires `SpeechRecognition` and `PyAudio` installed in the environment.
"""
import time
try:
    import speech_recognition as sr
except Exception:
    sr = None
try:
    from assistant import JarvisAssistant
except Exception:
    JarvisAssistant = None


def run_hotword_listener(callback=None, wake_words=None, energy_threshold=300):
    if sr is None:
        print('SpeechRecognition not installed. Install requirements to use hotword listener.')
        return

    if wake_words is None:
        wake_words = ['jarvis']
    wake_words = [w.lower() for w in wake_words]

    r = sr.Recognizer()
    try:
        mic = sr.Microphone()
    except Exception as e:
        print('Microphone not available or PyAudio missing:', e)
        return

    with mic as source:
        print('Calibrating for ambient noise...')
        r.adjust_for_ambient_noise(source, duration=1)
        r.energy_threshold = energy_threshold

    print('Hotword listener running. Say the wake word to trigger.')
    while True:
        try:
            with mic as source:
                audio = r.listen(source, timeout=5, phrase_time_limit=6)
        except sr.WaitTimeoutError:
            continue
        try:
            text = r.recognize_google(audio)
        except sr.UnknownValueError:
            continue
        except sr.RequestError as e:
            print('Recognition request error:', e)
            time.sleep(1)
            continue

        txt = text.lower()
        print('Heard:', txt)
        for w in wake_words:
            if w in txt:
                print('Wake word detected:', w)
                # If an assistant is available, attempt to parse and perform an action
                if JarvisAssistant:
                    jarvis = JarvisAssistant()
                    # try to parse a command from the spoken text
                    act = jarvis.parse_command(txt)
                    if act:
                        res = jarvis.perform_action(act[0], act[1])
                        print('Performed action:', res)
                if callback:
                    try:
                        callback(w, txt)
                    except Exception as e:
                        print('Callback error:', e)
                break


if __name__ == '__main__':
    def cb(w, txt):
        print('Callback received wake word', w, 'full text:', txt)

    run_hotword_listener(callback=cb)
