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
            return {"status": "idle", "text": ""}
    return {"status": "idle", "text": ""}


@app.route("/")
def index():
    state = read_state()
    # only populate textarea when explicitly asked to preserve (after actions)
    preserve = request.args.get('preserve', '0') == '1'
    if not preserve:
        # ensure text is empty on normal refreshes
        state['text'] = ''
    return render_template("index.html", state=state)


@app.post("/start")
def start():
    text = request.form.get("text", "")
    mode = request.form.get("mode", "slow")
    start_delay = request.form.get("start_delay", "0")
    if not text.strip():
        return redirect("/")
    if autotyper.is_active():
        # preserve textarea when user attempts to start while already typing
        return redirect("/?preserve=1")
    autotyper.start(text, mode, start_delay=start_delay)
    # redirect back preserving textarea so it doesn't clear immediately after start
    return redirect("/" + "?preserve=1")


@app.post("/pause")
def pause():
    autotyper.pause()
    return redirect("/?preserve=1")


@app.post("/resume")
def resume():
    autotyper.resume()
    return redirect("/?preserve=1")


@app.post("/terminate")
def terminate():
    autotyper.terminate()
    return redirect("/?preserve=1")


@app.post('/set_mode')
def set_mode():
    mode = request.form.get('mode')
    if mode in ('fast', 'slow'):
        try:
            autotyper.state.mode = mode
            autotyper.state.save()
        except Exception:
            pass
    return ('', 204)


@app.post("/clear")
def clear_text():
    # Clear the saved textarea preview in the state. This does not stop a running job;
    # it only clears what the UI will show when preserve=1 is used.
    try:
        autotyper.state._text_preview = ""
    except Exception:
        pass
    autotyper.state.save()
    # redirect to main page without preserve so textarea appears empty
    return redirect("/")


@app.get("/status")
def status():
    return jsonify(read_state())


if __name__ == "__main__":
    # Run on 0.0.0.0 to be reachable from phone on same Wi-Fi
    host = os.environ.get("AUTOTYPER_HOST", "0.0.0.0")
    port = int(os.environ.get("AUTOTYPER_PORT", "5050"))
    try:
        app.run(host=host, port=port, debug=False)
    except KeyboardInterrupt:
        try:
            autotyper.terminate()
        except Exception:
            pass
        print("Shutting down")
