import threading
import time
import webview

def start_server():
    # Import here so dependencies load only when running the app
    from webapp import app as flask_app
    # Run Flask server on a background thread
    flask_app.run(host='127.0.0.1', port=5000, debug=False, threaded=True)


if __name__ == '__main__':
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # wait a moment for server to start
    time.sleep(0.6)

    # open a native window with the web UI
    webview.create_window('Jarvis', 'http://127.0.0.1:5000', width=1000, height=800)
    webview.start()
