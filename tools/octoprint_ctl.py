#!/usr/bin/env python3
"""Small OctoPrint REST API helper for the Tronxy X5SA (Marlin) project.

Reads the application key from OCTOPRINT_API_KEY or
~/.config/opencode-octoprint/api_key (must be mode 0600).
The OctoPrint URL defaults to OCTOPRINT_URL or http://tronxy.local.

Only Python's standard library is required.
"""
import argparse
import base64
import json
import mimetypes
import os
import socket
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

DEFAULT_URL = "http://tronxy.local"
DEFAULT_KEY_FILE = Path.home() / ".config" / "opencode-octoprint" / "api_key"
BLOCKED_GCODE = ("M500", "M502", "M997")


def add_base_parser(p):
    p.add_argument("--url", default=os.environ.get("OCTOPRINT_URL", DEFAULT_URL))
    p.add_argument("--key-file", default=str(DEFAULT_KEY_FILE))


def load_key(args):
    key = os.environ.get("OCTOPRINT_API_KEY", "").strip()
    if not key:
        try:
            key = Path(os.path.expanduser(args.key_file)).read_text().strip()
        except OSError as e:
            sys.exit(f"Cannot read API key: {e}")
    if not key:
        sys.exit("Empty OctoPrint API key")
    return key


class Client:
    def __init__(self, base, key):
        self.base = base.rstrip("/")
        self.key = key

    def request(self, method, path, data=None, headers=None, timeout=30, raw=False, return_headers=False):
        url = path if path.startswith(("http://", "https://")) else self.base + path
        hdr = {"X-Api-Key": self.key, "Accept": "application/json"}
        if headers:
            hdr.update(headers)
        body = None
        if data is not None:
            if raw:
                body = data
            else:
                body = json.dumps(data).encode()
                hdr["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, headers=hdr, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode(errors="replace")
                if return_headers:
                    return resp.status, text, dict(resp.headers)
                return resp.status, text
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            raise RuntimeError(f"HTTP {e.code} for {method} {path}: {text[:1000]}")

    def json(self, method, path, data=None, timeout=30):
        _, text = self.request(method, path, data=data, timeout=timeout)
        return json.loads(text) if text.strip() else None

    def psu_state(self):
        return self.json("GET", "/api/plugin/psucontrol")

    def printer(self):
        return self.json("GET", "/api/printer")

    def job(self):
        return self.json("GET", "/api/job")

    def version(self):
        return self.json("GET", "/api/version")

    def connection(self):
        return self.json("GET", "/api/connection")

    def profiles(self):
        return self.json("GET", "/api/printerprofiles")

    def login_passive(self):
        return self.json("POST", "/api/login", data={"passive": True})

    def upload(self, path, select=False, print_flag=False):
        path = Path(path)
        boundary = "----opencode" + uuid.uuid4().hex
        ctype = mimetypes.guess_type(path.name)[0] or "text/x-gcode"
        parts = []
        for name, value in (("select", "true" if select else "false"), ("print", "true" if print_flag else "false")):
            parts.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
            )
        parts.append(
            (
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
                f"Content-Type: {ctype}\r\n\r\n"
            ).encode()
            + path.read_bytes()
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode())
        body = b"".join(parts)
        status, text = self.request(
            "POST",
            "/api/files/local",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            raw=True,
            timeout=120,
        )
        return status, json.loads(text) if text.strip() else None


