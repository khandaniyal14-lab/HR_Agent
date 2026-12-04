import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


BACKEND = Path(__file__).resolve().parent
URL = "http://localhost:8000"


def port_open() -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", 8000)) == 0


def tell_user(message: str):
    print(message)
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, "Hireline", 0x10)
    except Exception:
        pass


def wait_until_ready(process, timeout: int = 180):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process is not None and process.poll() is not None:
            raise RuntimeError("Hireline stopped before the window could open.")
        try:
            with urllib.request.urlopen(URL, timeout=2) as response:
                if response.status < 500:
                    return
        except Exception:
            time.sleep(1)
    raise RuntimeError(
        "Hireline did not start. Start PostgreSQL and Ollama, then open Hireline again."
    )


def main():
    started = None
    if not port_open():
        started = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
            ],
            cwd=BACKEND,
        )
    try:
        wait_until_ready(started)
        import webview
        webview.create_window(
            "Hireline",
            URL,
            width=1280,
            height=800,
            min_size=(960, 640),
        )
        webview.start()
    except Exception as error:
        tell_user(str(error))
        raise
    finally:
        if started is not None and started.poll() is None:
            started.terminate()
            try:
                started.wait(timeout=10)
            except subprocess.TimeoutExpired:
                started.kill()


if __name__ == "__main__":
    main()
