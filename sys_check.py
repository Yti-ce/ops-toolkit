from pathlib import Path
import sys
import json
import argparse
import subprocess
import shutil

def check_service(name):
    res = subprocess.run(
        ["systemctl","is-active",name],
        capture_output = True,
        text = True,
        timeout = 5,
    )
    return res.returncode == 0,res.stdout.strip()


parser = argparse.ArgumentParser(description="System health checker")
parser.add_argument("--config",default="check_config.json",help="Path to config JSON")
parser.add_argument("--json",action="store_true",help="Output report as JSON")
args = parser.parse_args()

p = Path(args.config)

if not p.exists():
    print("Error:file doesn't exist")
    sys.exit(1)

text = p.read_text(encoding="utf-8")

try:
    cfg = json.loads(text)
except json.JSONDecodeError as e:
    print(f"Error:invalid JSON - {e}")
    sys.exit(1)

def check_disk(path="/"):
    usage = shutil.disk_usage(path)
    return round(usage.used / usage.total * 100, 1)

disk_usage = check_disk(path = "/")

def check_mem():
    res = subprocess.run(
        ["free","-m"],
        capture_output = True,
        text = True,
        timeout = 5,
)
    AllMem = res.stdout.splitlines()[1].split()
    return round(int(AllMem[2])/int(AllMem[1]) * 100 ,1)

mem_usage = check_mem()

svc_results = {}
alerts = []

for svc in cfg["services"]:
    ok,status = check_service(svc)
    svc_results[svc] = status
    if not ok:
        alerts.append(status)

if disk_usage >= cfg["disk_warn_percent"]:
    alerts.append(disk_usage)

if mem_usage >= cfg["mem_warn_percent"]:
    alerts.append(mem_usage)

report = {"disk_percent": disk_usage, "mem_percent": mem_usage, "services": svc_results, "alerts": alerts}

if args.json:
    print(json.dumps(report,indent=2))
else:
    print(report)

if alerts:
    sys.exit(2)
else:
    sys.exit(0)
