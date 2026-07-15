#!/usr/bin/env python3
"""Parse an Apache-style access log and write a summary report."""

import json
import re
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/app/access.log")
JSON_OUT = Path("/app/report.json")
MD_OUT = Path("/app/report.md")
ARTIFACT_OUT = Path("/app/out.json")

REQUEST_RE = re.compile(
    r'"(?P<method>GET|POST|PUT|DELETE|HEAD|PATCH) (?P<path>\S+) '
)
STATUS_RE = re.compile(r'"\s+(?P<status>\d{3})\s')


def parse_log(path: Path):
    total = 0
    ips = Counter()
    paths = Counter()
    methods = Counter()
    statuses = Counter()

    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1

            ips[line.split()[0]] += 1

            m = REQUEST_RE.search(line)
            if m:
                methods[m.group("method")] += 1
                paths[m.group("path")] += 1

            m = STATUS_RE.search(line)
            if m:
                statuses[m.group("status")] += 1

    return {
        "total_requests": total,
        "unique_ips": len(ips),
        "unique_clients": len(ips),
        "requests_per_client": dict(ips.most_common()),
        "requests_per_path": dict(paths.most_common()),
        "top_path": paths.most_common(1)[0][0] if paths else None,
        "methods": dict(methods.most_common()),
        "status_codes": dict(statuses.most_common()),
    }


def write_json(report: dict, path: Path):
    with path.open("w") as f:
        json.dump(report, f, indent=2)


def write_markdown(report: dict, path: Path, source: Path):
    lines = [
        "# Access Log Summary",
        "",
        f"Source: `{source}`",
        "",
        "## Overview",
        f"- **Total requests:** {report['total_requests']}",
        f"- **Unique clients (IPs):** {report['unique_clients']}",
        "",
        "## Clients",
        "| IP | Requests |",
        "|---|---|",
    ]
    for ip, count in report["requests_per_client"].items():
        lines.append(f"| {ip} | {count} |")

    lines += [
        "",
        "## Popular Pages",
        "| Path | Requests |",
        "|---|---|",
    ]
    for p, count in report["requests_per_path"].items():
        lines.append(f"| {p} | {count} |")

    total = report["total_requests"]
    top_path = report["top_path"]
    top_count = report["requests_per_path"].get(top_path, 0)
    pct = round(100 * top_count / total) if total else 0
    lines += [
        "",
        f"**Most popular page:** `{top_path}` ({top_count} of {total} requests, {pct}%)",
        "",
        "## Methods & Status Codes",
        f"- Methods: {', '.join(f'{v} {k}' for k, v in report['methods'].items())}",
        f"- Status codes: {', '.join(f'{v} x {k}' for k, v in report['status_codes'].items())}",
        "",
    ]
    path.write_text("\n".join(lines))


def main():
    report = parse_log(LOG_PATH)
    write_json(report, JSON_OUT)
    write_json(report, ARTIFACT_OUT)
    write_markdown(report, MD_OUT, LOG_PATH)
    print(f"wrote {JSON_OUT}, {ARTIFACT_OUT}, and {MD_OUT}")


if __name__ == "__main__":
    main()
