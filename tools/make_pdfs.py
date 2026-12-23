"""Quarto post-render step: print every chapter and practice-set page to a PDF.

For each _site/chapters/*.html and _site/exercises/*.html (not index.html, not the
site_libs) this writes <same name>.pdf beside it. The page is printed by headless
Chrome / Chromium / Edge through the DevTools protocol (standard library only), using the
@media print rules in print.css. One browser is reused for all pages.

  * Browser: env SOC317_BROWSER (path), else PATH (google-chrome, chromium, chrome, msedge),
    else the usual Windows/macOS locations.
  * No browser: prints a warning and exits 0 on a local build; exits 1 when the env var CI is set.
  * A page is skipped when its PDF is newer than the HTML, print.css, print-prepare.js and this script.
  * tools/print-prepare.js runs in the browser copy only: widget notes with the page URL and
    the collected "Answers to Check yourself" section.
Usage: python tools/make_pdfs.py [site_dir]   (Quarto passes the output dir in QUARTO_PROJECT_OUTPUT_DIR)
"""
import base64
import html
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
SCRATCH_ENV = "SOC317_TMP"      # optional: where to put the temporary Chrome profile
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR") or ROOT / "_site")
if not SITE.is_absolute():
    SITE = (ROOT / SITE).resolve()
SECTIONS = ("chapters", "exercises")

BROWSER_NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "chrome.exe", "msedge", "msedge.exe")
BROWSER_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
]


class PrintError(Exception):
    pass


def find_browser():
    env = os.environ.get("SOC317_BROWSER")
    if env:
        return Path(env) if Path(env).exists() else None
    for name in BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return Path(found)
    for p in BROWSER_PATHS:
        if Path(p).exists():
            return Path(p)
    return None


def site_url():
    """The site URL from _quarto.yml (website: site-url), or None."""
    try:
        text = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^\s*site-url:\s*[\"']?([^\s\"']+)", text, re.M)
    return m.group(1).rstrip("/") if m else None


