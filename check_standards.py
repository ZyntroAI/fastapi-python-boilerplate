#!/usr/bin/env python3
"""FastAPI standards checker (AST). Scans app/ and services/ by default.

MUST   A1  blocking call inside async def
MUST   A2  client created inside a route handler (use lifespan; `with` usage is allowed)
MUST   D1  awaited DB call inside a loop (heuristic for N+1, review manually)
MUST   P1  route without response_model or return annotation
MUST   S2  hardcoded secret or token-shaped literal
SHOULD S1  mutating route (POST/PUT/PATCH/DELETE) with no Depends() (heuristic)
SHOULD D2  list endpoint without limit/offset/page parameter (heuristic)
SHOULD Q1  route path never appears in the tests directory (heuristic)
SHOULD L1  print() in application code

Suppress one finding with `# noqa: A1` on the reported line, and explain it in the PR.
Config: standards.toml (auto-detected; levels, paths, extra patterns). Python 3.11+ or `pip install tomli`.
Baseline: --write-baseline FILE records today's findings; later runs only fail on new ones.
Exit code 1 if any MUST finding exists (any finding with --strict). Core needs only the standard library.
"""
import argparse
import ast
import fnmatch
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

SKIP_DIRS = {"__pycache__", ".venv", "venv", "node_modules", "migrations", "alembic", "tests"}
HTTP = {"get", "post", "put", "patch", "delete", "options", "head"}
MUTATING = {"POST", "PUT", "PATCH", "DELETE"}
RULES = {
    "A1": ("MUST", "Blocking call inside async def",
           "Use an async client (httpx/asyncpg), or make the function a plain def so FastAPI runs it in a threadpool."),
    "A2": ("MUST", "Client created inside a route handler",
           "Create clients once in lifespan, store them on app.state and share them. Using the client as a `with` context manager is allowed."),
    "D1": ("MUST", "Awaited DB call inside a loop (possible N+1)",
           "Load related rows with selectinload/joinedload, or batch the query (WHERE id IN ...)."),
    "P1": ("MUST", "Route without response_model or return annotation",
           "Add response_model=Model or annotate the return type so output is filtered and documented."),
    "S2": ("MUST", "Hardcoded secret",
           "Read secrets from the environment with pydantic-settings, and rotate anything already committed."),
    "S1": ("SHOULD", "Mutating route without Depends()",
           "Add an auth dependency or router-level dependencies=[...]; if the route is public, add `# noqa: S1` and say why."),
    "D2": ("SHOULD", "List endpoint without pagination",
           "Add limit/offset (or page/cursor) parameters with a maximum page size."),
    "Q1": ("SHOULD", "Route path not found in tests",
           "Add a test that calls this path, for example with httpx.AsyncClient."),
    "L1": ("SHOULD", "print() in application code",
           "Use logging.getLogger(__name__) so output is structured and filterable."),
}
BLOCKING = {
    "time.sleep", "requests.get", "requests.post", "requests.put", "requests.patch",
    "requests.delete", "requests.head", "requests.request", "urllib.request.urlopen",
    "subprocess.run", "subprocess.call", "subprocess.check_call", "subprocess.check_output",
    "os.system", "sqlite3.connect", "psycopg2.connect",
}
CLIENT_CTORS = {
    "httpx.AsyncClient", "httpx.Client", "aiohttp.ClientSession", "Redis", "redis.Redis",
    "Redis.from_url", "redis.Redis.from_url", "aioredis.from_url", "create_engine",
    "create_async_engine", "sqlalchemy.create_engine", "AsyncOpenAI", "OpenAI", "AsyncGroq",
    "Groq", "AsyncAnthropic", "Anthropic",
}
DB_ATTRS = {"execute", "scalar", "scalars", "fetch", "fetchrow", "fetchval", "fetchone", "fetchall", "refresh"}
PAGING = {"limit", "offset", "skip", "page", "page_size", "per_page", "size", "cursor"}
DEFAULT_PUBLIC = ["login", "signup", "register", "token", "health", "webhook"]
SECRET_NAME = re.compile(r"(secret|password|passwd|api_?key|private_?key|auth_?token|access_?token)", re.I)
SAFE_SUFFIX = re.compile(r"(_url|_path|_header|_name|_field|_type|_endpoint|_env)$", re.I)
KEY_LITERAL = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16})")
NOQA = re.compile(r"#\s*noqa:\s*([A-Z0-9,\s]+)")


class Finding(NamedTuple):
    path: str
    line: int
    rule: str
    msg: str
    level: str = "MUST"
    text: str = ""


