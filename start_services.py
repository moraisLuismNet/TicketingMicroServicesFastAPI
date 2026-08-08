"""
start_services.py
Launches all 5 microservices concurrently and opens their API docs in the browser.
Equivalent to start-services.js in the Node.js version.

Usage:
    python start_services.py
    python start_services.py --no-browser    # Skip opening browser
"""
import subprocess
import sys
import os
import webbrowser
import time
import threading
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGS_DIR = os.path.join(BASE_DIR, "logs")

SERVICES = [
    ("Users", 8001, "UsersMicroService"),
    ("Tickets", 8002, "TicketsMicroService"),
    ("Notifications", 8003, "NotificationsMicroService"),
    ("AuditLogs", 8004, "AuditLogsMicroService"),
]

AUTO_OPEN_BROWSER = os.getenv("AUTO_OPEN_BROWSER", "true").lower() == "true"

def pipe_reader(stream, log_file):
    with open(log_file, "a", encoding="utf-8") as f:
        for line in iter(stream.readline, ""):
            f.write(line)
            f.flush()
    stream.close()

def wait_for_service(port, timeout=10):
    """Wait for a service to respond on the given port."""
    for _ in range(timeout):
        try:
            r = urllib.request.urlopen(f"http://localhost:{port}/api-docs", timeout=2)
            r.read()
            return True
        except Exception:
            time.sleep(1)
    return False

def main():
    os.makedirs(LOGS_DIR, exist_ok=True)
    no_browser = "--no-browser" in sys.argv or not AUTO_OPEN_BROWSER

    processes = []
    threads = []

    procs_by_name = {}
    try:
        for name, port, folder in SERVICES:
            log_file = os.path.join(LOGS_DIR, f"{name.lower()}.log")
            print(f"Starting {name} microservice on port {port}...")
            proc = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", str(port), "--reload"],
                cwd=os.path.join(BASE_DIR, folder),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            procs_by_name[name] = proc
            processes.append((name, proc))
            t = threading.Thread(target=pipe_reader, args=(proc.stdout, log_file), daemon=True)
            t.start()
            threads.append(t)

        print("\nWaiting for services to be ready...")
        for name, port, _ in SERVICES:
            ready = wait_for_service(port)
            status = "OK" if ready else "TIMEOUT"
            print(f"  {name}:{port} [{status}]")

        failed = [name for name, _, _ in SERVICES if procs_by_name[name].poll() is not None]

        if failed:
            print("\n[WARNING] Some services failed to start:")
            for name in failed:
                print(f"  [{name}] Check log: {os.path.join(LOGS_DIR, name.lower() + '.log')}")

        if not no_browser:
            print("\nOpening API documentation in browser...")
            for name, port, _ in SERVICES:
                url = f"http://localhost:{port}/api-docs"
                opened = webbrowser.open(url)
                time.sleep(0.5)
                print(f"  [{name}] {url} {'✓' if opened else '✗'}")

        print("\n" + "=" * 60)
        print("All microservices started!")
        print("=" * 60)
        for name, port, _ in SERVICES:
            status = "RUNNING" if procs_by_name[name].poll() is None else "FAILED"
            print(f"  {name:<7} http://localhost:{port}/api-docs  [{status}]")
        print("=" * 60)
        print(f"Logs: {LOGS_DIR}\\n")
        print("Press Ctrl+C to stop all services\n")

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down all services...")
        for name, proc in processes:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
                print(f"[{name}] Stopped")

if __name__ == "__main__":
    main()
