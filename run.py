#!/usr/bin/env python3
"""
Startup script for AI Interview Coach.
Runs FastAPI backend and Streamlit frontend simultaneously.
"""

import subprocess
import sys
import os
import time
import signal
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
processes = []


def start_backend():
    print("🚀 Starting FastAPI backend on http://localhost:8001 ...")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--reload", "--port", "8001"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    processes.append(proc)
    return proc


def start_frontend():
    print("🌐 Starting Streamlit frontend on http://localhost:8501 ...")
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "frontend/app.py",
         "--server.port", "8501", "--server.headless", "true"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    processes.append(proc)
    return proc


def cleanup(signum, frame):
    print("\n⚠️  Shutting down...")
    for p in processes:
        p.terminate()
    sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    backend_proc = start_backend()
    time.sleep(2)  # give backend a head start
    frontend_proc = start_frontend()

    print("\n✅ AI Interview Coach is running!")
    print("   Backend API: http://localhost:8001")
    print("   Frontend UI: http://localhost:8501")
    print("\nPress Ctrl+C to stop.\n")

    # Keep alive
    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        cleanup(None, None)