# ---------------------------------------------------------------- config
def load_config(path: Optional[str]) -> dict:
    if not path:
        return {}
    try:
        import tomllib
    except ModuleNotFoundError:
        try:
            import tomli as tomllib  # type: ignore
        except ModuleNotFoundError:
            raise ValueError("reading standards.toml needs Python 3.11+ or `pip install tomli`")
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def build_cfg(user: Optional[dict] = None) -> dict:
    u = user or {}
    levels = {r: v[0] for r, v in RULES.items()}
    for r, lv in (u.get("rules") or {}).items():
        if r not in RULES:
            raise ValueError(f"unknown rule '{r}' in [rules]")
        if lv not in ("MUST", "SHOULD", "off"):
            raise ValueError(f"rule {r}: level must be MUST, SHOULD or off (got '{lv}')")
        levels[r] = lv
    return {
        "levels": levels,
        "paths": list(u.get("paths", ["app", "services"])),
        "tests": list(u.get("tests", ["tests"])),
        "exclude": list(u.get("exclude", [])),
        "public": [p.lower() for p in u.get("public_paths", DEFAULT_PUBLIC)],
        "blocking": BLOCKING | set(u.get("extra_blocking", [])),
        "ctors": CLIENT_CTORS | set(u.get("extra_client_ctors", [])),
        "paging": PAGING | set(u.get("extra_paging_params", [])),
    }


# ---------------------------------------------------------------- AST checks
def dotted(node) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return ""


def route_info(node):
    for d in node.decorator_list:
        if (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                and d.func.attr in HTTP and isinstance(d.func.value, ast.Name)):
            return d.func.attr.upper(), {k.arg: k.value for k in d.keywords if k.arg}, d.args
    return None


class _Checker(ast.NodeVisitor):
    def __init__(self, filename, cfg, tests_text):
        self.f, self.cfg, self.tests = filename, cfg, tests_text
        self.out, self.stack, self.loops, self.ctx = [], [], 0, set()

    def add(self, node, rule, msg):
        lv = self.cfg["levels"][rule]
        if lv != "off":
            self.out.append(Finding(self.f, node.lineno, rule, msg, lv))

    def _func(self, node, kind):
        info = route_info(node)
        if info:
            self._route(node, info)
        self.stack.append((kind, bool(info)))
        saved, self.loops = self.loops, 0
        for stmt in node.body:
            self.visit(stmt)
        self.loops = saved
        self.stack.pop()

    def visit_FunctionDef(self, node):
        self._func(node, "sync")

    def visit_AsyncFunctionDef(self, node):
        self._func(node, "async")

    @staticmethod
    def _has_dep(node, kws):
        if "dependencies" in kws:
            return True
        parts = [d for d in node.args.defaults + node.args.kw_defaults if d is not None]
        parts += [a.annotation for a in node.args.args + node.args.kwonlyargs if a.annotation is not None]
        for p in parts:
            for sub in ast.walk(p):
                if isinstance(sub, ast.Call) and dotted(sub.func).split(".")[-1] in {"Depends", "Security"}:
                    return True
        return False

    def _route(self, node, info):
        method, kws, args = info
        path = str(args[0].value) if args and isinstance(args[0], ast.Constant) else "?"
        label = f"{method} {path}"
        sc = kws.get("status_code")
        exempt = "response_class" in kws or (isinstance(sc, ast.Constant) and sc.value == 204)
        has_rm = "response_model" in kws
        has_ret = node.returns is not None and not (
            isinstance(node.returns, ast.Constant) and node.returns.value is None)
        if not (has_rm or has_ret or exempt):
            self.add(node, "P1", f"{label} has no response_model or return annotation")
        shape = " ".join(ast.unparse(x) for x in (kws.get("response_model"), node.returns) if x is not None)
        if re.search(r"\b(list|List|Sequence)\[", shape):
            params = {a.arg for a in node.args.args + node.args.kwonlyargs}
            if not params & self.cfg["paging"]:
                self.add(node, "D2", f"{label} returns a list but has no limit/offset/page parameter")
        if (method in MUTATING and not self._has_dep(node, kws)
                and not any(p in path.lower() for p in self.cfg["public"])):
            self.add(node, "S1", f"{label} changes data but has no Depends(); add auth or mark it public")
        if self.tests is not None:
            needle = path.split("{")[0].rstrip("/")
            if len(needle) > 1 and needle not in self.tests:
                self.add(node, "Q1", f"{label} does not appear in the tests")

    def visit_For(self, node):
        self.visit(node.iter)
        self.loops += 1
        for s in node.body + node.orelse:
            self.visit(s)
        self.loops -= 1

    visit_AsyncFor = visit_For

    def _loop(self, node):
        self.loops += 1
        self.generic_visit(node)
        self.loops -= 1

    visit_While = visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _loop

    def visit_With(self, node):
        for item in node.items:
            if isinstance(item.context_expr, ast.Call):
                self.ctx.add(id(item.context_expr))
        self.generic_visit(node)

    visit_AsyncWith = visit_With

    def visit_Await(self, node):
        v = node.value
        if (self.loops and isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute)
                and v.func.attr in DB_ATTRS):
            self.add(node, "D1", f"awaited .{v.func.attr}() inside a loop; batch it or use eager loading")
        self.generic_visit(node)

    def _secret(self, value, name, at):
        if (name and SECRET_NAME.search(name) and not SAFE_SUFFIX.search(name)
                and isinstance(value, ast.Constant) and isinstance(value.value, str)
                and len(value.value) >= 8 and not re.search(r"\s|^https?://", value.value)):
            self.add(at, "S2", f"hardcoded secret in '{name}'; read it from the environment")

    def visit_Call(self, node):
        name = dotted(node.func)
        if self.stack and self.stack[-1][0] == "async" and name in self.cfg["blocking"]:
            self.add(node, "A1", f"{name}() blocks the event loop inside async def")
        if any(r for _, r in self.stack) and name in self.cfg["ctors"] and id(node) not in self.ctx:
            self.add(node, "A2", f"{name}() created per request; create it in lifespan and share it")
        if name == "print":
            self.add(node, "L1", "print() in application code; use logging")
        for kw in node.keywords:
            self._secret(kw.value, kw.arg, kw.value)
        self.generic_visit(node)

    def visit_Assign(self, node):
        for t in node.targets:
            n = t.id if isinstance(t, ast.Name) else t.attr if isinstance(t, ast.Attribute) else None
            self._secret(node.value, n, node)
        self.generic_visit(node)

    def visit_AnnAssign(self, node) -> None:
        t = node.target
        n = t.id if isinstance(t, ast.Name) else t.attr if isinstance(t, ast.Attribute) else None
        if node.value is not None:
            self._secret(node.value, n, node)
        self.generic_visit(node)

    def visit_Constant(self, node):
        if isinstance(node.value, str) and KEY_LITERAL.search(node.value):
            self.add(node, "S2", "token-shaped literal; never commit keys")