class MinimalWebSocket:
    """Tiny RFC6455 client for OctoPrint's /sockjs/websocket raw JSON endpoint."""

    def __init__(self, host, port, path="/sockjs/websocket"):
        self.sock = socket.create_connection((host, port), timeout=5)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        head = b""
        while not head.endswith(b"\r\n\r\n"):
            ch = self.sock.recv(1)
            if not ch:
                raise RuntimeError("WebSocket handshake failed: connection closed")
            head += ch
        first = head.split(b"\r\n", 1)[0]
        if b" 101 " not in first:
            raise RuntimeError(f"WebSocket handshake failed: {first.decode(errors='replace')}")
        self.sock.settimeout(0.2)

    def _send_frame(self, opcode, payload: bytes):
        mask = os.urandom(4)
        n = len(payload)
        header = bytearray([0x80 | opcode])
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header += struct.pack("!H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack("!Q", n)
        header += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def send_json(self, obj):
        self._send_frame(0x1, json.dumps(obj).encode())

    def _recv_exact(self, n):
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise EOFError("WebSocket closed")
            data += chunk
        return data

    def recv_json(self, timeout=0.2):
        """Return parsed JSON message or None on timeout/heartbeat."""
        self.sock.settimeout(timeout)
        try:
            b1, b2 = self._recv_exact(2)
        except socket.timeout:
            return None
        opcode = b1 & 0x0F
        masked = b2 & 0x80
        length = b2 & 0x7F
        if length == 126:
            length = struct.unpack("!H", self._recv_exact(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", self._recv_exact(8))[0]
        mask = self._recv_exact(4) if masked else None
        payload = self._recv_exact(length) if length else b""
        if mask:
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        if opcode == 0x9:  # ping
            self._send_frame(0xA, payload)
            return None
        if opcode == 0x8:  # close
            raise EOFError("WebSocket closed")
        if opcode != 0x1:
            return None
        text = payload.decode(errors="replace")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return None

    def close(self):
        try:
            self._send_frame(0x8, b"")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


def capture_command_output(c, gcode_list, timeout):
    """Send G-code via OctoPrint and capture serial log lines from the push socket."""
    login = c.login_passive()
    session = login.get("session")
    user = login.get("name")
    if not session:
        raise RuntimeError("Passive login did not return a session")
    u = urllib.parse.urlparse(c.base)
    host = u.hostname or "localhost"
    port = u.port or (443 if u.scheme == "https" else 80)
    ws = MinimalWebSocket(host, port)
    try:
        # Wait for the initial connected message, then authenticate.
        for _ in range(25):
            msg = ws.recv_json(timeout=0.2)
            if msg and "connected" in msg:
                break
        ws.send_json({"auth": f"{user}:{session}"})
        ws.send_json({"subscribe": {"state": {"logs": True, "messages": True}, "events": False, "plugins": False}})
        # Drain any initial history/log lines before sending the command.
        end_drain = time.time() + 0.4
        while time.time() < end_drain:
            ws.recv_json(timeout=0.1)
        status, text = c.request("POST", "/api/printer/command", data={"commands": gcode_list})
        print(f"Command(s) sent: HTTP {status} {text}".rstrip())
        end = time.time() + timeout
        while time.time() < end:
            msg = ws.recv_json(timeout=0.2)
            if not msg:
                continue
            for typ, payload in msg.items():
                if typ in ("current", "history") and isinstance(payload, dict):
                    for line in payload.get("logs") or []:
                        print(line, flush=True)
    finally:
        ws.close()


def cmd_status(c, args):
    conn_data = c.connection()
    conn = conn_data.get("current") or {}
    out = {
        "version": c.version(),
        "connection": conn,
        "job": c.job(),
        "psu": c.psu_state(),
    }
    try:
        out["printer"] = c.printer()
    except RuntimeError as e:
        out["printer"] = {"error": str(e)}
    if args.json:
        print(json.dumps(out, indent=2))
        return
    ver = out["version"].get("text", "?")
    pr = out["printer"]
    job = out["job"]
    jp = job.get("progress", {})
    print(f"OctoPrint: {ver}")
    print(f"Connection: {conn.get('state')} {conn.get('port')} @ {conn.get('baudrate')}")
    print(f"PSU: {'ON' if out['psu'].get('isPSUOn') else 'OFF'}")
    if "error" in pr:
        print(f"Printer: not available ({' '.join(pr['error'].split())[:200]})")
    else:
        st = pr.get("state", {})
        temps = pr.get("temperature", {})
        tool = temps.get("tool0", {})
        bed = temps.get("bed", {})
        print(f"Printer: {st.get('text')} error={st.get('error')!r} flags.error={st.get('flags', {}).get('error')}")
        print(f"Temperature: tool0 {tool.get('actual')} / {tool.get('target')} C, bed {bed.get('actual')} / {bed.get('target')} C")
    print(f"Job: {job.get('state')} error={job.get('error')!r} completion={jp.get('completion')} printTime={jp.get('printTime')} left={jp.get('printTimeLeft')}")


def cmd_psu(c, args):
    if args.action == "status":
        print(json.dumps(c.psu_state()))
        return
    cmd = {"on": "turnPSUOn", "off": "turnPSUOff"}[args.action]
    status, text = c.request("POST", "/api/plugin/psucontrol", data={"command": cmd})
    print(f"PSU {args.action}: HTTP {status} {text}".rstrip())
    print(json.dumps(c.psu_state()))


def cmd_profile(c, args):
    data = c.profiles()
    for pid, p in (data.get("profiles") or {}).items():
        vol = p.get("volume") or {}
        marks = []
        if p.get("current"):
            marks.append("current")
        if p.get("default"):
            marks.append("default")
        print(
            f"{pid}: {p.get('name')} / {p.get('model')} — "
            f"{vol.get('width')}x{vol.get('depth')}x{vol.get('height')} mm, "
            f"origin={vol.get('origin')}, heatedBed={p.get('heatedBed')} "
            f"[{', '.join(marks)}]"
        )


def cmd_files(c, args):
    data = c.json("GET", "/api/files/local")
    if args.json:
        print(json.dumps(data, indent=2))
        return
    for f in data.get("files", []):
        print(f"{f.get('name')}\t{f.get('size')} bytes\t{f.get('date')}")
    print(f"Free: {data.get('free')} / {data.get('total')} bytes")


def cmd_upload(c, args):
    status, data = c.upload(args.file, select=args.select, print_flag=False)
    print(f"Upload HTTP {status}: {json.dumps(data)}")
    if args.print:
        c.request("POST", "/api/job", data={"command": "start"})
        print("Print started: POST /api/job start")


def cmd_job(c, args):
    commands = {"start": "start", "pause": "pause", "resume": "resume", "cancel": "cancel"}
    cmd = commands[args.action]
    status, text = c.request("POST", "/api/job", data={"command": cmd})
    print(f"Job {cmd}: HTTP {status} {text}".rstrip())


def cmd_connect(c, args):
    if args.action == "disconnect":
        status, text = c.request("POST", "/api/connection", data={"command": "disconnect"})
        print(f"Disconnect: HTTP {status} {text}".rstrip())
        return
    data = c.connection()
    options = data.get("options") or {}
    port = args.port or (options.get("ports") or [None])[0]
    baud = args.baud or options.get("baudratePreference") or 115200
    profile = args.profile or options.get("printerProfilePreference") or (options.get("printerProfiles") or [{}])[0].get("id") or "_default"
    if not port:
        sys.exit("No serial port available in OctoPrint connection options")
    payload = {"command": "connect", "port": port, "baudrate": baud, "printerProfile": profile}
    status, text = c.request("POST", "/api/connection", data=payload)
    print(f"Connect ({port} @ {baud}, profile {profile}): HTTP {status} {text}".rstrip())


def cmd_command(c, args):
    for cmd in args.gcode:
        first = cmd.strip().split(None, 1)[0].upper() if cmd.strip() else ""
        if first in BLOCKED_GCODE or first.startswith(("M997", "M500", "M502")):
            if not args.allow_eeprom:
                sys.exit(
                    f"Refusing {cmd!r}: EEPROM write/reset or bootloader command is blocked "
                    "unless --allow-eeprom is given with explicit user approval."
                )
    if args.capture:
        capture_command_output(c, args.gcode, args.capture_timeout)
    else:
        status, text = c.request("POST", "/api/printer/command", data={"commands": args.gcode})
        print(f"Command(s) sent: HTTP {status} {text}".rstrip())
        print("Note: OctoPrint's REST command endpoint does not return the printer's reply; "
              "use --capture to print the serial log lines from the push socket.")


def cmd_monitor(c, args):
    t0 = time.time()
    seen_printing = False
    while True:
        job = c.job()
        printer = c.printer()
        psu = c.psu_state()
        state = job.get("state")
        progress = job.get("progress") or {}
        temps = printer.get("temperature") or {}
        st = printer.get("state") or {}
        flags = st.get("flags") or {}
        error = st.get("error") or job.get("error")
        el = time.time() - t0
        if state in ("Printing", "Pausing", "Paused", "Resuming"):
            seen_printing = True
        tool = temps.get("tool0", {})
        bed = temps.get("bed", {})
        print(
            f"[{el:6.1f}s] {state} comp={progress.get('completion')} "
            f"left={progress.get('printTimeLeft')} T={tool.get('actual')}/{tool.get('target')} "
            f"B={bed.get('actual')}/{bed.get('target')} PSU={psu.get('isPSUOn')} err={error!r}",
            flush=True,
        )
        if flags.get("error") or flags.get("closedOrError") or error:
            print("PRINT ERROR DETECTED", flush=True)
            sys.exit(2)
        if seen_printing and state not in ("Printing", "Pausing", "Paused", "Resuming"):
            print(f"PRINT ENDED state={state}", flush=True)
            sys.exit(0 if state == "Operational" else 1)
        if el > args.timeout:
            print("Monitor timeout", flush=True)
            sys.exit(3)
        time.sleep(args.interval)


def main():
    parser = argparse.ArgumentParser(description="OctoPrint REST helper for Tronxy X5SA")
    add_base_parser(parser)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status", help="show OctoPrint/printer/job/PSU status")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("psu", help="PSU Control on/off/status")
    p.add_argument("action", choices=["on", "off", "status"])
    p.set_defaults(func=cmd_psu)

    p = sub.add_parser("files", help="list local OctoPrint files")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_files)

    p = sub.add_parser("profile", help="list OctoPrint printer profiles")
    p.set_defaults(func=cmd_profile)

    p = sub.add_parser("upload", help="upload a G-code file")
    p.add_argument("file")
    p.add_argument("--select", action="store_true")
    p.add_argument("--print", dest="print", action="store_true", help="start printing after upload")
    p.set_defaults(func=cmd_upload)

    p = sub.add_parser("job", help="job control")
    p.add_argument("action", choices=["start", "pause", "resume", "cancel"])
    p.set_defaults(func=cmd_job)

    p = sub.add_parser("connection", help="connect/disconnect the printer serial connection")
    p.add_argument("action", choices=["connect", "disconnect"])
    p.add_argument("--port", default=None)
    p.add_argument("--baud", type=int, default=None)
    p.add_argument("--profile", default=None, help="OctoPrint printer profile id (e.g. tronxy_x5sa)")
    p.set_defaults(func=cmd_connect)

    p = sub.add_parser("command", help="send G-code commands via /api/printer/command")
    p.add_argument("--allow-eeprom", action="store_true", help="explicitly allow M500/M502/M997 (dangerous)")
    p.add_argument("--capture", action="store_true", help="also print serial reply lines from the WebSocket")
    p.add_argument("--capture-timeout", type=float, default=3.0, help="seconds to capture replies (default 3)")
    p.add_argument("gcode", nargs="+")
    p.set_defaults(func=cmd_command)

    p = sub.add_parser("monitor", help="monitor the current print job")
    p.add_argument("--interval", type=float, default=10.0)
    p.add_argument("--timeout", type=float, default=2400.0)
    p.set_defaults(func=cmd_monitor)

    args = parser.parse_args()
    client = Client(args.url, load_key(args))
    try:
        args.func(client, args)
    except RuntimeError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
