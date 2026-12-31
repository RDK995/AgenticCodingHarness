#!/usr/bin/env python3
"""Run a test file, save a verifier's or reviewer's slow pass, and say when it can be reused.

  slow-tests.py run --test-file F --milestone M --role worker|verifier|reviewer
                    [--timeout SECONDS] -- <command and arguments>
  slow-tests.py check --test-file F --milestone M -- <command and arguments>
  slow-tests.py list

The command is run without a shell, from the project root (git's top level). `run`
exits with the command's own status (124 on timeout, 128+signal if stopped, 127 if it
cannot start). `check` prints one line, `reuse: <reason>` or `run: <reason>`, and exits
0: any doubt, any error included, answers `run`. `list` prints the measured test files.
Everything saved is under `.harness/evidence/slow-tests/`.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

SLOW_SECONDS = 60
MAX_AGE_SECONDS = 24 * 60 * 60
KILL_WAIT_SECONDS = 2
REUSE_ROLES = ("verifier", "reviewer")
FOLDER = Path(".harness", "evidence", "slow-tests")
# The folder name `.harness`, but not `.harness-dev` or `self.harness`.
MENTION = re.compile(rb"(?<![A-Za-z0-9_])\.harness(?![A-Za-z0-9_-])")

clock = time.monotonic  # elapsed time of a test run
now = time.time  # when a pass finished, and how old it is


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def say(line, stream=None):
    stream = stream or sys.stdout
    line = " ".join(line.splitlines())
    try:
        print(line.encode("utf-8", "backslashreplace").decode(), file=stream, flush=True)
    except OSError:
        discard(stream)


def discard(stream):
    """The reader went away: that must not change the exit status."""
    try:
        with open(os.devnull, "w") as null:
            os.dup2(null.fileno(), stream.fileno())
    except (OSError, ValueError):
        pass


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def project_root():
    """(resolved root, whether it is a git work tree)."""
    try:
        top = git(None, "rev-parse", "--show-toplevel").rstrip(b"\n")
        if top:
            return Path(os.fsdecode(top)).resolve(), True
    except (OSError, subprocess.CalledProcessError):
        pass
    return Path.cwd().resolve(), False


def test_path(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"{name} is not a file inside the project")
    return path.relative_to(root).as_posix()


def saved_path(root, test_file, suffix):
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", test_file)[-60:]
    digest = hashlib.sha256(os.fsencode(test_file)).hexdigest()[:10]
    return root / FOLDER / f"{slug}-{digest}{suffix}"


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def checksum(record):
    text = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def fingerprint(root, test_file):
    """(hash of every non-ignored file outside `.harness/`, first that mentions `.harness`).

    Raises on anything it cannot cover.
    """
    listed = git(root, "ls-files", "-z", "--cached") + git(root, "ls-files", "-z", "--others", "--exclude-standard")
    total = hashlib.sha256()
    mention = None
    covered = False
    top = os.fsencode(root)
    for name in sorted(set(listed.split(b"\0")) - {b""}):
        if name == b".harness" or name.startswith(b".harness/"):
            continue
        path = os.path.join(top, name)
        shown = os.fsdecode(name)
        try:
            mode = os.lstat(path).st_mode
        except (FileNotFoundError, NotADirectoryError):
            continue
        link = b""
        if stat.S_ISLNK(mode):
            link = os.readlink(path)
            try:
                mode = os.stat(path).st_mode
            except FileNotFoundError:
                mode = 0  # dangling: the link text is all there is
            if stat.S_ISDIR(mode):
                if not Path(os.fsdecode(path)).resolve().is_relative_to(root):
                    raise ValueError(f"{shown} links to a folder outside the project")
                mode = 0  # its files are listed themselves
        elif stat.S_ISDIR(mode):
            raise ValueError(f"{shown} is a submodule, nested repository or replaced file")
        content = b""
        kind = b"-"
        if stat.S_ISREG(mode):
            with open(path, "rb") as source:
                content = source.read()
            kind = b"x" if mode & stat.S_IXUSR else b"f"
        elif mode:
            raise ValueError(f"{shown} is not an ordinary file")
        # Names hold no NUL and both digests have a fixed length, so entries cannot run together.
        total.update(name + b"\0" + kind + (b"l" if link else b"-")
                     + hashlib.sha256(link).digest() + hashlib.sha256(content).digest())
        covered = covered or shown == test_file
        markdown = name.lower().endswith((b".md", b".markdown"))
        if mention is None and (MENTION.search(link) or (not markdown and MENTION.search(content))):
            mention = shown
    if not covered:
        raise ValueError(f"{test_file} is not covered by the fingerprint (ignored by git or under .harness)")
    return total.hexdigest(), mention


def stop_group(proc):
    """Terminate the command's whole process group, then kill what is left."""
    for sig, wait in ((signal.SIGTERM, KILL_WAIT_SECONDS), (signal.SIGKILL, 0)):
        try:
            os.killpg(proc.pid, sig)
            deadline = time.monotonic() + wait
            while time.monotonic() < deadline:
                proc.poll()  # reap the leader, or the group never empties
                os.killpg(proc.pid, 0)
                time.sleep(0.05)
        except OSError:
            break
    proc.wait()


