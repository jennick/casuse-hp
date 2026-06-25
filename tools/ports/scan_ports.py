#!/usr/bin/env python3
"""
CASUSE-HP port scanner.

Doel:
- Read-only scan van repo/config/runtime-bestanden.
- Vindt hostpoort-mappings, APP_PORT-waarden, URL-poorten en databasepoorten.
- Markeert dubbele hostpoorten.
- Schrijft JSON + Markdown output.

Gebruik:
  python3 tools/ports/scan_ports.py --root . --label local
  python3 tools/ports/scan_ports.py --root /opt/casuse-hp/repo --label uat-repo

Belangrijk:
- Dit script wijzigt niets.
- Het start geen containers.
- Het doet geen docker compose up.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


PORT_MAPPING_RE = re.compile(r'["\']?(\d{2,5})\s*:\s*(\d{2,5})["\']?')
APP_PORT_RE = re.compile(
    r'\b(?:APP_PORT|PORT|BACKEND_PORT|FRONTEND_PORT|WEBSITE_BACKEND_PORT|VITE_PORT)\b\s*[:=]\s*["\']?(\d{2,5})["\']?'
)
URL_PORT_RE = re.compile(r'https?://[^/\s:"\']+:(\d{2,5})')
LOCALHOST_PORT_RE = re.compile(r'\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0):(\d{2,5})\b')
UVICORN_PORT_RE = re.compile(r'--port\s+(\d{2,5})')
POSTGRES_PORT_RE = re.compile(r'\b5432\b')

TEXT_FILE_EXTENSIONS = {
    ".yml",
    ".yaml",
    ".env",
    ".example",
    ".txt",
    ".md",
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".json",
    ".sh",
    ".ps1",
    ".toml",
    ".ini",
    ".conf",
    ".service",
}

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".cache",
    ".pytest_cache",
    "coverage",
}


@dataclass
class PortFinding:
    label: str
    source_file: str
    line: int
    kind: str
    host_port: int | None
    container_port: int | None
    raw: str
    module_guess: str
    service_guess: str


def is_text_candidate(path: Path) -> bool:
    if path.name in {".env", ".env.example"}:
        return True
    return path.suffix.lower() in TEXT_FILE_EXTENSIONS


def should_skip(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts.intersection(IGNORE_DIRS))


def guess_module(path: Path) -> str:
    parts = list(path.parts)

    if "modules" in parts:
        idx = parts.index("modules")
        if idx + 1 < len(parts):
            return parts[idx + 1]

    if "apps" in parts:
        idx = parts.index("apps")
        if idx + 1 < len(parts):
            return parts[idx + 1]

    if "core-backend" in parts or "core-frontend" in parts:
        return "core"

    if "ai-tools" in parts:
        return "ai-tools"

    if "infra" in parts:
        return "infra"

    return "root"


def guess_service(raw: str, path: Path) -> str:
    text = f"{path.as_posix()} {raw}".lower()

    if "frontend" in text:
        return "frontend"
    if "backend" in text:
        return "backend"
    if "db" in text or "postgres" in text or "database" in text:
        return "database"
    if "mailhog" in text or "mailpit" in text or "smtp" in text:
        return "mail"
    if "worker" in text or "queue" in text:
        return "worker"
    if "mcp" in text:
        return "mcp"
    if "gateway" in text:
        return "gateway"

    return "unknown"


def iter_files(root: Path) -> Iterable[Path]:
    for current_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        current = Path(current_root)

        if should_skip(current):
            continue

        for name in files:
            path = current / name
            if not should_skip(path) and is_text_candidate(path):
                yield path


def append_finding(
    findings: list[PortFinding],
    *,
    label: str,
    rel: str,
    line_number: int,
    kind: str,
    host_port: int | None,
    container_port: int | None,
    raw: str,
    module: str,
    service: str,
) -> None:
    findings.append(
        PortFinding(
            label=label,
            source_file=rel,
            line=line_number,
            kind=kind,
            host_port=host_port,
            container_port=container_port,
            raw=raw,
            module_guess=module,
            service_guess=service,
        )
    )


def scan_file(path: Path, root: Path, label: str) -> list[PortFinding]:
    findings: list[PortFinding] = []

    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return findings

    rel = path.relative_to(root).as_posix()
    module = guess_module(path)

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        for match in PORT_MAPPING_RE.finditer(line):
            host = int(match.group(1))
            container = int(match.group(2))
            append_finding(
                findings,
                label=label,
                rel=rel,
                line_number=idx,
                kind="port_mapping",
                host_port=host,
                container_port=container,
                raw=stripped,
                module=module,
                service=guess_service(stripped, path),
            )

        for match in APP_PORT_RE.finditer(line):
            port = int(match.group(1))
            append_finding(
                findings,
                label=label,
                rel=rel,
                line_number=idx,
                kind="app_port",
                host_port=None,
                container_port=port,
                raw=stripped,
                module=module,
                service=guess_service(stripped, path),
            )

        for regex, kind in (
            (URL_PORT_RE, "url_port"),
            (LOCALHOST_PORT_RE, "localhost_port"),
            (UVICORN_PORT_RE, "uvicorn_port"),
        ):
            for match in regex.finditer(line):
                port = int(match.group(1))
                append_finding(
                    findings,
                    label=label,
                    rel=rel,
                    line_number=idx,
                    kind=kind,
                    host_port=None,
                    container_port=port,
                    raw=stripped,
                    module=module,
                    service=guess_service(stripped, path),
                )

        if "5432" in line and POSTGRES_PORT_RE.search(line):
            append_finding(
                findings,
                label=label,
                rel=rel,
                line_number=idx,
                kind="postgres_reference",
                host_port=None,
                container_port=5432,
                raw=stripped,
                module=module,
                service="database",
            )

    return findings


def conflict_report(findings: list[PortFinding]) -> dict[str, list[dict]]:
    by_host_port: dict[int, list[PortFinding]] = defaultdict(list)

    for item in findings:
        if item.kind == "port_mapping" and item.host_port is not None:
            by_host_port[item.host_port].append(item)

    conflicts: dict[str, list[dict]] = {}
    for port, items in sorted(by_host_port.items()):
        unique_locations = {(i.source_file, i.line, i.raw) for i in items}
        if len(unique_locations) > 1:
            conflicts[str(port)] = [asdict(i) for i in items]

    return conflicts


def module_summary(findings: list[PortFinding]) -> dict[str, dict[str, list[int]]]:
    summary: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))

    for item in findings:
        port = item.host_port if item.host_port is not None else item.container_port
        if port is None:
            continue
        summary[item.module_guess][item.service_guess].add(port)

    return {
        module: {service: sorted(ports) for service, ports in services.items()}
        for module, services in sorted(summary.items())
    }


def write_markdown(path: Path, findings: list[PortFinding], conflicts: dict[str, list[dict]]) -> None:
    rows = [item for item in findings if item.kind == "port_mapping"]
    rows.sort(key=lambda x: (x.host_port or 0, x.source_file, x.line))

    summary = module_summary(findings)

    lines = [
        "# CASUSE-HP Port Scan Report",
        "",
        "## Module summary",
        "",
        "| Module guess | Service guess | Ports found |",
        "|---|---|---|",
    ]

    for module, services in summary.items():
        for service, ports in services.items():
            lines.append(f"| {module} | {service} | `{', '.join(str(p) for p in ports)}` |")

    lines.extend(
        [
            "",
            "## Host port mappings",
            "",
            "| Host port | Container port | Module guess | Service guess | File | Line | Raw |",
            "|---:|---:|---|---|---|---:|---|",
        ]
    )

    for item in rows:
        raw = item.raw.replace("|", "&#124;")
        lines.append(
            f"| {item.host_port} | {item.container_port} | {item.module_guess} | "
            f"{item.service_guess} | `{item.source_file}` | {item.line} | `{raw}` |"
        )

    lines.extend(["", "## Conflicts", ""])

    if not conflicts:
        lines.append("Geen dubbele hostpoorten gevonden binnen deze scan.")
    else:
        for port, items in conflicts.items():
            lines.append(f"### Hostpoort {port}")
            lines.append("")
            for item in items:
                lines.append(f"- `{item['source_file']}:{item['line']}` — `{item['raw']}`")
            lines.append("")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="Repo/root directory to scan")
    parser.add_argument("--label", required=True, help="Label, e.g. local, uat-repo, github-export")
    parser.add_argument("--out-dir", default="var/port-scan", help="Output directory")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        raise SystemExit(f"Root does not exist: {root}")

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    findings: list[PortFinding] = []
    for file_path in iter_files(root):
        findings.extend(scan_file(file_path, root, args.label))

    conflicts = conflict_report(findings)

    json_path = out_dir / f"{args.label}-ports.json"
    md_path = out_dir / f"{args.label}-ports.md"

    payload = {
        "label": args.label,
        "root": str(root),
        "finding_count": len(findings),
        "conflict_count": len(conflicts),
        "module_summary": module_summary(findings),
        "findings": [asdict(item) for item in findings],
        "conflicts": conflicts,
    }

    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(md_path, findings, conflicts)

    print(f"OK: wrote {json_path}")
    print(f"OK: wrote {md_path}")
    print(f"Findings: {len(findings)}")
    print(f"Conflicts: {len(conflicts)}")

    if conflicts:
        print("CONFLICTS FOUND:")
        for port in conflicts:
            print(f" - {port}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
