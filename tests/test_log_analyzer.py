from log_analyzer import parse_line,analyze_log
import subprocess
import sys

def test_parse_valid_line():
    line = '192.168.1.10 - - [18/Dec/2026:10:00:01 +0800] "GET /api/users HTTP/1.1" 200 123'
    res = parse_line(line)

    assert res =={
        "ip":"192.168.1.10",
        "method":"GET",
        "path":"/api/users",
        "status":200,
    }

def test_parse_invalid_line():
    res = parse_line("not a valid nginx line")
    assert res is None

def test_analyze_log_counts(tmp_path):
    f = tmp_path / "access.log"
    f.write_text(
        '10.0.0.1 - - [18/Dec/2026:10:00:01 +0800] "GET /ok HTTP/1.1" 200 10\n'
        '10.0.0.2 - - [18/Dec/2026:10:00:02 +0800] "GET /pay HTTP/1.1" 502 10\n'
        'broken line here\n'
    )
    report = analyze_log(f)
    assert report["total"] == 2
    assert report["skipped"] == 1
    assert report["err_5xx"] == 1
    assert report["rate_5xx_pct"] == 50.0

def test_analyze_log_empty_file(tmp_path):
    f = tmp_path / "empty.log"
    f.write_text("")
    report = analyze_log(f)
    assert report["total"] == 0
    assert report["rate_5xx_pct"] == 0

def test_block_path_traversal():
    result = subprocess.run(
        [sys.executable, "log_analyzer.py", "../../etc/passwd"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "Blocked" in result.stderr

def test_parse_499_status():
    line = '1.1.1.1 - - [18/Dec/2026:10:00:01 +0800] "GET /a HTTP/1.1" 499 10'
    res = parse_line(line)
    assert res["status"] == 499
