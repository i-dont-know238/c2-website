from flask import Flask, send_from_directory

import os

app = Flask(__name__)

@app.route('/')
def home():
    return send_from_directory(os.path.dirname(__file__), 'index.html')