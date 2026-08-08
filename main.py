import argparse
import sys
import webbrowser
from assistant import JarvisAssistant

try:
    from listener import listen_loop
except Exception:
    listen_loop = None


def main():
    parser = argparse.ArgumentParser(description="Simple Jarvis-like assistant")
    parser.add_argument("--voice", action="store_true", help="Enable text-to-speech if available")
    parser.add_argument("--mic", action="store_true", help="Enable microphone listening (requires SpeechRecognition and PyAudio)")
    args = parser.parse_args()

    jarvis = JarvisAssistant()

    if args.mic:
        if listen_loop is None:
            print("Microphone support not available (listener module missing or failed to import).")
            return
        try:
            listen_loop(jarvis, voice=args.voice)
        except KeyboardInterrupt:
            print("Exiting microphone mode.")
        return

    print("Jarvis: Ready. Type a message or 'exit' to quit.")
    while True:
        try:
            prompt = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not prompt:
            continue
        if prompt.strip().lower() in ("exit", "quit"):
            break

        # Quick built-in action: open url
        if prompt.startswith("open "):
            url = prompt[len("open "):].strip()
            if not url.startswith("http"):
                url = "https://" + url
            print("Jarvis: Opening", url)
            webbrowser.open(url)
            continue

        resp = jarvis.respond(prompt)
        print("Jarvis:", resp)
        if args.voice:
            jarvis.speak(resp)


if __name__ == "__main__":
    main()
