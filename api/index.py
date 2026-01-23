from flask import Flask, send_from_directory, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from flask_httpauth import HTTPBasicAuth
import os
import time

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
auth = HTTPBasicAuth()

computers = []
screenshots = {}
pending_commands = {}  # {computer_name: [commands]}
pending_clicks = {}  # {computer_name: [clicks]}

@auth.verify_password
def verify_password(username, password):
    if username == 'admin12' and password == '123!':
        return username
    return None

@app.route('/')
@auth.login_required
def home():
    return send_from_directory(os.path.dirname(__file__), 'index.html')

@app.route('/api/v1/connect', methods=['POST'])
def connect():
    data = request.get_json()
    if not data:
        return {'error': 'Invalid data'}, 400
    name = data.get('name')
    ip = data.get('ip')
    battery = data.get('battery')
    os_name = data.get('os')
    if name is None or ip is None or os_name is None:
        return {'error': 'Missing fields'}, 400
    
    private_ip = data.get('private_ip')
    location = data.get('location')
    root = data.get('root')
    os_version = data.get('os_version')
    machine = data.get('machine')
    processor = data.get('processor')
    
    for comp in computers:
        if comp['name'] == name:
            comp.update({
                'ip': ip,
                'private_ip': private_ip,
                'location': location,
                'battery': battery,
                'os': os_name,
                'root': root,
                'os_version': os_version,
                'machine': machine,
                'processor': processor,
                'online': True,
                'last_seen': time.time()
            })
            break
    else:
        computers.append({
            'name': name,
            'ip': ip,
            'private_ip': private_ip,
            'location': location,
            'battery': battery,
            'os': os_name,
            'root': root,
            'os_version': os_version,
            'machine': machine,
            'processor': processor,
            'online': True,
            'last_seen': time.time()
        })
    return {'status': 'connected'}

@app.route('/api/v1/screenshot', methods=['POST'])
def receive_screenshot():
    data = request.get_json()
    if not data:
        return {'error': 'Invalid data'}, 400
    name = data.get('name')
    screenshot = data.get('screenshot')
    if name and screenshot:
        screenshots[name] = screenshot
        # Broadcast to all connected clients via WebSocket
        socketio.emit('screenshot_update', {'name': name, 'screenshot': screenshot}, namespace='/')
        return {'status': 'received'}
    return {'error': 'Missing data'}, 400

@app.route('/api/v1/computers')
@auth.login_required
def get_computers():
    current_time = time.time()
    for comp in computers:
        if current_time - comp['last_seen'] > 120:
            comp['online'] = False
    return {'computers': computers}

@app.route('/api/v1/screenshot/<name>')
@auth.login_required
def get_screenshot(name):
    if name in screenshots:
        return {'screenshot': screenshots[name]}
    return {'error': 'No screenshot'}, 404

@app.route('/api/v1/command', methods=['POST'])
@auth.login_required
def send_command():
    data = request.get_json()
    computer_name = data.get('computer')
    command = data.get('command')
    if computer_name and command:
        if computer_name not in pending_commands:
            pending_commands[computer_name] = []
        pending_commands[computer_name].append(command)
        return {'status': 'queued'}
    return {'error': 'Missing data'}, 400

@app.route('/api/v1/get_command/<name>')
def get_command(name):
    if name in pending_commands and pending_commands[name]:
        command = pending_commands[name].pop(0)
        return {'command': command}
    return {'command': None}


@app.route('/api/v1/click', methods=['POST'])
@auth.login_required
def send_click():
    data = request.get_json()
    computer = data.get('computer')
    x = data.get('x')
    y = data.get('y')
    button = data.get('button', 'left')
    if computer and x is not None and y is not None:
        if computer not in pending_clicks:
            pending_clicks[computer] = []
        pending_clicks[computer].append({'x': x, 'y': y, 'button': button})
        return {'status': 'queued'}
    return {'error': 'Missing data'}, 400


@app.route('/api/v1/get_click/<name>')
def get_click(name):
    if name in pending_clicks and pending_clicks[name]:
        click = pending_clicks[name].pop(0)
        return {'click': click}
    return {'click': None}

@app.route('/api/v1/command_output', methods=['POST'])
def receive_output():
    data = request.get_json()
    computer_name = data.get('computer')
    output = data.get('output')
    if computer_name and output is not None:
        # Broadcast output to all connected dashboard clients
        socketio.emit('command_output', {'computer': computer_name, 'output': output}, namespace='/')
        return {'status': 'received'}
    return {'error': 'Missing data'}, 400

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    app.run(debug=True)