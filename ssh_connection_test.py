"""
SSH Connection Test — Server Monitor POC
Step 1: Validate Linux server connectivity using hostname + password via Paramiko.

Usage:
    python ssh_connection_test.py                  # uses .env config
    python ssh_connection_test.py --host 10.0.1.10 # override host inline
"""

import paramiko
import socket
import time
import logging
import argparse
import json
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
import os

load_dotenv()

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("ssh_test")


# ── Server definitions (mirrors config.yaml servers block) ────────────────────
# In POC: load from .env or pass via CLI args.
# In production: load from config.yaml via PyYAML.
SERVERS = [
    {
        "id":       "app01",
        "name":     "Application Server 1",
        "host":     os.getenv("APP01_HOST", "uat-app01.internal"),
        "port":     int(os.getenv("APP01_PORT", "22")),
        "username": os.getenv("APP01_USER", "monitor"),
        "password": os.getenv("APP01_PASS", ""),        # loaded from .env — never hardcode
    },
    {
        "id":       "app02",
        "name":     "Application Server 2",
        "host":     os.getenv("APP02_HOST", "uat-app02.internal"),
        "port":     int(os.getenv("APP02_PORT", "22")),
        "username": os.getenv("APP02_USER", "monitor"),
        "password": os.getenv("APP02_PASS", ""),
    },
    # Add app03 to app06 following the same pattern
]


# ── Core connection tester ─────────────────────────────────────────────────────
class SSHConnectionTester:
    """
    Tests SSH connectivity to a Linux server using hostname + password.
    Replaces the manual mRemote login — Step 1 of the manual process.
    """

    # Quick smoke-test commands that match what the team runs manually
    SMOKE_TEST_COMMANDS = {
        "hostname":       "hostname -f",
        "os_version":     "cat /etc/os-release | grep PRETTY_NAME | cut -d= -f2 | tr -d '\"'",
        "uptime":         "uptime -p",
        "current_user":   "whoami",
        "disk_summary":   "df -h --output=pcent,target | sort -rn | head -5",
        "memory_summary": "free -h | awk '/Mem:/{print \"Total:\",$2,\" Used:\",$3,\" Free:\",$4}'",
        "cpu_cores":      "nproc",
        "load_avg":       "cat /proc/loadavg | awk '{print \"1m:\"$1,\"5m:\"$2,\"15m:\"$3}'",
        "app_services":   "systemctl list-units --type=service --state=running | grep -v systemd | head -10",
    }

    def __init__(self, server: dict, timeout: int = 15):
        self.server  = server
        self.timeout = timeout
        self.client  = None

    # ── Phase 1: TCP reachability ──────────────────────────────────────────────
    def _check_tcp(self) -> tuple[bool, float]:
        """Check if the server port is reachable before attempting SSH."""
        start = time.time()
        try:
            sock = socket.create_connection(
                (self.server["host"], self.server["port"]),
                timeout=self.timeout
            )
            sock.close()
            latency = round((time.time() - start) * 1000, 1)
            return True, latency
        except socket.timeout:
            return False, -1
        except (socket.gaierror, ConnectionRefusedError, OSError):
            return False, -1

    # ── Phase 2: SSH authentication ───────────────────────────────────────────
    def _connect(self) -> tuple[bool, str]:
        """Authenticate via username + password (mirrors mRemote login)."""
        try:
            self.client = paramiko.SSHClient()

            # Accept host key on first connect (for POC).
            # In production: use RejectPolicy + pre-populate known_hosts.
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            self.client.connect(
                hostname=self.server["host"],
                port=self.server["port"],
                username=self.server["username"],
                password=self.server["password"],
                timeout=self.timeout,
                allow_agent=False,       # don't fall back to SSH agent
                look_for_keys=False,     # password-only for now
                banner_timeout=30,
            )
            return True, "Authentication successful"

        except paramiko.AuthenticationException:
            return False, "Authentication failed — check username / password"
        except paramiko.SSHException as e:
            return False, f"SSH negotiation error: {e}"
        except socket.timeout:
            return False, f"Connection timed out after {self.timeout}s"
        except Exception as e:
            return False, f"Unexpected error: {type(e).__name__}: {e}"

    # ── Phase 3: Run smoke-test commands ──────────────────────────────────────
    def _run_command(self, cmd: str) -> tuple[str, str, int]:
        """Execute a single remote command, return (stdout, stderr, exit_code)."""
        try:
            _, stdout, stderr = self.client.exec_command(cmd, timeout=30)
            exit_code = stdout.channel.recv_exit_status()
            return (
                stdout.read().decode("utf-8").strip(),
                stderr.read().decode("utf-8").strip(),
                exit_code,
            )
        except Exception as e:
            return "", str(e), -1

    def _run_smoke_tests(self) -> dict:
        """Run all smoke-test commands and collect results."""
        results = {}
        for label, cmd in self.SMOKE_TEST_COMMANDS.items():
            out, err, code = self._run_command(cmd)
            results[label] = {
                "output":    out if code == 0 else f"ERROR: {err}",
                "exit_code": code,
                "ok":        code == 0,
            }
        return results

    # ── Main test runner ───────────────────────────────────────────────────────
    def run(self) -> dict:
        """
        Full connection test pipeline:
          1. TCP reachability
          2. SSH authentication
          3. Smoke-test command execution
        Returns a structured result dict ready for Streamlit or JSON logging.
        """
        result = {
            "server_id":   self.server["id"],
            "server_name": self.server["name"],
            "host":        self.server["host"],
            "port":        self.server["port"],
            "username":    self.server["username"],
            "tested_at":   datetime.now().isoformat(),
            "tcp_ok":      False,
            "tcp_latency_ms": None,
            "auth_ok":     False,
            "auth_message": "",
            "smoke_tests": {},
            "overall":     "FAIL",
            "duration_ms": None,
        }

        start = time.time()
        log.info(f"{'─'*60}")
        log.info(f"Testing: {self.server['name']}  ({self.server['host']}:{self.server['port']})")

        # Phase 1 — TCP
        log.info("  [1/3] TCP reachability check ...")
        tcp_ok, latency = self._check_tcp()
        result["tcp_ok"] = tcp_ok
        result["tcp_latency_ms"] = latency

        if not tcp_ok:
            log.error(f"  [1/3] FAIL — Host unreachable or port {self.server['port']} closed")
            result["auth_message"] = "Aborted — TCP connection failed"
            result["duration_ms"]  = round((time.time() - start) * 1000)
            return result

        log.info(f"  [1/3] OK — TCP latency {latency} ms")

        # Phase 2 — SSH auth
        log.info("  [2/3] SSH authentication ...")
        auth_ok, auth_msg = self._connect()
        result["auth_ok"]      = auth_ok
        result["auth_message"] = auth_msg

        if not auth_ok:
            log.error(f"  [2/3] FAIL — {auth_msg}")
            result["duration_ms"] = round((time.time() - start) * 1000)
            return result

        log.info(f"  [2/3] OK — {auth_msg}")

        # Phase 3 — Smoke tests
        log.info("  [3/3] Running smoke-test commands ...")
        smoke = self._run_smoke_tests()
        result["smoke_tests"] = smoke
        passed = sum(1 for v in smoke.values() if v["ok"])
        total  = len(smoke)
        log.info(f"  [3/3] {passed}/{total} commands succeeded")

        for label, r in smoke.items():
            status = "✓" if r["ok"] else "✗"
            log.info(f"         {status}  {label:<20} {r['output'][:80]}")

        # Disconnect cleanly
        if self.client:
            self.client.close()

        result["overall"]     = "PASS" if auth_ok and passed == total else "PARTIAL"
        result["duration_ms"] = round((time.time() - start) * 1000)

        log.info(f"  Result: {result['overall']}  ({result['duration_ms']} ms)")
        return result