def echo(source, limit):
    """Copy the output's new bytes, up to `limit`, to stdout."""
    data = source.read(max(0, limit - source.tell()))
    out = getattr(sys.stdout, "buffer", None)
    if data and out:
        try:
            out.write(data)
            out.flush()
        except OSError:
            discard(sys.stdout)


def execute(command, root, timeout, stopped):
    """Run the command. Returns (exit status, output, seconds, why it was not completed)."""
    handle, temp = tempfile.mkstemp(prefix="slow-tests-")
    os.close(handle)
    proc = None
    try:
        with open(temp, "ab") as sink, open(temp, "rb") as source:
            start = clock()
            deadline = None if timeout is None else time.monotonic() + timeout
            try:
                proc = subprocess.Popen(command, cwd=root, stdout=sink, stderr=sink, start_new_session=True)
            except (OSError, ValueError) as error:
                return 127, b"", 0, f"the command could not start ({error})"
            why = None
            while proc.poll() is None and not stopped:
                if deadline is not None and time.monotonic() >= deadline:
                    why = "the run timed out"
                    break
                echo(source, os.fstat(source.fileno()).st_size)
                time.sleep(0.05)
            seconds = clock() - start
            if why or stopped:
                stop_group(proc)
            size = os.fstat(source.fileno()).st_size
            echo(source, size)
            source.seek(0)
            output = source.read(size)
        if output and not output.endswith(b"\n"):
            say("")
        status = proc.returncode if proc.returncode >= 0 else 128 - proc.returncode
        return (124 if why else status), output, seconds, why
    finally:
        if proc is not None and proc.poll() is None:
            stop_group(proc)
        Path(temp).unlink(missing_ok=True)


def take_fingerprint(root, in_git, test_file):
    """(fingerprint, None) or (None, why there is none)."""
    if not in_git:
        return None, "not a git project"
    try:
        return fingerprint(root, test_file)[0], None
    except Exception as error:
        return None, f"cannot fingerprint the code: {error}"


def save(root, args, test_file, status, output, seconds, before, after):
    """Record the time of a passing run and, when allowed, the pass. Returns the closing line."""
    if status != 0:
        return f"no pass saved: exit status {status}"
    timing = {"test_file": test_file, "command": args.command, "seconds": seconds}
    write_atomic(saved_path(root, test_file, ".time.json"), json.dumps(timing).encode())
    if args.role not in REUSE_ROLES:
        return f"no pass saved: a {args.role}'s pass is never reused"
    if seconds < SLOW_SECONDS:
        return "no pass saved: the run took under 1 minute"
    for _, problem in (before, after):
        if problem:
            return f"no pass saved: {problem}"
    if before[0] != after[0]:
        return "no pass saved: the code changed during the run"
    log = saved_path(root, test_file, ".log")
    record = {
        "test_file": test_file,
        "command": args.command,
        "exit_status": status,
        "log": log.relative_to(root).as_posix(),
        "log_sha256": hashlib.sha256(output).hexdigest(),
        "finished": datetime.datetime.fromtimestamp(now(), datetime.timezone.utc).isoformat(),
        "role": args.role,
        "milestone": args.milestone,
        "checkout": str(root),
        "fingerprint": after[0],
    }
    record["checksum"] = checksum(record)
    write_atomic(log, output)
    write_atomic(saved_path(root, test_file, ".pass.json"), json.dumps(record, indent=2).encode())
    return f"pass saved: {record['log']}"


def run(args):
    root, in_git = project_root()
    test_file = test_path(root, args.test_file)
    try:
        saved_path(root, test_file, ".pass.json").unlink(missing_ok=True)
    except OSError as error:
        say(f"slow-tests: not run: cannot delete the earlier pass ({error})")
        return 2

    stopped = []
    signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    old = {sig: signal.signal(sig, lambda number, frame: stopped.append(number)) for sig in signals}
    try:
        before = take_fingerprint(root, in_git, test_file)
        status, output, seconds, why = 0, b"", 0, None
        if not stopped:
            status, output, seconds, why = execute(args.command, root, args.timeout, stopped)
        line = f"no pass saved: {why}"
        if not why and not stopped:
            try:
                after = take_fingerprint(root, in_git, test_file)
                if not stopped:
                    line = save(root, args, test_file, status, output, seconds, before, after)
            except Exception as error:
                line = f"no pass saved: {error}"
        if stopped and not line.startswith("pass saved"):
            status = 128 + stopped[0]
            line = "no pass saved: the run was stopped by a signal"
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)
    say(f"slow-tests: {line}")
    return status


