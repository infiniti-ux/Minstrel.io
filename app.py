"""Minstrel.io desktop app: web/index.html in a native window (pywebview + WebView2).

    python app.py                 run the app
    python app.py --debug         run with developer tools
    python app.py --smoke-test    start, add a challenge through the UI, exit 0 on success
"""

import ctypes
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

import webview

VERSION = "0.8.0"
ROOT = Path(__file__).resolve().parent


def data_path() -> Path:
    folder = os.environ.get("MINSTREL_DATA_DIR")
    if folder:
        return Path(folder) / "data.json"
    base = os.environ.get("APPDATA") or os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "Minstrel.io" / "data.json"


class Api:
    """Public methods are callable from JavaScript as window.pywebview.api.<name>()."""

    def __init__(self, path: Path):
        self._path = path
        self._window: webview.Window | None = None
        self._fullscreen = False
        self._lock = threading.Lock()

    def info(self):
        return {"version": VERSION, "data_path": str(self._path)}

    def load(self):
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        try:
            json.loads(text)
        except ValueError:
            # Keep a damaged file for recovery instead of overwriting it.
            self._path.replace(self._path.with_name(f"data.corrupt-{int(time.time())}.json"))
            return None
        return text

    def save(self, text):
        json.loads(text)
        with self._lock:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            draft = self._path.with_suffix(".tmp")
            draft.write_text(text, encoding="utf-8")
            draft.replace(self._path)

    def export_data(self, text):
        picked = self._window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename="minstrel-challenges.json",
            file_types=("JSON files (*.json)",),
        )
        if not picked:
            return None
        target = Path(picked if isinstance(picked, str) else picked[0])
        target.write_text(text, encoding="utf-8")
        return str(target)

    def toggle_fullscreen(self):
        self._window.toggle_fullscreen()
        self._fullscreen = not self._fullscreen
        return self._fullscreen

    def maximize(self):
        self._window.maximize()

    def resize(self, width, height, x, y):
        self._window.restore()
        self._window.resize(int(width), int(height))
        self._window.move(int(x), int(y))


def webview2_missing() -> bool:
    # Without WebView2, pywebview falls back to Internet Explorer's engine, which cannot run the UI.
    if sys.platform != "win32" or webview.initialize().renderer != "mshtml":
        return False
    ctypes.windll.user32.MessageBoxW(
        None,
        "Minstrel.io needs the Microsoft Edge WebView2 Runtime.\n\n"
        "Install it from https://developer.microsoft.com/microsoft-edge/webview2/ and open the app again.",
        "Minstrel.io",
        0x10,
    )
    return True


def smoke_test(window: webview.Window, path: Path, passed: list):
    """Used by CI: drives the real UI to check saving and the window controls."""
    js = window.evaluate_js

    def wait_for(check, what):
        deadline = time.time() + 30
        while not check():
            if time.time() > deadline:
                raise TimeoutError(what)
            time.sleep(0.2)

    def click(selector):
        js(f"document.querySelector('{selector}').click()")

    filled = "innerWidth === screen.width && innerHeight === screen.height"
    try:
        wait_for(lambda: js("document.documentElement.dataset.ready") == "desktop", "UI never became ready")

        click('[data-action="new"]')
        js("document.querySelector('#editor form').elements.namedItem('name').value = 'Smoke test'")
        js("document.querySelector('#editor form').requestSubmit()")
        wait_for(lambda: path.exists() and "Smoke test" in path.read_text(encoding="utf-8"), "challenge was not saved")

        click('[data-action="fullscreen"]')
        wait_for(lambda: js(filled), "fullscreen did not fill the screen")
        click('[data-action="fullscreen"]')
        wait_for(lambda: not js(filled), "fullscreen did not end")

        js("document.querySelector('#size-form [name=width]').value = 900")
        js("document.querySelector('#size-form [name=height]').value = 600")
        js("document.querySelector('#size-form').requestSubmit()")
        wait_for(lambda: (window.width, window.height) == (900, 600), "window was not resized")

        passed.append(True)
    except Exception as error:
        print(f"::error title=Smoke test::{error}", flush=True)  # shown as an annotation on GitHub
    finally:
        window.destroy()


def main() -> int:
    if webview2_missing():
        return 1
    smoke = "--smoke-test" in sys.argv
    if smoke:
        os.environ["MINSTREL_DATA_DIR"] = tempfile.mkdtemp(prefix="minstrel-smoke-")
        watchdog = threading.Timer(90, os._exit, args=(2,))
        watchdog.daemon = True
        watchdog.start()

    path = data_path()
    api = Api(path)
    window = webview.create_window(
        "Minstrel.io", "web/index.html", js_api=api,
        width=1200, height=780, min_size=(760, 560), text_select=True,
    )
    api._window = window

    passed: list = []
    webview.start(
        smoke_test if smoke else None,
        (window, path, passed) if smoke else None,
        user_agent=f"Minstrel.io/{VERSION}",
        debug="--debug" in sys.argv,
        icon=str(ROOT / "assets" / "icon.ico"),  # the packaged .exe uses its own icon instead
    )
    return 0 if passed or not smoke else 1


if __name__ == "__main__":
    sys.exit(main())
