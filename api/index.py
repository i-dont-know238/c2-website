from flask import Flask, send_from_directory, request
from flask_cors import CORS
import os
import time

app = Flask(__name__)
CORS(app)

computers = []

@app.route('/')
def home():
    return send_from_directory(os.path.dirname(__file__), 'index.html')

@app.route('/connect', methods=['POST'])
def connect():
    data = request.get_json()
    if not data:
        return {'error': 'Invalid data'}, 400
    name = data.get('name')
    public_ip = data.get('public_ip')
    private_ip = data.get('private_ip')
    battery = data.get('battery')
    os_name = data.get('os')
    system_version = data.get('system_version')
    is_root = data.get('is_root')
    location = data.get('location')
    if name is None or public_ip is None or os_name is None:
        return {'error': 'Missing fields'}, 400
    # Update or add
    for comp in computers:
        if comp['name'] == name:
            comp.update({
                'public_ip': public_ip,
                'private_ip': private_ip,
                'battery': battery,
                'os': os_name,
                'system_version': system_version,
                'is_root': is_root,
                'location': location,
                'online': True,
                'last_seen': time.time()
            })
            break
    else:
        computers.append({
            'name': name,
            'public_ip': public_ip,
            'private_ip': private_ip,
            'battery': battery,
            'os': os_name,
            'system_version': system_version,
            'is_root': is_root,
            'location': location,
            'online': True,
            'last_seen': time.time()
        })
    return {'status': 'connected'}

@app.route('/api/computers')
def get_computers():
    current_time = time.time()
    for comp in computers:
        if current_time - comp['last_seen'] > 60:  # Mark offline after 1 min
            comp['online'] = False
    return {'computers': computers}

if __name__ == '__main__':
    app.run(debug=True)