# launcher.py
import subprocess
import sys
import time

SCRIPTS = [
    ("gag_seed.py",  "config.json"),
    ("gag_seed2.py", "config2.json")
]

def start_script(script, config):
    print(f"[LAUNCHER] Starting {script} with {config}")
    return subprocess.Popen(
        [sys.executable, script],
        creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS
    )

processes = {}
for script, config in SCRIPTS:
    processes[script] = start_script(script, config)

try:
    while True:
        for script in list(processes.keys()):
            proc = processes[script]
            if proc.poll() is not None:  # crashed / exited
                print(f"[LAUNCHER] {script} exited (code {proc.returncode}), restarting in 5s...")
                time.sleep(5)
                processes[script] = start_script(script, None)
        time.sleep(2)
except KeyboardInterrupt:
    print("[LAUNCHER] Shutting down...")
    for proc in processes.values():
        proc.kill()