# Does an update touch the AI? (28 Dec 2026, the owner: "Go ahead", asked whether updates that do not touch the AI may go out without the
# check by the real AI, which needs credit.) The fingerprint is of the whole server (main.py), its libraries and the real-AI cases, with
# only these left out: the server's version number, live help, and the words of the privacy page.
# Anything else that changes, a prompt, a rule, one letter of a comment, gives another fingerprint, and then the real AI is asked.
# Live help (1.28.3, 29 Dec): two people and a link, no AI. It is left out only while that can be seen in the code itself (live_only below):
# every name in it is its own, nothing outside uses them, and it changes nothing outside. If not, the whole server counts again.
# tests/ai_checked.json holds the fingerprint of the last server that passed the check by the real AI. After a server that changes the AI
# has passed, put its new fingerprint there: python3 tests/ai_print.py
import ast, hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
KEPT = os.path.join(HERE, "ai_checked.json")
START, END = "# ---- Live help: ", "# ---- The end of live help ----\n"
OWN = re.compile(r"(?:live|Live|LIVE|_live|_LIVE)(?:$|(?=[A-Z_])\w*)")
# What live help may use of the rest of the server: none of these reaches an AI
MAY_USE = {"app", "re", "time", "html", "hmac", "base64", "secrets", "asyncio", "deque", "BaseModel", "Header", "HTTPException", "HTMLResponse", "JSONResponse", "STATS", "PUBLIC_URL",
           "_check", "_hash", "_prune"}


def live_only(block: str, rest: str) -> None:
    """Raises ValueError unless the block is live help and nothing else."""
    def no(why): raise ValueError("live help is not on its own: " + why)
    tree = ast.parse(block); own = set(); known = set(dir(__builtins__) if not isinstance(__builtins__, dict) else __builtins__)
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names = [n.name]
            for d in n.decorator_list:
                a = d.args[0] if isinstance(d, ast.Call) and d.args else None
                if not (isinstance(a, ast.Constant) and str(a.value).startswith("/live/") and ast.unparse(d.func) in ("app.get", "app.post")): no("a decorator on " + n.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            names = [x.id if isinstance(x, ast.Name) else no("line %d" % n.lineno) for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in (t.elts if isinstance(t, ast.Tuple) else [t])]
        else: no("line %d" % n.lineno)
        for name in names:
            if not OWN.fullmatch(name): no("the name " + name)
        own |= set(names)
    for f in tree.body:
        mine = {a.arg for n in ast.walk(f) if isinstance(n, ast.arguments) for a in n.args + n.kwonlyargs} | {n.id for n in ast.walk(f) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        for n in ast.walk(f):
            if isinstance(n, (ast.Global, ast.Nonlocal, ast.Import)): no("line %d" % n.lineno)
            if isinstance(n, ast.ImportFrom):
                if n.module != "fastapi.responses": no("it imports " + str(n.module))
                mine |= {a.name for a in n.names}
            if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load): no("it sets %s" % ast.unparse(n))
        for n in ast.walk(f):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in own | mine | MAY_USE:
                if n.id not in known or n.id in ("exec", "eval", "globals", "locals", "vars", "setattr", "getattr", "delattr", "compile", "open", "__import__", "__builtins__"): no("it uses " + n.id)
    used = {n.id for n in ast.walk(ast.parse(rest)) if isinstance(n, ast.Name)} | {n.value for n in ast.walk(ast.parse(rest)) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    if used & own: no("the rest of the server uses " + ", ".join(sorted(used & own)))


def without(main: str) -> str:
    """main.py without the version number, live help and the words of the privacy page."""
    main, v = re.subn(r'^SERVER_VERSION = "[0-9.]+"$', "", main, flags=re.M)
    if v != 1 or main.count("\n" + START) != 1 or main.count("\n" + END) != 1:
        raise ValueError("main.py has another shape now: %d version numbers, %d live helps" % (v, main.count("\n" + START)))
    a, b = main.index("\n" + START) + 1, main.index("\n" + END) + 1 + len(END)
    block, main = main[a:b], main[:a] + main[b:]
    main, p = re.subn(r'(?<=\nasync def privacy\(\):\n)(    contact = [^\n]*\n    page = """)(?:(?!""").)*(""")', r"\1\2", main, flags=re.S)
    if p != 1:
        raise ValueError("the privacy page has another shape now")
    live_only(block, main)
    return main


def fingerprint(main: str, cases: str, libraries: str) -> str:
    return hashlib.sha256("\0".join([without(main), cases, libraries]).encode("utf-8")).hexdigest()


def now() -> str:
    def read(*p): return open(os.path.join(HERE, *p), encoding="utf-8").read()
    return fingerprint(read("..", "main.py"), read("real_ai_cases.json"), read("..", "requirements.txt"))


def untouched() -> bool:
    try:
        return now() == json.load(open(KEPT, encoding="utf-8"))["fingerprint"]
    except (OSError, ValueError, KeyError, SyntaxError):
        return False   # not sure: ask the real AI


if __name__ == "__main__":
    print(json.dumps({"server": re.search(r'^SERVER_VERSION = "([0-9.]+)"$', open(os.path.join(HERE, "..", "main.py"), encoding="utf-8").read(), re.M).group(1), "fingerprint": now()}))
