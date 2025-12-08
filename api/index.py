from flask import Flask, send_from_directory, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
import time

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

computers = []
screenshots = {}

@app.route('/')
def home():
    return send_from_directory(os.path.dirname(__file__), 'index.html')

@app.route('/connect', methods=['POST'])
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

@app.route('/screenshot', methods=['POST'])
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

@app.route('/api/computers')
def get_computers():
    current_time = time.time()
    for comp in computers:
        if current_time - comp['last_seen'] > 60:
            comp['online'] = False
    return {'computers': computers}

@app.route('/api/screenshot/<name>')
def get_screenshot(name):
    if name in screenshots:
        return {'screenshot': screenshots[name]}
    return {'error': 'No screenshot'}, 404

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    app.run(debug=True)