# ---- minimal DevTools client (RFC 6455 websocket, stdlib only) ---------------------------------
class _WebSocket:
    def __init__(self, url, timeout=120):
        m = re.match(r"ws://([^/:]+):(\d+)(/.*)", url)
        host, port, path = m.group(1), int(m.group(2)), m.group(3)
        self.sock = socket.create_connection((host, port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\n"
                           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise PrintError("DevTools closed the connection during handshake")
            head += chunk
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise PrintError(f"DevTools refused websocket: {head[:200]!r}")
        self.buf = head.split(b"\r\n\r\n", 1)[1]

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 20)
            if not chunk:
                raise PrintError("DevTools connection closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, text):
        payload = text.encode()
        n = len(payload)
        head = bytes([0x81])
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            head += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def recv(self):
        parts = []
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            payload = self._read(n)
            opcode = b0 & 0x0F
            if opcode == 8:
                raise PrintError("DevTools closed the connection")
            if opcode in (0, 1, 2):
                parts.append(payload)
                if b0 & 0x80:
                    return b"".join(parts).decode()

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class DevTools:
    def __init__(self, ws_url):
        self.ws = _WebSocket(ws_url)
        self.next_id = 0

    def call(self, method, **params):
        self.next_id += 1
        self.ws.send(json.dumps({"id": self.next_id, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.next_id:
                if "error" in msg:
                    raise PrintError(f"{method}: {msg['error'].get('message')}")
                return msg.get("result", {})

    def eval(self, expression):
        r = self.call("Runtime.evaluate", expression=expression, returnByValue=True)
        if "exceptionDetails" in r:
            raise PrintError("page script error: " + json.dumps(r["exceptionDetails"])[:300])
        return r.get("result", {}).get("value")


class Browser:
    def __init__(self, exe):
        base = os.environ.get(SCRATCH_ENV)
        if base:
            Path(base).mkdir(parents=True, exist_ok=True)
        self.profile = Path(tempfile.mkdtemp(prefix="soc317-pdf-", dir=base or None))
        self.proc = subprocess.Popen([
            str(exe), "--headless=new", "--disable-gpu", "--no-sandbox", "--remote-debugging-port=0",
            f"--user-data-dir={self.profile}", "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", "--window-size=1100,1400", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.dt = None
        try:
            port_file = self.profile / "DevToolsActivePort"
            deadline = time.monotonic() + 30
            port = None
            while port is None:
                try:
                    port = int(port_file.read_text().split()[0])
                except (OSError, ValueError, IndexError):
                    if self.proc.poll() is not None:
                        raise PrintError(f"browser exited at startup (code {self.proc.returncode})")
                    if time.monotonic() > deadline:
                        raise PrintError("browser did not open its DevTools port within 30 s")
                    time.sleep(0.1)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=10) as r:
                pages = [t for t in json.load(r) if t.get("type") == "page"]
            if not pages:
                raise PrintError("browser has no page target")
            self.dt = DevTools(pages[0]["webSocketDebuggerUrl"])
            self.dt.call("Page.enable")
            # PDFs are always the light theme, whatever the machine's dark-mode setting is
            self.dt.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "light"}])
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.dt:
            try:
                self.dt.ws.send(json.dumps({"id": 0, "method": "Browser.close"}))
            except OSError:
                pass
            self.dt.ws.close()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True)
            else:
                self.proc.kill()
            self.proc.wait()
        for _ in range(40):
            shutil.rmtree(self.profile, ignore_errors=True)
            if not self.profile.exists():
                break
            time.sleep(0.25)

    def print_page(self, html_path, page_url, title):
        dt = self.dt
        nav = dt.call("Page.navigate", url=html_path.as_uri())
        if nav.get("errorText"):
            raise PrintError(f"could not load {html_path}: {nav['errorText']}")
        ready = ("document.readyState === 'complete' && document.fonts.status === 'loaded'"
                 " && Array.from(document.images).every(function (i) { return i.complete; })")
        deadline = time.monotonic() + 60
        while not dt.eval(ready):
            if time.monotonic() > deadline:
                raise PrintError("page did not finish loading within 60 s")
            time.sleep(0.1)
        time.sleep(0.3)             # deferred scripts (check-yourself.js, widgets) have run
        js = (TOOLS / "print-prepare.js").read_text(encoding="utf-8")
        dt.eval(f"window.__PAGE_URL__ = {json.dumps(page_url)}; window.__printReady = false;")
        dt.eval(js)
        if not dt.eval("window.__printReady === true"):
            raise PrintError("print-prepare.js did not finish")
        t = html.escape(title)
        footer = ('<div style="font-size:8px;color:#5b6770;width:100%;padding:0 0.8in;display:flex;'
                  'justify-content:space-between;font-family:Arial,Helvetica,sans-serif;">'
                  f'<span>SOC 317L: {t}</span>'
                  '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>')
        opts = dict(printBackground=True, preferCSSPageSize=True,
                    displayHeaderFooter=True, headerTemplate="<div></div>", footerTemplate=footer)
        try:
            # Bookmarks made from the page's headings (they need a tagged PDF).
            res = dt.call("Page.printToPDF", generateTaggedPDF=True, generateDocumentOutline=True, **opts)
        except PrintError as err:                      # a browser that does not know these options
            print(f"make_pdfs: NOTE: {html_path.name} printed without bookmarks ({err})")
            res = dt.call("Page.printToPDF", **opts)
        return base64.b64decode(res["data"])


def pdf_pages(data):
    return len(re.findall(rb"/Type\s*/Page[^s]", data))


def page_title(html_text):
    m = re.search(r"<h1[^>]*class=\"[^\"]*title[^\"]*\"[^>]*>(.*?)</h1>", html_text, re.S)
    if m:
        return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    m = re.search(r"<title>(.*?)</title>", html_text, re.S)
    return html.unescape(m.group(1)).split(" \u2013 ")[0].strip() if m else "SOC 317L readings"


def main():
    pages = []
    for sec in SECTIONS:
        pages += sorted((SITE / sec).glob("*.html"))
    pages = [p for p in pages if not p.name.startswith("_")]
    if not pages:
        print(f"make_pdfs: no chapter or exercise pages in {SITE}; nothing to do")
        return 0

    newest_input = max((ROOT / "print.css").stat().st_mtime, (TOOLS / "print-prepare.js").stat().st_mtime,
                       Path(__file__).stat().st_mtime)
    todo = []
    for p in pages:
        pdf = p.with_suffix(".pdf")
        if pdf.exists() and pdf.stat().st_size > 10_000 and pdf.stat().st_mtime >= max(p.stat().st_mtime, newest_input):
            continue
        todo.append(p)
    if not todo:
        print(f"make_pdfs: {len(pages)} PDFs already up to date")
        return 0

    exe = find_browser()
    if exe is None:
        msg = ("make_pdfs: no Chrome, Chromium or Edge found (set SOC317_BROWSER to its path). "
               "PDFs were NOT built.")
        if os.environ.get("CI"):
            print("ERROR: " + msg)
            return 1
        print("WARNING: " + msg + " The site is built without PDFs.")
        return 0

    base = site_url()
    print(f"make_pdfs: printing {len(todo)} of {len(pages)} pages with {exe.name}")
    failures = 0
    browser = Browser(exe)
    try:
        for p in todo:
            rel = p.relative_to(SITE).as_posix()
            url = f"{base}/{rel}" if base else rel
            text = p.read_text(encoding="utf-8")
            try:
                data = browser.print_page(p, url, page_title(text))
                n = pdf_pages(data)
                if not data.startswith(b"%PDF") or len(data) < 10_000 or n < 1:
                    raise PrintError(f"PDF looks blank ({len(data)} bytes, {n} pages)")
                out = p.with_suffix(".pdf")
                tmp = out.with_suffix(".pdf.tmp")
                tmp.write_bytes(data)
                os.replace(tmp, out)
                print(f"  {out.relative_to(SITE).as_posix()}  {n} pages, {len(data) // 1024} KB")
            except PrintError as e:
                failures += 1
                print(f"ERROR: {rel}: {e}")
    finally:
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
