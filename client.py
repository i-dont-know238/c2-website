#!/usr/bin/env python3
import requests
import socket
import psutil
import time
import platform

def get_ip():
    try:
        # Try connecting to external server to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        pass
    try:
        # Fallback to hostname resolution
        return socket.gethostbyname(socket.gethostname())
    except:
        return 'unknown'

def get_battery():
    battery = psutil.sensors_battery()
    if battery:
        return int(battery.percent)
    return None

def connect():
    name = socket.gethostname()
    ip = get_ip()
    battery = get_battery()
    os_name = platform.system()
    data = {'name': name, 'ip': ip, 'battery': battery, 'os': os_name}
    url = 'https://c2-website.vercel.app/connect'
    try:
        response = requests.post(url, json=data, timeout=10)
        print(f"Connected: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f'Failed to connect: {e}')

if __name__ == '__main__':
    connect()
    # Keep sending updates every 30 seconds
    while True:
        time.sleep(30)
        connect()