# ── Multi-server runner ────────────────────────────────────────────────────────
def test_all_servers(servers: list, single_host: Optional[dict] = None) -> list:
    """
    Test connectivity to all configured servers sequentially.
    (Parallel version using ThreadPoolExecutor comes in Step 2.)
    """
    target_servers = [single_host] if single_host else servers
    results = []

    log.info(f"\n{'═'*60}")
    log.info(f"  SSH CONNECTION TEST  —  {len(target_servers)} server(s)")
    log.info(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log.info(f"{'═'*60}\n")

    for server in target_servers:
        tester = SSHConnectionTester(server)
        results.append(tester.run())

    return results


# ── Summary report ─────────────────────────────────────────────────────────────
def print_summary(results: list):
    """Print a clean summary table of all test results."""
    log.info(f"\n{'═'*60}")
    log.info("  SUMMARY")
    log.info(f"{'═'*60}")
    log.info(f"  {'SERVER':<30} {'TCP':>5}  {'AUTH':>6}  {'CMDS':>6}  {'STATUS':>8}")
    log.info(f"  {'─'*56}")

    for r in results:
        tcp  = "OK"   if r["tcp_ok"]  else "FAIL"
        auth = "OK"   if r["auth_ok"] else "FAIL"
        cmds = f"{sum(1 for v in r['smoke_tests'].values() if v['ok'])}/{len(r['smoke_tests'])}" \
               if r["smoke_tests"] else "—"
        status = r["overall"]
        log.info(f"  {r['server_name']:<30} {tcp:>5}  {auth:>6}  {cmds:>6}  {status:>8}")

    passed = sum(1 for r in results if r["overall"] == "PASS")
    log.info(f"\n  {passed}/{len(results)} servers fully reachable")
    log.info(f"{'═'*60}\n")


# ── CLI entrypoint ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test SSH connectivity to UAT servers")
    parser.add_argument("--host",     help="Override: hostname or IP")
    parser.add_argument("--port",     help="Override: SSH port",     default="22")
    parser.add_argument("--username", help="Override: SSH username", default="")
    parser.add_argument("--password", help="Override: SSH password", default="")
    parser.add_argument("--json",     action="store_true", help="Output raw JSON results")
    args = parser.parse_args()

    # Allow a single ad-hoc server test from CLI (useful for quick debugging)
    single = None
    if args.host:
        single = {
            "id":       "cli_test",
            "name":     f"CLI test ({args.host})",
            "host":     args.host,
            "port":     int(args.port),
            "username": args.username or os.getenv("SSH_USER", "monitor"),
            "password": args.password or os.getenv("SSH_PASS", ""),
        }

    results = test_all_servers(SERVERS, single_host=single)
    print_summary(results)

    if args.json:
        print(json.dumps(results, indent=2))