"""
Reel 7: Live Burning ASCII Bonfire
Turns Bonfire.mp4 into a live crackling ASCII fire with perforated drum glow,
flickering flame glyphs, and rising embers.

Usage:
  python 07_bonfire_ascii.py --tab   # Opens in browser tab
  python 07_bonfire_ascii.py         # Clean borderless app window
"""

import argparse
import functools
import http.server
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def find_chromium_browser() -> str | None:
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LocalAppData", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    return shutil.which("chrome") or shutil.which("msedge")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tab", action="store_true", help="Open in normal browser tab.")
    parser.add_argument("--smoke-test", action="store_true", help="Verify server startup and files, then exit.")
    args = parser.parse_args()

    html_file = BASE_DIR / "bonfire_ascii.html"
    if not html_file.is_file():
        print(f"Missing simulation file: {html_file}", file=sys.stderr)
        sys.exit(1)

    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        url = f"http://127.0.0.1:{port}/bonfire_ascii.html"

        if args.smoke_test:
            print(f"BONFIRE_ASCII_READY:{url}")
            return

        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        browser_exe = find_chromium_browser()
        print(f"Launching Live Burning ASCII Bonfire at {url}")
        print("Controls: [Left-Click/B] Stoke fire | [Mouse] Night breeze | [Space] Pause/Play | [R] Reset | [F] Fullscreen")

        if browser_exe and not args.tab:
            proc = subprocess.Popen([browser_exe, f"--app={url}", "--window-size=1280,800"])
            try:
                proc.wait()
            except KeyboardInterrupt:
                proc.terminate()
        else:
            webbrowser.open(url)
            try:
                thread.join()
            except KeyboardInterrupt:
                pass
        httpd.shutdown()


if __name__ == "__main__":
    main()
