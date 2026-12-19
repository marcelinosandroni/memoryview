#!/usr/bin/env python3
"""MemoryView local agent — expõe o snapshot de memória da máquina que roda:
   GET http://127.0.0.1:8765/snapshot  (JSON, CORS liberado)
   GET http://127.0.0.1:8765/health
Sem dependências externas. Funciona em macOS, Linux e Windows."""
import http.server, json, os, platform, re, socket, subprocess, sys, time

PORT = int(os.environ.get("MEMORYVIEW_PORT", "8765"))
ORIGINS = {
    "https://memoryview.vercel.app",
    "https://memoryview.marcelinosandroni.com",
    "https://memoryview.dev.marcelinosandroni.com",
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:8000", "http://127.0.0.1:8000",
}
HOSTNAME = socket.gethostname()
SYSTEM = platform.system()


def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def processes():
    """[(name, rss_kb)]"""
    out = []
    if SYSTEM == "Windows":
        raw = sh('powershell -NoProfile -Command "Get-Process | ForEach-Object { $_.ProcessName + \'|\' + [int64]$_.WorkingSet64 }"')
        for line in raw.splitlines():
            if "|" in line:
                name, mem = line.rsplit("|", 1)
                try:
                    out.append((name + ".exe", int(mem) // 1024))
                except ValueError:
                    pass
    else:
        raw = sh("ps -eo pid,rss,comm")
        for line in raw.splitlines()[1:]:
            m = re.match(r"\s*\d+\s+(\d+)\s+(.*)$", line)
            if m:
                comm = m.group(2).strip()
                am = re.search(r"([^/]+\.app)(?:/|$)", comm)
                name = am.group(1)[:-4] if am else os.path.basename(comm)
                out.append((name, int(m.group(1))))
    return out


def memory_totals():
    """(total_gb, used_gb, unused_gb, swap_total_mb, swap_used_mb, compressor_mb, wired_mb)"""
    if SYSTEM == "Darwin":
        total = int(sh("sysctl -n hw.memsize") or 0) / 1024**3
        pm = sh("top -l 1 -n 0 | grep PhysMem")
        used = re.search(r"(\d+)G used", pm)
        unused = re.search(r"(\d+)M unused", pm)
        wired = re.search(r"(\d+)M wired", pm)
        comp = re.search(r"(\d+)M compressor", pm)
        sw = re.search(r"total = ([\d.]+)M\s+used = ([\d.]+)M", sh("sysctl -n vm.swapusage"))
        return (round(total, 1), int(used.group(1)) if used else 0,
                round(int(unused.group(1)) / 1024, 1) if unused else 0,
                float(sw.group(1)) if sw else 0, float(sw.group(2)) if sw else 0,
                int(comp.group(1)) if comp else 0, int(wired.group(1)) if wired else 0)
    if SYSTEM == "Linux":
        mem = {}
        for l in open("/proc/meminfo"):
            k, v = l.split(":", 1)
            mem[k] = int(v.split()[0])
        total = mem.get("MemTotal", 0) / 1024**2
        avail = mem.get("MemAvailable", mem.get("MemFree", 0)) / 1024**2
        si = sh("cat /proc/swaps | tail -n +2 | awk '{s+=$3} END {print s}'")
        return (round(total, 1), round(total - avail, 1), round(avail, 1), 0, float(si or 0) / 1024, 0, 0)
    raw = sh('powershell -NoProfile -Command "Get-CimInstance Win32_OperatingSystem | ForEach-Object { [int64]($_.TotalVisibleMemorySize) + \'|\' + [int64]($_.FreePhysicalMemory) }"')
    t = raw.splitlines()[0].split("|") if "|" in raw else ["0", "0"]
    total = int(t[0]) / 1024**2
    free = int(t[1]) / 1024**2
    return (round(total, 1), round(total - free, 1), round(free, 1), 0, 0, 0, 0)


def snapshot():
    total, used, unused, swt, swu, comp, wired = memory_totals()
    groups = {}
    for name, rss in processes():
        g = groups.setdefault(name, {"rss": 0, "n": 0})
        g["rss"] += rss
        g["n"] += 1
    items = [{"name": k, "mb": v["rss"] / 1024, "n": v["n"]} for k, v in groups.items() if v["rss"] / 1024 >= 10]
    items.sort(key=lambda x: -x["mb"])
    rows = []
    for it in items[:14]:
        rows.append({"name": it["name"], "mb": it["mb"], "n": it["n"],
                     "members": [{"name": it["name"], "mb": it["mb"], "n": it["n"]}]})
    rest = items[14:]
    if rest:
        rows.append({"name": "Outros processos", "mb": sum(i["mb"] for i in rest), "n": sum(i["n"] for i in rest),
                     "members": rest[:40]})
    return {"ts": time.strftime("%d/%m/%Y %H:%M:%S"), "host": HOSTNAME, "os": f"{SYSTEM} {platform.release()}",
            "total_gb": total, "used_gb": used, "unused_gb": unused, "swap_total": swt, "swap_used": swu,
            "compressor_mb": comp, "wired_mb": wired, "rows": rows}


class Handler(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        allow = origin if origin in ORIGINS else ""
        if allow:
            self.send_header("Access-Control-Allow-Origin", allow)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/health"):
            body = json.dumps({"status": "ok", "host": HOSTNAME}).encode()
        elif self.path.startswith("/snapshot"):
            body = json.dumps(snapshot(), ensure_ascii=False).encode()
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"MemoryView agent on http://127.0.0.1:{PORT}  (host {HOSTNAME}, {SYSTEM})")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
