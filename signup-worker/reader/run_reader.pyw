"""Scheduled entry for the invitation reply reader (Windows Task Scheduler, every 10 minutes).

Runs read_replies.mjs without a console window, appends its output to a log outside the repo and keeps
the log short. Off switch: create C:/Users/Lenovo/.secrets/dj-invitations/reader.off
"""
import datetime
import os
import subprocess
import sys

NODE = "C:/Program Files/nodejs/node.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "read_replies.mjs")
DATA = "C:/Users/Lenovo/.secrets/dj-invitations"
LOG = os.path.join(DATA, "reader.log")
OFF = os.path.join(DATA, "reader.off")

if os.path.exists(OFF):
    sys.exit(0)

env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}
try:
    run = subprocess.run(
        [NODE, SCRIPT], cwd=os.path.dirname(HERE), env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=120, creationflags=0x08000000,  # CREATE_NO_WINDOW
    )
    out, code = (run.stdout + run.stderr).strip(), run.returncode
except subprocess.TimeoutExpired:
    out, code = "timeout after 120 s", 1

if out or code:
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        old = open(LOG, encoding="utf-8").read()[-100000:]
    except OSError:
        old = ""
    open(LOG, "w", encoding="utf-8").write(old + f"{stamp} exit={code} {out}\n")
sys.exit(code)
