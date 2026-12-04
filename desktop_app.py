"""Standalone Windows Desktop App launcher for the Multilingual College Helpdesk.

Starts the Streamlit app silently on localhost and opens it inside its own
native desktop window (not inside a normal browser with tabs/address bar).
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent

# Guard against None stdio when launched via pythonw.exe on Windows
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")


def _can_bind(port: int) -> bool:
    for host in ("127.0.0.1", "0.0.0.0"):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
            except OSError:
                return False
    return True


def find_free_port(preferred: int = 8501) -> int:
    for candidate in range(preferred, preferred + 20):
        if _can_bind(candidate):
            return candidate
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_for_server(url: str, proc: subprocess.Popen[str], timeout_s: float = 30.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if proc.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1.5) as resp:
                if resp.read().decode().strip() == "ok":
                    return True
        except Exception:
            time.sleep(0.35)
    return False


def open_app_window(url: str) -> None:
    try:
        import webview

        webview.create_window(
            "College Helpdesk (EN / KN)",
            url,
            width=1240,
            height=820,
            min_size=(900, 620),
        )
        webview.start()
        return
    except Exception as exc:
        print(f"Native webview fallback triggered: {exc}", flush=True)

    # Fallback: launch dedicated Edge/Chrome app-mode window and WAIT until closed
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for exe in candidates:
        if Path(exe).exists():
            with tempfile.TemporaryDirectory() as profile_dir:
                app_proc = subprocess.Popen(
                    [
                        exe,
                        f"--app={url}",
                        "--new-window",
                        f"--user-data-dir={profile_dir}",
                        "--no-first-run",
                    ]
                )
                app_proc.wait()
            return
    raise RuntimeError("Could not open desktop window or app-mode browser.")


def _start_streamlit(port: int, log_file: Path) -> tuple[subprocess.Popen[str], Any]:
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    log_handle = open(log_file, "w", encoding="utf-8")
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(APP_DIR / "streamlit_app.py"),
            "--server.headless=true",
            "--server.address=127.0.0.1",
            f"--server.port={port}",
            "--browser.gatherUsageStats=false",
        ],
        cwd=str(APP_DIR),
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        text=True,
        creationflags=creation_flags,
        env=os.environ.copy(),
    )
    return proc, log_handle


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        log_file = Path(tmp_dir) / "streamlit_server.log"
        port = find_free_port(8501)
        url = f"http://127.0.0.1:{port}"
        print(f"Starting College Helpdesk Desktop App on {url} ...", flush=True)
        proc, log_handle = _start_streamlit(port, log_file)

        try:
            if not wait_for_server(url, proc):
                if proc.poll() is None:
                    proc.kill()
                proc.wait(timeout=4)
                log_handle.close()
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(("127.0.0.1", 0))
                    port = int(s.getsockname()[1])
                url = f"http://127.0.0.1:{port}"
                print(f"Retrying on port {port} ...", flush=True)
                proc, log_handle = _start_streamlit(port, log_file)
                if not wait_for_server(url, proc):
                    log_handle.flush()
                    details = log_file.read_text(encoding="utf-8", errors="ignore")
                    raise RuntimeError(f"Streamlit server failed to start:\n{details}")

            print("Opening desktop app window...", flush=True)
            open_app_window(url)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except Exception:
                proc.kill()
                proc.wait(timeout=4)
            log_handle.close()


if __name__ == "__main__":
    main()
