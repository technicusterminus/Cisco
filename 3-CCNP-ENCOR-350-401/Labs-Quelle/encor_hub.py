"""Local ENCOR learning hub. Python 3, standard library only."""
import json
import mimetypes
import os
import re
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = Path.home() / ".encor-results.jsonl"


def record(number, passed, source, cause=None, details=None):
    if os.environ.get("ENCOR_PROFILE") != "1":
        return
    try:
        with JOURNAL.open("a", encoding="utf8") as stream:
            row = [int(time.time()*1000), int(number), bool(passed), source]
            if cause or details:
                row.append(cause or "")
            if details:
                row.append(details)
            print(json.dumps(row), file=stream)
    except OSError as exc:
        print("Profil nicht gespeichert", exc, file=sys.stderr)


def case_session(number):
    """Run the unchanged CML exercise locally and record each completed case."""
    import importlib.util
    import random
    spec = importlib.util.spec_from_file_location("fallkonsole", ROOT / "CML-Labs/fallkonsole.py")
    console = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(console)
    grade = console.score

    def capture(*args):
        result = grade(*args)
        record(number, all(result), "Fallkonsole")
        return result

    console.score = capture
    rng = random.SystemRandom()
    cases = list(range(4))
    rng.shuffle(cases)
    while cases:
        console.run(number, "de", rng, cases.pop())
        if not cases or input("Noch ein Fall? / Next case? [j/y] > ").lower() not in ("j", "y"):
            break
    return 0


def cards():
    index = {}
    file = ROOT / "Anki/EN/Quelle/ENCOR_v1.2_Kompendium_EN.txt"
    for line in file.read_text(encoding="utf8").splitlines():
        parts = line.split("\t")
        if len(parts) < 5 or line.startswith("#"):
            continue
        tag = re.search(r"\bziel_([\d_a-d]+)\b", parts[2])
        if tag:
            index.setdefault(tag[1].replace("_", "."), []).append(parts[:2])
    return index


def resource(path):
    if path == "due.json":
        try:
            data = json.loads((Path.home()/".encor-due.json").read_text("utf8"))
            return json.dumps(data if isinstance(data, dict) else {}).encode()
        except (OSError, ValueError):
            return b"{}"
    if path == "cards.json":
        return json.dumps(cards()).encode()
    if path == "incidents.json":
        from blind_pool import CASES
        return json.dumps(sorted(CASES)).encode()
    if path == "labs.json":
        return JOURNAL.read_bytes() if JOURNAL.exists() else b""
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT):
        return None
    rel = p.relative_to(ROOT)
    if not rel.parts:
        return None
    if rel.parts[0] in ("Trainer","Pruefungssimulation") and p.suffix in (".html",".js",".css"):
        src = p.read_bytes()
        if p.suffix == ".html":
            src = src.replace(b"<script>", b'<script src="/Trainer/profile.js"></script><script>', 1)
        return src
    if rel.parts[0] == "CML-Labs" and p.suffix == ".md":
        return p.read_bytes()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != "127.0.0.1:"+str(self.server.server_port):
            return self.send_error(403)
        path = unquote(urlsplit(self.path).path).lstrip("/") or "Trainer/campus.html"
        try:
            body = resource(path)
        except (OSError, ValueError):
            body = None
        if body is None:
            return self.send_error(404)
        self.send_response(200)
        mime = "text/plain" if path.endswith(".md") else mimetypes.guess_type(path)[0]
        self.send_header("Content-Type", (mime or "text/plain")+"; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8147), Handler) as http:
        url = "http://127.0.0.1:8147/"
        print(url, "· Zum Beenden Strg+C")
        if "--test" not in sys.argv:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
