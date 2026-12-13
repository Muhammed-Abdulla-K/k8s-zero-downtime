import os
import socket
from flask import Flask

app = Flask(__name__)
VERSION = os.environ.get("APP_VERSION", "v1")
MESSAGE = os.environ.get("APP_MESSAGE", "No message set")
KEY_LOADED = "yes" if os.environ.get("API_KEY") else "no"

@app.route("/")
def home():
    return (
        "<h1>Hello, I'm Muhammed</h1>"
        f"<p>Version: <b>{VERSION}</b></p>"
        f"<p>Message from ConfigMap: {MESSAGE}</p>"
        f"<p>Secret loaded: {KEY_LOADED}</p>"
        f"<p>Served by pod: {socket.gethostname()}</p>"
    )

@app.route("/health")
def health():
    return "OK", 200
