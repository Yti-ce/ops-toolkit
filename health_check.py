import requests
import time
import socket
import argparse
import json
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Health checker")
    parser.add_argument("--config", default="targets.json")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()

    p = Path(args.config)
    if not p.exists():
        print(f"config file doesn't exist:{p}", file=sys.stderr)
        sys.exit(1)
    try:
        cfg = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"JSON format wrong:{e}", file=sys.stderr)
        sys.exit(1)
    timeout = cfg.get("timeout", 3)
    retries = cfg.get("retries", 3)
    results = []
    for item in cfg["targets"]:
        if item["type"] == "http":
            results.append(check_http(item["url"], timeout=timeout, retries=retries))
        elif item["type"] == "tcp":
            results.append(check_tcp(item["host"], item["port"], timeout=timeout))
    all_ok = all(r["ok"] for r in results)
    if args.json:
        print(json.dumps({"ok":all_ok, "results": results}, indent=2))
    else:
        for r in results:
            tag = "[OK]" if r["ok"] else "[ALERT]"
            print(f"{tag} {r['target']} status={r['status']} latency={r['latency_ms']}ms err={r['error']}")
    if all_ok:
        sys.exit(0)
    else:
        sys.exit(2)

def check_http(url, timeout =3, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=timeout)
            ms = round(r.elapsed.total_seconds() * 1000, 1)
            ok = 200 <= r.status_code < 400
            if r.status_code < 500:
                return {"target": url, "type": "http", "ok": ok, "status": r.status_code, "latency_ms": ms, "error": "","attempt":attempt + 1}
            else:
                last_result = {"target": url, "type": "http", "ok": ok, "status": r.status_code, "latency_ms": ms, "error": "","attempt":attempt + 1}
        except requests.RequestException as e:
            last_result = {"target": url, "type": "http", "ok": False, "status": None, "latency_ms": None, "error": str(e),"attempt":attempt + 1}
        if attempt < retries - 1:
            delay = 2 ** attempt
            print(f"[retry] {url} failed (attempt {attempt + 1}), sleeping {delay}s...", file=sys.stderr)
            time.sleep(delay)
    return last_result

def check_tcp(host,port,timeout =3):
    try:
        start = time.monotonic()
        with socket.create_connection((host,port),timeout=timeout):
            ms = round((time.monotonic() - start) * 1000, 1)
        return {"target": f"{host}:{port}", "type": "tcp", "ok": True, "status": None, "latency_ms": ms, "error": "", "attempt": 1}
    except OSError as e:
        return {"target": f"{host}:{port}", "type": "tcp", "ok": False, "status": None, "latency_ms": None, "error": str(e), "attempt": 1}

if __name__ == "__main__":
    main()
