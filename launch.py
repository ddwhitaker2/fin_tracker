
# This file will start our main program and all four microservices
# I wanted a way to run everything at once for the final demonstration

import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path


# get the folder where this file is located
ROOT = Path(__file__).resolve().parent

processes = []
stop_requested = threading.Event()


# find the server files inside our microservice folders
def find_server(filename, folder_hint=None):

    matches = []

    for path in ROOT.rglob(filename):
        if ".venv" not in path.parts and "venv" not in path.parts:
            matches.append(path)

    if folder_hint:
        preferred = []

        for path in matches:
            if folder_hint.lower() in str(path.parent).lower():
                preferred.append(path)

        if preferred:
            matches = preferred

    if not matches:
        raise FileNotFoundError(f"Could not find {filename}")

    return sorted(matches)[0]


# this tells the launcher that we want to stop everything
def stop_everything(*args):
    stop_requested.set()


# we can type q and press enter to stop everything
def watch_keyboard():

    while not stop_requested.is_set():
        try:
            command = input()
        except (EOFError, OSError):
            return

        if command.strip().lower() == "q":
            stop_requested.set()
            return


# start each program in its own process
def start(name, command, folder):

    options = {
        "cwd": str(folder),
        "env": os.environ.copy()
    }

    # create a separate process group so we can stop it later
    if os.name == "nt":
        options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        options["start_new_session"] = True

    process = subprocess.Popen(command, **options)

    processes.append((name, process))

    print(f"Started {name} - PID {process.pid}", flush=True)


# stop all the processes when we're finished
def shutdown():

    print("\nStopping all processes...", flush=True)

    for name, process in reversed(processes):

        if process.poll() is not None:
            continue

        try:
            if os.name == "nt":
                process.terminate()
            else:
                os.killpg(process.pid, signal.SIGTERM)

        except ProcessLookupError:
            pass

    # give each program a chance to close
    for name, process in reversed(processes):

        try:
            process.wait(timeout=3)

        except subprocess.TimeoutExpired:
            print(f"Force stopping {name}", flush=True)

            if os.name == "nt":
                process.kill()
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

            process.wait()

    print("Everything stopped.", flush=True)


# main launcher
def main():

    signal.signal(signal.SIGINT, stop_everything)

    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, stop_everything)

    try:
        # find our four microservices
        servers = [
            ("Search Filter", find_server("filter_microservice.py")),
            ("Randomizer", find_server("randomizer_ms.py")),
            ("Streak Counter", find_server("streak_ms.py")),
            ("Data Visualization",
             find_server("server.py", "data_visualization"))
        ]

        if not (ROOT / "app.py").exists():
            raise FileNotFoundError("Could not find app.py")

        # start the four microservices
        for name, path in servers:
            start(
                name,
                [sys.executable, "-u", str(path)],
                path.parent
            )

        # start Flask without the automatic reloader
        # otherwise Flask might create another process
        start(
            "Flask",
            [
                sys.executable,
                "-m",
                "flask",
                "--app",
                "app",
                "run",
                "--no-reload",
                "--port",
                "5000"
            ],
            ROOT
        )

        print("\nAll five processes have been launched.", flush=True)
        print("Open http://127.0.0.1:5000", flush=True)
        print("Press Ctrl+C or type q and Enter to stop.\n", flush=True)

        # watch for keyboard input
        threading.Thread(
            target=watch_keyboard,
            daemon=True
        ).start()

        # check if any of our programs stops unexpectedly
        while not stop_requested.is_set():

            for name, process in processes:

                if process.poll() is not None:
                    print(
                        f"{name} stopped with code {process.returncode}",
                        flush=True
                    )
                    stop_requested.set()
                    break

            time.sleep(0.3)

    except (FileNotFoundError, OSError) as error:
        print(f"Launch failed: {error}", flush=True)

    finally:
        shutdown()


if __name__ == "__main__":
    main()
