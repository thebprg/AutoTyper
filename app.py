import json
import os
from flask import Flask, request, redirect, render_template, jsonify

from autotyper import autotyper, STATE_FILE


app = Flask(__name__)


def read_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {"status": "idle"}
    return {"status": "idle"}


@app.route("/")
def index():
    state = read_state()
    return render_template("index.html", state=state)


@app.post("/start")
def start():
    text = request.form.get("text", "")
    mode = request.form.get("mode", "fast")
    if not text.strip():
        return redirect("/")
    if autotyper.is_active():
        return redirect("/")
    autotyper.start(text, mode)
    return redirect("/")


@app.post("/pause")
def pause():
    autotyper.pause()
    return redirect("/")


@app.post("/resume")
def resume():
    autotyper.resume()
    return redirect("/")


@app.post("/terminate")
def terminate():
    autotyper.terminate()
    return redirect("/")


@app.get("/status")
def status():
    return jsonify(read_state())


if __name__ == "__main__":
    # Run on 0.0.0.0 to be reachable from phone on same Wi-Fi
    app.run(host="0.0.0.0", port=5050, debug=False)


