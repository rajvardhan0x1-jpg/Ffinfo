import json
import time
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import requests

UPSTREAM_URL = "https://info.killersharmabot.online/player-info"
CACHE_TTL_SECONDS = 60
_CACHE = {}

HEADERS_LIST = [
    {
        "User-Agent": "Mozilla/5.0 (Linux; Android 12; V2204) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    },
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    },
]


class handler(BaseHTTPRequestHandler):
    def _set_cors_headers(self, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def _send_json(self, status_code, payload):
        self._set_cors_headers(status_code)
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._set_cors_headers(204)

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        uid = (params.get("uid", [""])[0] or "").strip()

        if not uid or not uid.isdigit() or not (4 <= len(uid) <= 15):
            self._send_json(400, {
                "ok": False,
                "error": "Invalid or missing UID. Pass ?uid=YOUR_UID"
            })
            return

        now = time.time()
        cached = _CACHE.get(uid)
        if cached and (now - cached["ts"] < CACHE_TTL_SECONDS):
            self._send_json(200, {
                "ok": True,
                "cached": True,
                "uid": uid,
                "data": cached["data"]
            })
            return

        last_status = 502
        last_error = "Upstream request failed"

        for hdr in HEADERS_LIST:
            try:
                resp = requests.get(
                    UPSTREAM_URL,
                    params={"uid": uid},
                    headers=hdr,
                    timeout=15
                )
                last_status = resp.status_code

                if resp.status_code == 200:
                    data = resp.json()
                    _CACHE[uid] = {"ts": now, "data": data}
                    self._send_json(200, {
                        "ok": True,
                        "cached": False,
                        "uid": uid,
                        "data": data
                    })
                    return

                last_error = resp.text[:250] if resp.text else f"HTTP {resp.status_code}"
                if resp.status_code != 403:
                    break

            except requests.Timeout:
                last_status = 504
                last_error = "Upstream API timeout"
            except requests.RequestException as e:
                last_status = 502
                last_error = f"Network error: {str(e)}"
            except ValueError:
                last_status = 502
                last_error = "Invalid JSON received from upstream API"

        self._send_json(last_status, {
            "ok": False,
            "uid": uid,
            "status": last_status,
            "error": "Upstream API returned 403 Forbidden" if last_status == 403 else last_error
        })