def check_source(source: str, filename: str = "<src>", cfg: Optional[dict] = None,
                 tests_text: Optional[str] = None) -> List[Finding]:
    tree = ast.parse(source)
    c = _Checker(filename, cfg or build_cfg(), tests_text)
    c.visit(tree)
    lines = source.splitlines()
    out, seen = [], set()
    for f in sorted(c.out, key=lambda x: (x.line, x.rule)):
        text = lines[f.line - 1] if 0 < f.line <= len(lines) else ""
        m = NOQA.search(text)
        if m and f.rule in {x.strip() for x in m.group(1).split(",")}:
            continue
        if (f.line, f.rule) not in seen:
            seen.add((f.line, f.rule))
            out.append(f._replace(text=text.strip()))
    return out


# ---------------------------------------------------------------- baseline
def fingerprint(f: Finding) -> str:
    return hashlib.sha1(f"{f.path}|{f.rule}|{f.text}".encode()).hexdigest()[:16]


def make_baseline(findings: List[Finding]) -> dict:
    return {"version": 1, "findings": [{"path": f.path, "rule": f.rule, "fp": fingerprint(f)} for f in findings]}


def apply_baseline(findings: List[Finding], baseline: dict):
    left = Counter(e["fp"] for e in baseline.get("findings", []))
    kept, suppressed = [], 0
    for f in findings:
        fp = fingerprint(f)
        if left[fp] > 0:
            left[fp] -= 1
            suppressed += 1
        else:
            kept.append(f)
    return kept, suppressed


# ---------------------------------------------------------------- output
def render(findings, fmt, strict, n_files, suppressed):
    fails = [x for x in findings if x.level == "MUST" or strict]
    if fmt == "json":
        print(json.dumps({
            "files": n_files, "failing": len(fails), "warnings": len(findings) - len(fails),
            "suppressed_by_baseline": suppressed,
            "findings": [{"path": x.path, "line": x.line, "rule": x.rule, "level": x.level, "message": x.msg}
                         for x in findings]}, indent=2))
    elif fmt == "markdown":
        if not findings:
            print("### FastAPI standards: no findings")
        else:
            print(f"### FastAPI standards: {len(fails)} failing, {len(findings) - len(fails)} warning(s)\n")
            print("| File | Line | Rule | Level | Message |\n|---|---|---|---|---|")
            for x in findings:
                print(f"| `{x.path}` | {x.line} | {x.rule} | {x.level} | {x.msg.replace('|', '/')} |")
    else:
        for x in findings:
            if fmt == "github":
                kind = "error" if x.level == "MUST" or strict else "warning"
                print(f"::{kind} file={x.path},line={x.line},title={x.rule}::{x.msg}")
            else:
                print(f"{x.path}:{x.line}: {x.rule} {x.msg} [{x.level}]")
        extra = f", {suppressed} suppressed by baseline" if suppressed else ""
        print(f"\n{n_files} files checked: {len(fails)} failing, {len(findings) - len(fails)} warning(s){extra}")
    return fails


def py_files(roots, exclude=()):
    for r in roots:
        p = Path(r)
        if p.exists():
            for f in sorted(p.rglob("*.py")):
                if SKIP_DIRS.intersection(f.parts):
                    continue
                if any(fnmatch.fnmatch(f.as_posix(), g) for g in exclude):
                    continue
                yield f


def read_tests(dirs) -> Optional[str]:
    chunks = []
    for d in dirs:
        p = Path(d)
        if p.exists():
            chunks += [f.read_text(encoding="utf-8", errors="replace") for f in sorted(p.rglob("*.py"))]
    return "\n".join(chunks) if chunks else None


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paths", nargs="*", help="directories to scan (default: from config, else app services)")
    ap.add_argument("--config", help="path to standards.toml (default: ./standards.toml if present)")
    ap.add_argument("--select", help="comma-separated rule IDs, e.g. A1,P1")
    ap.add_argument("--strict", action="store_true", help="fail on SHOULD findings too")
    ap.add_argument("--format", choices=["text", "github", "json", "markdown"], default="text")
    ap.add_argument("--baseline", help="ignore findings recorded in this file (default: ./standards-baseline.json if present)")
    ap.add_argument("--write-baseline", metavar="FILE", help="record current findings and exit 0")
    ap.add_argument("--list-rules", action="store_true", help="show all rules and exit")
    ap.add_argument("--explain", metavar="RULE", help="show why a rule exists and how to fix it")
    a = ap.parse_args(argv)

    if a.list_rules:
        for r, (lv, title, _) in RULES.items():
            print(f"{r}  {lv:<6}  {title}")
        return 0
    if a.explain:
        r = a.explain.upper()
        if r not in RULES:
            print(f"unknown rule '{a.explain}'. Known: {', '.join(RULES)}", file=sys.stderr)
            return 2
        print(f"{r} [{RULES[r][0]}] {RULES[r][1]}\nFix: {RULES[r][2]}")
        return 0

    cfg_path = a.config or ("standards.toml" if Path("standards.toml").exists() else None)
    try:
        cfg = build_cfg(load_config(cfg_path))
    except (ValueError, OSError) as e:
        print(f"config error: {e}", file=sys.stderr)
        return 2

    tests_text = None
    if cfg["levels"]["Q1"] != "off":
        tests_text = read_tests(cfg["tests"])
        if tests_text is None:
            print("note: Q1 skipped, no test files found", file=sys.stderr)

    findings, n = [], 0
    for f in py_files(a.paths or cfg["paths"], cfg["exclude"]):
        n += 1
        try:
            findings += check_source(f.read_text(encoding="utf-8"), f.as_posix(), cfg, tests_text)
        except SyntaxError as e:
            print(f"warning: {f}:{e.lineno}: syntax error, skipped", file=sys.stderr)
    if a.select:
        chosen = {x.strip() for x in a.select.split(",")}
        findings = [x for x in findings if x.rule in chosen]

    if a.write_baseline:
        Path(a.write_baseline).write_text(json.dumps(make_baseline(findings), indent=1) + "\n", encoding="utf-8")
        print(f"baseline written: {len(findings)} finding(s) -> {a.write_baseline}")
        return 0

    base_path = a.baseline or ("standards-baseline.json" if Path("standards-baseline.json").exists() else None)
    suppressed = 0
    if base_path:
        try:
            findings, suppressed = apply_baseline(findings, json.loads(Path(base_path).read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            print(f"baseline error: {e}", file=sys.stderr)
            return 2

    return 1 if render(findings, a.format, a.strict, n, suppressed) else 0


if __name__ == "__main__":
    sys.exit(main())