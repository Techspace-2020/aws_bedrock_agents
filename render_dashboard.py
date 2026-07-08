"""
render_dashboard.py
Renders the Jinja2 dashboard template with server metrics.

Run:
    python render_dashboard.py              # writes output/dashboard.html
    python render_dashboard.py --serve      # also opens browser at localhost:8000
    python render_dashboard.py --watch      # re-renders every 10 min (POC mode)
"""

import os, sys, json, time, argparse, threading, http.server
import webbrowser
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape

# Add parent to path so mock_data imports cleanly
sys.path.insert(0, str(Path(__file__).parent))
from mock_data import get_all_servers, get_summary

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent
TMPL_DIR  = BASE_DIR
TEMPLATE_NAME = "server_dashboard.html"
OUT_DIR   = BASE_DIR / "output"
OUT_FILE  = OUT_DIR  / "dashboard.html"


# ── Jinja2 env ─────────────────────────────────────────────────────────────────
def make_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TMPL_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    # Custom filter: pretty-print JSON inside template if needed
    env.filters["tojson"] = lambda v: json.dumps(v)
    return env


# ── Renderer ────────────────────────────────────────────────────────────────────
def render(verbose=True) -> Path:
    """
    Pull live metrics (or mock data for POC), inject into Jinja2 template,
    write the resulting HTML to output/dashboard.html.
    """
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    servers = get_all_servers()   # swap for real DB query in production
    summary = get_summary(servers)

    env      = make_env()
    template = env.get_template(TEMPLATE_NAME)
    html     = template.render(servers=servers, summary=summary)

    OUT_FILE.write_text(html, encoding="utf-8")

    if verbose:
        print(f"[{datetime.now().strftime('%H:%M:%S')}]  Rendered → {OUT_FILE}")
        crit = sum(1 for s in servers if s["severity"] == "critical")
        warn = sum(1 for s in servers if s["severity"] == "warn")
        print(f"            Critical: {crit}  Warning: {warn}  Healthy: {len(servers)-crit-warn}")

    return OUT_FILE


# ── Simple HTTP server (dev only) ───────────────────────────────────────────────
def serve(port=8001):
    os.chdir(OUT_DIR)

    class SilentHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_): pass  # suppress access logs

    httpd = http.server.HTTPServer(("", port), SilentHandler)
    print(f"\n  Dashboard live →  http://localhost:{port}/dashboard.html")
    print(f"  Press Ctrl+C to stop.\n")
    httpd.serve_forever()


# ── Watch loop ──────────────────────────────────────────────────────────────────
def watch(interval_minutes=10):
    """Re-render on the same cadence as the metric collector (10 min for POC)."""
    print(f"  Watch mode — re-rendering every {interval_minutes} min")
    while True:
        render()
        time.sleep(interval_minutes * 60)


# ── CLI ─────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Jinja2 server-monitor dashboard")
    parser.add_argument("--serve", action="store_true", help="Serve output on localhost:8001")
    parser.add_argument("--watch", action="store_true", help="Re-render every 10 min")
    parser.add_argument("--port",  type=int, default=8001, help="Port for HTTP server (default: 8001)")
    args = parser.parse_args()

    # Always render once first
    out = render()

    if args.serve:
        # Optionally open browser
        url = f"http://localhost:{args.port}/dashboard.html"
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

        if args.watch:
            # Background thread re-renders while HTTP server runs
            threading.Thread(target=watch, daemon=True).start()

        serve(port=args.port)

    elif args.watch:
        watch()
    else:
        print(f"\n  Open:  {OUT_FILE.resolve()}\n")
        print("  Tip:   run with --serve to open in browser automatically")
        print("         run with --serve --watch to keep auto-refreshing\n")