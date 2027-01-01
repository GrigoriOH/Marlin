#!/usr/bin/env python3
"""Small OctoPrint REST API helper for the Tronxy X5SA (Marlin) project.

Reads the application key from OCTOPRINT_API_KEY or
~/.config/opencode-octoprint/api_key (must be mode 0600).
The OctoPrint URL defaults to OCTOPRINT_URL or http://tronxy.local.

Only Python's standard library is required.
"""
import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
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
    profile = options.get("printerProfilePreference") or (options.get("printerProfiles") or [{}])[0].get("id") or "_default"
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
    status, text = c.request("POST", "/api/printer/command", data={"commands": args.gcode})
    print(f"Command(s) sent: HTTP {status} {text}".rstrip())
    print("Note: OctoPrint's REST command endpoint does not return the printer's reply; "
          "use the OctoPrint terminal/web UI for M503/M851/M115 output.")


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
    p.set_defaults(func=cmd_connect)

    p = sub.add_parser("command", help="send G-code commands via /api/printer/command")
    p.add_argument("--allow-eeprom", action="store_true", help="explicitly allow M500/M502/M997 (dangerous)")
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
