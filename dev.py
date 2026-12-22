
import subprocess
import sys
import os
import signal
from pathlib import Path

ROOT = Path(__file__).resolve().parent

BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"

processes = []


def start_project():
    print("\nStarting RAG System...\n")

    backend_python = BACKEND / ".venv" / "Scripts" / "python.exe"

    if not backend_python.exists():
        print("Backend virtual environment not found.")
        sys.exit(1)

    if not (FRONTEND / "node_modules").exists():
        print("Frontend dependencies missing. Run npm install first.")
        sys.exit(1)

    backend = subprocess.Popen(
        [str(backend_python), "run_server.py"],
        cwd=BACKEND
    )
    processes.append(backend)

    frontend = subprocess.Popen(
        ["npm.cmd", "run", "dev"],
        cwd=FRONTEND,
        shell=True
    )
    processes.append(frontend)

    print("\nRAG System started!")
    print("Frontend: http://localhost:5173")
    print("Backend:  http://127.0.0.1:8000")
    print("\nPress CTRL+C to stop both services.\n")

    try:
        while True:
            for process in processes:
                if process.poll() is not None:
                    raise RuntimeError(
                        f"A service stopped unexpectedly (exit code {process.returncode})."
                    )
            import time
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping RAG System...")

    except RuntimeError as error:
        print(error)

    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()

        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

        print("RAG System stopped.")


if __name__ == "__main__":
    start_project()
