# ops-toolkit

Lightweight, read-only Linux & SRE CLI toolkit built with Python for automated host inspection, service health probing, and Nginx log diagnostics.
轻量级只读 Linux/SRE 运维工具集，支持主机巡检、HTTP/TCP 探活与 Nginx 日志 5xx 排错，全部支持纯净 JSON 输出与标准化退出码。

## 1. Tools & Toil Eliminated（工具清单）

| Tool | Purpose | Key Features |
|---|---|---|
| `sys_check.py` | 主机资源与服务巡检 | 磁盘/内存阈值告警、`systemctl` 服务状态检查、`--json` 输出 |
| `health_check.py` | HTTP/TCP 批量探活 | `timeout` 防卡死、4xx 不重试、5xx/超时指数退避重试、延迟统计 |
| `log_analyzer.py` | Nginx 日志 5xx 分析 | 正则提取、5xx 占比与 Top IP/错误路径统计、只读目录白名单 |

**Standardized Exit Codes**：`0` = Healthy / OK，`1` = Config/Input/Security Error，`2` = Alert Triggered.

## 2. Safety & Engineering Guardrails（安全红线与工程设计）

- **Read-Only by Design**：全工具仅做只读采集，零修改/删除操作。
- **Path Traversal Protection**：`log_analyzer.py` 使用 `Path.resolve()` + `is_relative_to()` 白名单校验，拦截 `../../etc/passwd` 类越权访问。
- **No Shell Injection**：系统命令全部使用 `subprocess.run([...])` 列表传参，禁用 `shell=True`。
- **Clean stdout / stderr Separation**：过程与错误日志通过 `logging` 输出到 `stderr`，保证 `stdout` 为纯净 JSON，可直接对接管道（如 `| jq .`）。

## 3. Quick Start（快速开始）

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

    python sys_check.py --config check_config.json --json
    python health_check.py --config targets.json --json
    python log_analyzer.py sample.log

## 4. Verification（自动化测试）

    python -m pytest -v

- 6 unit & CLI integration tests covering valid/invalid log parsing, empty-file zero-division guard (`tmp_path`), 499 boundary check, and `../` path-traversal rejection (`returncode == 1`).
