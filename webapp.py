from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from assistant import JarvisAssistant

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)
jarvis = JarvisAssistant()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/message', methods=['POST'])
def api_message():
    data = request.json or {}
    text = data.get('message', '')
    # First, get a textual response (from OpenAI or fallback)
    resp = jarvis.respond(text)

    # Also parse for an explicit command and run action if present
    action = jarvis.parse_command(text)
    action_result = None
    if action:
        action_result = jarvis.perform_action(action[0], action[1])

    result = {'response': resp}
    if action_result:
        result['action'] = action_result
        # include short caption if action requested short mode
        if action_result.get('short_caption'):
            result['short_caption'] = action_result.get('short_caption')

    # honor explicit short flag in request (frontend wants caption shown)
    if data.get('short', False) and not result.get('short_caption'):
        result['short_caption'] = resp

    return jsonify(result)
    


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
