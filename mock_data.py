"""
mock_data.py — Simulated server metrics for POC dashboard.
In production: replace get_all_servers() with real SQLite queries
from the metric collector and Bedrock AI analysis results.
"""

from datetime import datetime, timedelta
import random, math

# ── Deterministic "live" metrics (seeded to look realistic) ──────────────────

def _spark(base, length=24, noise=8, spike_at=None):
    """Generate a sparkline history list."""
    pts = []
    for i in range(length):
        v = base + math.sin(i * 0.4) * noise * 0.5 + random.uniform(-noise * 0.3, noise * 0.3)
        if spike_at and i == spike_at:
            v = min(99, v + random.randint(20, 35))
        pts.append(round(max(0, min(99, v)), 1))
    return pts

def _ts_labels(n=24):
    now = datetime.now()
    return [(now - timedelta(hours=n - i)).strftime("%H:%M") for i in range(n)]

def get_all_servers():
    labels = _ts_labels(24)
    return [
        {
            "id":          "app01",
            "name":        "Payment Gateway",
            "host":        "uat-app01.internal",
            "env":         "UAT",
            "severity":    "critical",
            "app_status":  "DEGRADED",
            "uptime":      "12d 4h 31m",
            "last_check":  "2 min ago",
            "cpu":         94,
            "mem":         78,
            "disk":        55,
            "net":         42,
            "cpu_spark":   _spark(60, spike_at=20),
            "mem_spark":   _spark(70),
            "disk_spark":  _spark(50),
            "labels":      labels,
            "ai": {
                "severity":    "critical",
                "root_cause":  "Runaway Java process PID 18042 consuming 67% CPU. Pattern matches Nov 14 connection pool leak incident.",
                "confidence":  92,
                "auto_fixable": True,
                "action_taken": "Killed PID 18042 · restarted payment-service · heap dump saved",
                "action_key":  "kill_process",
                "escalate":    True,
            },
            "logs": [
                {"time": "09:14", "level": "AUTO",  "msg": "Killed PID 18042 (java) — 67% CPU consumed"},
                {"time": "09:14", "level": "AUTO",  "msg": "Restarted payment-service.service"},
                {"time": "09:12", "level": "ALERT", "msg": "CPU crossed 90% threshold — Slack alert sent"},
                {"time": "09:08", "level": "WARN",  "msg": "CPU trending up: 72% → 88% in 8 min"},
                {"time": "08:50", "level": "INFO",  "msg": "Scheduled health check passed"},
            ],
        },
        {
            "id":          "app02",
            "name":        "User Auth Service",
            "host":        "uat-app02.internal",
            "env":         "UAT",
            "severity":    "warn",
            "app_status":  "RUNNING",
            "uptime":      "8d 17h 02m",
            "last_check":  "2 min ago",
            "cpu":         61,
            "mem":         82,
            "disk":        87,
            "net":         18,
            "cpu_spark":   _spark(55),
            "mem_spark":   _spark(78),
            "disk_spark":  _spark(80, spike_at=18),
            "labels":      labels,
            "ai": {
                "severity":    "warn",
                "root_cause":  "Disk /var at 87% — projected to hit 95% in ~4 hrs at current log growth rate (2.3 GB/day).",
                "confidence":  88,
                "auto_fixable": True,
                "action_taken": "Compressed rotated logs — freed 4.2 GB · disk now at 68%",
                "action_key":  "disk_cleanup",
                "escalate":    False,
            },
            "logs": [
                {"time": "09:10", "level": "AUTO",  "msg": "Compressed /var/log/auth/*.gz.1 — freed 4.2 GB"},
                {"time": "09:05", "level": "WARN",  "msg": "Disk /var at 87% — approaching threshold"},
                {"time": "08:50", "level": "INFO",  "msg": "Memory at 82% — within acceptable range"},
                {"time": "08:00", "level": "INFO",  "msg": "Scheduled health check passed"},
            ],
        },
        {
            "id":          "app03",
            "name":        "Reporting Engine",
            "host":        "uat-app03.internal",
            "env":         "UAT",
            "severity":    "ok",
            "app_status":  "RUNNING",
            "uptime":      "21d 3h 14m",
            "last_check":  "2 min ago",
            "cpu":         34,
            "mem":         51,
            "disk":        42,
            "net":         28,
            "cpu_spark":   _spark(30),
            "mem_spark":   _spark(48),
            "disk_spark":  _spark(40),
            "labels":      labels,
            "ai": {
                "severity":    "ok",
                "root_cause":  "All metrics within normal baselines. Nightly batch ran at 02:00, completed in 18 min — 14% faster than last week.",
                "confidence":  97,
                "auto_fixable": False,
                "action_taken": None,
                "action_key":  None,
                "escalate":    False,
            },
            "logs": [
                {"time": "02:18", "level": "INFO", "msg": "Nightly batch completed — 18 min (avg 21 min)"},
                {"time": "02:00", "level": "INFO", "msg": "Nightly batch started"},
                {"time": "00:00", "level": "INFO", "msg": "Scheduled health check passed"},
            ],
        },
        {
            "id":          "app04",
            "name":        "Inventory API",
            "host":        "uat-app04.internal",
            "env":         "UAT",
            "severity":    "ok",
            "app_status":  "RUNNING",
            "uptime":      "5d 9h 47m",
            "last_check":  "2 min ago",
            "cpu":         22,
            "mem":         44,
            "disk":        31,
            "net":         15,
            "cpu_spark":   _spark(20),
            "mem_spark":   _spark(42),
            "disk_spark":  _spark(29),
            "labels":      labels,
            "ai": {
                "severity":    "ok",
                "root_cause":  "Stable. Network throughput 12% above 3-day average — correlates with expected morning traffic ramp.",
                "confidence":  95,
                "auto_fixable": False,
                "action_taken": None,
                "action_key":  None,
                "escalate":    False,
            },
            "logs": [
                {"time": "09:00", "level": "INFO", "msg": "Health check passed — all endpoints responding"},
                {"time": "08:30", "level": "INFO", "msg": "Traffic ramp detected — within normal bounds"},
            ],
        },
        {
            "id":          "app05",
            "name":        "Notification Service",
            "host":        "uat-app05.internal",
            "env":         "UAT",
            "severity":    "ok",
            "app_status":  "RUNNING",
            "uptime":      "14d 22h 05m",
            "last_check":  "2 min ago",
            "cpu":         18,
            "mem":         39,
            "disk":        28,
            "net":         55,
            "cpu_spark":   _spark(17),
            "mem_spark":   _spark(37),
            "disk_spark":  _spark(27),
            "labels":      labels,
            "ai": {
                "severity":    "ok",
                "root_cause":  "All clear. Email queue depth 0. SMS queue 12 items processing normally. Uptime 99.97% this week.",
                "confidence":  99,
                "auto_fixable": False,
                "action_taken": None,
                "action_key":  None,
                "escalate":    False,
            },
            "logs": [
                {"time": "09:00", "level": "INFO", "msg": "Health check passed — queue depth 12"},
                {"time": "06:00", "level": "INFO", "msg": "Daily queue flush completed"},
            ],
        },
        {
            "id":          "app06",
            "name":        "Data Pipeline",
            "host":        "uat-app06.internal",
            "env":         "UAT",
            "severity":    "ok",
            "app_status":  "RUNNING",
            "uptime":      "3d 6h 18m",
            "last_check":  "2 min ago",
            "cpu":         45,
            "mem":         62,
            "disk":        58,
            "net":         72,
            "cpu_spark":   _spark(42),
            "mem_spark":   _spark(59),
            "disk_spark":  _spark(55),
            "labels":      labels,
            "ai": {
                "severity":    "ok",
                "root_cause":  "Pipeline throughput 1.2M records/hr — 8% above SLA minimum. Network elevated at 72% reflecting large ingestion job.",
                "confidence":  94,
                "auto_fixable": False,
                "action_taken": None,
                "action_key":  None,
                "escalate":    False,
            },
            "logs": [
                {"time": "09:10", "level": "INFO", "msg": "Throughput 1.2M rec/hr — above SLA floor"},
                {"time": "08:00", "level": "INFO", "msg": "Large ingestion job started (est. 4 hr)"},
            ],
        },
    ]

def get_summary(servers):
    return {
        "total":        len(servers),
        "critical":     sum(1 for s in servers if s["severity"] == "critical"),
        "warning":      sum(1 for s in servers if s["severity"] == "warn"),
        "healthy":      sum(1 for s in servers if s["severity"] == "ok"),
        "autofixes":    7,
        "hours_saved":  3.8,
        "alerts_sent":  2,
        "next_check":   "7 min 43 sec",
        "last_run":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }