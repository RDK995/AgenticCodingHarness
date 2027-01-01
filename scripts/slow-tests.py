#!/usr/bin/env python3
"""Run a test file, save a verifier's or reviewer's slow pass, and say when it can be reused.

  slow-tests.py run --test-file F --milestone M --role worker|verifier|reviewer
                    [--timeout SECONDS] -- <command and arguments>
  slow-tests.py check --test-file F --milestone M -- <command and arguments>
  slow-tests.py list
  slow-tests.py times --junit <report> [--folder <folder>]

The command is run without a shell, from the project root (git's top level). `run`
exits with the command's own status (124 on timeout, 128+signal if stopped, 127 if it
cannot start). `check` prints one line, `reuse: <reason>` or `run: <reason>`, and exits
0: any doubt, any error included, answers `run`. `list` prints the measured test files.
`times` records each test file's time from the JUnit XML report of a passing run of many
files, and never saves a pass. `<report>` and `<folder>` are paths from the project root;
the report's relative file names start from `<folder>` (default: the root). It exits 2,
changing no time, when the report cannot be read or does not show a passing run.
Everything saved is under `.harness/evidence/slow-tests/`.

The fingerprint takes in the `.harness/` files that the test, the command and the project files
they import or name use. When those cannot be told (a path built while running, a wildcard, a path
used in any way not known to be safe, code that cannot be followed), `check` answers `run` and says why.
"""
import argparse
import ast
import datetime
import hashlib
import json
import math
import os
import posixpath
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
import warnings
import xml.etree.ElementTree as ElementTree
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


# A named path: `.harness` and the longest run of ordinary path characters after it.
NAMED = re.compile(r"(?<![A-Za-z0-9_])\.harness(?![A-Za-z0-9_-])(?:/[\w.@/-]*)?")
CANNOT_TELL = "cannot tell which .harness/ files are used: "
BUILDS = "builds the path while running"
WILD = "uses a wildcard"
ODD = "uses a .harness/ path in a way that is not recognised"  # the default: a use must be known to be safe
SHELL_BEFORE = re.compile(r"""[\s|&;<>()$`'"=]""")  # before a path, it makes the string more than a path
CHDIR = re.compile(r"(?<![\w.-])(cd|pushd)(?![\w.-])")
READS = {"cat", "head", "tail", "grep", "wc", "ls", "test", "diff", "cmp"}  # programs that only read
DIR_OPTIONS = {"-C", "--directory", "--cwd", "--chdir", "--prefix", "--rootdir"}
WILD_NAMES = {"glob", "rglob", "iglob", "fnmatch"}
WORD = re.compile(r"""[^\s'"`(){}\[\]<>,;:=|&]+""")
MODULE = re.compile(r"[^\W\d]\w*(\.[^\W\d]\w*)*")

PYTHON = (".py",)
TS = (".ts", ".tsx", ".mts", ".cts")
SCRIPTS = (".js", ".jsx", ".mjs", ".cjs", *TS)
MARKDOWN = (".md", ".markdown")
JS_TOOLS = ("npm", "npx", "pnpm", "yarn", "bun")
JS_SETUP = re.compile(r"package\.json|(playwright|vitest|vite|jest|cypress)([.\w-]*)\.config\.\w+")

# Python: methods that make another path out of one, and calls that hand the same path on.
PY_CLIMBS = {"parent", "parents", "with_name", "with_suffix", "with_stem", "joinpath", "format", "format_map",
             "replace", "removesuffix", "split", "rsplit", "partition", "rpartition", "__add__"}
PY_SAME = {"resolve", "absolute", "as_posix", "expanduser", "rstrip", "strip"}
# Calls that join their arguments, so only the last one ends the path.
PY_JOINS = {"join", "joinpath", "resolve", "Path", "PurePath", "PosixPath", "PurePosixPath", "WindowsPath",
            "PureWindowsPath"}
PY_WRAPPERS = PY_JOINS | {"str", "fspath", "abspath", "normpath", "realpath", "expanduser"}
# Calls given the path first, and methods on it, whose result is not a path.
PY_READERS = {"open", "exists", "lexists", "isfile", "isdir", "islink", "getsize", "getmtime", "stat", "lstat",
              "access", "listdir", "remove", "unlink", "mkdir", "makedirs", "rmtree"}
PY_METHODS = {"read_text", "read_bytes", "write_text", "write_bytes", "open", "exists", "is_file", "is_dir", "stat",
              "lstat", "unlink", "mkdir", "touch"}
PY_OWN = PY_READERS | PY_METHODS | PY_WRAPPERS | PY_SAME  # names that count as the project's once rebound
PY_MODULES = {"os", "os.path", "shutil", "posixpath", "ntpath", "io", "codecs"}
PY_STDLIB = PY_MODULES | {"pathlib", "builtins", "subprocess"}
PY_BROWSERS = {"playwright", "selenium", "pyppeteer", "cypress", "puppeteer", "splinter"}
PY_BROWSER_ARGS = {"page", "browser", "context", "driver"}  # pytest-playwright and pytest-selenium fixtures

JS_FROM = re.compile(r"""(?:\bfrom|(?<![\w$.])import)\s*(["'])([^"'\s]+)\1""")
JS_CALL = re.compile(r"(?<![\w$.])(?:require|import)\s*\(\s*")
JS_LITERAL = re.compile(r"""(?:"([^"\n]*)"|'([^'\n]*)'|`([^`$]*)`)\s*[,)]""")
JS_PATTERN_IMPORT = re.compile(r"\bimport\.meta\.glob|\brequire\.context\b")
JS_BROWSER = re.compile(r"(@playwright/|@cypress/)|(playwright|playwright-core|cypress|puppeteer|puppeteer-core"
                        r"|selenium-webdriver|webdriverio)(/|$)")
JS_GLOB = re.compile(r"(?<![\w$])(glob|globSync|rglob|iglob|fnmatch|minimatch)(?![\w$])")
JS_JOINS = {"join", "resolve", "joinPath", "normalize"}
JS_READERS = {"readFileSync", "readFile", "existsSync", "statSync", "stat", "lstatSync", "accessSync", "access",
              "readdirSync", "readdir", "createReadStream", "openSync", "open", "writeFileSync", "writeFile",
              "mkdirSync", "rmSync", "unlinkSync"}
JS_OWN = JS_READERS | JS_JOINS | {"String", "split"}
# Where a name is assigned, and the parameters of a function.
JS_REBINDS = re.compile(r"(?<![\w$])([\w$]+)\s*=(?![=>])|\(([^()]*)\)\s*(?::[^=(){};]*)?(?:=>|\{)"
                        r"|(?<![\w$])([\w$]+)\s*=>")
# A comment, a string, a regular expression, or what opens or closes a template's `${`.
JS_TOKEN = re.compile(r"""//[^\n]*|/\*.*?(?:\*/|\Z)|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'"""
                      r"""|(?<=[(,=:\[!&|?;{])\s*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/|[`{}]""", re.S)
JS_CHUNK = re.compile(r"(?:\\.|\$(?!\{)|[^`\\$])*", re.S)
# The ways a project file gives a name its own meaning.
JS_DEFINES = (
    re.compile(r"(?:\bfunction\s*\*?|\bclass|\bconst|\blet|\bvar|\bas|\bimport)\s+([\w$]+)"),
    re.compile(r"^[^\S\n]*(?:(?:export|public|private|static|async)\s+)*([\w$]+)\s*\([^()]*\)"
               r"\s*(?::[^{};\n]*)?\{", re.M),
    re.compile(r"(?<![\w$])([\w$]+)\s*[:=]\s*(?:async\s*)?(?:function\b|\([^()]*\)\s*=>|[\w$]+\s*=>)"))
NODE_BUILTINS = set("""assert async_hooks buffer child_process cluster console constants crypto dgram
    diagnostics_channel dns domain events fs http http2 https inspector module net os path perf_hooks process
    punycode querystring readline repl stream string_decoder sys test timers tls trace_events tty url util v8
    vm wasi worker_threads zlib""".split())


def callee(call):
    func = call.func
    return func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")


def takes_browser(node):
    """Whether this is a pytest test or fixture that is handed a browser."""
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return False
    decorators = [getattr(d, "func", d) for d in node.decorator_list]
    if not (node.name.startswith("test") or any("fixture" in target_names(d) for d in decorators)):
        return False
    args = node.args
    return any(arg.arg in PY_BROWSER_ARGS for arg in [*args.posonlyargs, *args.args, *args.kwonlyargs])


def target_names(node):
    if isinstance(node, ast.Name):
        return {node.id}
    if isinstance(node, ast.Attribute):
        return {node.attr}
    if isinstance(node, (ast.Tuple, ast.List)):
        return set().union(*(target_names(part) for part in node.elts))
    return set()


def only_reads(command):
    """Whether every part of a shell command only reads what it is given."""
    if CHDIR.search(command) or re.search(r"`|\$\(|[<>]\(", command):
        return False
    return all(part.split()[0] in READS for part in re.split(r"[|&;\n]", command) if part.strip())


