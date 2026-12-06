#!/usr/bin/env python3
"""Run the project's full browser suite and write a report.

The suite command comes from `--command`, else `full_suite_command` in
`<root>/.harness/settings.json`. Output is copied to stdout and to a log; a
markdown report with the result and best-effort failing-test names is written
beside it under `<root>/.harness/full-suite/`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import time

# Best-effort failing-test patterns; group 1 is the test name. Extend as needed.
FAILING_TEST_PATTERNS = [
    re.compile(r"^FAILED\s+(\S.*?)(?:\s+-\s+.*)?$"),
    re.compile(r"^\s*(?:✘|✗|×)\s+(?:\d+\s+)?(\S.*)$"),
    re.compile(r"^\s*\d+\)\s+(\[[^\]]+\]\s+›\s+.+)$"),
    re.compile(r"^\s*FAIL\s+(\S.*)$"),
]

NO_COMMAND = (
    'full-suite: no suite command. Set "full_suite_command" in '
    ".harness/settings.json or pass --command."
)


def failing_tests(lines: list[str]) -> list[str]:
    names: list[str] = []
    for line in lines:
        line = line.rstrip()
        for pattern in FAILING_TEST_PATTERNS:
            m = pattern.match(line)
            if m:
                name = m.group(1).strip()
                if name not in names:
                    names.append(name)
                break
    return names


def resolve_command(root: Path, flag: str | None) -> str | None:
    if flag:
        return flag
    settings = root / ".harness" / "settings.json"
    if not settings.exists():
        print(NO_COMMAND, file=sys.stderr)
        return None
    try:
        data = json.loads(settings.read_text())
    except (OSError, ValueError) as exc:
        print(f"full-suite: cannot read {settings}: {exc}. Fix it or pass --command.",
              file=sys.stderr)
        return None
    value = data.get("full_suite_command") if isinstance(data, dict) else None
    if not isinstance(value, str) or not value.strip():
        print(NO_COMMAND, file=sys.stderr)
        return None
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command", help="suite command (overrides settings.json)")
    parser.add_argument("--root", default=".", help="project root (default: cwd)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    command = resolve_command(root, args.command)
    if command is None:
        return 2

    started = datetime.now(timezone.utc)
    stamp = started.strftime("%Y%m%dT%H%M%SZ")
    out_dir = root / ".harness" / "full-suite"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = stamp
    for n in range(1, 10000):
        if not (out_dir / f"{stem}.log").exists() and not (out_dir / f"{stem}.md").exists():
            break
        stem = f"{stamp}-{n}"
    log_path = out_dir / f"{stem}.log"
    report_path = out_dir / f"{stem}.md"

    lines: list[str] = []
    t0 = time.monotonic()
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.Popen(command, shell=True, cwd=root, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace")
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            log.write(line)
            lines.append(line)
        status = proc.wait()
    duration = time.monotonic() - t0

    result = "PASS" if status == 0 else "FAIL"
    names = failing_tests(lines)
    if names:
        body = "\n".join(f"- {name}" for name in names)
    elif status == 0:
        body = "None identified."
    else:
        body = "None identified; see the log."
    report = (
        f"# Full suite run {stamp}\n\n"
        f"- Command: `{command}`\n"
        f"- Started: {started.strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
        f"- Duration: {duration:.1f}s\n"
        f"- Exit status: {status}\n"
        f"- Result: {result}\n"
        f"- Log: {log_path.relative_to(root)}\n\n"
        f"## Failing tests\n\n{body}\n"
    )
    report_path.write_text(report, encoding="utf-8")
    print(f"full-suite: {result} — report {report_path}")
    return 0 if status == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
