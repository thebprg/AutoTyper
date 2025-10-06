# AutoTyper Web Controller (macOS)

Control a human-like background typer from your phone over the same Wi-Fi.

## Requirements
- Python 3.9+
- macOS Accessibility permissions for your terminal (or IDE) to allow keystroke automation

## Install
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On first run, macOS will prompt for Accessibility permissions. If typing does not occur, grant permissions at:
- System Settings → Privacy & Security → Accessibility → enable your Terminal/iTerm/IDE.

## Run
```bash
python3 app.py
```
The server listens on 0.0.0.0:5050 so it’s reachable from your phone.

On your laptop, find your local IP:
```bash
ipconfig getifaddr en0   # or: ifconfig | grep inet
```
Then open from your phone: `http://<local-ip>:5050`

## Usage
- Paste text/code in the box
- Choose mode: Fast (default) or Slow (~66% speed)
- Start Typing sends keystrokes to whatever window is focused
- Pause halts typing without losing progress; Resume continues
- Terminate stops the typing thread and resets to Idle

Live status updates display at the top (Idle / Running / Paused and progress).

Only one typing session can run at a time.

## Notes
- Typing targets the currently focused application. Put the cursor in the text field where you want typing to happen before pressing Start.
- State file: `/tmp/typer_state.json` is updated as the typer runs.
- Endpoints: `/start`, `/pause`, `/resume`, `/terminate`, `/status`.