def read_time(path):
    data = json.loads(path.read_bytes())
    seconds, command, test_file = data["seconds"], data["command"], data["test_file"]
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not isinstance(test_file, str):
        raise ValueError("bad values")
    return test_file, seconds, shlex.join(command)


def one_decimal(seconds):
    return Decimal(repr(float(seconds))).quantize(Decimal("0.1"), rounding=ROUND_DOWN)


def answer(args):
    """(reuse or run, reason)."""
    root, in_git = project_root()
    if not in_git:
        return "run", "not a git project"
    test_file = test_path(root, args.test_file)

    try:
        _, seconds, _ = read_time(saved_path(root, test_file, ".time.json"))
    except FileNotFoundError:
        return "run", "no recorded time for this test file"
    except Exception as error:
        return "run", f"the time file is damaged ({error})"
    if seconds < SLOW_SECONDS:
        return "run", f"the last run took {one_decimal(seconds)}s, under 1 minute"

    try:
        record = json.loads(saved_path(root, test_file, ".pass.json").read_bytes())
    except FileNotFoundError:
        return "run", "no saved pass"
    except ValueError:
        return "run", "the saved pass record is damaged"
    if not isinstance(record, dict) or record.pop("checksum", None) != checksum(record):
        return "run", "the saved pass record has been altered"
    for field, value, reason in (
            ("test_file", test_file, "the pass is for another test file"),
            ("command", args.command, "the pass is for another command"),
            ("milestone", args.milestone, "the pass is from another milestone"),
            ("checkout", str(root), "the pass is from another checkout"),
            ("exit_status", 0, "the saved exit status is not 0")):
        if record[field] != value:
            return "run", reason
    if record["role"] not in REUSE_ROLES:
        return "run", f"the pass was made by a {record['role']}"
    age = now() - datetime.datetime.fromisoformat(record["finished"]).timestamp()
    if not 0 <= age < MAX_AGE_SECONDS:
        return "run", "the pass is 24 hours old or more, or dated in the future"
    log = saved_path(root, test_file, ".log")
    try:
        output = log.read_bytes()
    except FileNotFoundError:
        return "run", "the saved log is missing"
    if hashlib.sha256(output).hexdigest() != record["log_sha256"]:
        return "run", "the saved log has changed"

    code, mention = fingerprint(root, test_file)
    if any(MENTION.search(os.fsencode(part)) for part in args.command):
        return "run", "the command mentions .harness"
    if MENTION.search((root / test_file).read_bytes()):
        return "run", f"{test_file} mentions .harness"
    if mention:
        return "run", f"{mention} mentions .harness"
    if record["fingerprint"] != code:
        return "run", "the code has changed since the pass"
    return "reuse", (f"{test_file} passed: {shlex.join(args.command)}; exit status 0; log "
                     f"{log.relative_to(root).as_posix()}; finished {record['finished']} by the {record['role']}")


def list_times():
    root, _ = project_root()
    rows = []
    for path in (root / FOLDER).glob("*.time.json"):
        try:
            rows.append(read_time(path))
        except Exception as error:
            say(f"slow-tests: warning: skipped damaged time file {path.name} ({error})", sys.stderr)
    for test_file, seconds, command in sorted(rows):
        label = "slow" if seconds >= SLOW_SECONDS else "quick"
        say(f"{label} {one_decimal(seconds)}s {test_file} {command}")
    if not rows:
        say("No test file has a recorded time yet.")
    return 0


def parse(argv):
    """Split off the command after `--`, then parse the rest."""
    split = argv.index("--") if "--" in argv else len(argv)
    name, options, command = argv[:1], argv[1:split], argv[split + 1:]
    if name == ["list"]:
        if argv[1:]:
            raise ValueError("list takes no arguments")
        return argparse.Namespace(name="list")
    if name not in (["run"], ["check"]):
        raise ValueError("expected run, check or list")
    parser = Parser(prog=f"slow-tests.py {name[0]}", allow_abbrev=False, add_help=False)
    parser.add_argument("--test-file", required=True)
    parser.add_argument("--milestone", required=True)
    if name == ["run"]:
        parser.add_argument("--role", required=True, choices=("worker", *REUSE_ROLES))
        parser.add_argument("--timeout", type=float)
    args = parser.parse_args(options)
    if not command:
        raise ValueError("no command after --")
    args.name, args.command = name[0], command
    return args


def main(argv):
    if argv[:1] == ["check"]:
        try:
            verdict, reason = answer(parse(argv))
        except BaseException as error:
            verdict, reason = "run", str(error) or type(error).__name__
        say(f"{verdict}: {reason}")
        return 0
    try:
        args = parse(argv)
        return run(args) if args.name == "run" else list_times()
    except ValueError as error:
        say(f"slow-tests: {error}", sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
