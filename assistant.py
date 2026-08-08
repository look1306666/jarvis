import os
import json
import time
import threading
import webbrowser
import subprocess
try:
    import openai
except Exception:
    openai = None
try:
    import pyttsx3
except Exception:
    pyttsx3 = None


class JarvisAssistant:
    def __init__(self, config_path="config.json"):
        self.config = self._load_config(config_path)
        self.openai_key = self.config.get("OPENAI_API_KEY")
        if self.openai_key and openai:
            openai.api_key = self.openai_key
        self.tts_engine = None
        if pyttsx3:
            try:
                self.tts_engine = pyttsx3.init()
            except Exception:
                self.tts_engine = None

    def _load_config(self, path):
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def speak(self, text):
        if not text:
            return
        if self.tts_engine:
            try:
                # speak in a separate thread so it doesn't block
                threading.Thread(target=self.tts_engine.say, args=(text,)).start()
                self.tts_engine.runAndWait()
            except Exception:
                pass

    def _openai_response(self, prompt):
        if not openai or not self.openai_key:
            return None
        try:
            messages = [{"role": "user", "content": prompt}]
            resp = openai.ChatCompletion.create(model=self.config.get("MODEL", "gpt-3.5-turbo"), messages=messages, max_tokens=500)
            return resp.choices[0].message.content.strip()
        except Exception:
            return None

    def respond(self, prompt):
        # Try OpenAI first
        if self.openai_key and openai:
            resp = self._openai_response(prompt)
            if resp:
                # after getting text response, also check for actionable commands
                act = self.parse_command(prompt)
                if act:
                    # run action in background where appropriate
                    try:
                        result = self.perform_action(act[0], act[1])
                        # append a short confirmation to the response
                        return resp + "\n\nAction: " + result.get('message', str(result))
                    except Exception:
                        return resp
                return resp

        # Simple rule-based fallbacks
        low = prompt.lower()
        if any(g in low for g in ["hello", "hi", "hey"]):
            return "Hello! How can I assist you today?"
        if "time" in low:
            return time.strftime("%Y-%m-%d %H:%M:%S")
        if "open" in low and "browser" in low:
            return "I can open URLs if you provide one."
        # Default echo
        # check for commands even without OpenAI
        act = self.parse_command(prompt)
        if act:
            return self.perform_action(act[0], act[1]).get('message', '')
        return "I heard: " + prompt

    # --- Command parsing and action handlers ---
    def parse_command(self, text):
        """Parse the user's text for known commands.
        Returns (action_name, params) or None.
        Actions: open_url, search_web, play_youtube, open_app, time, short_mode
        """
        if not text:
            return None
        low = text.lower().strip()
        # time
        if 'time' in low and ('what' in low or '?' in low or 'time' == low.split()[-1]):
            return ('time', {})

        # open url
        if low.startswith('open ') and ('http' in low or '.' in low.split(' ',1)[1]):
            target = text.split(' ',1)[1].strip()
            return ('open_url', {'url': target})

        # open brave or app
        if low.startswith('open ') and 'brave' in low:
            return ('open_app', {'app': 'brave'})
        if low.startswith('open ') and 'notepad' in low:
            return ('open_app', {'app': 'notepad'})

        # play youtube
        if low.startswith('play ') and 'youtube' in low:
            # e.g. "play youtube cats" or "play youtube https://..."
            remainder = text.split(' ',2)[-1]
            return ('play_youtube', {'query': remainder})

        # direct youtube url
        if 'youtube.com/watch' in low or 'youtu.be/' in low or 'youtube.com/shorts' in low:
            # open as url
            return ('open_url', {'url': text.strip()})

        # search
        if low.startswith('search ') or low.startswith('google '):
            q = text.split(' ',1)[1]
            return ('search_web', {'q': q})

        # short mode trigger
        if 'short mode' in low or 'show short' in low or 'big caption' in low:
            return ('short_mode', {'caption': text})

        return None

    def perform_action(self, action, params):
        """Execute a named action and return a result dict.
        result: { ok: bool, message: str }
        """
        try:
            if action == 'time':
                m = time.strftime("%Y-%m-%d %H:%M:%S")
                return {'ok': True, 'message': f'The time is {m}'}

            if action == 'open_url':
                url = params.get('url')
                if not url.startswith('http'):
                    url = 'https://' + url
                webbrowser.open(url)
                return {'ok': True, 'message': f'Opened {url}'}

            if action == 'search_web':
                q = params.get('q','')
                import urllib.parse
                url = 'https://www.google.com/search?q=' + urllib.parse.quote_plus(q)
                webbrowser.open(url)
                return {'ok': True, 'message': f'Searching for {q}'}

            if action == 'play_youtube':
                q = params.get('query','')
                import urllib.parse
                if q.startswith('http'):
                    url = q
                else:
                    url = 'https://www.youtube.com/results?search_query=' + urllib.parse.quote_plus(q)
                webbrowser.open(url)
                return {'ok': True, 'message': f'Playing YouTube: {q}'}

            if action == 'open_app':
                app = params.get('app','').lower()
                # safe mapping - extend as needed
                mapping = {
                    'notepad': 'notepad.exe',
                    'calculator': 'calc.exe',
                    'brave': None,  # try to resolve
                    'chrome': None,
                    'edge': None,
                    'vscode': 'code',
                    'spotify': None,
                    'explorer': 'explorer',
                    'powershell': 'powershell',
                    'cmd': 'cmd',
                }
                target = mapping.get(app, app)

                # handle browser launch specially
                if app in ('brave','chrome','edge'):
                    possible = []
                    if app == 'brave':
                        possible = [
                            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                            r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
                        ]
                    elif app == 'chrome':
                        possible = [
                            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                        ]
                    elif app == 'edge':
                        possible = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]

                    for p in possible:
                        if os.path.exists(p):
                            subprocess.Popen([p])
                            return {'ok': True, 'message': f'Opened {app}'}
                    # fallback to opening the website
                    webbrowser.open('https://' + app + '.com')
                    return {'ok': True, 'message': f'Opened {app} (fallback)'}

                # vscode via code CLI
                if app == 'vscode' or target == 'code':
                    try:
                        subprocess.Popen([target])
                        return {'ok': True, 'message': 'Opened VSCode'}
                    except Exception:
                        # fallback to opening website
                        webbrowser.open('https://code.visualstudio.com')
                        return {'ok': True, 'message': 'Opened VSCode (fallback)'}

                # spotify - open web
                if app == 'spotify':
                    webbrowser.open('https://open.spotify.com')
                    return {'ok': True, 'message': 'Opened Spotify (web)'}

                try:
                    if os.name == 'nt':
                        os.startfile(target)
                    else:
                        subprocess.Popen([target])
                    return {'ok': True, 'message': f'Opened {app}'}
                except Exception as e:
                    return {'ok': False, 'message': f'Failed to open {app}: {e}'}

            if action == 'short_mode':
                # instruct frontends to open short mode via API payload
                caption = params.get('caption','')
                return {'ok': True, 'message': f'Short mode: {caption}', 'short_caption': caption}

            return {'ok': False, 'message': 'Unknown action'}
        except Exception as e:
            return {'ok': False, 'message': f'Error performing action: {e}'}
