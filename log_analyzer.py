import re
from pathlib import Path
from collections import Counter
import json
import argparse
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

def main():
    parser = argparse.ArgumentParser(description="Analyze Nginx access log")
    parser.add_argument("logfile",help="Path to log file")
    args = parser.parse_args()

    ALLOWED_DIRS = [Path("/var/log/nginx").resolve(), Path.cwd().resolve()]
    p = Path(args.logfile).resolve()

    if not any(p.is_relative_to(d) for d in ALLOWED_DIRS):
        logging.error("Blocked: %s is outside allowed dirs", p)
        sys.exit(1)
    if not p.is_file():
        logging.error("File is not found: %s", p)
        sys.exit(1)
    logging.info("Analyzing %s", p)
    report = analyze_log(p)
    print(json.dumps(report, indent=2))

LOG_PATTERN = re.compile(r'(?P<ip>\d+\.\d+\.\d+\.\d+).*"(?P<method>\w+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d{3})')

def parse_line(line):
    m = LOG_PATTERN.search(line)
    if not m:
        return None
    else:
        return {"ip": m.group("ip"), "method": m.group("method"), "path": m.group("path"), "status": int(m.group("status"))}

def analyze_log(file_path):
    total = 0
    skipped = 0
    err_5x = 0
    ip_counts = Counter()
    err_paths = Counter()

    with file_path.open() as f:
        for line in f:
            res = parse_line(line)
            if not res:
                skipped += 1
            else:
                total += 1
                ip_counts[res["ip"]] += 1
                if res["status"] >= 500:
                    err_5x += 1
                    err_paths[res["path"]] += 1
    rate_5xx = round(err_5x / total * 100, 2) if total > 0 else 0.0
    return {"total":total, "skipped":skipped, "err_5xx":err_5x, "rate_5xx_pct":rate_5xx, "top_ips":ip_counts.most_common(3), "top_5xx_paths":err_paths.most_common(3)}

if __name__ == "__main__":
    main()
