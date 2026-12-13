import os
import socket
from flask import Flask

app = Flask(__name__)
VERSION = os.environ.get("APP_VERSION", "v1")

@app.route("/")
def home():
    return f"<h1>Hello, I'm Muhammed</h1><p>Version: <b>{VERSION}</b></p><p>Served by pod: {socket.gethostname()}</p>"

@app.route("/health")
def health():
    return "OK", 200
