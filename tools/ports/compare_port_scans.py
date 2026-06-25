#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def load_payload(path: str) -> dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        raise SystemExit(f"Missing file: {file_path}")
    return json.loads(file_path.read_text(encoding="utf-8"))


def extract_host_ports(payload: dict[str, Any]) -> dict[int, list[dict[str, Any]]]:
    ports: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for item in payload.get("findings", []):
        if item.get("kind") != "port_mapping":
            continue
        host_port = item.get("host_port")
        if host_port is None:
            continue
        ports[int(host_port)].append(item)
    return dict(sorted(ports.items()))


def signature(items: list[dict[str, Any]]) -> list[tuple[str, str, int | None]]:
    return sorted(
        (
            str(item.get("module_guess", "unknown")),
            str(item.get("service_guess", "unknown")),
            item.get("container_port"),
        )
        for item in items
    )


def format_items(items: list[dict[str, Any]]) -> str:
    values = []
    for item in items:
        module = item.get("module_guess", "unknown")
        service = item.get("service_guess", "unknown")
        container_port = item.get("container_port", "?")
        source_file = item.get("source_file", "?")
        line = item.get("line", "?")
        values.append(f"{module}/{service} -> {container_port} (`{source_file}:{line}`)")
    return "<br>".join(values)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--left", required=True)
    parser.add_argument("--right", required=True)
    parser.add_argument("--left-label", default="left")
    parser.add_argument("--right-label", default="right")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    left = extract_host_ports(load_payload(args.left))
    right = extract_host_ports(load_payload(args.right))

    left_ports = set(left.keys())
    right_ports = set(right.keys())

    only_left = sorted(left_ports - right_ports)
    only_right = sorted(right_ports - left_ports)
    common = sorted(left_ports & right_ports)
    changed = [port for port in common if signature(left[port]) != signature(right[port])]
    same = [port for port in common if signature(left[port]) == signature(right[port])]

    lines = [
        "# CASUSE-HP Port Scan Comparison",
        "",
        f"Vergelijking: `{args.left_label}` versus `{args.right_label}`",
        "",
        "## Samenvatting",
        "",
        "| Controle | Aantal |",
        "|---|---:|",
        f"| Alleen in {args.left_label} | {len(only_left)} |",
        f"| Alleen in {args.right_label} | {len(only_right)} |",
        f"| Zelfde hostpoort maar andere betekenis | {len(changed)} |",
        f"| Zelfde hostpoort met zelfde betekenis | {len(same)} |",
        "",
    ]

    lines += [f"## Alleen in {args.left_label}", ""]
    if only_left:
        lines += ["| Hostpoort | Details |", "|---:|---|"]
        for port in only_left:
            lines.append(f"| {port} | {format_items(left[port])} |")
    else:
        lines.append("Geen.")

    lines += ["", f"## Alleen in {args.right_label}", ""]
    if only_right:
        lines += ["| Hostpoort | Details |", "|---:|---|"]
        for port in only_right:
            lines.append(f"| {port} | {format_items(right[port])} |")
    else:
        lines.append("Geen.")

    lines += ["", "## Zelfde hostpoort maar andere betekenis", ""]
    if changed:
        lines += [f"| Hostpoort | {args.left_label} | {args.right_label} |", "|---:|---|---|"]
        for port in changed:
            lines.append(f"| {port} | {format_items(left[port])} | {format_items(right[port])} |")
    else:
        lines.append("Geen.")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"OK: wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