def py_use(node, parents, local, opens):
    """(what is wrong with this use of a path: None, BUILDS or ODD; the names that now hold it).

    `local` are the names that the project gives its own meaning, so a call by one is not known.
    The calls that open the path are added to `opens`: the file they give back still knows it.
    """
    bound = set()
    while node in parents:
        up, field = parents[node]
        if isinstance(up, ast.BinOp):
            # `a + path` and `a / path` are still the path; `path + a`, `path / a`, `x % path` are not.
            if not isinstance(up.op, (ast.Add, ast.Div, ast.Mod)):
                return ODD, bound
            if field == ("right" if isinstance(up.op, ast.Mod) else "left"):
                return BUILDS, bound
        elif isinstance(up, ast.JoinedStr):
            if up.values[-1] is not node:
                return BUILDS, bound
        elif isinstance(up, (ast.Tuple, ast.List)):
            above, where = parents.get(up, (None, None))
            if isinstance(above, ast.Call) and callee(above) == "join":
                if up.elts[-1] is not node:
                    return BUILDS, bound
            elif isinstance(above, ast.BinOp) and isinstance(above.op, ast.Mod):
                return BUILDS, bound
            elif isinstance(above, (ast.For, ast.AsyncFor, ast.comprehension)) and where == "iter" \
                    and isinstance(above.target, ast.Name):
                return None, bound | {above.target.id}
            else:  # otherwise only a program and its arguments
                program = up.elts[0]
                reads = (isinstance(above, ast.Call) and where == "args" and above.args[0] is up
                         and callee(above) not in local
                         and isinstance(program, ast.Constant) and program.value in READS)
                return None if reads else ODD, bound
        elif isinstance(up, ast.Call):
            name = callee(up)
            if field != "args":
                return ODD, bound
            if name in ("format", "format_map", "dirname") or name in PY_JOINS and up.args[-1] is not node:
                return BUILDS, bound
            if name in local:
                return ODD, bound
            if up.args[0] is node and name in PY_READERS and (
                    isinstance(up.func, ast.Name) or ast.unparse(up.func.value) in PY_MODULES):
                if name == "open":
                    opens.add(up)
                return None, bound
            if not (name in PY_WRAPPERS and up.args[-1] is node):
                return ODD, bound
        elif isinstance(up, ast.Attribute):
            # A literal that ends with the path and is formatted only fills in what comes before it.
            filled = isinstance(node, ast.Constant) and up.attr.startswith("format")
            if up.attr in PY_CLIMBS and not filled:
                return BUILDS, bound
            call, where = parents.get(up, (None, None))
            if not isinstance(call, ast.Call) or where != "func":
                return ODD, bound
            if not filled:
                if up.attr in local:
                    return ODD, bound
                if up.attr in PY_METHODS:
                    if up.attr == "open":
                        opens.add(call)
                    return None, bound
                if up.attr not in PY_SAME:
                    return ODD, bound
            up = call
        elif isinstance(up, ast.Subscript):
            return BUILDS if field == "value" and isinstance(up.slice, ast.Slice) else ODD, bound
        elif isinstance(up, ast.AugAssign):
            if field == "target":
                return BUILDS, bound | target_names(up.target)
            if isinstance(up.op, (ast.Add, ast.Div)) and isinstance(up.target, (ast.Name, ast.Attribute)):
                return None, bound | target_names(up.target)
            return ODD, bound
        elif isinstance(up, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            targets = getattr(up, "targets", None) or [up.target]
            if field != "value" or not all(isinstance(t, (ast.Name, ast.Attribute)) for t in targets):
                return ODD, bound
            bound = bound.union(*(target_names(t) for t in targets))
            if not isinstance(up, ast.NamedExpr):  # `:=` also hands the path on
                return None, bound
        elif isinstance(up, ast.arguments):
            positional = [*up.posonlyargs, *up.args]
            pairs = [*zip(positional[::-1], up.defaults[::-1]), *zip(up.kwonlyargs, up.kw_defaults)]
            return None, bound | {arg.arg for arg, value in pairs if value is node}
        elif isinstance(up, (ast.Expr, ast.Compare)) or field == "test" and isinstance(
                up, (ast.If, ast.While, ast.Assert, ast.IfExp)):
            return None, bound
        elif not isinstance(up, (ast.FormattedValue, ast.IfExp, ast.BoolOp, ast.Await)):
            return ODD, bound
        node = up
    return None, bound


def js_mask(text):
    """(the text with comments blanked and the inside of strings replaced, the span of each string)."""
    code, literals, templates = list(text), [], []  # for each open template: [start, braces open in `${`]

    def fill(start, end, char):
        code[start:end] = char * (end - start)

    def chunk(position):
        """Pass the template's text, up to its end or its next `${`."""
        end = JS_CHUNK.match(text, position).end()
        fill(position, end, "_")
        if text.startswith("${", end):
            return end + 2
        literals.append((templates.pop()[0], min(end + 1, len(text))))
        return end + 1

    position = 0
    while token := JS_TOKEN.search(text, position):
        word = token[0].lstrip()
        start, position = token.end() - len(word), token.end()
        if word.startswith(("//", "/*")):
            fill(start, position, " ")
        elif word == "`":
            templates.append([start, 0])
            position = chunk(position)
        elif word == "{":
            if templates:
                templates[-1][1] += 1
        elif word == "}":
            if templates and templates[-1][1]:
                templates[-1][1] -= 1
            elif templates:
                position = chunk(position)
        else:
            fill(start + 1, position - 1, "_")
            literals.append((start, position))
    return "".join(code), literals


def js_call(text, position):
    """(name of the function whose `(` is still open at `position`, where its expression starts), or Nones."""
    depth = 0
    for index in range(position - 1, max(-1, position - 2000), -1):
        if text[index] in ")]}":
            depth += 1
        elif text[index] in "([{":
            if depth:
                depth -= 1
                continue
            before = text[max(0, index - 80):index]
            found = re.search(r"(?:(?<![\w$])new\s+)?(?:[\w$]+\s*\??\.\s*)*([\w$]+)\s*$", before)
            if text[index] == "(" and found:
                return found[1], index - len(found[0])
            break
    return None, None


def js_joined(text, position):
    """Whether something is joined after the expression that ends at `position`."""
    while True:
        position = re.compile(r"\s*").match(text, position).end()
        if re.compile(r"\+|/(?![/*])|\.(concat|replace|slice|substring|split)\b").match(text, position):
            return True
        following = text[position:position + 1]
        if following not in (",", ")"):
            return False
        name, _ = js_call(text, position)
        if name == "dirname":
            return True
        if following == ",":
            return name in JS_JOINS and not re.compile(r",\s*\)").match(text, position)
        if name not in JS_JOINS | {"String"}:
            return False
        position += 1


def js_use(code, start, end, local, handles):
    """`py_use` for the JavaScript or TypeScript expression at code[start:end]."""
    while True:
        if js_joined(code, end):
            return BUILDS, set()
        head = code[max(0, start - 300):start].rstrip()
        tail = code[end:end + 300]
        rest = tail.lstrip()
        name, outer = js_call(code, end) if rest[:1] in (",", ")") else (None, None)
        if name in JS_JOINS | {"String"} and name not in local and head.endswith(("(", ",")) \
                and re.match(r",?\s*\)", rest):  # the last argument: judge the whole call
            start, end = outer, code.index(")", end) + 1
            continue
        break
    named = re.search(r"([\w$]+)\s*(?::\s*string\s*)?[=:]$", head)
    bound = {named[1]} if named else set()  # followed even when this use is not recognised
    if head.endswith("(") and name in JS_READERS and name not in local:
        if name == "createReadStream":  # the stream gives the path back as `.path`
            depth, position = 1, len(code[:start].rstrip())
            for character in code[position:]:  # to the call's closing bracket
                depth += {"(": 1, ")": -1}.get(character, 0)
                position += 1
                if not depth:
                    break
            if re.compile(r"\s*\??\.\s*path(?![\w$])").match(code, position):
                return ODD, bound
            kept = re.search(r"([\w$]+)\s*(?::[^=;{}\n]+)?=\s*(?:[\w$]+\s*\??\.\s*)*createReadStream\s*\($", head)
            if kept:
                handles.add(kept[1])
        return None, bound
    if code[start] in "\"'`" and re.search(r"(?:\bfrom|(?<![\w$.])import|(?<![\w$.])(?:require|import)\s*\()$", head):
        return None, bound
    if head.endswith(("==", "!=")) or rest.startswith(("==", "!=")):
        return None, bound
    stop = re.match(r"[ \t\r]*(;|\Z)", tail)
    wrapped = re.match(r"[ \t\r]*\n", tail) and not re.match(r"[.?\[(|&^+\-*/%<>=,:!)\]`]", rest)
    declared = re.search(r"(?:\A|[;{}\n])[ \t]*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*"
                         r"(?::\s*[\w$.\[\]<>| ]+?)?\s*=$", head)
    member = re.search(r"(?:\A|[;{}\n])[ \t]*(?!(?:module|exports)\b)(?:[\w$]+\.)+([\w$]+)\s*=$", head)
    if (declared or member) and (stop or wrapped):
        return None, {(declared or member)[1]}
    if (not head or head[-1] in ";{}") and (stop or wrapped and not rest.startswith("}")):
        return None, bound
    return ODD, bound


class Uses:
    """Follows the project files a test reaches and collects the `.harness/` paths they name."""

    def __init__(self, root, files):
        self.root = root
        self.files = files
        self.named = set()
        self.built = None  # why the named paths cannot be trusted
        self.odd = None  # a use of a named path that is not recognised
        self.unfollowed = None  # why the reached files may not be all of them
        self.seen = set()
        self.queue = []
        self.endings = {}  # every path ending at a folder boundary -> the files with it
        for name in sorted(files):
            parts = name.split("/")
            for index in range(len(parts)):
                self.endings.setdefault("/".join(parts[index:]), []).append(name)
        self.python = []  # (file, parents of each node, whether it names a path, its strings with a path)
        self.scripts = []  # (file, text, masked text, strings, matches of a path)
        self.local = set()  # names that a Python file gives its own meaning
        self.held = {}  # file -> variables holding a named path
        self.opens = set()  # Python calls that open a named path
        self.handles = set()  # JavaScript variables holding a stream of a named path
        self.packages = None

    def build_doubt(self, source, why):
        self.built = self.built or f"{CANNOT_TELL}{source} {why}"

    def doubt(self, source, why):
        if why == BUILDS:
            self.build_doubt(source, why)
        elif why:
            self.odd = self.odd or f"{CANNOT_TELL}{source} {why}"

    def follow_doubt(self, source, why):
        self.unfollowed = self.unfollowed or f"{CANNOT_TELL}{source} {why}"

    def add(self, *names):
        for name in names:
            if name in self.files and name not in self.seen and not name.lower().endswith(MARKDOWN):
                self.seen.add(name)
                self.queue.append(name)

    def module(self, parts):
        path = "/".join(parts)
        for ending in (f"{path}.py", f"{path}/__init__.py", f"{path}/__main__.py"):
            self.add(*self.endings.get(ending, ()))

    def words(self, text, modules=True):
        """Reach the files that a string names."""
        for word in WORD.findall(text):
            word = word.rstrip(".")
            self.add(*self.endings.get(word.rsplit("/", 1)[-1], ()))
            if modules and "." in word and MODULE.fullmatch(word):
                self.module(word.split("."))

    def bare_modules(self, text):
        """In code, any word may be a module: `-m module`, `import helper`."""
        for word in WORD.findall(text):
            if MODULE.fullmatch(word.rstrip(".")):
                self.module(word.rstrip(".").split("."))

    def paths(self, source, text):
        """Record the paths a string names; yield (match, whether the string ends with it)."""
        for match in NAMED.finditer(text):
            rest = text[match.end():]
            name = match[0].rstrip(".")
            if rest.startswith("${"):
                self.build_doubt(source, BUILDS)
            elif rest[:1] and rest[0] in "*?[{$":
                self.build_doubt(source, WILD)
            elif name in (".harness", ".harness/") or ".." in match[0].split("/"):
                self.build_doubt(source, BUILDS)
            else:
                self.named.add(posixpath.normpath(name) + ("/" if name.endswith("/") else ""))
                yield match, not rest.strip(".")

    def command(self, command):
        for index, part in enumerate(command):
            option, _, value = part.partition("=")
            if option not in DIR_OPTIONS:
                value = part[2:] if part.startswith("-C") else ""
            elif not value:
                value = "".join(command[index + 1:index + 2])
            if CHDIR.search(part) or MENTION.search(os.fsencode(value)):
                self.doubt("the command", ODD)
            list(self.paths("the command", part))
            self.words(part)
            if index:
                self.bare_modules(part)
        tools = {os.path.basename(part) for part in command}
        if tools.intersection(JS_TOOLS):
            self.add(*self.endings.get("package.json", ()))
        if "make" in tools:
            self.add("GNUmakefile", "makefile", "Makefile")

    def follow(self, test_file, command):
        self.command(command)
        self.seen.add(test_file)
        if test_file in self.queue:
            self.queue.remove(test_file)
        self.queue.insert(0, test_file)
        folders = test_file.split("/")[:-1]
        if test_file.endswith(PYTHON):
            self.add(*("/".join([*folders[:n], "conftest.py"]) for n in range(len(folders) + 1)))
        elif test_file.endswith(SCRIPTS):
            self.add(*(name for name in sorted(self.files) if JS_SETUP.fullmatch(name.rsplit("/", 1)[-1])))
        else:
            self.follow_doubt(test_file, "is in a language whose imports are not followed")
        done = 0
        for name in self.queue:  # reading a file adds to the queue
            done += 1
            data = (self.root / name).read_bytes()
            text = data.decode("utf-8", "replace")
            if name.endswith(PYTHON):
                self.read_python(name, data, text)
            elif name.endswith(SCRIPTS):
                self.read_script(name, text)
            else:
                if MENTION.search(data):
                    self.follow_doubt(name, "is neither Python nor JavaScript and mentions .harness")
                self.words(text)
        self.check_python()
        self.check_scripts()

    def read_python(self, name, data, text):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # `check` prints one line and nothing on stderr
                tree = ast.parse(data)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            self.follow_doubt(name, "does not parse")
            self.words(text)
            return
        folders = name.split("/")[:-1]
        self.add(*("/".join([*folders[:n], "__init__.py"]) for n in range(len(folders) + 1)))
        parents, docstrings, strings = {}, set(), []
        for node in ast.walk(tree):
            for field, value in ast.iter_fields(node):
                for child in value if isinstance(value, list) else [value]:
                    if isinstance(child, ast.AST) and not isinstance(child, (ast.expr_context, ast.operator)):
                        parents[child] = (node, field)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                first = node.body[0] if node.body else None
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    docstrings.add(first.value)
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                self.local.add(node.name)
            rebound = node.arg if isinstance(node, ast.arg) else None
            if isinstance(getattr(node, "ctx", None), ast.Store):
                rebound = getattr(node, "id", getattr(node, "attr", None))
            if rebound in PY_OWN:
                self.local.add(rebound)
            if takes_browser(node):
                self.follow_doubt(name, "drives a browser")
            modules = []
            if isinstance(node, ast.Import):
                modules = [alias.name.split(".") for alias in node.names]
                self.local.update(alias.asname for alias in node.names if alias.asname)
                for parts in modules:
                    self.module(parts)
            elif isinstance(node, ast.ImportFrom):
                base = node.module.split(".") if node.module else []
                modules = [base]
                stdlib = not node.level and node.module in PY_STDLIB
                self.local.update(alias.asname or alias.name for alias in node.names
                                  if not stdlib or alias.asname not in (None, alias.name))
                wanted = [base, *([*base, alias.name] for alias in node.names)]
                found = []  # for a relative import, whether each of `wanted` is a listed file
                for parts in wanted:
                    if not node.level:
                        self.module(parts)
                        continue
                    path = "/".join([*folders[:len(folders) - node.level + 1], *parts])
                    candidates = (f"{path}.py", posixpath.join(path, "__init__.py"))
                    self.add(*candidates)
                    found.append(any(c in self.files for c in candidates))
                # A folder without `__init__.py` is fine when every name is a module in it. A name after
                # `from . import` may be defined in the package, so it is not looked for.
                if node.level and node.module and not (found[0] or all(found[1:])):
                    self.follow_doubt(name, f"imports {'.' * node.level}{node.module}, which cannot be followed")
            elif isinstance(node, ast.Call) and callee(node) in ("import_module", "__import__"):
                given = node.args[0] if node.args else None
                if isinstance(given, ast.Constant) and isinstance(given.value, str):
                    self.module(given.value.lstrip(".").split("."))
                else:
                    self.follow_doubt(name, "imports by a computed name")
            elif isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
                strings.append(node)
            if any(parts and parts[0] in PY_BROWSERS for parts in modules):
                self.follow_doubt(name, "drives a browser")
        literals = []  # judged once every file has been read
        for node in strings:
            if node in docstrings:
                continue
            value = node.value if isinstance(node.value, str) else node.value.decode("utf-8", "replace")
            self.words(value)
            if re.search(r"\bimport\b", value):  # code to run, e.g. `python -c`
                self.bare_modules(value)
            # `".harness/x-%s" % n` and `.format()` fill in the path itself.
            above, _ = parents.get(node, (None, None))
            if re.search(NAMED.pattern + r"[%{]", value) and (
                    isinstance(above, ast.BinOp) and isinstance(above.op, ast.Mod)
                    or isinstance(above, ast.Attribute) and above.attr.startswith("format")):
                self.build_doubt(name, BUILDS)
            for match, at_end in self.paths(name, value):
                alone = at_end and not SHELL_BEFORE.search(value[:match.start()])
                literals.append((node, value, at_end, alone))
        self.held.setdefault(name, set())
        self.python.append((name, parents, bool(literals), literals))

    def check_python(self):
        """Look at every use of a named path, and of a variable holding it wherever it was imported to."""
        for name, parents, _, literals in self.python:
            for node, value, at_end, alone in literals:
                why, bound = py_use(node, parents, self.local, self.opens)
                if at_end:
                    self.held[name] |= bound
                if not alone:  # only a whole shell command that just reads is known
                    call, where = parents.get(node, (None, None))
                    if (isinstance(call, ast.Call) and where == "args" and call.args[0] is node
                            and callee(call) not in self.local | PY_WRAPPERS | {"split"} and only_reads(value)):
                        continue
                    why = BUILDS if at_end and why == BUILDS else ODD
                self.doubt(name, why)
        before = None
        while before != (before := sum(map(len, self.held.values()))):  # until no new name is held
            everywhere = set().union(*self.held.values()) if self.held else set()
            for name, parents, names_a_path, _ in self.python:
                held = self.held[name]
                wild = used = False
                for node, (up, _) in parents.items():
                    if isinstance(node, ast.alias):
                        wild = wild or node.name.split(".")[-1] in WILD_NAMES
                        if node.name in everywhere:
                            held.add(node.asname or node.name)
                        elif node.name == "*":
                            held |= everywhere
                        continue
                    if isinstance(node, ast.Name):
                        word, known = node.id, held
                    elif isinstance(node, ast.Attribute):
                        word, known = node.attr, everywhere
                    else:
                        continue
                    wild = wild or word in WILD_NAMES
                    stored = isinstance(node.ctx, ast.Store)
                    if word not in known or stored and not isinstance(up, ast.AugAssign):
                        continue
                    used = True
                    why, bound = py_use(node, parents, self.local, self.opens)
                    held |= bound
                    self.doubt(name, why)
                if wild and (names_a_path or used):
                    self.build_doubt(name, WILD)
        self.check_python_ways_round()

    def check_python_ways_round(self):
        """A held name given as a string, and a path read back off an opened file."""
        held = set().union(*self.held.values()) if self.held else set()
        handles = set()
        for _, parents, _, _ in self.python:
            for call in self.opens.intersection(parents):
                up = parents[call][0]
                if isinstance(up, ast.withitem):
                    handles |= target_names(up.optional_vars)
                elif isinstance(up, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
                    for target in getattr(up, "targets", None) or [up.target]:
                        handles |= target_names(target)
        for name, parents, _, _ in self.python:
            for node in parents:
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in held:
                    self.doubt(name, ODD)
                elif isinstance(node, ast.Call) and callee(node) in ("eval", "exec"):
                    for part in (part for arg in node.args for part in ast.walk(arg)):
                        if isinstance(part, ast.Constant) and held.intersection(re.findall(r"\w+", str(part.value))):
                            self.doubt(name, ODD)
                elif isinstance(node, ast.Attribute) and node.attr == "name":
                    part = node.value
                    while part is not None:  # also `f.buffer.name`
                        if part in self.opens or getattr(part, "id", getattr(part, "attr", None)) in handles:
                            self.doubt(name, ODD)
                        part = part.value if isinstance(part, ast.Attribute) else None

    def read_script(self, name, text):
        if JS_PATTERN_IMPORT.search(text):
            self.follow_doubt(name, "imports by a computed name")
        specs = [match[2] for match in JS_FROM.finditer(text)]
        for call in JS_CALL.finditer(text):
            literal = JS_LITERAL.match(text, call.end())
            if literal:
                specs.append(next(group for group in literal.groups() if group is not None))
            else:
                self.follow_doubt(name, "imports by a computed name")
        config = ".config." in name  # a browser tool's settings file does not drive the browser
        if not config and (any(JS_BROWSER.match(spec) for spec in specs) or re.search(r"\bcy\.\w+\(", text)):
            self.follow_doubt(name, "drives a browser")
        for spec in specs:
            self.script_import(name, spec)
        self.words(text, modules=False)
        code, literals = js_mask(text)
        matches = [match for match, _ in self.paths(name, text)]
        self.held.setdefault(name, set())
        self.scripts.append((name, text, code, literals, matches))

    def script_import(self, source, spec):
        spec = spec.split("?")[0]
        if spec.split("/")[0] in (".", ".."):
            base = posixpath.normpath(posixpath.join(posixpath.dirname(source), spec))
            candidates = self.candidates("" if base == "." else base)
            candidates.append(f"{base}.json")
            self.add(*candidates)
            # A `.harness/` import is not listed here; `paths` tracks it by name.
            if not MENTION.search(spec.encode()) and not any(c in self.files for c in candidates):
                self.follow_doubt(source, f"imports {spec}, which cannot be followed")
            return
        if spec.startswith("node:") or spec.split("/")[0] in NODE_BUILTINS:
            return
        local, ordinary, other = self.dependencies()
        parts = spec.split("/")
        package = "/".join(parts[:2 if spec.startswith("@") else 1])
        if package in local:  # a workspace package: its entry can be anywhere in its folder
            self.add(*(name for name in sorted(self.files) if name.startswith(local[package])))
            return
        installed = package in ordinary and package not in other
        found = False
        # A path alias or baseUrl: match the end of the path, dropping leading segments.
        for index in range(1 if installed else len(parts)):
            for candidate in self.candidates("/".join(parts[index:])):
                matches = self.endings.get(candidate, ())
                found = found or bool(matches)
                self.add(*matches)
        if not found and not installed:
            self.follow_doubt(source, f"imports {spec}, which cannot be followed")

    def candidates(self, base):
        stem, suffix = posixpath.splitext(base)
        names = [base, *(base + s for s in SCRIPTS), posixpath.join(base, "package.json"),
                 *(posixpath.join(base, "index" + s) for s in SCRIPTS)]
        if suffix in (".js", ".jsx", ".mjs", ".cjs"):  # TypeScript writes `./x.js` for x.ts
            names += [stem + s for s in TS]
        return names

    def dependencies(self):
        """(local package name -> its folder, installed names, names that point elsewhere)."""
        if self.packages is None:
            local, ordinary, other = self.packages = ({}, set(), set())
            for name in self.endings.get("package.json", ()):
                try:
                    data = json.loads((self.root / name).read_bytes())
                    if isinstance(data.get("name"), str):
                        local[data["name"]] = name[:-len("package.json")]
                    for kind in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
                        for package, version in data.get(kind, {}).items():
                            linked = str(version).startswith(("workspace:", "file:", "link:", "portal:"))
                            (other if linked else ordinary).add(package)
                except (ValueError, AttributeError):
                    continue  # its imports then count as not followed
        return self.packages

    def check_scripts(self):
        local = {found[1] for script in self.scripts for pattern in JS_DEFINES for found in pattern.finditer(script[2])}
        for script in self.scripts:
            for found in JS_REBINDS.finditer(script[2]):
                given = found[1] or found[2] or found[3] or ""  # in a parameter list, `fs.open` is not a parameter
                local |= JS_OWN.intersection(re.findall(r"(?<![\w$.])[\w$]+" if found[2] else r"[\w$]+", given))
        for name, text, code, literals, matches in self.scripts:
            for match in matches:
                self.check_literal(name, text, code, literals, match, local)
        before = None
        while before != (before := sum(map(len, self.held.values()))):  # until no new name is held
            everywhere = set().union(*self.held.values()) if self.held else set()
            for name, text, code, literals, matches in self.scripts:
                held = self.held[name]
                for word in everywhere:
                    escaped = re.escape(word)
                    clause = re.search(rf"""\bimport\b[^;'"]*?(?<![\w$]){escaped}(?![\w$])[^;'"]*?\bfrom\b"""
                                       rf"""|\{{[^}}]*(?<![\w$]){escaped}(?![\w$])[^}}]*\}}\s*=\s*require""", text)
                    if clause:
                        alias = re.search(rf"(?<![\w$]){escaped}\s*(?:as\s|:)\s*([\w$]+)", clause[0])
                        held.add(alias[1] if alias else word)
                clauses = [found.span() for found in re.finditer(
                    r"""\bimport\b[^;'"()=]*?\bfrom\b|\{[^{}]*\}\s*=\s*(?:await\s+)?(?:require|import)\b""", code)]
                used = False
                for word in everywhere | held:
                    # A variable of this file or an imported one, or an attribute of anything.
                    start = r"(?<![\w$])" if word in held else r"(?<=\.)"
                    for match in re.finditer(rf"{start}{re.escape(word)}(?![\w$])", code):
                        used = True
                        if not any(low <= match.start() < high for low, high in clauses):
                            self.check_variable(name, text, code, literals, match, held, local)
                if (matches or used) and JS_GLOB.search(text):
                    self.build_doubt(name, WILD)
        everywhere = set().union(*self.held.values()) if self.held else set()
        for name, text, code, literals, _ in self.scripts:
            if (any(text[start + 1:end - 1] in everywhere for start, end in literals)
                    or any(re.search(rf"(?<![\w$]){re.escape(handle)}\s*\??\.\s*path(?![\w$])", code)
                           for handle in self.handles)):
                self.doubt(name, ODD)

    def check_literal(self, name, text, code, literals, match, local):
        """Judge one named path where a script writes it."""
        span = min((s for s in literals if s[0] < match.start() < s[1]), key=lambda s: s[1] - s[0], default=None)
        if not span:
            if code[match.start()] != " ":  # not in a comment
                self.doubt(name, ODD)
            return
        start, end = span
        at_end = not text[match.end():end - 1].strip(".")
        why, bound = js_use(code, start, end, local, self.handles)
        if at_end:
            self.held[name] |= bound
        if not at_end or SHELL_BEFORE.search(re.sub(r"\$\{[^}]*\}", "", text[start + 1:match.start()])):
            # Only a whole shell command that just reads is known.
            called, _ = js_call(code, start)
            if (code[:start].rstrip().endswith("(") and called
                    and called not in local | JS_JOINS | {"String", "split"}
                    and code[end:].lstrip()[:1] in (",", ")") and only_reads(text[start + 1:end - 1])):
                return
            why = BUILDS if at_end and why == BUILDS else ODD
        self.doubt(name, why)

    def check_variable(self, name, text, code, literals, match, held, local):
        """Judge one use of a variable that holds a named path."""
        start, end = match.span()
        start -= len(re.search(r"(?:[\w$]+\s*\??\.\s*)*$", code[max(0, start - 80):start])[0])
        head = code[max(0, start - 80):start].rstrip()
        after = code[end:end + 80]
        if (re.search(r"(?<![\w$.])(const|let|var)$", head) or re.match(r"\s*(?::\s*string\s*)?=(?![=>])", after)
                or head.endswith(("{", ",", ";")) and re.match(r"\s*\??:", after)):
            return  # it is being given a value, not used
        if head.endswith("${"):
            if re.compile(r"\}[^\s`\"']").match(text, end):
                return self.doubt(name, BUILDS)
            # The template is the path when the variable ends it and only a path stands before.
            span = min((s for s in literals if s[0] < start < s[1]), key=lambda s: s[1] - s[0], default=None)
            if not (span and code.startswith("}`", end)) or SHELL_BEFORE.search(
                    re.sub(r"\$\{[^}]*\}", "", text[span[0] + 1:start].rsplit("${", 1)[0])):
                return self.doubt(name, ODD)
            start, end = span
        why, bound = js_use(code, start, end, local, self.handles)
        held |= bound
        self.doubt(name, why)

    def entries(self):
        """Yield (path, kind, link, content) for every `.harness/` entry a named path starts."""
        if not self.named:
            return
        named = [name.lower() for name in self.named]
        saved = FOLDER.as_posix() + "/"
        if any(saved.startswith(name) or name.startswith(saved) for name in named):
            self.build_doubt(min(self.named), "takes in the saved passes, which this script rewrites")
        pending = [".harness"]
        for rel in pending:  # folders add to the list as it is read
            path = self.root / rel
            low = rel.lower()
            try:
                mode = os.lstat(path).st_mode
            except (FileNotFoundError, NotADirectoryError):
                continue
            link = os.readlink(os.fsencode(path)) if stat.S_ISLNK(mode) else b""
            if link:
                try:
                    mode = os.stat(path).st_mode
                except FileNotFoundError:
                    mode = 0  # dangling: the link text is all there is
            folder = stat.S_ISDIR(mode)
            forms = (low, low + "/") if folder else (low,)
            matched = any(form.startswith(name) for form in forms for name in named)
            on_the_way = any(name.startswith(low + "/") for name in named)
            if not (matched or on_the_way) or low + "/" == saved:
                continue
            content = b""
            if folder:
                if link:
                    self.build_doubt(rel, "is a link to a folder")
                    continue
                pending += sorted(f"{rel}/{child}" for child in os.listdir(path))
                kind = b"d"
            elif not matched:
                continue
            elif stat.S_ISREG(mode):
                content = path.read_bytes()
                kind = b"x" if mode & stat.S_IXUSR else b"f"
                if low.endswith(PYTHON + SCRIPTS + (".sh",)):
                    # Only the command may name it, so no listed file need mention `.harness`.
                    self.build_doubt(rel, "is a script under .harness/, which is not followed")
            elif mode:
                raise ValueError(f"{rel} is not an ordinary file")
            else:
                kind = b"-"
            if matched:
                yield rel, kind, link, content


def framed(name, kind, link, content):
    # Names hold no NUL and both digests have a fixed length, so entries cannot run together.
    return (name + b"\0" + kind + (b"l" if link else b"-")
            + hashlib.sha256(link).digest() + hashlib.sha256(content).digest())


def fingerprint(root, test_file, command):
    """(hash of every non-ignored file and the used `.harness/` files, why those cannot be told or None).

    Raises on anything it cannot cover.
    """
    listed = git(root, "ls-files", "-z", "--cached") + git(root, "ls-files", "-z", "--others", "--exclude-standard")
    total = hashlib.sha256()
    mentioned = False
    files = set()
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
        total.update(framed(name, kind, link, content))
        if kind != b"-":
            files.add(shown)
        markdown = shown.lower().endswith(MARKDOWN)
        if shown == test_file:  # whatever its kind
            markdown = False
        if not mentioned and shown.rsplit("/", 1)[-1] != ".gitignore":
            mentioned = bool(MENTION.search(link) or (not markdown and MENTION.search(content)))
    if test_file not in files:
        raise ValueError(f"{test_file} is not covered by the fingerprint (ignored by git or under .harness)")
    uses = Uses(root, files)
    uses.follow(test_file, command)
    for rel, kind, link, content in uses.entries():
        total.update(framed(os.fsencode(rel), kind, link, content))
    for name in sorted(uses.named):
        total.update(b"\0named\0" + os.fsencode(name) + b"\0")
    # A file that cannot be followed only matters in a project that mentions `.harness` somewhere.
    doubt = uses.built or uses.odd or (uses.unfollowed if mentioned else None)
    if doubt:
        total.update(b"\0doubt\0" + doubt.encode("utf-8", "backslashreplace"))
    return total.hexdigest(), doubt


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


def take_fingerprint(root, in_git, test_file, command):
    """(fingerprint, None) or (None, why there is none)."""
    if not in_git:
        return None, "not a git project"
    try:
        return fingerprint(root, test_file, command)[0], None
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
        before = take_fingerprint(root, in_git, test_file, args.command)
        status, output, seconds, why = 0, b"", 0, None
        if not stopped:
            status, output, seconds, why = execute(args.command, root, args.timeout, stopped)
        line = f"no pass saved: {why}"
        if not why and not stopped:
            try:
                after = take_fingerprint(root, in_git, test_file, args.command)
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

    code, doubt = fingerprint(root, test_file, args.command)
    if doubt:
        return "run", doubt
    if record["fingerprint"] != code:
        return "run", "the code has changed since the pass"
    return "reuse", (f"{test_file} passed: {shlex.join(args.command)}; exit status 0; log "
                     f"{log.relative_to(root).as_posix()}; finished {record['finished']} by the {record['role']}")


def read_report(path):
    """The root of a JUnit XML report of a passing run."""
    report = ElementTree.fromstring(path.read_bytes())
    if report.tag not in ("testsuites", "testsuite"):
        raise ValueError("not a JUnit XML report")
    for element in report.iter():
        counts = (element.get("failures", "0"), element.get("errors", "0"))
        if element.tag in ("failure", "error") or (
                element.tag in ("testsuites", "testsuite") and any(int(count) for count in counts)):
            raise ValueError("it shows a failure or error")
    return report


def case_file(root, folder, case, suite):
    """The project file a test case belongs to, or None."""
    classname = case.get("classname", "")
    names = [case.get("file"), suite.get("file"), classname, suite.get("name")]
    if MODULE.fullmatch(classname):
        parts = classname.split(".")
        names += ["/".join(parts[:end]) + ".py" for end in range(len(parts), 0, -1)]
    for name in filter(None, names):
        try:
            return test_path(root, folder / name)
        except (OSError, ValueError):
            pass
    return None


def usable_time(element):
    try:
        seconds = float(element.get("time"))
    except (TypeError, ValueError):
        return None
    return seconds if math.isfinite(seconds) and seconds >= 0 else None


def file_times(root, folder, report):
    """({test file: seconds}, number of cases matched to no file)."""
    parts, ran, unmatched = {}, set(), 0  # parts: a file's time from each suite holding it
    for suite in report.iter():
        held = {}
        cases = suite.findall("testcase")
        for case in cases:
            name = case_file(root, folder, case, suite)
            if name is None:
                unmatched += 1
                continue
            held.setdefault(name, []).append(usable_time(case))
            if case.find("skipped") is None:
                ran.add(name)
        own = None
        if suite.tag == "testsuite" and suite.find(".//testsuite") is None:
            own = usable_time(suite)
        for name, seconds in held.items():
            whole = own is not None and len(seconds) == len(cases)
            parts.setdefault(name, []).extend([own] if whole else seconds)
    times = {}
    for name in ran:
        try:
            times[name] = math.fsum(parts[name])
        except (TypeError, OverflowError):  # a time that is needed is unusable, or the sum is too big
            pass
    return times, unmatched


def recorded_command(path):
    try:
        read_time(path)
        command = json.loads(path.read_bytes())["command"]
    except Exception:
        return []
    return command if isinstance(command, list) else []


def record_times(args):
    root, _ = project_root()
    try:
        times, unmatched = file_times(root, root / args.folder, read_report(root / args.junit))
    except (OSError, ValueError, LookupError, ElementTree.ParseError) as error:
        say(f"slow-tests: no time changed: cannot use the report {args.junit} ({error})")
        return 2
    for test_file, seconds in times.items():
        path = saved_path(root, test_file, ".time.json")
        timing = {"test_file": test_file, "command": recorded_command(path), "seconds": seconds}
        write_atomic(path, json.dumps(timing).encode())
    count = len(times)
    line = f"times recorded for {count} test file{'s' * (count != 1)}" if count else "no test file could be timed"
    if unmatched:
        line += f"; {unmatched} test case{'s' * (unmatched != 1)} matched no file"
    say(f"slow-tests: {line}")
    return 0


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
        say(f"{label} {one_decimal(seconds)}s {test_file} {command}".rstrip())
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
    if name == ["times"]:
        parser = Parser(prog="slow-tests.py times", allow_abbrev=False, add_help=False)
        parser.add_argument("--junit", required=True)
        parser.add_argument("--folder", default=".")
        args = parser.parse_args(argv[1:])
        args.name = "times"
        return args
    if name not in (["run"], ["check"]):
        raise ValueError("expected run, check, list or times")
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
        if args.name == "times":
            return record_times(args)
        return run(args) if args.name == "run" else list_times()
    except ValueError as error:
        say(f"slow-tests: {error}", sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
